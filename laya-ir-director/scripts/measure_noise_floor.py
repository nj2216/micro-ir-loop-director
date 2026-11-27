#!/usr/bin/env python3
"""
scripts/measure_noise_floor.py
Phase 2: Empirical Noise Floor Determination via Multi-Kernel A/A Testing.

Protocol Requirements:
- Compiles two identical -O3 binaries (A1 and A2) for each kernel.
- Evaluates across at least 4 kernels (including 2 short-running <10 ms and 2 long-running).
- 30 randomized paired A/A trials per kernel, pinned to Core 2 via taskset.
- Records CPU scaling governor and checks perf event availability.
- Computes per-kernel P95 |ln(A1/A2)| and selects worst-case as threshold.
- Writes verified results directly to data/noise_floor.json.
"""

import os
import sys
import json
import math
import random
import subprocess
import numpy as np

CLANG = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
POLYBENCH_BASE = os.path.expanduser("~/polybench")
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
OUT_JSON = os.path.join(DATA_DIR, "noise_floor.json")
CORE = 2
NUM_PAIRED_TRIALS = 30

KERNELS = [
    # 2 short-running kernels (< 10 ms)
    {
        "name": "atax",
        "subpath": "linear-algebra/kernels/atax",
        "type": "short (<10ms)"
    },
    {
        "name": "trisolv",
        "subpath": "linear-algebra/solvers/trisolv",
        "type": "short (<10ms)"
    },
    # 2 long-running kernels
    {
        "name": "gemm",
        "subpath": "linear-algebra/blas/gemm",
        "type": "medium/long (~350ms)"
    },
    {
        "name": "2mm",
        "subpath": "linear-algebra/kernels/2mm",
        "type": "long (~3.3s)"
    }
]

def get_cpu_governor(core=CORE):
    gov_path = f"/sys/devices/system/cpu/cpu{core}/cpufreq/scaling_governor"
    try:
        with open(gov_path, "r") as f:
            return f.read().strip()
    except Exception as e:
        return f"unknown ({e})"

def check_perf_stat():
    res = subprocess.run("perf stat -e cycles -- true 2>&1", shell=True, capture_output=True, text=True)
    if res.returncode == 0:
        return "available"
    return "restricted (kernel.perf_event_paranoid >= 2, wall-clock timing only)"

def compile_binary(src_file, inc_dir, out_bin):
    cmd = (
        f"{CLANG} -O3 -march=native -mavx2 -mfma -DLARGE_DATASET -DPOLYBENCH_TIME "
        f"-I {POLYBENCH_BASE}/utilities -I {inc_dir} "
        f"{src_file} {POLYBENCH_BASE}/utilities/polybench.c -lm -o {out_bin}"
    )
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f"Compilation failed for {src_file}:\n{res.stderr}")

def run_pinned(bin_path, core=CORE):
    cmd = f"taskset -c {core} {bin_path}"
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    try:
        val = float(res.stdout.strip())
        return val if val > 0 else None
    except ValueError:
        return None

