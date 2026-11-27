#!/usr/bin/env python3
"""
evaluate_leak_free_ablation.py
Strict, Leakage-Free Tabular vs Sequence Ablation:
- Masks function names from manifest text
- Extracts full 18-feature representation for tabular models
- Evaluates with GroupKFold partitioned strictly by benchmark
- Reports accuracy separately on Empirical Winners vs Distilled Baselines
"""

import json
import re
import numpy as np
import lightgbm as lgb
import xgboost as xgb
from sklearn.model_selection import GroupKFold
from sklearn.metrics import accuracy_score
from collections import Counter

# 1. Full Feature Extractor (All 18 Manifest Dimensions)
REGIMES = [
    "Compute-Tiled-Contraction",
    "Bandwidth-Constrained-Stencil",
    "Irregular-Control-Flow",
    "Stream-Initialization"
]

def extract_full_features(text):
    def get_num(pattern, default=0.0):
        m = re.search(pattern, text)
        return float(m.group(1)) if m else default

    depth = get_num(r"Depth:\s*(\d+)")
    insts = get_num(r"Instructions:\s*(\d+)")
    trip = get_num(r"Trip Count:\s*(-?\d+)")
    flops = get_num(r"Operations:\s*(\d+)\s*FLOPs")
    int_ops = get_num(r"(\d+)\s*Integer Ops")
    loads = get_num(r"(\d+)\s*Loads")
    load_bytes = get_num(r"Loads\s*\((\d+)\s*bytes\)")
    stores = get_num(r"(\d+)\s*Stores")
    intensity = get_num(r"Intensity:\s*([\d\.]+)\s*FLOP/Byte")
    phis = get_num(r"Header PHIs:\s*(\d+)")
    
    is_stencil = 1.0 if "Stencil Neighbor Access: True" in text else 0.0
    is_reduction = 1.0 if "Reduction: True" in text else 0.0
    is_dynamic = 1.0 if "Dynamic Bound" in text else 0.0
    is_gather = 1.0 if ("Mixed Strided/Gather" in text or "Non-Unit Strided" in text) else 0.0
    is_double = 1.0 if "64-bit double" in text else 0.0

    # One-hot encode Regime
    regime_vec = [1.0 if f"Regime: {r}" in text else 0.0 for r in REGIMES]

    return [
        depth, insts, trip, flops, int_ops, loads, load_bytes, stores,
        intensity, phis, is_stencil, is_reduction, is_dynamic, is_gather, is_double
    ] + regime_vec

def mask_manifest_text(text):
    # Strip Function: <name> completely to prevent leakage
    return re.sub(r"Function:\s*[\w\.-]+\s*\|\s*", "Function: loop_body | ", text)

