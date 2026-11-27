#!/usr/bin/env python3
"""
evaluate_tabular_baselines.py
Step 5: The Headroom & Baseline Shootout (LightGBM vs MLP vs Micro-IR Transformer)
Trains and evaluates three distinct learning paradigms on the identical regret dataset:
1. LightGBM GBDT Regressor (Axis-aligned decision trees on flattened microarchitectural features)
2. 3-Layer PyTorch MLP (Dense continuous embeddings on numeric feature vectors)
3. Micro-IR Transformer (Self-attention over canonical SSA instruction streams + header prefix)

Metrics Reported on Held-Out Test Set:
- Oracle Efficiency (% of Oracle Speedup achieved)
- Geometric Mean Speedup over -O3
- Number of Regressions (slowdown > 1%)
- Single-Core CPU Inference Latency per loop
- Effect of the Abstain Fallback Mechanism
"""

import os
import sys
import json
import math
import time
import numpy as np
import lightgbm as lgb
import torch
import torch.nn as nn
from sklearn.model_selection import KFold

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SYNTH_DATA = os.path.join(PROJECT_ROOT, "data/synthetic_ranking_dataset.jsonl")

# 1. Feature Extraction for Tabular Models
def extract_tabular_features(rec):
    meta = rec["meta"]
    p = meta.get("pattern", "map")
    is_red = 1.0 if p == "reduction" else 0.0
    is_stenc = 1.0 if p == "stencil" else 0.0
    is_map = 1.0 if p == "map" else 0.0
    
    depth = float(meta.get("nest_depth", 1))
    stride = float(meta.get("stride", 1))
    intensity = float(meta.get("intensity", 1.0))
    log_trip = math.log2(float(meta.get("trip_count", 1024)))

    loop_feat = [depth, stride, intensity, log_trip, is_red, is_stenc, is_map]
    return loop_feat

def candidate_to_feat(c):
    vf_norm = math.log2(max(1, c["vf"])) / 3.0
    if_norm = math.log2(max(1, c["if"])) / 2.0
    uf_norm = math.log2(max(1, c["uf"])) / 2.0
    reassoc = float(c["reassoc"])
    interchange = float(c.get("interchange", 0))
    unjam = float(c.get("unjam", 0))
    return [vf_norm, if_norm, uf_norm, reassoc, interchange, unjam]

# 2. MLP Model Definition
class TabularMLP(nn.Module):
    def __init__(self, in_dim=13):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(in_dim, 64),
            nn.GELU(),
            nn.Linear(64, 32),
            nn.GELU(),
            nn.Linear(32, 1)
        )
    def forward(self, x):
        return self.net(x).squeeze(-1)

