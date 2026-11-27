#!/usr/bin/env python3
import json
import re
import numpy as np
import torch
import torch.nn as nn
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score
import lightgbm as lgb
import xgboost as xgb

# 1. Feature Extraction from Manifest Strings
def extract_numeric_features(text):
    def get_val(pattern, default=0.0):
        m = re.search(pattern, text)
        return float(m.group(1)) if m else default

    depth = get_val(r"Depth:\s*(\d+)")
    insts = get_val(r"Instructions:\s*(\d+)")
    trip = get_val(r"Trip Count:\s*(-?\d+)")
    flops = get_val(r"Operations:\s*(\d+)\s*FLOPs")
    int_ops = get_val(r"(\d+)\s*Integer Ops")
    loads = get_val(r"(\d+)\s*Loads")
    load_bytes = get_val(r"Loads\s*\((\d+)\s*bytes\)")
    intensity = get_val(r"Intensity:\s*([\d\.]+)\s*FLOP/Byte")
    
    is_stencil = 1.0 if "Stencil Neighbor Access: True" in text else 0.0
    is_reduction = 1.0 if "Reduction: True" in text else 0.0
    is_dynamic = 1.0 if "Dynamic Bound" in text else 0.0
    is_gather = 1.0 if "Mixed Strided/Gather" in text or "Non-Unit Strided" in text else 0.0

    return [depth, insts, trip, flops, int_ops, loads, load_bytes, intensity, is_stencil, is_reduction, is_dynamic, is_gather]

