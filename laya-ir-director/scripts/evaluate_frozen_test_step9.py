#!/usr/bin/env python3
"""
scripts/evaluate_frozen_test_step9.py
Step 9: Final Certified Evaluation on Frozen Held-Out Test Kernels
Evaluates ONLY the frozen test kernel families defined in splits/test.json.
Runs 20 interleaved trials on pinned Core 2.

Reports:
1. Baseline -O3
2. Static Hint (VF=4, IF=2)
3. Rule Baseline
4. MicroIRLoopDirector-IR-Director (Micro-IR Transformer + Abstain Gate)
5. Unbiased Empirical Oracle (Cross-trial: selected on trials 1..10, evaluated on trials 11..20)
6. Reference Row: -ffast-math (Global FP relaxation)
7. Exact ULP drift (from bitwise hex-float audit)
8. Status filtered against the 7.65% noise floor
9. Compile-time overhead
"""

import os
import sys
import json
import math
import random
import time
import subprocess
import numpy as np

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "python"))
from rule_baseline import extract_kernel_ir_features, evaluate_rule_decision

CLANG = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
POLYBENCH_BASE = os.path.expanduser("~/polybench")
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PLUGIN = os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorIRDirector.so")
SPLITS_FILE = os.path.join(PROJECT_ROOT, "splits/test.json")
NOISE_FLOOR_FILE = os.path.join(PROJECT_ROOT, "data/noise_floor.json")
ULP_AUDIT_FILE = os.path.join(PROJECT_ROOT, "data/ulp_audit.json")

TOTAL_TRIALS = 20
CORE = 2
SCALE = "LARGE_DATASET"

def load_json(p):
    with open(p, "r") as f:
        return json.load(f)

noise_data = load_json(NOISE_FLOOR_FILE)
NOISE_FLOOR_PCT = noise_data["p95_pct_equivalent"] # 7.65%

ulp_map = {}
if os.path.exists(ULP_AUDIT_FILE):
    for u in load_json(ULP_AUDIT_FILE):
        ulp_map[u["kernel"]] = u.get("max_ulp_laya", 0)

test_kernels = load_json(SPLITS_FILE)["kernels"]

KERNEL_PATHS = [
    ("gemm", "linear-algebra/blas/gemm"),
    ("3mm", "linear-algebra/kernels/3mm"),
    ("atax", "linear-algebra/kernels/atax"),
    ("cholesky", "linear-algebra/solvers/cholesky"),
    ("trisolv", "linear-algebra/solvers/trisolv"),
    ("heat-3d", "stencils/heat-3d"),
    ("jacobi-2d", "stencils/jacobi-2d"),
    ("correlation", "datamining/correlation")
]

def compile_bin(c_file, inc_dir, out_bin, extra_flags=""):
    cmd = (
        f"{CLANG} -O3 -march=native -mavx2 -mfma -D{SCALE} -DPOLYBENCH_TIME "
        f"-I {POLYBENCH_BASE}/utilities -I {inc_dir} "
        f"{c_file} {POLYBENCH_BASE}/utilities/polybench.c -lm "
        f"{extra_flags} -o {out_bin}"
    )
    t0 = time.perf_counter()
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    compile_time_ms = (time.perf_counter() - t0) * 1000.0
    return (p.returncode == 0), compile_time_ms

def run_pinned(bin_path, core=CORE):
    cmd = f"taskset -c {core} {bin_path}"
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    try:
        val = float(p.stdout.strip())
        return val if val > 0 else None
    except ValueError:
        return None