def measure_kernel_noise(kernel_info):
    name = kernel_info["name"]
    subpath = kernel_info["subpath"]
    k_type = kernel_info["type"]
    c_src = os.path.join(POLYBENCH_BASE, subpath, f"{name}.c")
    inc_dir = os.path.join(POLYBENCH_BASE, subpath)

    bin_a1 = f"/tmp/{name}_noise_a1"
    bin_a2 = f"/tmp/{name}_noise_a2"

    print(f"\n[*] Measuring Kernel: {name:<10} ({k_type})")
    compile_binary(c_src, inc_dir, bin_a1)
    compile_binary(c_src, inc_dir, bin_a2)

    # Warmup
    for _ in range(3):
        run_pinned(bin_a1, CORE)
        run_pinned(bin_a2, CORE)

    paired_log_ratios = []
    a1_times = []
    a2_times = []

    for trial in range(NUM_PAIRED_TRIALS):
        order = ["A1", "A2"]
        random.shuffle(order)

        t_dict = {}
        for item in order:
            b = bin_a1 if item == "A1" else bin_a2
            t = run_pinned(b, CORE)
            t_dict[item] = t

        t1, t2 = t_dict["A1"], t_dict["A2"]
        if t1 is None or t2 is None or t1 <= 0 or t2 <= 0:
            continue

        a1_times.append(t1)
        a2_times.append(t2)
        ratio = t1 / t2
        abs_log_r = abs(math.log(ratio))
        paired_log_ratios.append(abs_log_r)

    p95 = float(np.percentile(paired_log_ratios, 95))
    p95_pct = (math.exp(p95) - 1.0) * 100.0
    mean_val = float(np.mean(paired_log_ratios))
    max_val = float(np.max(paired_log_ratios))
    med_time = float(np.median(a1_times))

    print(f"    Median Runtime: {med_time*1000:.2f} ms")
    print(f"    P95 |ln(A1/A2)|: {p95:.5f} ({p95_pct:.2f}% variation)")
    print(f"    Mean |ln(A1/A2)|: {mean_val:.5f} | Max: {max_val:.5f}")

    return {
        "kernel": name,
        "type": k_type,
        "median_runtime_sec": med_time,
        "p95_abs_log_ratio": p95,
        "p95_pct_equivalent": p95_pct,
        "mean_abs_log_ratio": mean_val,
        "max_abs_log_ratio": max_val,
        "paired_log_ratios": paired_log_ratios
    }

def main():
    print("=" * 80)
    print(" PHASE 2: RIGOROUS EMPIRICAL NOISE FLOOR DETERMINATION")
    print("=" * 80)

    governor = get_cpu_governor(CORE)
    perf_status = check_perf_stat()
    print(f"[*] Target Core:        {CORE}")
    print(f"[*] CPU Governor:       {governor}")
    print(f"[*] Hardware Counters:  {perf_status}")
    print(f"[*] Paired Trials:      {NUM_PAIRED_TRIALS} per kernel")

    kernel_results = []
    for k_info in KERNELS:
        res = measure_kernel_noise(k_info)
        kernel_results.append(res)

    worst_p95_log = max(r["p95_abs_log_ratio"] for r in kernel_results)
    worst_p95_pct = (math.exp(worst_p95_log) - 1.0) * 100.0
    mean_p95_pct = float(np.mean([r["p95_pct_equivalent"] for r in kernel_results]))

    summary = {
        "cpu_core": CORE,
        "cpu_governor": governor,
        "perf_counter_status": perf_status,
        "num_paired_trials_per_kernel": NUM_PAIRED_TRIALS,
        "worst_case_p95_abs_log_ratio": worst_p95_log,
        "worst_case_significance_threshold_pct": worst_p95_pct,
        "mean_p95_pct_equivalent": mean_p95_pct,
        # Backward compatibility aliases
        "p95_abs_log_ratio": worst_p95_log,
        "p95_pct_equivalent": worst_p95_pct,
        "per_kernel_noise": kernel_results
    }

    os.makedirs(DATA_DIR, exist_ok=True)
    with open(OUT_JSON, "w") as f:
        json.dump(summary, f, indent=2)

    print("\n" + "=" * 80)
    print(" NOISE FLOOR SUMMARY TABLE")
    print("=" * 80)
    print(f"{'Kernel':<12} | {'Category':<22} | {'Median (ms)':<12} | {'P95 |ln|':<10} | {'P95 Floor (%)'}")
    print("-" * 80)
    for r in kernel_results:
        print(f"{r['kernel']:<12} | {r['type']:<22} | {r['median_runtime_sec']*1000:<12.2f} | {r['p95_abs_log_ratio']:<10.5f} | {r['p95_pct_equivalent']:.2f}%")
    print("=" * 80)
    print(f"[!] WORST-CASE SIGNIFICANCE THRESHOLD: {worst_p95_pct:.2f}% ({worst_p95_log:.5f} log-ratio)")
    print(f"    Any performance delta smaller than {worst_p95_pct:.2f}% is treated as indistinguishable from noise.")
    print(f"[+] Written verified noise specification to: {OUT_JSON}")

if __name__ == "__main__":
    main()
