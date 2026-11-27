#!/usr/bin/env python3
import os
import sys
import subprocess
import time
import json
import math

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
POLYBENCH_DIR = os.path.expanduser("~/polybench")
PLUGIN_PATH = os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorDirectorUnroll.so")
REPORT_DIR = os.path.join(PROJECT_ROOT, "reports_director")
AUDIT_LOG = "/tmp/laya_director_audit.log"
PYTHON_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/python")
CLANG_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
ARCH_FLAGS = "-march=native -mavx2 -mfma"
DATASET_SCALE = os.environ.get("DATASET_SCALE", "MEDIUM_DATASET")

TARGET_BENCHMARKS = ["heat-3d", "fdtd-2d", "jacobi-1d", "jacobi-2d", "gemm"]

def run_cmd(cmd):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return p.stdout, p.stderr, p.returncode

def ensure_daemon():
    if not os.path.exists(PLUGIN_PATH):
        print(f"[!] Error: Plugin not found at {PLUGIN_PATH}. Run 'ninja -C build' first.")
        return False
    print("[+] In-Process C++ Neural Director Active (Zero-IPC, embedded ONNX Runtime in build/MicroIRLoopDirectorDirectorUnroll.so).")
    return True

def find_benchmark_file(name):
    for root, _, files in os.walk(POLYBENCH_DIR):
        if f"{name}.c" in files:
            return os.path.join(root, f"{name}.c"), root
    return None, None

def warm_cpu_frequency():
    cmd = "taskset -c 2 python3 -c 'import time; t=time.time()+0.15; [x*x for x in range(100000) if time.time()<t]'"
    run_cmd(cmd)

def run_interleaved_trials(bin_base, bin_laya, num_trials=3):
    cmd_base = f"taskset -c 2 {bin_base}"
    cmd_laya = f"taskset -c 2 {bin_laya}"

    warm_cpu_frequency()
    run_cmd(cmd_base)
    run_cmd(cmd_laya)

    base_times = []
    laya_times = []

    for _ in range(num_trials):
        out1, _, c1 = run_cmd(cmd_base)
        out2, _, c2 = run_cmd(cmd_laya)
        if c1 == 0 and c2 == 0:
            try:
                base_times.append(float(out1.strip()))
                laya_times.append(float(out2.strip()))
            except ValueError:
                pass

    if not base_times or not laya_times:
        return -1.0, -1.0, 0.0

    base_times.sort()
    laya_times.sort()
    med_base = base_times[len(base_times) // 2]
    med_laya = laya_times[len(laya_times) // 2]

    mean_base = sum(base_times) / len(base_times)
    var = sum((x - mean_base) ** 2 for x in base_times) / len(base_times)
    std_pct = (math.sqrt(var) / mean_base) * 100 if mean_base > 0 else 0.0

    return med_base, med_laya, std_pct

def main():
    if not ensure_daemon():
        sys.exit(1)

    print(f"[*] Evaluation Dataset Scale: {DATASET_SCALE}")
    header = f"{'Benchmark':<12} | {'Base(s)':<8} | {'Director':<9} | {'Speedup':<8} | {'Decisions':<30}"
    print(header)
    print("-" * len(header))

    for name in TARGET_BENCHMARKS:
        c_file, full_dir = find_benchmark_file(name)
        if not c_file:
            print(f"[!] Benchmark source not found: {name}")
            continue

        base_bin = f"/tmp/{name}_base_dir"
        dir_bin = f"/tmp/{name}_laya_dir"
        inc_flags = f"-I {POLYBENCH_DIR}/utilities -I {full_dir} -DPOLYBENCH_TIME -D{DATASET_SCALE} {ARCH_FLAGS}"
        link_flags = f"{inc_flags} {POLYBENCH_DIR}/utilities/polybench.c -lm"

        if os.path.exists(AUDIT_LOG):
            os.remove(AUDIT_LOG)

        # Compile Target Binaries (Enforce zero silent bailouts)
        _, _, r3 = run_cmd(f"{CLANG_BIN} -O3 {link_flags} {c_file} -o {base_bin}")
        _, _, r4 = run_cmd(f"DIRECTOR_ENABLE_FALLBACK=0 {CLANG_BIN} -O3 -fpass-plugin={PLUGIN_PATH} {link_flags} {c_file} -o {dir_bin}")
        if r3 != 0 or r4 != 0:
            print(f"[!] Compilation failed for {name}")
            continue

        # Inspect audit decisions
        decisions = []
        if os.path.exists(AUDIT_LOG):
            with open(AUDIT_LOG) as f:
                for line in f:
                    if line.strip():
                        rec = json.loads(line)
                        strat = rec.get("strategy")
                        app = rec.get("applied")
                        conf = rec.get("confidence", 0.0)
                        decisions.append(f"{strat}({conf:.2f})->{'APPLY' if app else 'DEF'}")

        dec_str = ", ".join(decisions) if decisions else "No decisions"

        base_t, dir_t, _ = run_interleaved_trials(base_bin, dir_bin, num_trials=3)
        speedup = (base_t / dir_t) if (base_t > 0 and dir_t > 0) else 0.0
        print(f"{name:<12} | {base_t:<8.4f} | {dir_t:<9.4f} | {speedup:<8.3f}x | {dec_str:<30}")

if __name__ == "__main__":
    main()
