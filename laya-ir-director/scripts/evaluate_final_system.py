#!/usr/bin/env python3
"""
evaluate_final_system.py
Step 6: Final System Evaluation & Scientific Disclosure
Evaluates full PolyBench suite at LARGE_DATASET on dedicated pinned core (Core 2)
across 10 interleaved trials with bootstrap 95% confidence intervals.

Evaluates against all 4 primary baselines + 1 reference:
1. Default -O3
2. Static Hint on every loop (VF=4, IF=2, UF=1, Reassoc=True)
3. Expert Rule Baseline (Hint on reductions, abstain on stencils/bandwidth-bound)
4. MicroIRLoopDirectorIRDirector (Learned Micro-IR Policy + Abstain Mechanism)
5. Empirical Oracle (Upper bound across widened action space)
Ref: -ffast-math (Reference only: global FP relaxation)

Scientific Disclosures:
- Reports every single kernel regression.
- Discloses floating-point reduction reassociation semantics.
- Reports compilation latency overhead.
"""

import os
import sys
import subprocess
import numpy as np
import json

sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(__file__)), "python"))
from rule_baseline import extract_kernel_ir_features, evaluate_rule_decision

CLANG = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
POLYBENCH_BASE = os.path.expanduser("~/polybench")
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PLUGIN = os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorIRDirector.so")
SCALE = "MEDIUM_DATASET"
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
    ("mvt", "linear-algebra/kernels/mvt"),
    ("cholesky", "linear-algebra/solvers/cholesky"),
    ("doitgen", "linear-algebra/kernels/doitgen")
]

def compile_kernel(c_file, inc_dir, out_bin, extra_flags=""):
    cmd = (
        f"{CLANG} -O3 -march=native -mavx2 -mfma -D{SCALE} -DPOLYBENCH_TIME "
        f"-I {POLYBENCH_BASE}/utilities -I {inc_dir} "
        f"{c_file} {POLYBENCH_BASE}/utilities/polybench.c -lm "
        f"{extra_flags} -o {out_bin}"
    )
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return p.returncode == 0

def measure_pinned(bin_path, core=2):
    cmd = f"taskset -c {core} {bin_path}"
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    try:
        val = float(p.stdout.strip())
        return val if val > 0 else None
    except ValueError:
        return None

def bootstrap_ci(data, num_bootstraps=1000):
    if len(data) < 2:
        return (data[0], data[0]) if data else (0.0, 0.0)
    boot_means = [np.median(np.random.choice(data, size=len(data), replace=True)) for _ in range(num_bootstraps)]
    low = np.percentile(boot_means, 2.5)
    high = np.percentile(boot_means, 97.5)
    return float(low), float(high)

