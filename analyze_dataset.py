#!/usr/bin/env python3
"""
Dataset Analysis Tool for MicroIRLoopDirector Neural Compiler Director
Analyzes distribution of factorized optimization directives (VF, IF, UF, TF),
empirical speedups, knowledge distillation breakdown, and benchmark category splits.
"""

import os
import json
import argparse
from collections import Counter, defaultdict

def analyze_dataset(file_path):
    if not os.path.exists(file_path):
        print(f"[!] Error: File not found: {file_path}")
        return

    print("=" * 80)
    print(f"       DATASET PROFILE: {os.path.basename(file_path)}")
    print("=" * 80)

    records = []
    with open(file_path, "r") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))

    print(f"[*] Total Samples: {len(records)}")

    # 1. Decision Source Breakdown
    sources = Counter(r.get("source", "legacy" if r.get("applied", False) else "fallback") for r in records)
    print("\n[+] Decision Source Breakdown:")
    for src, count in sources.items():
        pct = (count / len(records)) * 100
        print(f"    - {src:<30}: {count:>4} ({pct:>5.1f}%)")

    # 2. Factor Distributions
    vf_counts = Counter(r["raw_factors"]["vf"] for r in records)
    if_counts = Counter(r["raw_factors"]["if"] for r in records)
    uf_counts = Counter(r["raw_factors"]["uf"] for r in records)
    tf_counts = Counter(r["raw_factors"]["tf"] for r in records)

    print("\n[+] Decoupled Multi-Task Head Distributions:")
    print("    [-] Vectorization Factor (VF):")
    for v in [1, 2, 4, 8]:
        c = vf_counts.get(v, 0)
        label = "Scalar (None)" if v == 1 else f"SIMD {v}-way"
        print(f"        * VF={v:<2} ({label:<15}): {c:>4} ({c/len(records)*100:>5.1f}%)")

    print("    [-] Interleave Factor (IF):")
    for i in [1, 2, 4]:
        c = if_counts.get(i, 0)
        label = "Single issue" if i == 1 else f"{i}-way dual issue"
        print(f"        * IF={i:<2} ({label:<15}): {c:>4} ({c/len(records)*100:>5.1f}%)")

    print("    [-] Unroll Factor (UF):")
    for u in [1, 2, 4, 8]:
        c = uf_counts.get(u, 0)
        label = "No unroll" if u == 1 else f"{u}x unrolled"
        print(f"        * UF={u:<2} ({label:<15}): {c:>4} ({c/len(records)*100:>5.1f}%)")

    print("    [-] Tail-Folding (TF):")
    for t in [False, True]:
        c = tf_counts.get(t, 0)
        label = "Masked vector tail" if t else "Scalar epilogue peel"
        print(f"        * TF={str(t):<5} ({label:<20}): {c:>4} ({c/len(records)*100:>5.1f}%)")

    # 3. Empirical Speedup Metrics
    speedups = [r["speedup"] for r in records if r.get("speedup", 1.0) > 1.0]
    applied_records = [r for r in records if r.get("applied", False)]
    print("\n[+] Performance Acceleration Metrics:")
    print(f"    - Accelerated Loops (Empirical Argmin > 1.02x): {len(applied_records)} / {len(records)} ({len(applied_records)/len(records)*100:.1f}%)")
    if speedups:
        geomean = (math_prod(speedups)) ** (1.0 / len(speedups))
        print(f"    - Maximum Speedup Observed                  : {max(speedups):.3f}x")
        print(f"    - Geometric Mean Speedup on Accelerated Loops: {geomean:.3f}x")

    # 4. Access Pattern vs Vectorization
    print("\n[+] Microarchitectural Access Pattern Alignment:")
    access_groups = defaultdict(lambda: Counter())
    for r in records:
        txt = r.get("text", "")
        access = "Unit-Stride"
        if "Mixed Strided/Gather" in txt:
            access = "Mixed Strided/Gather"
        elif "Non-Unit Strided" in txt:
            access = "Non-Unit Strided"
        elif "Memory-Bandwidth Stencil" in txt:
            access = "Stencil Neighbor"
        
        vf = r["raw_factors"]["vf"]
        access_groups[access][vf] += 1

    for acc, counts in access_groups.items():
        total = sum(counts.values())
        vf_str = ", ".join([f"VF={v}:{c}" for v, c in sorted(counts.items())])
        print(f"    - {acc:<22} (N={total:>3}): {vf_str}")

def math_prod(iterable):
    p = 1.0
    for x in iterable:
        p *= x
    return p

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Analyze MicroIRLoopDirector Director factorized dataset")
    parser.add_argument("file", nargs="?", default="data/director_factorized_distilled.jsonl",
                        help="Path to JSONL dataset to inspect")
    args = parser.parse_args()
    analyze_dataset(args.file)
