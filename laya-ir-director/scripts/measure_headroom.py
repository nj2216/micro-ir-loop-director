#!/usr/bin/env python3
"""
measure_headroom.py
Step 1: Empirical Headroom Measurement Harness (Rigorous Pre-Training Audit)
Performs 10 interleaved trials pinned to Core 2 per kernel at LARGE_DATASET:
1. Baseline -O3
2. Static hint on every loop (VF=4, IF=2, Reassoc=True)
3. Expert Rule baseline (Hint only where reduction reassociation needed, safeguard stencils/gemm)
4. Empirical Oracle (Best measured candidate schedule per kernel)

Computes Headroom = Oracle Speedup / Best-Heuristic Speedup.
Identifies exactly where heuristics leave performance on the table.
"""

import os
import sys
import subprocess
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "python"))
from rule_baseline import extract_kernel_ir_features, evaluate_rule_decision

CLANG = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
POLYBENCH_BASE = os.path.expanduser("~/polybench")
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SCALE = "LARGE_DATASET"
CORE = 2
NUM_TRIALS = 10

KERNELS = [
    ("2mm", "linear-algebra/kernels/2mm"),
    ("3mm", "linear-algebra/kernels/3mm"),
    ("gemm", "linear-algebra/blas/gemm"),
    ("heat-3d", "stencils/heat-3d"),
    ("jacobi-2d", "stencils/jacobi-2d"),
    ("correlation", "datamining/correlation"),
    ("atax", "linear-algebra/kernels/atax"),
    ("bicg", "linear-algebra/kernels/bicg"),
    ("trisolv", "linear-algebra/solvers/trisolv"),
    ("mvt", "linear-algebra/kernels/mvt")
]

# Candidates to sweep for Oracle discovery
CANDIDATE_CONFIGS = [
    # Baseline action: No hint (do nothing)
    {"name": "NoHint (Default -O3)", "flags": ""},
    # Static vectorization hint
    {"name": "VecHints (V4,I2)", "flags": "-mllvm -force-vector-width=4 -mllvm -force-vector-interleave=2"},
    # Vectorization + unroll
    {"name": "Vec+Unroll2 (V4,I1,U2)", "flags": "-mllvm -force-vector-width=4 -mllvm -force-vector-interleave=1 -mllvm -unroll-count=2"},
    # Interleaved vectorization
    {"name": "VecInterleave (V4,I4)", "flags": "-mllvm -force-vector-width=4 -mllvm -force-vector-interleave=4"},
    # Conservative vectorization
    {"name": "Vec2 (V2,I1)", "flags": "-mllvm -force-vector-width=2 -mllvm -force-vector-interleave=1"},
]

def compile_bin(c_file, inc_dir, out_bin, extra_flags=""):
    cmd = (
        f"{CLANG} -O3 -march=native -mavx2 -mfma -D{SCALE} -DPOLYBENCH_TIME "
        f"-I {POLYBENCH_BASE}/utilities -I {inc_dir} "
        f"{c_file} {POLYBENCH_BASE}/utilities/polybench.c -lm "
        f"{extra_flags} -o {out_bin}"
    )
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return p.returncode == 0

def run_pinned(bin_path, core=2):
    cmd = f"taskset -c {core} {bin_path}"
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    try:
        val = float(p.stdout.strip())
        return val if val > 0 else None
    except ValueError:
        return None

def main():
    print("=" * 115)
    print(f" STEP 1: EMPIRICAL HEADROOM AUDIT ({SCALE}, {NUM_TRIALS} Interleaved Trials, Core {CORE})")
    print("=" * 115)

    headers = f"{'Kernel':<12} | {'-O3 Base (s)':<12} | {'Static Hint (s)':<15} | {'Rule Base (s)':<13} | {'Oracle (s)':<11} | {'Oracle Best':<18} | {'Headroom Gap'}"
    print(headers)
    print("-" * 115)

    summary_gaps = []

    for name, subpath in KERNELS:
        c_file = os.path.join(POLYBENCH_BASE, subpath, f"{name}.c")
        inc_dir = os.path.join(POLYBENCH_BASE, subpath)

        # 1. Compile all configurations
        bin_base = f"/tmp/{name}_base_step1"
        bin_static = f"/tmp/{name}_static_step1"
        bin_rule = f"/tmp/{name}_rule_step1"
        
        compile_bin(c_file, inc_dir, bin_base, extra_flags="")
        compile_bin(c_file, inc_dir, bin_static, extra_flags="-mllvm -force-vector-width=4 -mllvm -force-vector-interleave=2")
        rule_features = extract_kernel_ir_features(c_file, inc_dir, CLANG, SCALE)
        rule_fires = evaluate_rule_decision(rule_features)
        rule_flags = "-mllvm -force-vector-width=4 -mllvm -force-vector-interleave=2" if rule_fires else ""
        compile_bin(c_file, inc_dir, bin_rule, extra_flags=rule_flags)

        cand_bins = []
        for idx, cand in enumerate(CANDIDATE_CONFIGS):
            b_path = f"/tmp/{name}_cand_{idx}_step1"
            compile_bin(c_file, inc_dir, b_path, extra_flags=cand["flags"])
            cand_bins.append(b_path)

        # 2. Interleaved measurements (10 trials each)
        times_base = []
        times_static = []
        times_rule = []
        times_cands = [[] for _ in CANDIDATE_CONFIGS]

        for trial in range(NUM_TRIALS):
            # Interleave trials to eliminate drift/thermal throttling artifacts
            t_b = run_pinned(bin_base, CORE)
            if t_b: times_base.append(t_b)

            t_s = run_pinned(bin_static, CORE)
            if t_s: times_static.append(t_s)
            t_r = run_pinned(bin_rule, CORE)
            if t_r: times_rule.append(t_r)

            for idx, b_path in enumerate(cand_bins):
                t_c = run_pinned(b_path, CORE)
                if t_c: times_cands[idx].append(t_c)

        med_base = float(np.median(times_base)) if times_base else 1.0
        med_static = float(np.median(times_static)) if times_static else 1.0
        med_rule = float(np.median(times_rule)) if times_rule else med_base

        # 3. Discover Oracle (best candidate for this kernel)
        med_cands = [float(np.median(tc)) if tc else 999.0 for tc in times_cands]
        best_cand_idx = int(np.argmin(med_cands))
        med_oracle = med_cands[best_cand_idx]
        best_cand_name = CANDIDATE_CONFIGS[best_cand_idx]["name"]

        best_heuristic = min(med_static, med_rule)
        # Headroom: How much faster is Oracle compared to the best static heuristic?
        headroom_ratio = best_heuristic / med_oracle if med_oracle > 0 else 1.0
        headroom_pct = (headroom_ratio - 1.0) * 100.0
        summary_gaps.append(headroom_ratio)

        print(f"{name:<12} | {med_base:<12.4f} | {med_static:<15.4f} | {med_rule:<13.4f} | {med_oracle:<11.4f} | {best_cand_name:<18} | {headroom_pct:+.2f}%")

    geomean_headroom = float(np.exp(np.mean([np.log(g) for g in summary_gaps])))
    print("=" * 115)
    print(f"[+] Overall Geometric Mean Headroom (Oracle Ã· Best-Heuristic): {geomean_headroom:.3f}x ({(geomean_headroom - 1.0)*100:+.2f}%)")

if __name__ == "__main__":
    main()