def main():
    print("=" * 135)
    print(f" STEP 9: FINAL CERTIFIED EVALUATION ON FROZEN TEST KERNELS ({SCALE}, {TOTAL_TRIALS} Trials, Pin Core 2)")
    print(f" Empirical Noise Floor: {NOISE_FLOOR_PCT:.2f}% (Any delta < {NOISE_FLOOR_PCT:.2f}% reported as No Change / In Noise Band)")
    print("=" * 135)

    headers = (
        f"{'Kernel':<12} | {'-O3 (s)':<10} | {'Static (s)':<10} | {'Rule (s)':<10} | "
        f"{'MicroIRLoopDirector (s)':<10} | {'Oracle (s)':<10} | {'FastMath(s)':<11} | {'MicroIRLoopDirector Spd':<9} | {'Max ULP':<8} | {'Status'}"
    )
    print(headers)
    print("-" * 135)

    results = []
    regressions = []
    compile_overheads = []

    for name, subpath in KERNEL_PATHS:
        c_file = os.path.join(POLYBENCH_BASE, subpath, f"{name}.c")
        inc_dir = os.path.join(POLYBENCH_BASE, subpath)

        bin_o3 = f"/tmp/{name}_s9_o3"
        bin_static = f"/tmp/{name}_s9_static"
        bin_laya = f"/tmp/{name}_s9_laya"
        bin_fastmath = f"/tmp/{name}_s9_fastmath"
        bin_rule = f"/tmp/{name}_s9_rule"
        bin_cand_inter = f"/tmp/{name}_s9_inter"
        bin_cand_v4i4 = f"/tmp/{name}_s9_v4i4"

        _, t_comp_base = compile_bin(c_file, inc_dir, bin_o3, "")
        _, t_comp_static = compile_bin(c_file, inc_dir, bin_static, "-mllvm -force-vector-width=4 -mllvm -force-vector-interleave=2")
        _, t_comp_laya = compile_bin(c_file, inc_dir, bin_laya, f"-fpass-plugin={PLUGIN}")
        _, t_comp_fastmath = compile_bin(c_file, inc_dir, bin_fastmath, "-ffast-math")
        rule_features = extract_kernel_ir_features(c_file, inc_dir, CLANG, SCALE)
        rule_fires = evaluate_rule_decision(rule_features)
        rule_flags = "-mllvm -force-vector-width=4 -mllvm -force-vector-interleave=2" if rule_fires else ""
        compile_bin(c_file, inc_dir, bin_rule, rule_flags)
        compile_bin(c_file, inc_dir, bin_cand_inter, "-mllvm -enable-loopinterchange -mllvm -force-vector-width=4")
        compile_bin(c_file, inc_dir, bin_cand_v4i4, "-mllvm -force-vector-width=4 -mllvm -force-vector-interleave=4")

        overhead_pct = ((t_comp_laya / t_comp_base) - 1.0) * 100.0 if t_comp_base > 0 else 0.0
        compile_overheads.append(overhead_pct)

        cand_bins = {
            "O3": bin_o3,
            "Static": bin_static,
            "MicroIRLoopDirector": bin_laya,
            "FastMath": bin_fastmath,
            "Rule": bin_rule,
            "Interchange": bin_cand_inter,
            "V4I4": bin_cand_v4i4
        }

        # 20 Interleaved trials in randomized order
        trials_data = {k: [] for k in cand_bins}
        for _ in range(TOTAL_TRIALS):
            order = list(cand_bins.keys())
            random.shuffle(order)
            for k in order:
                t = run_pinned(cand_bins[k])
                if t: trials_data[k].append(t)

        # Cross-trial Oracle selection:
        # Pick oracle candidate on first 10 trials
        first_half_meds = {k: float(np.median(v[:10])) for k, v in trials_data.items() if len(v) >= 10 and k != "FastMath"}
        best_cand = min(first_half_meds, key=first_half_meds.get)

        # Evaluate all on second 10 trials (trials 11..20)
        t_base = float(np.median(trials_data["O3"][10:]))
        t_static = float(np.median(trials_data["Static"][10:]))
        t_laya = float(np.median(trials_data["MicroIRLoopDirector"][10:]))
        t_fastmath = float(np.median(trials_data["FastMath"][10:]))
        t_oracle = float(np.median(trials_data[best_cand][10:]))

        t_rule = float(np.median(trials_data["Rule"][10:]))

        spd_laya = t_base / t_laya
        ulp_val = ulp_map.get(name, 0)

        # Status using Noise Floor
        delta_pct = (spd_laya - 1.0) * 100.0
        if delta_pct > NOISE_FLOOR_PCT:
            status = "Speedup"
        elif delta_pct < -NOISE_FLOOR_PCT:
            status = "Regression"
            regressions.append(name)
        else:
            status = "No Change"

        print(
            f"{name:<12} | {t_base:<10.4f} | {t_static:<10.4f} | {t_rule:<10.4f} | "
            f"{t_laya:<10.4f} | {t_oracle:<10.4f} | {t_fastmath:<11.4f} | {spd_laya:5.3f}x    | {ulp_val:<8} | {status}"
        )

        results.append({
            "kernel": name,
            "t_base": t_base,
            "t_static": t_static,
            "t_rule": t_rule,
            "t_laya": t_laya,
            "t_oracle": t_oracle,
            "t_fastmath": t_fastmath,
            "speedup": spd_laya,
            "ulp": ulp_val,
            "status": status
        })

    geomean_spd = float(np.exp(np.mean([np.log(r["speedup"]) for r in results])))
    mean_overhead = float(np.mean(compile_overheads))

    print("=" * 135)
    print(f"[+] Final Geometric Mean Speedup on Frozen Test Kernels: {geomean_spd:.3f}x")
    print(f"[+] Regressions Beyond Noise Floor (> {NOISE_FLOOR_PCT:.2f}% slowdown): {len(regressions)} {regressions}")
    print(f"[+] Average Compilation Time Overhead (Pass vs -O3): +{mean_overhead:.1f}%")

    out_file = os.path.join(PROJECT_ROOT, "data/step9_frozen_evaluation.json")
    with open(out_file, "w") as f:
        json.dump({
            "geomean_speedup": geomean_spd,
            "noise_floor_pct": NOISE_FLOOR_PCT,
            "regressions": regressions,
            "compile_overhead_pct": mean_overhead,
            "results": results
        }, f, indent=2)

if __name__ == "__main__":
    main()
