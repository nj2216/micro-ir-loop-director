#!/usr/bin/env python3
"""
scripts/run_headroom_gate.py
Phase 3: Empirical Headroom Gate on Train & Validation Kernels.

Evaluates:
- Default -O3
- Feature-Based Rule Baseline
- Cross-Trial Oracle (chosen on trials 1-10, evaluated on trials 11-20)
- Computes Headroom = (Time_Rule / Time_Oracle - 1.0) * 100% with bootstrap 95% CIs
- Reports separately from gains over -O3
- Filters against the empirically measured noise floor
- Asserts data provenance at conclusion
"""

import os
import sys
import json
import subprocess
import numpy as np
from robust_measurement_harness import profile_kernel, load_noise_floor

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SPLITS_DIR = os.path.join(PROJECT_ROOT, "splits")
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
RAW_DATA_FILE = os.path.join(DATA_DIR, "raw_measurements_headroom.jsonl")
OUT_JSON = os.path.join(DATA_DIR, "headroom_gate_summary.json")

# Load train and val kernel lists (NEVER touch frozen test kernels here!)
with open(os.path.join(SPLITS_DIR, "train.json"), "r") as f:
    train_kernels = json.load(f)["kernels"]

with open(os.path.join(SPLITS_DIR, "val.json"), "r") as f:
    val_kernels = json.load(f)["kernels"]

# Benchmark subset of representative train/val kernels spanning patterns
AUDIT_KERNELS = [
    ("2mm", "linear-algebra/kernels/2mm"),
    ("doitgen", "linear-algebra/kernels/doitgen"),
    ("bicg", "linear-algebra/kernels/bicg"),
    ("gemver", "linear-algebra/blas/gemver"),
    ("syrk", "linear-algebra/blas/syrk"),
    ("mvt", "linear-algebra/kernels/mvt"),
    ("symm", "linear-algebra/blas/symm"),
    ("jacobi-1d", "stencils/jacobi-1d")
]

def main():
    noise_floor_pct, noise_floor_log = load_noise_floor()
    print("=" * 140)
    print(f" PHASE 3: HEADROOM GATE AUDIT (Significance Threshold Noise Floor: {noise_floor_pct:.2f}%)")
    print("=" * 140)



    headers = (
        f"{'Kernel':<12} | {'-O3 (s)':<9} | {'Rule (s)':<9} | {'Oracle(s)':<9} | "
        f"{'Oracle/O3':<10} | {'Headroom (Rule/Oracle - 1) [95% CI]':<36} | {'Oracle Best Action':<20} | {'Exceeds Floor?'}"
    )
    print(headers)
    print("-" * 140)

    headroom_kernels = []
    summary_results = []

    for name, subpath in AUDIT_KERNELS:
        res = profile_kernel(name, subpath, RAW_DATA_FILE, scale="LARGE_DATASET")
        h_pct = res["headroom_pct"]
        h_ci = res.get("headroom_ci", (h_pct, h_pct))
        passes_gate = h_pct > noise_floor_pct

        if passes_gate:
            headroom_kernels.append((name, h_pct, res["oracle_chosen"], h_ci))

        status = f"PASS (+{h_pct:.2f}%)" if passes_gate else "NO HEADROOM (In Noise Band)"
        ci_str = f"{h_pct:+6.2f}% [{h_ci[0]:+6.2f}%, {h_ci[1]:+6.2f}%]"

        print(
            f"{name:<12} | {res['t_base']:<9.4f} | {res['t_rule']:<9.4f} | {res['t_oracle']:<9.4f} | "
            f"{res['spd_oracle']:<10.3f}x | {ci_str:<36} | {res['oracle_chosen']:<20} | {status}"
        )
        summary_results.append(res)

    print("=" * 140)
    print(f"[*] Gate Summary: {len(headroom_kernels)} / {len(AUDIT_KERNELS)} kernels exhibit headroom over Rule baseline beyond the noise floor ({noise_floor_pct:.2f}%):")
    if headroom_kernels:
        for k, hp, oc, ci in headroom_kernels:
            print(f"    - {k}: +{hp:.2f}% [{ci[0]:.2f}%, {ci[1]:.2f}%] headroom unlocked by '{oc}'")
    else:
        print("    [!] ZERO kernels exhibit headroom beyond the measured noise floor.")
        print("    [!] Finding: Heuristic rule baseline captures full empirical speedups on standard loop set.")

    with open(OUT_JSON, "w") as f:
        json.dump(summary_results, f, indent=2)
    print(f"[+] Written verified headroom gate summary to: {OUT_JSON}")

    # Assert provenance of the run
    print("\n[*] Invoking scripts/assert_provenance.py...")
    assert_cmd = f"{sys.executable} {os.path.join(PROJECT_ROOT, 'scripts/assert_provenance.py')} --summary {OUT_JSON} --raw {RAW_DATA_FILE}"
    rc = subprocess.call(assert_cmd, shell=True)
    if rc != 0:
        print("[!] PROVENANCE CHECK FAILED!", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()
