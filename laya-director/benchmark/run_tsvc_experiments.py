#!/usr/bin/env python3
import os
import sys
import subprocess
import time
import math
import json

PROJECT_ROOT = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
TSVC_DIR = os.path.join(PROJECT_ROOT, "benchmark/tsvc")
TSVC_SRC = os.path.join(TSVC_DIR, "tsvc_runner.c")
PLUGIN_PATH = os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorDirectorUnroll.so")
CLANG_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
REPORT_FILE = os.path.join(PROJECT_ROOT, "reports_director/tsvc_summary.json")

os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)

def run_cmd(cmd, timeout=300):
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired:
        return "", "TimeoutExpired", 124

def parse_tsvc_output(output):
    results = {}
    for line in output.splitlines():
        line = line.strip()
        if not line or line.startswith("Loop") or line.startswith("Running"):
            continue
        parts = line.split()
        if len(parts) >= 3:
            loop_name = parts[0].upper()
            try:
                time_sec = float(parts[1])
                checksum = parts[2]
                results[loop_name] = {"time": time_sec, "checksum": checksum}
            except ValueError:
                pass
    return results

def main():
    print("=" * 80)
    print("       TSVC (TEST SUITE FOR VECTORIZING COMPILERS) BENCHMARK EVALUATION")
    print("=" * 80)
    print(f"[*] TSVC Source: {TSVC_SRC}")
    print(f"[*] Plugin: {PLUGIN_PATH}")
    print(f"[*] Clang: {CLANG_BIN}\n")

    bin_base = "/tmp/tsvc_base"
    bin_dir = "/tmp/tsvc_director"

    # 1. Compile clean -O3 baseline
    print("[*] Compiling Baseline TSVC (-O3 -march=native -mavx2 -mfma -DUSE_CLOCK)...")
    cmd_base = f"{CLANG_BIN} -O3 -march=native -mavx2 -mfma -DUSE_CLOCK {TSVC_SRC} -lm -o {bin_base}"
    _, err, rc = run_cmd(cmd_base)
    if rc != 0:
        print(f"[!] Compilation failed for baseline:\n{err}")
        return

    # 2. Compile with MicroIRLoopDirector Director pass
    print("[*] Compiling MicroIRLoopDirector Director TSVC (-fpass-plugin=build/MicroIRLoopDirectorDirectorUnroll.so -DUSE_CLOCK)...")
    cmd_dir = f"{CLANG_BIN} -O3 -march=native -mavx2 -mfma -DUSE_CLOCK -fpass-plugin={PLUGIN_PATH} {TSVC_SRC} -lm -o {bin_dir}"
    _, err, rc = run_cmd(cmd_dir)
    if rc != 0:
        print(f"[!] Compilation failed for director:\n{err}")
        return

    # 3. Run execution benchmarks pinned to Core 2
    # Use 3000 iterations for stable microsecond timings
    niters = 3000
    print(f"\n[*] Executing 151 TSVC loop idioms ({niters} iterations each) on Core 2...")
    
    # Warmup
    run_cmd(f"taskset -c 2 {bin_base} {niters} 6")
    
    out_base, _, _ = run_cmd(f"taskset -c 2 {bin_base} {niters} 6")
    out_dir, _, _ = run_cmd(f"taskset -c 2 {bin_dir} {niters} 6")

    base_results = parse_tsvc_output(out_base)
    dir_results = parse_tsvc_output(out_dir)

    print(f"[+] Parsed {len(base_results)} baseline loops and {len(dir_results)} director loops.\n")

    header = f"{'Loop':<8} | {'Base (s)':<10} | {'Director (s)':<12} | {'Speedup':<9} | {'Status'}"
    print(header)
    print("-" * len(header))

    speedups = []
    vector_wins = []
    neutral_safe = []
    regressions = []
    loop_data = []

    for name in sorted(base_results.keys()):
        if name in dir_results:
            t_base = base_results[name]["time"]
            t_dir = dir_results[name]["time"]

            # Compute speedup safely
            if t_base > 0 and t_dir > 0:
                sp = t_base / t_dir
            elif t_base == 0.0 and t_dir == 0.0:
                sp = 1.000
            else:
                sp = 1.000

            speedups.append(sp)

            if sp >= 1.050:
                status = "Vector Speedup"
                vector_wins.append(name)
            elif sp >= 0.950:
                status = "Clean Safeguard"
                neutral_safe.append(name)
            else:
                status = "Regression"
                regressions.append(name)

            record = {
                "loop": name,
                "base_time": t_base,
                "director_time": t_dir,
                "speedup": round(sp, 4),
                "status": status,
                "checksum_match": (base_results[name]["checksum"] == dir_results[name]["checksum"])
            }
            loop_data.append(record)

            if sp >= 1.050 or sp < 0.950:
                print(f"{name:<8} | {t_base:<10.4f} | {t_dir:<12.4f} | {sp:<9.3f}x | {status}")

    geomean = math.exp(sum(math.log(max(0.1, x)) for x in speedups) / len(speedups)) if speedups else 1.0

    print("-" * len(header))
    print(f"\n=======================================================")
    print(f"            TSVC SUITE-WIDE EVALUATION SUMMARY")
    print(f"=======================================================")
    print(f"[*] Total Loops Evaluated:       {len(speedups)}")
    print(f"[*] Vector Speedup Loops (>=1.05x): {len(vector_wins)} ({len(vector_wins)/len(speedups)*100:.1f}%)")
    print(f"[*] Clean Safeguard Loops (0.95-1.05x): {len(neutral_safe)} ({len(neutral_safe)/len(speedups)*100:.1f}%)")
    print(f"[*] Regressed Loops (<0.95x):    {len(regressions)} ({len(regressions)/len(speedups)*100:.1f}%)")
    print(f"[*] Geometric Mean Speedup:      {geomean:.3f}x")
    print(f"=======================================================")

    summary = {
        "suite": "TSVC",
        "total_loops": len(speedups),
        "geometric_mean_speedup": round(geomean, 4),
        "vector_speedup_count": len(vector_wins),
        "safeguard_neutral_count": len(neutral_safe),
        "regression_count": len(regressions),
        "loops": loop_data
    }

    with open(REPORT_FILE, "w") as f:
        json.dump(summary, f, indent=2)

    print(f"[+] Full TSVC results saved to: {REPORT_FILE}")

if __name__ == "__main__":
    main()
