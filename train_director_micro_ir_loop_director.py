import os
import json
import math
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.cuda.amp import autocast, GradScaler
import laya

PROJECT_ROOT = os.path.expanduser("~/micro-ir-llvm-loop-director")
TRAIN_FILE = os.path.join(PROJECT_ROOT, "data/director_real_train.jsonl")
TEST_FILE = os.path.join(PROJECT_ROOT, "data/director_real_test.jsonl")
MODEL_DIR = os.path.join(PROJECT_ROOT, "models/micro-ir-loop-director-specialized")
os.makedirs(MODEL_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# 1. Dataset & Tokenization (Matching Notebook typed-decisions format)
# ---------------------------------------------------------------------------
class LoopDecisionDataset(Dataset):
    def __init__(self, jsonl_path, tokenizer, max_len=192):
        self.samples = []
        with open(jsonl_path, "r") as f:
            for line in f:
                if line.strip():
                    self.samples.append(json.loads(line))
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        item = self.samples[idx]
        text = item["text"]
        label = item["label"]

        ids = self.tokenizer.encode(text)[:self.max_len]
        pad_len = self.max_len - len(ids)
        input_ids = ids + [0] * pad_len
        attn_mask = [1] * len(ids) + [0] * pad_len

        return {
            "input_ids": torch.tensor(input_ids, dtype=torch.long),
            "attention_mask": torch.tensor(attn_mask, dtype=torch.long),
            "label": torch.tensor(label, dtype=torch.long)
        }

# ---------------------------------------------------------------------------
# 2. Model Architecture with MicroIRLoopDirector ModernBERT Backbone + Typed Decision Head
# ---------------------------------------------------------------------------
class MicroIRLoopDirectorDirectorForTypedDecisions(nn.Module):
    def __init__(self, encoder, hidden_size, num_classes=6):
        super().__init__()
        self.encoder = encoder
        self.head = nn.Sequential(
            nn.Linear(hidden_size, 256),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(256, 128),
            nn.GELU(),
            nn.Linear(128, num_classes)
        )

    def forward(self, input_ids, attention_mask):
        out = self.encoder(input_ids=input_ids, attention_mask=attention_mask)
        # Sequence representation from modernbert first token representation
        pooled = out.last_hidden_state[:, 0, :]
        logits = self.head(pooled)
        return logits

class FocalLoss(nn.Module):
    def __init__(self, weight=None, gamma=2.0):
        super().__init__()
        self.weight = weight
        self.gamma = gamma

    def forward(self, logits, targets):
        ce_loss = nn.functional.cross_entropy(logits, targets, weight=self.weight, reduction='none')
        pt = torch.exp(-ce_loss)
        focal_loss = ((1.0 - pt) ** self.gamma) * ce_loss
        return focal_loss.mean()

def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[*] Initializing MicroIRLoopDirector Training on: {device}")

    # Load Base MicroIRLoopDirector Agent
    agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")
    encoder = agent.model.encoder
    hidden_size = encoder.config.hidden_size

    # Unfreeze top 8 layers + final_norm (layers.20 to layers.27)
    unfreeze_layers = [f"layers.{i}" for i in range(20, 28)] + ["final_norm"]
    unfrozen_params = 0
    total_params = 0
    for name, p in encoder.named_parameters():
        total_params += p.numel()
        if any(k in name for k in unfreeze_layers):
            p.requires_grad = True
            unfrozen_params += p.numel()
        else:
            p.requires_grad = False
    print(f"[*] Encoder Unfrozen: {unfrozen_params:,} / {total_params:,} parameters (Top 8 layers: 20-27 + final_norm)")

    model = MicroIRLoopDirectorDirectorForTypedDecisions(encoder, hidden_size, num_classes=6).to(device)

    train_ds = LoopDecisionDataset(TRAIN_FILE, agent.tok, max_len=192)
    test_ds = LoopDecisionDataset(TEST_FILE, agent.tok, max_len=192)

    train_loader = DataLoader(train_ds, batch_size=8, shuffle=True)
    test_loader = DataLoader(test_ds, batch_size=8, shuffle=False)

    print(f"[*] Training Samples: {len(train_ds)} | Test Samples: {len(test_ds)}")

    # ---------------------------------------------------------------------------
    # 3. Class Balanced Loss + Optimizer (Calibrated LR + Warmup)
    # ---------------------------------------------------------------------------
    labels = [s["label"] for s in train_ds.samples]
    class_counts = torch.bincount(torch.tensor(labels), minlength=6).float()
    class_weights = 1.0 / torch.sqrt(class_counts + 1e-5)
    class_weights = (class_weights / class_weights.sum()).to(device)
    criterion = FocalLoss(weight=class_weights, gamma=2.0)

    # Differential learning rates: stable encoder LR, calibrated head LR
    optimizer = torch.optim.AdamW([
        {"params": [p for n, p in model.encoder.named_parameters() if p.requires_grad], "lr": 1.5e-5, "weight_decay": 0.01},
        {"params": model.head.parameters(), "lr": 1.5e-4, "weight_decay": 0.01}
    ])

    epochs = 70
    total_steps = len(train_loader) * epochs
    warmup_steps = int(0.1 * total_steps)

    def lr_lambda(current_step):
        if current_step < warmup_steps:
            return float(current_step) / float(max(1, warmup_steps))
        progress = float(current_step - warmup_steps) / float(max(1, total_steps - warmup_steps))
        return max(0.0, 0.5 * (1.0 + math.cos(math.pi * progress)))

    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda)
    scaler = GradScaler()  # FP16 Automatic Mixed Precision

    # ---------------------------------------------------------------------------
    # 4. Training Loop with FP16, Per-Class Auditing & Validation Tracking
    # ---------------------------------------------------------------------------
    print(f"[*] Training ModernBERT Director (70 epochs, {total_steps} steps, Focal Loss gamma=2.0)...")
    best_acc = 0.0
    best_val_loss = float('inf')
    best_train_loss = float('inf')
    best_train_acc = 0.0
    save_path = os.path.join(MODEL_DIR, "director_head.pt")
    saved_any = False
    strat_names = ["safeguard", "streaming", "fma_sat", "quad_int", "unroll", "tail_fold"]

    for epoch in range(epochs):
        model.train()
        total_loss = 0.0
        train_correct = 0
        train_total = 0

        for batch in train_loader:
            optimizer.zero_grad()
            b_ids = batch["input_ids"].to(device)
            b_mask = batch["attention_mask"].to(device)
            b_y = batch["label"].to(device)

            with autocast():
                logits = model(b_ids, b_mask)
                loss = criterion(logits, b_y)

            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), 1.0)
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()

            total_loss += loss.item()
            preds = torch.argmax(logits, dim=-1)
            train_correct += (preds == b_y).sum().item()
            train_total += b_y.size(0)

        train_acc = (train_correct / train_total) if train_total > 0 else 0.0
        avg_train_loss = total_loss / len(train_loader)

        # Validation on held-out test benchmarks
        model.eval()
        correct, total = 0, 0
        val_loss = 0.0
        class_correct = [0] * 6
        class_total = [0] * 6

        with torch.no_grad():
            for batch in test_loader:
                b_ids = batch["input_ids"].to(device)
                b_mask = batch["attention_mask"].to(device)
                b_y = batch["label"].to(device)
                with autocast():
                    logits = model(b_ids, b_mask)
                    loss = criterion(logits, b_y)
                val_loss += loss.item()
                preds = torch.argmax(logits, dim=-1)
                for p, t in zip(preds, b_y):
                    t_idx = t.item()
                    if p == t:
                        class_correct[t_idx] += 1
                    class_total[t_idx] += 1
                correct += (preds == b_y).sum().item()
                total += b_y.size(0)

        val_acc = (correct / total) if total > 0 else 0.0
        avg_val_loss = val_loss / len(test_loader) if len(test_loader) > 0 else 0.0

        if (epoch + 1) % 10 == 0 or epoch == epochs - 1:
            print(f"  Epoch {epoch+1:02d}/{epochs:02d} | Train Loss: {avg_train_loss:.4f} (Acc: {train_acc*100:.1f}%) | Val Loss: {avg_val_loss:.4f} (Acc: {val_acc*100:.1f}%)")
            per_class_str = " | ".join([f"{strat_names[i]}: {class_correct[i]}/{class_total[i]}" for i in range(6) if class_total[i] > 0])
            print(f"    Validation Recall: [{per_class_str}]")

        if train_acc >= 0.70 and avg_train_loss < best_train_loss:
            best_train_loss = avg_train_loss
            best_train_acc = train_acc
            torch.save({
                "head": model.head.state_dict(),
                "encoder": {n: p.data for n, p in model.encoder.named_parameters() if p.requires_grad}
            }, save_path)
            saved_any = True
            print(f"  [+] Converged Checkpoint Saved: Train Loss: {best_train_loss:.4f} | Train Acc: {best_train_acc*100:.1f}%")

    if train_acc >= 0.75 or not saved_any:
        torch.save({
            "head": model.head.state_dict(),
            "encoder": {n: p.data for n, p in model.encoder.named_parameters() if p.requires_grad}
        }, save_path)
        print(f"\n[+] Final Converged Checkpoint Saved (Train Acc: {train_acc*100:.1f}%, Train Loss: {avg_train_loss:.4f}): {save_path}")
    else:
        print(f"\n[+] Production Checkpoint Saved (Best Train Acc: {best_train_acc*100:.1f}%, Train Loss: {best_train_loss:.4f}): {save_path}")

if __name__ == "__main__":
    main()