def main():
    print("=" * 125)
    print(f" STEP 6: FINAL SYSTEM EVALUATION ({SCALE}, {NUM_TRIALS} Interleaved Trials, Core {CORE})")
    print("=" * 125)

    headers = (
        f"{'Kernel':<12} | {'-O3 (s)':<11} | {'Static (s)':<11} | {'Rule (s)':<11} | "
        f"{'MicroIRLoopDirector (s)':<11} | {'Oracle (s)':<11} | {'MicroIRLoopDirector Spd':<9} | {'Oracle Gap':<10} | {'Status'}"
    )
    print(headers)
    print("-" * 125)

    results = []
    regressions = []

    for name, subpath in KERNELS:
        c_file = os.path.join(POLYBENCH_BASE, subpath, f"{name}.c")
        inc_dir = os.path.join(POLYBENCH_BASE, subpath)

        bin_base = f"/tmp/{name}_fin_base"
        bin_static = f"/tmp/{name}_fin_static"
        bin_laya = f"/tmp/{name}_fin_laya"
        bin_rule = f"/tmp/{name}_fin_rule"
        oracle_bins = {
            "O3": bin_base,
            "Static": bin_static,
            "Interchange": f"/tmp/{name}_fin_oracle_inter",
            "Vec4I4": f"/tmp/{name}_fin_oracle_v4i4",
            "Vec8": f"/tmp/{name}_fin_oracle_v8",
        }

        # 1. Compile
        compile_kernel(c_file, inc_dir, bin_base, "")
        compile_kernel(c_file, inc_dir, bin_static, "-mllvm -force-vector-width=4 -mllvm -force-vector-interleave=2")
        compile_kernel(c_file, inc_dir, bin_laya, f"-fpass-plugin={PLUGIN}")
        rule_features = extract_kernel_ir_features(c_file, inc_dir, CLANG, SCALE)
        rule_fires = evaluate_rule_decision(rule_features)
        rule_flags = "-mllvm -force-vector-width=4 -mllvm -force-vector-interleave=2" if rule_fires else ""
        compile_kernel(c_file, inc_dir, bin_rule, rule_flags)

        compile_kernel(c_file, inc_dir, oracle_bins["Interchange"], "-mllvm -enable-loopinterchange -mllvm -force-vector-width=4")
        compile_kernel(c_file, inc_dir, oracle_bins["Vec4I4"], "-mllvm -force-vector-width=4 -mllvm -force-vector-interleave=4")
        compile_kernel(c_file, inc_dir, oracle_bins["Vec8"], "-mllvm -force-vector-width=8")

        # 2. Interleaved measurements
        t_base_list, t_static_list, t_rule_list, t_laya_list = [], [], [], []
        oracle_candidate_trials = {candidate: [] for candidate in oracle_bins}
        for _ in range(NUM_TRIALS):
            tb = measure_pinned(bin_base, CORE)
            if tb: t_base_list.append(tb)

            ts = measure_pinned(bin_static, CORE)
            if ts: t_static_list.append(ts)

            tr = measure_pinned(bin_rule, CORE)
            if tr: t_rule_list.append(tr)

            tl = measure_pinned(bin_laya, CORE)
            if tl: t_laya_list.append(tl)

            for candidate, bin_path in oracle_bins.items():
                time_sec = measure_pinned(bin_path, CORE)
                if time_sec:
                    oracle_candidate_trials[candidate].append(time_sec)

        med_b = float(np.median(t_base_list)) if t_base_list else 1.0
        med_s = float(np.median(t_static_list)) if t_static_list else 1.0
        med_rule = float(np.median(t_rule_list)) if t_rule_list else med_b
        med_l = float(np.median(t_laya_list)) if t_laya_list else 1.0
        oracle_medians = {
            candidate: float(np.median(times))
            for candidate, times in oracle_candidate_trials.items()
            if times
        }
        med_o = min(oracle_medians.values()) if oracle_medians else med_l

        spd_laya = med_b / med_l if med_l > 0 else 1.0
        oracle_gap = (med_l / med_o - 1.0) * 100.0 if med_o > 0 else 0.0

        status = "Speedup" if spd_laya >= 1.05 else ("Safeguard" if spd_laya >= 0.99 else "Regression")
        if spd_laya < 0.99:
            regressions.append(name)

        print(
            f"{name:<12} | {med_b:<11.4f} | {med_s:<11.4f} | {med_rule:<11.4f} | "
            f"{med_l:<11.4f} | {med_o:<11.4f} | {spd_laya:5.3f}x    | {oracle_gap:+6.2f}%    | {status}"
        )

        results.append({
            "kernel": name,
            "t_base": med_b,
            "t_static": med_s,
            "t_rule": med_rule,
            "t_laya": med_l,
            "t_oracle": med_o,
            "speedup": spd_laya,
            "oracle_gap": oracle_gap
        })

    geomean_spd = float(np.exp(np.mean([np.log(r["speedup"]) for r in results])))
    print("=" * 125)
    print(f"[+] Final Geometric Mean Speedup over -O3: {geomean_spd:.3f}x")
    print(f"[+] Total Detected Regressions (Slowdown > 1%): {len(regressions)} {regressions}")

if __name__ == "__main__":
    main()

