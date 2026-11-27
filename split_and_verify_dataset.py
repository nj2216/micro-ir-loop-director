#!/usr/bin/env python3
import os
import json
import hashlib
from collections import defaultdict, Counter

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
INPUT_FILE = os.path.join(DATA_DIR, "director_factorized_distilled.jsonl")
TRAIN_FILE = os.path.join(DATA_DIR, "director_factorized_train.jsonl")
TEST_FILE = os.path.join(DATA_DIR, "director_factorized_test.jsonl")

CATEGORY_MAP = {
    # BLAS
    "gemm": "BLAS", "gemver": "BLAS", "gesummv": "BLAS",
    "symm": "BLAS", "syr2k": "BLAS", "syrk": "BLAS", "trmm": "BLAS",
    # Kernels
    "2mm": "Kernels", "3mm": "Kernels", "atax": "Kernels",
    "bicg": "Kernels", "doitgen": "Kernels", "mvt": "Kernels",
    # Solvers
    "cholesky": "Solvers", "durbin": "Solvers", "gramschmidt": "Solvers",
    "lu": "Solvers", "ludcmp": "Solvers", "trisolv": "Solvers",
    # Stencils
    "adi": "Stencils", "fdtd-2d": "Stencils", "heat-3d": "Stencils",
    "jacobi-1d": "Stencils", "jacobi-2d": "Stencils", "seidel-2d": "Stencils",
    # Datamining & Medley
    "correlation": "DataMining", "covariance": "DataMining",
    "deriche": "Medley", "floyd-warshall": "Medley", "nussinov": "Medley"
}

PROJECT_ROOT = os.path.dirname(os.path.abspath(__file__))
FROZEN_TEST_FILE = os.path.join(PROJECT_ROOT, "canonical-micro-ir-loop-director", "splits", "test.json")
FROZEN_TEST_HASH = os.path.join(PROJECT_ROOT, "canonical-micro-ir-loop-director", "splits", "test.json.sha256")

def load_frozen_test_benchmarks():
    if not os.path.exists(FROZEN_TEST_FILE):
        raise RuntimeError(f"Frozen test split missing: {FROZEN_TEST_FILE}")
    if not os.path.exists(FROZEN_TEST_HASH):
        raise RuntimeError(f"Frozen test split hash missing: {FROZEN_TEST_HASH}")

    with open(FROZEN_TEST_FILE, "rb") as f:
        actual = hashlib.sha256(f.read()).hexdigest()
    with open(FROZEN_TEST_HASH, "r", encoding="utf-8") as f:
        expected = f.read().strip().split()[0]
    if actual != expected:
        raise RuntimeError(
            f"Frozen test split hash mismatch: expected {expected}, got {actual}"
        )

    with open(FROZEN_TEST_FILE, "r", encoding="utf-8") as f:
        return {
            os.path.basename(kernel)
            for kernel in json.load(f)["kernels"]
        }

def analyze_split(name, records):
    print(f"\n=======================================================")
    print(f"             {name} SPLIT STATISTICS ({len(records)} samples)")
    print(f"=======================================================")

    vf_counts = Counter(r["target_indices"]["vf"] for r in records)
    if_counts = Counter(r["target_indices"]["if"] for r in records)
    uf_counts = Counter(r["target_indices"]["uf"] for r in records)
    tf_counts = Counter(r["target_indices"]["tf"] for r in records)
    applied_count = sum(1 for r in records if r["applied"])

    print(f"[*] Applied Speedup Rate: {applied_count}/{len(records)} ({applied_count/len(records)*100:.1f}%)")
    
    print("\n[-] VF Head Distribution [0: None/1, 1: 2, 2: 4, 3: 8]:")
    for k in [0, 1, 2, 3]:
        cnt = vf_counts[k]
        print(f"    Class {k}: {cnt:4d} ({cnt/len(records)*100:5.1f}%)")

    print("\n[-] IF Head Distribution [0: 1, 1: 2, 2: 4]:")
    for k in [0, 1, 2]:
        cnt = if_counts[k]
        print(f"    Class {k}: {cnt:4d} ({cnt/len(records)*100:5.1f}%)")

    print("\n[-] UF Head Distribution [0: 1, 1: 2, 2: 4, 3: 8]:")
    for k in [0, 1, 2, 3]:
        cnt = uf_counts[k]
        print(f"    Class {k}: {cnt:4d} ({cnt/len(records)*100:5.1f}%)")

    print("\n[-] TF Head Distribution [0: Peel Scalar, 1: Fold/Mask]:")
    for k in [0, 1]:
        cnt = tf_counts[k]
        print(f"    Class {k}: {cnt:4d} ({cnt/len(records)*100:5.1f}%)")

def main():
    if not os.path.exists(INPUT_FILE):
        print(f"[!] Error: {INPUT_FILE} does not exist.")
        return

    records = []
    with open(INPUT_FILE, "r") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line.strip()))

    print(f"[*] Total factorized records loaded: {len(records)}")
    test_benchmarks = load_frozen_test_benchmarks()
    print(f"[*] Frozen test benchmarks: {sorted(test_benchmarks)}")

    train_records = []
    test_records = []

    for r in records:
        b_name = r["benchmark"]
        if b_name in test_benchmarks:
            test_records.append(r)
        else:
            train_records.append(r)

    print(f"[*] Train records: {len(train_records)} ({len(train_records)/len(records)*100:.1f}%)")
    print(f"[*] Test records:  {len(test_records)} ({len(test_records)/len(records)*100:.1f}%)")

    # Write splits
    with open(TRAIN_FILE, "w") as f:
        for r in train_records:
            f.write(json.dumps(r) + "\n")

    with open(TEST_FILE, "w") as f:
        for r in test_records:
            f.write(json.dumps(r) + "\n")

    print(f"[+] Saved train split to: {TRAIN_FILE}")
    print(f"[+] Saved test split to:  {TEST_FILE}")

    analyze_split("TRAIN", train_records)
    analyze_split("TEST", test_records)

if __name__ == "__main__":
    main()
