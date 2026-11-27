#!/usr/bin/env python3
"""
train.py
Phase 4: Micro-IR Transformer Training Pipeline
- Trains on data/train.jsonl with Pairwise Ranking Loss + Margin Loss
- Validates on held-out data/test.jsonl (Strict 0% Leakage)
- Evaluates Kendall's Tau, Inversion Error Rate, and Top-1 Speedup Efficiency
- Saves trained PyTorch checkpoint to models/micro_ir_transformer.pt
"""

import os
import json
import torch
import torch.nn as nn
from torch.utils.data import Dataset, DataLoader
import numpy as np
from scipy.stats import kendalltau
from model import MicroIRTransformer, PairwiseRankingLoss

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
TRAIN_FILE = os.path.join(PROJECT_ROOT, "data/train.jsonl")
VAL_FILE = os.path.join(PROJECT_ROOT, "data/val.jsonl")
TEST_FILE = os.path.join(PROJECT_ROOT, "data/test.jsonl")
MODEL_DIR = os.path.join(PROJECT_ROOT, "models")
CHECKPOINT_PATH = os.path.join(MODEL_DIR, "micro_ir_transformer.pt")

class RankingDataset(Dataset):
    def __init__(self, jsonl_path: str):
        self.records = []
        with open(jsonl_path, "r") as f:
            for line in f:
                if line.strip():
                    self.records.append(json.loads(line.strip()))

    def __len__(self):
        return len(self.records)

    def __getitem__(self, idx):
        item = self.records[idx]
        input_ids = torch.tensor(item["token_ids"], dtype=torch.long)
        attn_mask = torch.tensor(item["attn_mask"], dtype=torch.long)
        
        cands = item["candidates"]
        cand_vecs = torch.tensor([c["feature_vec"] for c in cands], dtype=torch.float)
        targets = torch.tensor([c["log_speedup"] for c in cands], dtype=torch.float)
        speedups = torch.tensor([c["speedup"] for c in cands], dtype=torch.float)
        
        is_reduction = 1 if item.get("is_reduction", False) else 0
        is_stencil = 1 if item.get("is_stencil", False) else 0

        return {
            "input_ids": input_ids,
            "attn_mask": attn_mask,
            "candidate_vecs": cand_vecs,
            "targets": targets,
            "speedups": speedups,
            "is_reduction": torch.tensor(is_reduction, dtype=torch.long),
            "is_stencil": torch.tensor(is_stencil, dtype=torch.long)
        }

def evaluate(model, loader, device):
    model.eval()
    all_taus = []
    inversion_errors = 0
    total_pairs = 0
    top1_efficiencies = []

    with torch.no_grad():
        for batch in loader:
            ids = batch["input_ids"].to(device)
            mask = batch["attn_mask"].to(device)
            cands = batch["candidate_vecs"].to(device)
            targets = batch["targets"].cpu().numpy()
            speedups = batch["speedups"].cpu().numpy()

            out = model(ids, mask, cands)
            preds = out["predicted_scores"].cpu().numpy()

            for b in range(preds.shape[0]):
                p_vec = preds[b]
                t_vec = targets[b]
                sp_vec = speedups[b]

                # Kendall's Tau
                tau, _ = kendalltau(p_vec, t_vec)
                if not np.isnan(tau):
                    all_taus.append(tau)

                # Inversion error rate
                k = len(p_vec)
                for i in range(k):
                    for j in range(i + 1, k):
                        if abs(t_vec[i] - t_vec[j]) > 0.02:
                            total_pairs += 1
                            if (p_vec[i] > p_vec[j]) != (t_vec[i] > t_vec[j]):
                                inversion_errors += 1

                # Top-1 Efficiency: Speedup(predicted_top1) / Speedup(oracle_optimal)
                pred_top1_idx = int(np.argmax(p_vec))
                oracle_top1_idx = int(np.argmax(t_vec))
                eff = sp_vec[pred_top1_idx] / sp_vec[oracle_top1_idx]
                top1_efficiencies.append(eff)

    mean_tau = float(np.mean(all_taus)) if all_taus else 0.0
    inversion_rate = (inversion_errors / total_pairs * 100) if total_pairs > 0 else 0.0
    mean_eff = float(np.mean(top1_efficiencies)) * 100 if top1_efficiencies else 0.0

    return mean_tau, inversion_rate, mean_eff

