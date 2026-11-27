import os
import sys
import json
import torch
import laya

PROJECT_ROOT = os.path.expanduser("~/micro-ir-llvm-loop-director")
TRAIN_FILE = os.path.join(PROJECT_ROOT, "data/provable_train.jsonl")
MODEL_DIR = os.path.join(PROJECT_ROOT, "models/laya-compiler-provable")
os.makedirs(MODEL_DIR, exist_ok=True)

records = []
with open(TRAIN_FILE, "r") as f:
    for line in f:
        records.append(json.loads(line))

print(f"[*] Loaded {len(records)} 4-Pillar Provable training samples.")
print(f"[*] Sample Manifest:\n    '{records[0]['text']}'")

agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")
encoder = agent.model.encoder

device = next(encoder.parameters()).device
print(f"[+] Active Training Device: {device}")

for p in encoder.parameters():
    p.requires_grad = False
encoder.eval()

hidden_size = encoder.config.hidden_size
head = torch.nn.Sequential(
    torch.nn.Linear(hidden_size, 128),
    torch.nn.GELU(),
    torch.nn.Dropout(0.1),
    torch.nn.Linear(128, 2)
).to(device)

LABEL_MAP = {"safeguard_1x": 0, "unroll_2x": 0, "unroll_4x": 1}

texts = [r["text"] for r in records]
labels = [LABEL_MAP[r["target"]] for r in records]

encoded = [agent.tok.encode(t)[:192] for t in texts]
max_l = max(len(x) for x in encoded)
padded_ids = [x + [0] * (max_l - len(x)) for x in encoded]
attn_mask = [[1] * len(x) + [0] * (max_l - len(x)) for x in encoded]

input_ids = torch.tensor(padded_ids, dtype=torch.long)
attention_mask = torch.tensor(attn_mask, dtype=torch.long)
target_labels = torch.tensor(labels, dtype=torch.long)

dataset = torch.utils.data.TensorDataset(input_ids, attention_mask, target_labels)
dataloader = torch.utils.data.DataLoader(dataset, batch_size=8, shuffle=True)

weights = torch.tensor([1.0, 2.5]).to(device)
criterion = torch.nn.CrossEntropyLoss(weight=weights)
optimizer = torch.optim.AdamW(head.parameters(), lr=1e-3)
head.train()

print(f"[*] Fine-tuning ModernBERT on 4-Pillar Manifest ({device})...")
for epoch in range(25):
    total_loss = 0.0
    for b_ids, b_mask, b_y in dataloader:
        b_ids, b_mask, b_y = b_ids.to(device), b_mask.to(device), b_y.to(device)
        optimizer.zero_grad()
        with torch.no_grad():
            pooled = encoder(input_ids=b_ids, attention_mask=b_mask).last_hidden_state[:, 0, :]
        logits = head(pooled)
        loss = criterion(logits, b_y)
        loss.backward()
        optimizer.step()
        total_loss += loss.item()

    if (epoch + 1) % 5 == 0:
        print(f"  Epoch {epoch+1}/25 - Loss: {total_loss / len(dataloader):.4f}")

torch.save(head.state_dict(), os.path.join(MODEL_DIR, "compiler_head.pt"))
print(f"[+] Provable specialized model saved to: {MODEL_DIR}/compiler_head.pt")