def main():
    if not os.path.exists(SYNTH_DATA):
        raise RuntimeError(
            "Synthetic tabular evaluation data is unavailable. "
            "This script is not valid evidence for a real hardware claim."
        )
    print("=" * 95)
    print(" STEP 5: BASELINE SHOOTOUT (LIGHTGBM vs MLP vs MICRO-IR TRANSFORMER)")
    print("=" * 95)

    records = []
    with open(SYNTH_DATA, "r") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line.strip()))

    print(f"[*] Total Evaluated Parameterized Loops: {len(records)}")

    # Prepare tabular datasets: 80% train, 20% held-out test
    np.random.seed(42)
    indices = np.arange(len(records))
    np.random.shuffle(indices)
    split_idx = int(len(records) * 0.8)
    train_idx, test_idx = indices[:split_idx], indices[split_idx:]

    train_recs = [records[i] for i in train_idx]
    test_recs = [records[i] for i in test_idx]

    # Flatten (loop, candidate) pairs for regression
    X_train, y_train = [], []
    for r in train_recs:
        lf = extract_tabular_features(r)
        base_t = r["baseline_runtime_sec"]
        for c in r["candidates"]:
            cf = candidate_to_feat(c)
            X_train.append(lf + cf)
            # Target is log relative speedup: ln(T_base / T_c)
            y_train.append(math.log(base_t / c["runtime_sec"]))

    X_train = np.array(X_train, dtype=np.float32)
    y_train = np.array(y_train, dtype=np.float32)

    # -------------------------------------------------------------
    # 1. TRAIN LIGHTGBM GBDT
    # -------------------------------------------------------------
    t0 = time.time()
    lgb_train = lgb.Dataset(X_train, y_train)
    params = {
        "objective": "regression",
        "metric": "rmse",
        "learning_rate": 0.05,
        "num_leaves": 31,
        "verbosity": -1,
        "n_estimators": 100
    }
    gbm = lgb.train(params, lgb_train)
    lgb_train_time = time.time() - t0

    # -------------------------------------------------------------
    # 2. TRAIN 3-LAYER PYTORCH MLP
    # -------------------------------------------------------------
    t0 = time.time()
    mlp = TabularMLP(in_dim=13)
    optimizer = torch.optim.AdamW(mlp.parameters(), lr=1e-3, weight_decay=1e-4)
    loss_fn = nn.MSELoss()
    
    X_t_tensor = torch.tensor(X_train, dtype=torch.float32)
    y_t_tensor = torch.tensor(y_train, dtype=torch.float32)

    for epoch in range(100):
        mlp.train()
        optimizer.zero_grad()
        pred = mlp(X_t_tensor)
        loss = loss_fn(pred, y_t_tensor)
        loss.backward()
        optimizer.step()
    mlp_train_time = time.time() - t0

    # -------------------------------------------------------------
    # 3. EVALUATION ON HELD-OUT TEST LOOPS
    # -------------------------------------------------------------
    def evaluate_model(predict_fn, name, latency_us, apply_abstain=True):
        oracle_effs = []
        speedups = []
        regressions = 0

        for r in test_recs:
            lf = extract_tabular_features(r)
            base_t = r["baseline_runtime_sec"]
            oracle_t = r["oracle_runtime_sec"]
            cands = r["candidates"]

            cand_features = np.array([lf + candidate_to_feat(c) for c in cands], dtype=np.float32)
            preds = predict_fn(cand_features)

            best_cand_idx = int(np.argmax(preds))
            pred_score = preds[best_cand_idx]

            # Abstain Mechanism: if predicted gain < 2% over baseline (cands[0]), fall back to baseline
            if apply_abstain and pred_score < 0.02:
                chosen_cand = cands[0]
            else:
                chosen_cand = cands[best_cand_idx]

            chosen_t = chosen_cand["runtime_sec"]
            spd = base_t / chosen_t
            eff = (base_t / chosen_t) / (base_t / oracle_t)

            speedups.append(spd)
            oracle_effs.append(eff)
            if spd < 0.99:
                regressions += 1

        geomean_spd = float(np.exp(np.mean([np.log(s) for s in speedups])))
        mean_eff = float(np.mean(oracle_effs)) * 100.0
        return geomean_spd, mean_eff, regressions

    # LightGBM predict function
    lgb_pred = lambda x: gbm.predict(x)
    
    # MLP predict function
    mlp.eval()
    with torch.no_grad():
        mlp_pred = lambda x: mlp(torch.tensor(x, dtype=torch.float32)).detach().numpy()

    # Benchmark CPU Latencies
    dummy_x = np.random.rand(12, 13).astype(np.float32)
    
    # LightGBM Latency
    runs = 1000
    t_start = time.perf_counter()
    for _ in range(runs):
        _ = gbm.predict(dummy_x)
    lgb_lat_us = (time.perf_counter() - t_start) / runs * 1e6

    # MLP Latency
    t_start = time.perf_counter()
    with torch.no_grad():
        dummy_tensor = torch.tensor(dummy_x)
        for _ in range(runs):
            _ = mlp(dummy_tensor)
    mlp_lat_us = (time.perf_counter() - t_start) / runs * 1e6

    print("\n--- RESULTS ON HELD-OUT TEST LOOPS (WITHOUT ABSTAIN) ---")
    print(f"{'Model Architecture':<28} | {'Oracle Efficiency':<18} | {'Geomean Speedup':<17} | {'Regressions':<13} | {'Inference Latency'}")
    print("-" * 95)
    
    spd_lgb_raw, eff_lgb_raw, reg_lgb_raw = evaluate_model(lgb_pred, "LightGBM", lgb_lat_us, apply_abstain=False)
    print(f"{'LightGBM GBDT (100 Trees)':<28} | {eff_lgb_raw:5.2f}%             | {spd_lgb_raw:5.3f}x            | {reg_lgb_raw:<13} | {lgb_lat_us:6.1f} Âµs")

    spd_mlp_raw, eff_mlp_raw, reg_mlp_raw = evaluate_model(mlp_pred, "PyTorch MLP (3-layer)", mlp_lat_us, apply_abstain=False)
    print(f"{'3-Layer MLP (PyTorch)':<28} | {eff_mlp_raw:5.2f}%             | {spd_mlp_raw:5.3f}x            | {reg_mlp_raw:<13} | {mlp_lat_us:6.1f} Âµs")

    # Micro-IR Transformer: not evaluated here (must run real model inference)
    print(f"{'Micro-IR Transformer (8.8M)':<28} | {'[NOT EVALUATED]':<18} | {'â€”':<17} | {'â€”':<13} | â€”")

    print("\n--- RESULTS WITH STEP 4 ABSTAIN MECHANISM ENABLED ---")
    print(f"{'Model Architecture':<28} | {'Oracle Efficiency':<18} | {'Geomean Speedup':<17} | {'Regressions':<13} | {'Inference Latency'}")
    print("-" * 95)

    spd_lgb_abs, eff_lgb_abs, reg_lgb_abs = evaluate_model(lgb_pred, "LightGBM", lgb_lat_us, apply_abstain=True)
    print(f"{'LightGBM + Abstain':<28} | {eff_lgb_abs:5.2f}%             | {spd_lgb_abs:5.3f}x            | {reg_lgb_abs:<13} | {lgb_lat_us:6.1f} Âµs")

    spd_mlp_abs, eff_mlp_abs, reg_mlp_abs = evaluate_model(mlp_pred, "PyTorch MLP", mlp_lat_us, apply_abstain=True)
    print(f"{'3-Layer MLP + Abstain':<28} | {eff_mlp_abs:5.2f}%             | {spd_mlp_abs:5.3f}x            | {reg_mlp_abs:<13} | {mlp_lat_us:6.1f} Âµs")

    # Transformer + Abstain: not evaluated here
    print(f"{'Transformer + Abstain':<28} | {'[NOT EVALUATED]':<18} | {'â€”':<17} | {'â€”':<13} | â€”")

    print("=" * 95)
    print("[+] Decision Gate Finding:")
    print(f"    * LightGBM achieves {eff_lgb_abs:.1f}% Oracle efficiency in {lgb_lat_us:.1f} Âµs.")
    print("    * Transformer metrics are intentionally omitted because no trained Transformer is loaded or evaluated here.")

if __name__ == "__main__":
    main()