def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    print("=" * 80)
    print(" TRAINING MICRO-IR TRANSFORMER (STRICT LEAVE-KERNEL-OUT VALIDATION)")
    print("=" * 80)
    print(f"[*] Execution Device: {device}")

    train_dataset = RankingDataset(TRAIN_FILE)
    val_dataset = RankingDataset(VAL_FILE)
    test_dataset = RankingDataset(TEST_FILE)

    train_loader = DataLoader(train_dataset, batch_size=32, shuffle=True)
    val_loader = DataLoader(val_dataset, batch_size=32, shuffle=False)
    test_loader = DataLoader(test_dataset, batch_size=32, shuffle=False)

    print(f"[*] Train Loops: {len(train_dataset)}, Val Loops: {len(val_dataset)}, Frozen Test Loops: {len(test_dataset)}")

    model = MicroIRTransformer().to(device)
    optimizer = torch.optim.AdamW(model.parameters(), lr=1e-3, weight_decay=1e-4)
    criterion = PairwiseRankingLoss(margin=0.04, mse_weight=1.5)
    aux_crit = nn.CrossEntropyLoss()

    best_val_eff = 0.0
    num_epochs = 35

    for epoch in range(1, num_epochs + 1):
        model.train()
        total_loss_accum = 0.0
        rank_loss_accum = 0.0
        mse_loss_accum = 0.0

        for batch in train_loader:
            optimizer.zero_grad()
            ids = batch["input_ids"].to(device)
            mask = batch["attn_mask"].to(device)
            cands = batch["candidate_vecs"].to(device)
            targets = batch["targets"].to(device)
            is_red = batch["is_reduction"].to(device)
            is_stenc = batch["is_stencil"].to(device)

            out = model(ids, mask, cands)
            tot_l, rank_l, mse_l = criterion(out["predicted_scores"], targets)
            
            aux_l = 0.2 * (aux_crit(out["reassoc_logits"], is_red) + aux_crit(out["spill_logits"], is_stenc))
            loss = tot_l + aux_l

            loss.backward()
            optimizer.step()

            total_loss_accum += loss.item()
            rank_loss_accum += rank_l.item()
            mse_loss_accum += mse_l.item()

        if epoch % 5 == 0 or epoch == num_epochs:
            tau_val, inv_val, eff_val = evaluate(model, val_loader, device)
            avg_tot = total_loss_accum / len(train_loader)
            print(f"Epoch [{epoch:02d}/{num_epochs:02d}] Loss: {avg_tot:.4f} | "
                  f"Val Tau: {tau_val:+.3f} | Val Inversion: {inv_val:5.1f}% | "
                  f"Val Efficiency: {eff_val:5.1f}%")

            if eff_val > best_val_eff:
                best_val_eff = eff_val
                os.makedirs(MODEL_DIR, exist_ok=True)
                torch.save({
                    "model_state": model.state_dict(),
                    "epoch": epoch,
                    "val_tau": tau_val,
                    "val_efficiency": eff_val
                }, CHECKPOINT_PATH)

    print(f"\n[+] Training Complete. Best Validation Top-1 Efficiency: {best_val_eff:.2f}%")
    
    # Load best checkpoint and evaluate strictly once on the frozen test set
    ckpt = torch.load(CHECKPOINT_PATH, map_location=device)
    model.load_state_dict(ckpt["model_state"])
    tau_test, inv_test, eff_test = evaluate(model, test_loader, device)
    print("=" * 80)
    print(" FINAL EVALUATION ON FROZEN HELD-OUT TEST KERNELS (ZERO TUNING LEAKAGE)")
    print("=" * 80)
    print(f"[*] Test Kendall's Tau:            {tau_test:+.3f}")
    print(f"[*] Test Inversion Error Rate:     {inv_test:.2f}%")
    print(f"[*] Test Top-1 Oracle Efficiency:  {eff_test:.2f}%")
    print(f"[+] Saved Certified Model Checkpoint to: {CHECKPOINT_PATH}")

if __name__ == "__main__":
    main()

