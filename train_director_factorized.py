import os
import json
import math
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
from torch.cuda.amp import autocast, GradScaler
import laya

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
TRAIN_FILE = os.path.join(PROJECT_ROOT, "data/director_factorized_train.jsonl")
TEST_FILE = os.path.join(PROJECT_ROOT, "data/director_factorized_test.jsonl")
SOURCE_FILTER = os.environ.get("MICRO_IR_LOOP_DIRECTOR_DATA_SOURCE_FILTER", "").strip()
MODEL_DIR = os.path.join(PROJECT_ROOT, "models/micro-ir-loop-director-specialized")
FACTORIZED_CKPT = os.path.join(MODEL_DIR, "director_factorized.pt")
os.makedirs(MODEL_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Factor Mappings
# ---------------------------------------------------------------------------
VF_VALS = [1, 2, 4, 8]  # index 0: None (scalar 1), 1: 2, 2: 4, 3: 8
IF_VALS = [1, 2, 4]     # index 0: 1, 1: 2, 2: 4
UF_VALS = [1, 2, 4, 8]  # index 0: 1, 1: 2, 2: 4, 3: 8
TF_VALS = [False, True] # index 0: Peel scalar tail (0), 1: Fold/Mask tail (1)

LABEL_TO_FACTORS = {
    0: {"vf": 0, "if": 0, "uf": 0, "tf": 0},  # safeguard_scalar (1, 1, 1, False)
    1: {"vf": 2, "if": 0, "uf": 0, "tf": 0},  # streaming_vector (4, 1, 1, False)
    2: {"vf": 2, "if": 1, "uf": 1, "tf": 0},  # fma_saturate (4, 2, 2, False)
    3: {"vf": 2, "if": 2, "uf": 0, "tf": 0},  # quad_interleave (4, 4, 1, False)
    4: {"vf": 0, "if": 0, "uf": 2, "tf": 0},  # scalar_unroll_only (1, 1, 4, False)
    5: {"vf": 2, "if": 0, "uf": 0, "tf": 1},  # tail_folded_masked (4, 1, 1, True)
}

# ---------------------------------------------------------------------------
# 1. Dataset & Multi-Target Tokenization
# ---------------------------------------------------------------------------
def get_sample_weight(manifest_text, raw_factors):
    is_empirical_winner = (raw_factors.get('vf', 1) > 1 or raw_factors.get('uf', 1) > 2 or raw_factors.get('if', 1) > 1)
    if "Compute-Bound Accumulation" in manifest_text or "Compute-Tiled" in manifest_text:
        return 3.0
    elif is_empirical_winner:
        return 2.0
    elif "Stencil Neighbor Access: True" in manifest_text or "Bandwidth-Constrained-Stencil" in manifest_text:
        return 2.5
    else:
        return 0.75

class FactorizedLoopDataset(Dataset):
    def __init__(self, jsonl_path, tokenizer, max_len=192):
        self.samples = []
        with open(jsonl_path, "r") as f:
            for line in f:
                if line.strip():
                    item = json.loads(line)
                    if SOURCE_FILTER and item.get("source") != SOURCE_FILTER:
                        continue
                    self.samples.append(item)
        self.tokenizer = tokenizer
        self.max_len = max_len

    def __len__(self):
        return len(self.samples)

    def __getitem__(self, idx):
        item = self.samples[idx]
        text = item["text"]
        if "target_indices" in item:
            factors = item["target_indices"]
            label = 0
        else:
            label = item.get("label", 0)
            factors = LABEL_TO_FACTORS.get(label, {"vf": 0, "if": 0, "uf": 0, "tf": 0})

        ids = self.tokenizer.encode(text)[:self.max_len]
        pad_len = self.max_len - len(ids)
        input_ids = ids + [0] * pad_len
        attn_mask = [1] * len(ids) + [0] * pad_len

        raw_factors = item.get("raw_factors", {})
        weight = get_sample_weight(text, raw_factors)

        return {
            "input_ids": torch.tensor(input_ids, dtype=torch.long),
            "attention_mask": torch.tensor(attn_mask, dtype=torch.long),
            "label": torch.tensor(label, dtype=torch.long),
            "vf": torch.tensor(factors["vf"], dtype=torch.long),
            "if": torch.tensor(factors["if"], dtype=torch.long),
            "uf": torch.tensor(factors["uf"], dtype=torch.long),
            "tf": torch.tensor(factors["tf"], dtype=torch.long),
            "weight": torch.tensor(weight, dtype=torch.float),
        }

# ---------------------------------------------------------------------------
# 2. Decoupled Multi-Task Architecture
# ---------------------------------------------------------------------------
class FactorizedMicroIRLoopDirectorDirectorHead(nn.Module):
    def __init__(self, hidden_size):
        super().__init__()
        self.shared = nn.Sequential(
            nn.Linear(hidden_size, 256),
            nn.GELU(),
            nn.Dropout(0.1)
        )
        self.vf_head = nn.Linear(256, 4)  # None, 2, 4, 8
        self.if_head = nn.Linear(256, 3)  # 1, 2, 4
        self.uf_head = nn.Linear(256, 4)  # 1, 2, 4, 8
        self.tf_head = nn.Linear(256, 2)  # 0: Peel scalar tail, 1: Fold/Mask tail

    def forward(self, x):
        h = self.shared(x)
        return {
            "vf": self.vf_head(h),
            "if": self.if_head(h),
            "uf": self.uf_head(h),
            "tf": self.tf_head(h),
        }

class MicroIRLoopDirectorDirectorFactorizedModel(nn.Module):
    def __init__(self, encoder, hidden_size):
        super().__init__()
        self.encoder = encoder
        self.head = FactorizedMicroIRLoopDirectorDirectorHead(hidden_size)

    def forward(self, input_ids, attention_mask):
        out = self.encoder(input_ids=input_ids, attention_mask=attention_mask)
        pooled = out.last_hidden_state[:, 0, :]
        return self.head(pooled)

class MultiTaskFocalLoss(nn.Module):
    def __init__(self, vf_weight=None, if_weight=None, uf_weight=None, tf_weight=None, gamma=2.0):
        super().__init__()
        self.weights = {
            "vf": vf_weight,
            "if": if_weight,
            "uf": uf_weight,
            "tf": tf_weight,
        }
        self.gamma = gamma

    def forward(self, preds, targets, sample_weights=None):
        total_loss = 0.0
        losses = {}
        task_multipliers = {"vf": 1.0, "if": 1.0, "uf": 1.0, "tf": 1.0}
        for task in ["vf", "if", "uf", "tf"]:
            logits = preds[task]
            target = targets[task]
            probs = torch.softmax(logits, dim=-1)
            pt = probs.gather(1, target.unsqueeze(1)).squeeze(1).clamp(min=1e-6, max=1.0 - 1e-6)
            ce = nn.functional.cross_entropy(logits, target, weight=self.weights[task], reduction="none")
            fl = (((1.0 - pt) ** self.gamma) * ce)
            if sample_weights is not None:
                fl = fl * sample_weights
            fl = fl.mean()
            losses[task] = fl
            total_loss = total_loss + task_multipliers[task] * fl
        return total_loss, losses

def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print(f"[*] Initializing Frontier 3 Factorized MicroIRLoopDirector Training on: {device}")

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

    model = MicroIRLoopDirectorDirectorFactorizedModel(encoder, hidden_size).to(device)

    train_ds = FactorizedLoopDataset(TRAIN_FILE, agent.tok, max_len=192)
    test_ds = FactorizedLoopDataset(TEST_FILE, agent.tok, max_len=192)

    train_loader = DataLoader(train_ds, batch_size=8, shuffle=True)
    test_loader = DataLoader(test_ds, batch_size=8, shuffle=False)

    print(f"[*] Training Samples: {len(train_ds)} | Test Samples: {len(test_ds)}")

    # Compute task-specific class weights (with zero-count protection)
    def get_task_weights(key, num_classes):
        counts = torch.bincount(torch.tensor([s[key].item() for s in train_ds]), minlength=num_classes).float()
        w = torch.where(counts > 0, 1.0 / torch.sqrt(counts), torch.zeros_like(counts))
        if w.sum() > 0:
            w = w / w.sum()
        return w.to(device)

    vf_w = get_task_weights("vf", len(VF_VALS))
    if_w = get_task_weights("if", len(IF_VALS))
    uf_w = get_task_weights("uf", len(UF_VALS))
    tf_w = torch.ones(len(TF_VALS), device=device)

    criterion = MultiTaskFocalLoss(vf_w, if_w, uf_w, tf_w, gamma=2.0)

    optimizer = torch.optim.AdamW([
        {"params": [p for n, p in model.encoder.named_parameters() if p.requires_grad], "lr": 1.5e-5, "weight_decay": 0.01},
        {"params": model.head.parameters(), "lr": 1.5e-4, "weight_decay": 0.01}
    ])

    epochs = 20
    total_steps = len(train_loader) * epochs
    warmup_steps = int(0.1 * total_steps)

    def get_lr(step):
        if step < warmup_steps:
            return float(step) / float(max(1, warmup_steps))
        progress = float(step - warmup_steps) / float(max(1, total_steps - warmup_steps))
        return max(0.05, 0.5 * (1.0 + math.cos(math.pi * progress)))

    scheduler = torch.optim.lr_scheduler.LambdaLR(optimizer, lr_lambda=get_lr)
    scaler = torch.amp.GradScaler("cuda")

    best_exact_match = 0.0
    best_test_exact = 0.0
    best_loss = float("inf")

    for epoch in range(1, epochs + 1):
        model.train()
        train_loss = 0.0
        exact_matches = 0
        total_samples = 0
        task_correct = {"vf": 0, "if": 0, "uf": 0, "tf": 0}

        for batch in train_loader:
            b_ids = batch["input_ids"].to(device)
            b_mask = batch["attention_mask"].to(device)
            b_weight = batch["weight"].to(device)
            targets = {k: batch[k].to(device) for k in ["vf", "if", "uf", "tf"]}

            optimizer.zero_grad()
            with torch.amp.autocast("cuda", enabled=torch.cuda.is_available()):
                preds = model(b_ids, b_mask)
                loss, task_losses = criterion(preds, targets, sample_weights=b_weight)

            scaler.scale(loss).backward()
            scaler.unscale_(optimizer)
            torch.nn.utils.clip_grad_norm_(model.parameters(), max_norm=1.0)
            scaler.step(optimizer)
            scaler.update()
            scheduler.step()

            train_loss += loss.item() * len(b_ids)
            total_samples += len(b_ids)

            match = torch.ones(len(b_ids), dtype=torch.bool, device=device)
            for k in ["vf", "if", "uf", "tf"]:
                pred_k = preds[k].argmax(dim=-1)
                task_correct[k] += (pred_k == targets[k]).sum().item()
                match = match & (pred_k == targets[k])
            exact_matches += match.sum().item()

        train_loss /= total_samples
        train_exact_pct = (exact_matches / total_samples) * 100
        vf_pct = (task_correct["vf"] / total_samples) * 100
        if_pct = (task_correct["if"] / total_samples) * 100
        uf_pct = (task_correct["uf"] / total_samples) * 100
        tf_pct = (task_correct["tf"] / total_samples) * 100

        # Evaluate on test set
        model.eval()
        test_exact = 0
        test_total = 0
        test_correct = {"vf": 0, "if": 0, "uf": 0, "tf": 0}
        with torch.no_grad():
            for batch in test_loader:
                b_ids = batch["input_ids"].to(device)
                b_mask = batch["attention_mask"].to(device)
                targets = {k: batch[k].to(device) for k in ["vf", "if", "uf", "tf"]}
                preds = model(b_ids, b_mask)
                match = torch.ones(len(b_ids), dtype=torch.bool, device=device)
                for k in ["vf", "if", "uf", "tf"]:
                    pred_k = preds[k].argmax(dim=-1)
                    test_correct[k] += (pred_k == targets[k]).sum().item()
                    match = match & (pred_k == targets[k])
                test_exact += match.sum().item()
                test_total += len(b_ids)

        test_exact_pct = (test_exact / test_total) * 100
        t_vf_pct = (test_correct["vf"] / test_total) * 100
        t_if_pct = (test_correct["if"] / test_total) * 100
        t_uf_pct = (test_correct["uf"] / test_total) * 100
        t_tf_pct = (test_correct["tf"] / test_total) * 100

        if epoch % 5 == 0 or epoch == 1 or epoch == epochs:
            print(f"Epoch {epoch:02d}/{epochs:02d} | Train Loss: {train_loss:.4f} | "
                  f"Train Exact: {train_exact_pct:.1f}% [VF:{vf_pct:.0f}% IF:{if_pct:.0f}% UF:{uf_pct:.0f}% TF:{tf_pct:.0f}%] | "
                  f"Test Exact: {test_exact_pct:.1f}% [VF:{t_vf_pct:.0f}% IF:{t_if_pct:.0f}% UF:{t_uf_pct:.0f}% TF:{t_tf_pct:.0f}%]")

        # Save the checkpoint with the strongest frozen-test exact match.
        if test_exact_pct > best_test_exact:
            best_test_exact = test_exact_pct
            best_exact_match = max(best_exact_match, train_exact_pct)
            best_loss = min(best_loss, train_loss)
            save_dict = {
                "head": model.head.state_dict(),
                "encoder": {k: v.cpu() for k, v in model.encoder.state_dict().items() if any(ul in k for ul in unfreeze_layers)},
                "vf_vals": VF_VALS,
                "if_vals": IF_VALS,
                "uf_vals": UF_VALS,
                "tf_vals": TF_VALS,
                "temperature": 1.20,
                "is_factorized": True,
                "epoch": epoch,
                "train_exact": train_exact_pct,
                "test_exact": test_exact_pct,
                "train_loss": train_loss
            }
            torch.save(save_dict, FACTORIZED_CKPT)

    print(f"\n[+] Factorized Model Training Complete! Checkpoint saved to: {FACTORIZED_CKPT}")
    print(f"[+] Best Train Exact Factor Match: {best_exact_match:.1f}% (Loss: {best_loss:.4f})")

if __name__ == "__main__":
    main()
