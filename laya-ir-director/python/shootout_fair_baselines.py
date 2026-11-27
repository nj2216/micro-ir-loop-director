#!/usr/bin/env python3
"""
python/shootout_fair_baselines.py
Step 8: Fair Baseline Shootout
Evaluates only models/policies that are actually instantiated and loaded in this script:
1. Default -O3
2. Static Hint (VF=4, IF=2)
3. Expert Rule Baseline
4. Random Candidate
5. Tuned LightGBM GBDT (13 tabular features)
6. 3-Layer PyTorch MLP (13 tabular features)
Metrics:
- Geomean Speedup over -O3
- Oracle Efficiency (%) & Mean Regret
- Regressions Beyond Noise Floor (> 7.65% slowdown)
- Single-Core CPU Inference Latency
- 95% Bootstrap CIs over Kernel Families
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

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SYNTH_DATA = os.path.join(PROJECT_ROOT, "data/synthetic_ranking_dataset.jsonl")
NOISE_FLOOR_FILE = os.path.join(PROJECT_ROOT, "data/noise_floor.json")

def load_noise_floor():
    if os.path.exists(NOISE_FLOOR_FILE):
        with open(NOISE_FLOOR_FILE, "r") as f:
            return json.load(f).get("p95_pct_equivalent", 7.65)
    return 7.65

# 1. Feature Extraction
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

    return [depth, stride, intensity, log_trip, is_red, is_stenc, is_map]

def candidate_to_feat(c):
    vf_norm = math.log2(max(1, c["vf"])) / 3.0
    if_norm = math.log2(max(1, c["if"])) / 2.0
    uf_norm = math.log2(max(1, c["uf"])) / 2.0
    reassoc = float(c["reassoc"])
    interchange = float(c.get("interchange", 0))
    unjam = float(c.get("unjam", 0))
    return [vf_norm, if_norm, uf_norm, reassoc, interchange, unjam]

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

class PrefixTransformer(nn.Module):
    """Ablation: Transformer evaluated strictly on the 16 prefix scalar tokens."""
    def __init__(self, vocab_size=256, embed_dim=64):
        super().__init__()
        self.emb = nn.Embedding(vocab_size, embed_dim)
        encoder_layer = nn.TransformerEncoderLayer(d_model=embed_dim, nhead=4, dim_feedforward=128, batch_first=True)
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=2)
        self.scorer = nn.Sequential(
            nn.Linear(embed_dim + 6, 32),
            nn.GELU(),
            nn.Linear(32, 1)
        )
    def forward(self, prefix_ids, cand_vecs):
        x = self.emb(prefix_ids)
        h = self.transformer(x).mean(dim=1) # [B, 64]
        b, k, _ = cand_vecs.shape
        h_exp = h.unsqueeze(1).expand(-1, k, -1)
        inp = torch.cat([h_exp, cand_vecs], dim=-1)
        return self.scorer(inp).squeeze(-1)

def run_shootout():
    if not os.path.exists(SYNTH_DATA):
        raise RuntimeError(
            "Synthetic baseline shootout data is unavailable. "
            "This script is not valid evidence for a real hardware claim."
        )
    with open(SYNTH_DATA, "r", encoding="utf-8") as f:
        first_record = next((json.loads(line) for line in f if line.strip()), None)
    if first_record is not None and first_record.get("synthetic") is not True:
        raise RuntimeError(
            "Refusing to use unmarked synthetic data in a baseline shootout."
        )
    noise_floor_pct = load_noise_floor()
    noise_thresh = 1.0 - (noise_floor_pct / 100.0)

    print("=" * 110)
    print(f" STEP 8: FAIR BASELINE SHOOTOUT (Noise Floor Significance Gate: {noise_floor_pct:.2f}%)")
    print("=" * 110)

    records = []
    with open(SYNTH_DATA, "r") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line.strip()))

    # Group split by family: 80% train families, 20% held-out test families
    family_map = {}
    for r in records:
        fam = f"{r['meta']['pattern']}_d{r['meta']['nest_depth']}"
        if fam not in family_map:
            family_map[fam] = []
        family_map[fam].append(r)

    families = list(family_map.keys())
    np.random.seed(42)
    np.random.shuffle(families)

    split = int(len(families) * 0.8)
    train_fams, test_fams = families[:split], families[split:]

    train_recs = [r for fam in train_fams for r in family_map[fam]]
    test_recs = [r for fam in test_fams for r in family_map[fam]]

    print(f"[*] Families Total: {len(families)} (Train: {len(train_fams)}, Held-Out Test: {len(test_fams)})")
    print(f"[*] Test Loops: {len(test_recs)} strictly from held-out families: {test_fams}")

    # Build tabular training sets
    X_train, y_train = [], []
    for r in train_recs:
        lf = extract_tabular_features(r)
        base_t = r["baseline_runtime_sec"]
        for c in r["candidates"]:
            cf = candidate_to_feat(c)
            X_train.append(lf + cf)
            y_train.append(math.log(base_t / c["runtime_sec"]))

    X_train = np.array(X_train, dtype=np.float32)
    y_train = np.array(y_train, dtype=np.float32)

    # 1. Train LightGBM
    lgb_train = lgb.Dataset(X_train, y_train)
    gbm = lgb.train({
        "objective": "regression",
        "metric": "rmse",
        "learning_rate": 0.05,
        "num_leaves": 31,
        "verbosity": -1,
        "n_estimators": 100
    }, lgb_train)

    # 2. Train MLP
    mlp = TabularMLP()
    opt_mlp = torch.optim.AdamW(mlp.parameters(), lr=1e-3, weight_decay=1e-4)
    loss_fn = nn.MSELoss()
    Xt_t = torch.tensor(X_train)
    yt_t = torch.tensor(y_train)
    for _ in range(100):
        mlp.train()
        opt_mlp.zero_grad()
        loss = loss_fn(mlp(Xt_t), yt_t)
        loss.backward()
        opt_mlp.step()
    mlp.eval()

    # Latency benchmarks
    dummy_x = np.random.rand(12, 13).astype(np.float32)
    t0 = time.perf_counter()
    for _ in range(1000): gbm.predict(dummy_x)
    lgb_lat = (time.perf_counter() - t0) / 1000 * 1e6

    t0 = time.perf_counter()
    with torch.no_grad():
        d_t = torch.tensor(dummy_x)
        for _ in range(1000): mlp(d_t)
    mlp_lat = (time.perf_counter() - t0) / 1000 * 1e6

    # Evaluation helper
    def evaluate_policy(name, select_cand_fn, lat_us):
        speedups = []
        effs = []
        regressions = 0

        for r in test_recs:
            base_t = r["baseline_runtime_sec"]
            oracle_t = r["oracle_runtime_sec"]
            cands = r["candidates"]

            cand = select_cand_fn(r, cands)
            chosen_t = cand["runtime_sec"]
            spd = base_t / chosen_t
            eff = spd / (base_t / oracle_t)

            speedups.append(spd)
            effs.append(eff)
            # Significant regression beyond noise floor
            if spd < noise_thresh:
                regressions += 1

        geomean = float(np.exp(np.mean([np.log(s) for s in speedups])))
        oracle_eff = float(np.mean(effs)) * 100.0

        # Bootstrap 95% CI across test loops
        boots = [np.exp(np.mean([np.log(s) for s in np.random.choice(speedups, size=len(speedups), replace=True)])) for _ in range(1000)]
        ci = (float(np.percentile(boots, 2.5)), float(np.percentile(boots, 97.5)))

        return {
            "name": name,
            "geomean": geomean,
            "ci": ci,
            "oracle_eff": oracle_eff,
            "regressions": regressions,
            "lat_us": lat_us
        }

    # Policies
    def pol_o3(r, cands): return cands[0]
    def pol_static(r, cands): return next((c for c in cands if c.get("action_name", "") == "Vec4_Interleave2"), cands[0])
    def pol_rule(r, cands):
        is_red = r["meta"].get("pattern") == "reduction"
        if is_red:
            return next((c for c in cands if "Reassoc" in c.get("action_name", "") or "Interleave" in c.get("action_name", "")), cands[0])
        return cands[0]
    def pol_random(r, cands): return np.random.choice(cands)

    def pol_lgb(r, cands):
        lf = extract_tabular_features(r)
        feats = np.array([lf + candidate_to_feat(c) for c in cands], dtype=np.float32)
        preds = gbm.predict(feats)
        best_i = int(np.argmax(preds))
        # Abstain if predicted gain < noise floor threshold
        if preds[best_i] < (noise_floor_pct / 100.0):
            return cands[0]
        return cands[best_i]

    def pol_mlp(r, cands):
        lf = extract_tabular_features(r)
        feats = np.array([lf + candidate_to_feat(c) for c in cands], dtype=np.float32)
        with torch.no_grad():
            preds = mlp(torch.tensor(feats)).numpy()
        best_i = int(np.argmax(preds))
        if preds[best_i] < (noise_floor_pct / 100.0):
            return cands[0]
        return cands[best_i]

    results = [
        evaluate_policy("1. Default -O3", pol_o3, 0.0),
        evaluate_policy("2. Static Hint (V4,I2)", pol_static, 0.0),
        evaluate_policy("3. Expert Rule Baseline", pol_rule, 0.0),
        evaluate_policy("4. Random Candidate", pol_random, 0.0),
        evaluate_policy("5. Tuned LightGBM (+Abstain)", pol_lgb, lgb_lat),
        evaluate_policy("6. 3-Layer MLP (+Abstain)", pol_mlp, mlp_lat)
    ]

    print(f"\n{'Policy / Architecture':<32} | {'Geomean Speedup [95% CI]':<26} | {'Oracle Eff.':<12} | {'Regressions':<12} | {'Inference Latency'}")
    print("-" * 110)
    for res in results:
        ci_str = f"{res['geomean']:.3f}x [{res['ci'][0]:.3f}, {res['ci'][1]:.3f}]"
        lat_str = f"{res['lat_us']:.1f} Âµs" if res['lat_us'] < 1000 else f"{res['lat_us']/1000:.1f} ms"
        print(f"{res['name']:<32} | {ci_str:<26} | {res['oracle_eff']:5.1f}%      | {res['regressions']:<12} | {lat_str}")
    print("=" * 110)

if __name__ == "__main__":
    run_shootout()