def main():
    # 2. Ingest Dataset
    X, groups, sources = [], [], []
    y_vf, y_if, y_uf, y_tf = [], [], [], []

    VF_MAP = {1: 0, 2: 1, 4: 2, 8: 3}
    IF_MAP = {1: 0, 2: 1, 4: 2}
    UF_MAP = {1: 0, 2: 1, 4: 2, 8: 3}

    with open("data/director_factorized_distilled.jsonl") as f:
        for line in f:
            if not line.strip(): continue
            d = json.loads(line)
            text = mask_manifest_text(d["text"])
            rf = d["raw_factors"]
            
            X.append(extract_full_features(text))
            groups.append(d.get("benchmark", "unknown"))
            sources.append(d.get("source", "unknown"))
            
            y_vf.append(VF_MAP.get(rf.get("vf", 1), 0))
            y_if.append(IF_MAP.get(rf.get("if", 1), 0))
            y_uf.append(UF_MAP.get(rf.get("uf", 1), 0))
            y_tf.append(1 if rf.get("tf", False) else 0)

    X = np.array(X, dtype=np.float32)
    groups = np.array(groups)
    sources = np.array(sources)
    y_vf = np.array(y_vf, dtype=np.int64)
    y_if = np.array(y_if, dtype=np.int64)
    y_uf = np.array(y_uf, dtype=np.int64)
    y_tf = np.array(y_tf, dtype=np.int64)

    # 3. 5-Fold GroupKFold Evaluation (Strict Benchmark Isolation)
    gkf = GroupKFold(n_splits=5)

    xgb_matches, lgb_matches, maj_matches = [], [], []
    winner_xgb_matches, winner_lgb_matches = [], []
    distill_xgb_matches, distill_lgb_matches = [], []

    print("=" * 75)
    print(f"RUNNING STRICT 5-FOLD GROUP-KFOLD (Unique Benchmarks: {len(set(groups))})")
    print(f"Total Loops: {len(X)} | Empirical Winners: {sum(sources == 'empirical_hardware_winner')} | Distilled: {sum(sources != 'empirical_hardware_winner')}")
    print("=" * 75)

    for fold, (tr_idx, te_idx) in enumerate(gkf.split(X, y_vf, groups)):
        X_tr, X_te = X[tr_idx], X[te_idx]
        src_te = sources[te_idx]
        is_winner = (src_te == "empirical_hardware_winner")

        # Majority class baseline
        maj_vf = Counter(y_vf[tr_idx]).most_common(1)[0][0]
        maj_if = Counter(y_if[tr_idx]).most_common(1)[0][0]
        maj_uf = Counter(y_uf[tr_idx]).most_common(1)[0][0]
        maj_match = (y_vf[te_idx] == maj_vf) & (y_if[te_idx] == maj_if) & (y_uf[te_idx] == maj_uf) & (y_tf[te_idx] == 0)
        maj_matches.append(np.mean(maj_match))

        # Train LightGBM per head
        def fit_lgb(y_tr, y_te):
            clf = lgb.LGBMClassifier(n_estimators=100, learning_rate=0.05, num_leaves=15, random_state=42, verbose=-1)
            clf.fit(X_tr, y_tr)
            return clf.predict(X_te)

        lgb_vf = fit_lgb(y_vf[tr_idx], y_vf[te_idx])
        lgb_if = fit_lgb(y_if[tr_idx], y_if[te_idx])
        lgb_uf = fit_lgb(y_uf[tr_idx], y_uf[te_idx])
        lgb_tf = fit_lgb(y_tf[tr_idx], y_tf[te_idx])

        lgb_m = (lgb_vf == y_vf[te_idx]) & (lgb_if == y_if[te_idx]) & (lgb_uf == y_uf[te_idx]) & (lgb_tf == y_tf[te_idx])
        lgb_matches.append(np.mean(lgb_m))
        if np.any(is_winner):
            winner_lgb_matches.append(np.mean(lgb_m[is_winner]))
        if np.any(~is_winner):
            distill_lgb_matches.append(np.mean(lgb_m[~is_winner]))

        # Train XGBoost per head
        def fit_xgb(y_tr, y_te):
            clf = xgb.XGBClassifier(n_estimators=100, learning_rate=0.05, max_depth=4, random_state=42, verbosity=0)
            clf.fit(X_tr, y_tr)
            return clf.predict(X_te)

        xgb_vf = fit_xgb(y_vf[tr_idx], y_vf[te_idx])
        xgb_if = fit_xgb(y_if[tr_idx], y_if[te_idx])
        xgb_uf = fit_xgb(y_uf[tr_idx], y_uf[te_idx])
        xgb_tf = fit_xgb(y_tf[tr_idx], y_tf[te_idx])

        xgb_m = (xgb_vf == y_vf[te_idx]) & (xgb_if == y_if[te_idx]) & (xgb_uf == y_uf[te_idx]) & (xgb_tf == y_tf[te_idx])
        xgb_matches.append(np.mean(xgb_m))
        if np.any(is_winner):
            winner_xgb_matches.append(np.mean(xgb_m[is_winner]))
        if np.any(~is_winner):
            distill_xgb_matches.append(np.mean(xgb_m[~is_winner]))

    print(f"Majority-Class Baseline Match:   {np.mean(maj_matches)*100:.2f}%")
    print(f"\nLightGBM Overall 4-Match:         {np.mean(lgb_matches)*100:.2f}%")
    print(f"  â”œâ”€ Empirical Winners (Holdout): {np.mean(winner_lgb_matches)*100:.2f}%")
    print(f"  â””â”€ Distilled Baselines (Holdout): {np.mean(distill_lgb_matches)*100:.2f}%")
    print(f"\nXGBoost Overall 4-Match:          {np.mean(xgb_matches)*100:.2f}%")
    print(f"  â”œâ”€ Empirical Winners (Holdout): {np.mean(winner_xgb_matches)*100:.2f}%")
    print(f"  â””â”€ Distilled Baselines (Holdout): {np.mean(distill_xgb_matches)*100:.2f}%")
    print("=" * 75)

if __name__ == "__main__":
    main()