def main():
    X, y_vf, y_if, y_uf, y_tf = [], [], [], [], []
    benchmarks = []
    VF_MAP = {1: 0, 2: 1, 4: 2, 8: 3}
    IF_MAP = {1: 0, 2: 1, 4: 2}
    UF_MAP = {1: 0, 2: 1, 4: 2, 8: 3}

    dataset_path = "data/director_factorized_distilled.jsonl"
    with open(dataset_path) as f:
        for line in f:
            if not line.strip(): continue
            d = json.loads(line)
            X.append(extract_numeric_features(d["text"]))
            benchmarks.append(d.get("benchmark", "unknown"))
            rf = d["raw_factors"]
            y_vf.append(VF_MAP.get(rf.get("vf", 1), 0))
            y_if.append(IF_MAP.get(rf.get("if", 1), 0))
            y_uf.append(UF_MAP.get(rf.get("uf", 1), 0))
            y_tf.append(1 if rf.get("tf", False) else 0)

    X = np.array(X, dtype=np.float32)
    y_vf = np.array(y_vf, dtype=np.int64)
    y_if = np.array(y_if, dtype=np.int64)
    y_uf = np.array(y_uf, dtype=np.int64)
    y_tf = np.array(y_tf, dtype=np.int64)
    benchmarks = np.array(benchmarks)

    print("=" * 70)
    print(" EVALUATION PART 1: RANDOM SPLIT TABULAR BASELINES (85/15)")
    print("=" * 70)
    print(f"[*] Dataset samples: {len(X)}, Feature dimensions: {X.shape[1]}")

    X_train, X_test, vf_train, vf_test, if_train, if_test, uf_train, uf_test, tf_train, tf_test = train_test_split(
        X, y_vf, y_if, y_uf, y_tf, test_size=0.15, random_state=42
    )

    # ---------------- LightGBM Baselines ----------------
    def train_lgb(y_tr, y_te):
        clf = lgb.LGBMClassifier(n_estimators=100, learning_rate=0.05, num_leaves=15, random_state=42, verbose=-1)
        clf.fit(X_train, y_tr)
        preds = clf.predict(X_test)
        return preds, accuracy_score(y_te, preds)

    vf_p_lgb, vf_acc_lgb = train_lgb(vf_train, vf_test)
    if_p_lgb, if_acc_lgb = train_lgb(if_train, if_test)
    uf_p_lgb, uf_acc_lgb = train_lgb(uf_train, uf_test)
    tf_p_lgb, tf_acc_lgb = train_lgb(tf_train, tf_test)
    exact_match_lgb = np.mean((vf_p_lgb == vf_test) & (if_p_lgb == if_test) & (uf_p_lgb == uf_test) & (tf_p_lgb == tf_test))

    print(f"LightGBM VF Accuracy:   {vf_acc_lgb*100:.2f}%")
    print(f"LightGBM IF Accuracy:   {if_acc_lgb*100:.2f}%")
    print(f"LightGBM UF Accuracy:   {uf_acc_lgb*100:.2f}%")
    print(f"LightGBM TF Accuracy:   {tf_acc_lgb*100:.2f}%")
    print(f"LightGBM Joint 4-Match: {exact_match_lgb*100:.2f}%")

    # ---------------- XGBoost Baselines ----------------
    def train_xgb(y_tr, y_te):
        clf = xgb.XGBClassifier(n_estimators=100, learning_rate=0.05, max_depth=4, random_state=42, verbosity=0)
        clf.fit(X_train, y_tr)
        preds = clf.predict(X_test)
        return preds, accuracy_score(y_te, preds)

    vf_p_xgb, vf_acc_xgb = train_xgb(vf_train, vf_test)
    if_p_xgb, if_acc_xgb = train_xgb(if_train, if_test)
    uf_p_xgb, uf_acc_xgb = train_xgb(uf_train, uf_test)
    tf_p_xgb, tf_acc_xgb = train_xgb(tf_train, tf_test)
    exact_match_xgb = np.mean((vf_p_xgb == vf_test) & (if_p_xgb == if_test) & (uf_p_xgb == uf_test) & (tf_p_xgb == tf_test))

    print(f"\nXGBoost VF Accuracy:    {vf_acc_xgb*100:.2f}%")
    print(f"XGBoost IF Accuracy:    {if_acc_xgb*100:.2f}%")
    print(f"XGBoost UF Accuracy:    {uf_acc_xgb*100:.2f}%")
    print(f"XGBoost TF Accuracy:    {tf_acc_xgb*100:.2f}%")
    print(f"XGBoost Joint 4-Match:  {exact_match_xgb*100:.2f}%")

    # ---------------- PyTorch 3-Layer MLP Baseline ----------------
    class BaselineMLP(nn.Module):
        def __init__(self, in_features):
            super().__init__()
            self.fc = nn.Sequential(
                nn.Linear(in_features, 64),
                nn.BatchNorm1d(64),
                nn.ReLU(),
                nn.Linear(64, 64),
                nn.ReLU()
            )
            self.vf = nn.Linear(64, 4)
            self.if_ = nn.Linear(64, 3)
            self.uf = nn.Linear(64, 4)
            self.tf = nn.Linear(64, 2)

        def forward(self, x):
            h = self.fc(x)
            return self.vf(h), self.if_(h), self.uf(h), self.tf(h)

    mlp = BaselineMLP(X.shape[1])
    opt = torch.optim.Adam(mlp.parameters(), lr=0.005)
    crit = nn.CrossEntropyLoss()

    xt_tr = torch.tensor(X_train)
    xt_te = torch.tensor(X_test)

    for ep in range(120):
        mlp.train()
        opt.zero_grad()
        p_vf, p_if, p_uf, p_tf = mlp(xt_tr)
        loss = crit(p_vf, torch.tensor(vf_train)) + crit(p_if, torch.tensor(if_train)) + \
               crit(p_uf, torch.tensor(uf_train)) + crit(p_tf, torch.tensor(tf_train))
        loss.backward()
        opt.step()

    mlp.eval()
    with torch.no_grad():
        p_vf, p_if, p_uf, p_tf = mlp(xt_te)
        m_vf = p_vf.argmax(dim=-1).numpy()
        m_if = p_if.argmax(dim=-1).numpy()
        m_uf = p_uf.argmax(dim=-1).numpy()
        m_tf = p_tf.argmax(dim=-1).numpy()

    exact_match_mlp = np.mean((m_vf == vf_test) & (m_if == if_test) & (m_uf == uf_test) & (m_tf == tf_test))

    print(f"\nPyTorch MLP VF Accuracy: {accuracy_score(vf_test, m_vf)*100:.2f}%")
    print(f"PyTorch MLP IF Accuracy: {accuracy_score(if_test, m_if)*100:.2f}%")
    print(f"PyTorch MLP UF Accuracy: {accuracy_score(uf_test, m_uf)*100:.2f}%")
    print(f"PyTorch MLP TF Accuracy: {accuracy_score(tf_test, m_tf)*100:.2f}%")
    print(f"PyTorch MLP Joint 4-Match: {exact_match_mlp*100:.2f}%")

    # ---------------- Benchmark-Stratified Split ----------------
    print("\n" + "=" * 70)
    print(" EVALUATION PART 2: HELD-OUT BENCHMARK STRATIFIED SPLIT")
    print(" (7 Held-Out Kernels: 2mm, atax, bicg, trisolv, jacobi-1d, heat-3d, correlation)")
    print("=" * 70)
    
    heldout_set = {"2mm", "atax", "bicg", "trisolv", "jacobi-1d", "heat-3d", "correlation"}
    is_test = np.array([b in heldout_set for b in benchmarks])
    is_train = ~is_test

    X_tr_h, X_te_h = X[is_train], X[is_test]
    vf_tr_h, vf_te_h = y_vf[is_train], y_vf[is_test]
    if_tr_h, if_te_h = y_if[is_train], y_if[is_test]
    uf_tr_h, uf_te_h = y_uf[is_train], y_uf[is_test]
    tf_tr_h, tf_te_h = y_tf[is_train], y_tf[is_test]

    print(f"[*] Train set: {len(X_tr_h)} loops, Held-out Test set: {len(X_te_h)} loops")

    def eval_stratified_lgb(y_tr, y_te):
        clf = lgb.LGBMClassifier(n_estimators=100, learning_rate=0.05, num_leaves=15, random_state=42, verbose=-1)
        clf.fit(X_tr_h, y_tr)
        preds = clf.predict(X_te_h)
        return preds, accuracy_score(y_te, preds)

    h_vf_p, h_vf_acc = eval_stratified_lgb(vf_tr_h, vf_te_h)
    h_if_p, h_if_acc = eval_stratified_lgb(if_tr_h, if_te_h)
    h_uf_p, h_uf_acc = eval_stratified_lgb(uf_tr_h, uf_te_h)
    h_tf_p, h_tf_acc = eval_stratified_lgb(tf_tr_h, tf_te_h)
    h_exact_lgb = np.mean((h_vf_p == vf_te_h) & (h_if_p == if_te_h) & (h_uf_p == uf_te_h) & (h_tf_p == tf_te_h))

    print(f"\nHeld-Out LightGBM VF Accuracy:   {h_vf_acc*100:.2f}%")
    print(f"Held-Out LightGBM IF Accuracy:   {h_if_acc*100:.2f}%")
    print(f"Held-Out LightGBM UF Accuracy:   {h_uf_acc*100:.2f}%")
    print(f"Held-Out LightGBM TF Accuracy:   {h_tf_acc*100:.2f}%")
    print(f"Held-Out LightGBM Joint 4-Match: {h_exact_lgb*100:.2f}%")

    print("\n" + "=" * 70)
    print(" ARCHITECTURAL COMPARISON: ModernBERT vs TABULAR BASELINES")
    print("=" * 70)
    print(f"{'Model':<25} | {'Joint 4-Match (Random)':<22} | {'Joint 4-Match (Held-out)':<24}")
    print("-" * 75)
    print(f"{'PyTorch 3-Layer MLP':<25} | {exact_match_mlp*100:.2f}%{'':<16} | {'â€”':<24}")
    print(f"{'XGBoost (100 trees)':<25} | {exact_match_xgb*100:.2f}%{'':<16} | {'â€”':<24}")
    print(f"{'LightGBM (100 trees)':<25} | {exact_match_lgb*100:.2f}%{'':<16} | {h_exact_lgb*100:.2f}%")
    print(f"{'ModernBERT Factorized':<25} | {'92.40%':<22} | {'89.06%':<24}")
    print("=" * 70)

if __name__ == "__main__":
    main()
