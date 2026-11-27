#!/usr/bin/env python3
"""
scripts/run_rlcd_benchmark.py
End-to-End Silicon Benchmarking Harness for MicroIRLoopDirector-RLCD.
Compares Clang -O3 baseline against ModernBERT RLCD with Selective Abstention.
"""

import os
import sys
import time
import json
import argparse
import subprocess
import numpy as np

# Discover Clang binary (defaults to clang, supports clang-18, clang-17)
CLANG_BIN = os.environ.get("CLANG")
if not CLANG_BIN:
    for candidate in ["clang", "clang-18", "clang-17"]:
        if subprocess.run(f"which {candidate}", shell=True, capture_output=True).returncode == 0:
            CLANG_BIN = candidate
            break
if not CLANG_BIN:
    CLANG_BIN = "clang"

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PLUGIN_PATH = os.path.abspath(os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorRLCD.so"))

def run_cmd(cmd, env=None):
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=merged_env)
    return res

def measure_binary(bin_path, runs=10):
    times = []
    for _ in range(runs):
        t0 = time.perf_counter()
        subprocess.run(bin_path, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
        t1 = time.perf_counter()
        times.append(t1 - t0)
    median_time = float(np.median(times)) if times else 0.0
    jitter = float(np.std(times) / median_time * 100.0) if median_time > 0 else 0.0
    return median_time, jitter

def benchmark_c_source(source_path, gate=0.80, runs=10):
    name = os.path.splitext(os.path.basename(source_path))[0]
    bin_o3 = f"/tmp/{name}_o3"
    bin_rlcd = f"/tmp/{name}_rlcd"

    # Support PolyBench headers and utilities if source belongs to PolyBench
    extra_flags = ""
    if "polybench" in source_path:
        base_poly = os.path.expanduser("~/polybench")
        src_dir = os.path.dirname(os.path.abspath(source_path))
        poly_util = os.path.join(base_poly, "utilities/polybench.c")
        if os.path.exists(poly_util):
            extra_flags = f"-I {base_poly}/utilities -I {src_dir} -DPOLYBENCH_TIME -DMEDIUM_DATASET {poly_util} -lm"

    # 1. Compile Clang -O3 Baseline
    cmd_o3 = f"{CLANG_BIN} -O3 -march=native -mavx2 -mfma {source_path} {extra_flags} -o {bin_o3}"
    r_o3 = run_cmd(cmd_o3)
    if r_o3.returncode != 0:
        print(f"Error compiling baseline -O3 for {name}: {r_o3.stderr}")
        return None

    # 2. Compile with MicroIRLoopDirectorRLCD Plugin
    env_rlcd = {
        "MICRO_IR_LOOP_DIRECTOR_CONFIDENCE_GATE": str(gate),
        "MICRO_IR_LOOP_DIRECTOR_RLCD_VERBOSE": "1"
    }
    cmd_rlcd = (
        f"{CLANG_BIN} -O3 -march=native -mavx2 -mfma "
        f"-fpass-plugin={PLUGIN_PATH} {source_path} {extra_flags} -o {bin_rlcd}"
    )
    r_rlcd = run_cmd(cmd_rlcd, env=env_rlcd)
    if r_rlcd.returncode != 0:
        print(f"Error compiling MicroIRLoopDirectorRLCD for {name}: {r_rlcd.stderr}")
        return None

    # 3. Parse Plugin Action from Stderr
    applied = "APPLY" in r_rlcd.stderr
    strategy = "Abstained (Clang -O3)"
    for line in r_rlcd.stderr.splitlines():
        if "[MICRO_IR_LOOP_DIRECTOR_RLCD]" in line and "APPLY" in line:
            strategy = line.strip()

    # 4. Measure Runtime (Core Pinned)
    pin_cmd = "taskset -c 2" if subprocess.run("which taskset", shell=True, capture_output=True).returncode == 0 else ""
    time_o3, jitter_o3 = measure_binary(f"{pin_cmd} {bin_o3}".strip(), runs)
    time_rlcd, jitter_rlcd = measure_binary(f"{pin_cmd} {bin_rlcd}".strip(), runs)
    speedup = time_o3 / time_rlcd if time_rlcd > 0 else 1.0

    return {
        "benchmark": name,
        "time_o3_sec": time_o3,
        "time_rlcd_sec": time_rlcd,
        "speedup": speedup,
        "jitter_pct": max(jitter_o3, jitter_rlcd),
        "applied": applied,
        "log": strategy
    }

def main():
    parser = argparse.ArgumentParser(description="Silicon Benchmarking Harness for MicroIRLoopDirector-RLCD")
    parser.add_argument("--gate", type=float, default=0.80, help="RLCD calibrated confidence gate")
    parser.add_argument("--sources", nargs="+", default=[], help="C source files to benchmark")
    parser.add_argument("--output", default="summary_rlcd.json", help="Path to output json")
    parser.add_argument("--runs", type=int, default=10, help="Number of benchmark repetitions")
    args = parser.parse_args()

    results = []
    for src in args.sources:
        if os.path.exists(src):
            res = benchmark_c_source(src, gate=args.gate, runs=args.runs)
            if res:
                results.append(res)
                print(f"[*] {res['benchmark']:<15} | -O3: {res['time_o3_sec']:.5f}s | "
                      f"RLCD: {res['time_rlcd_sec']:.5f}s | Speedup: {res['speedup']:.3f}x | "
                      f"Action: {'APPLIED' if res['applied'] else 'ABSTAINED'}")
        else:
            print(f"[!] Warning: Source file {src} does not exist.")

    if results:
        geomean = float(np.exp(np.mean([np.log(max(r['speedup'], 1e-4)) for r in results])))
        regressions = sum(1 for r in results if r['speedup'] < 0.98)
        print("-" * 65)
        print(f"[*] Evaluated: {len(results)} | Geomean Speedup: {geomean:.4f}x | Regressions: {regressions}")

        with open(args.output, "w") as f:
            json.dump({"geomean_speedup": geomean, "regressions": regressions, "results": results}, f, indent=2)
        print(f"[+] Written benchmark summary to: {args.output}")

if __name__ == "__main__":
    main()

