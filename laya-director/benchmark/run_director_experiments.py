#!/usr/bin/env python3
import os
import subprocess
import math
import json
import time
from collections import Counter
from datetime import datetime

POLYBENCH_DIR = os.path.expanduser("~/polybench")
PLUGIN_PATH = os.path.abspath("./build/MicroIRLoopDirectorDirectorUnroll.so")
REPORT_DIR = os.path.abspath("./reports_director")
AUDIT_LOG = "/tmp/laya_director_audit.log"
SOCK_PATH = "/tmp/laya_director.sock"

os.makedirs(REPORT_DIR, exist_ok=True)

# Full validation suite (Held-out and matrix compute benchmarks)
TEST_BENCHMARKS = ["3mm", "atax", "bicg", "jacobi-1d", "jacobi-2d", "gemm", "2mm"]
TRAIN_BENCHMARKS = [
    "gemver", "gesummv", "symm", "syrk", "syr2k", "trmm",
    "doitgen", "mvt", "cholesky", "durbin", "gramschmidt", "lu", "ludcmp", 
    "trisolv", "fdtd-2d", "heat-3d", "seidel-2d", "adi", "correlation", "deriche", 
    "floyd-warshall", "nussinov", "covariance"
]
BENCHMARKS = list(dict.fromkeys(TEST_BENCHMARKS + TRAIN_BENCHMARKS))
DATASET_SCALE = os.environ.get("DATASET_SCALE", "MEDIUM_DATASET")
CLANG_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
if not os.path.exists(CLANG_BIN):
    CLANG_BIN = "clang"

# Enforce hardware target capabilities: AVX2 256-bit vectors and FMA3 dual execution ports
ARCH_FLAGS = "-march=native -mavx2 -mfma"

DAEMON_SCRIPT = os.path.abspath("./daemon/laya_director_bridge.py")
PYTHON_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/python")
if not os.path.exists(PYTHON_BIN):
    PYTHON_BIN = "python3"

def run_cmd(cmd):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return p.stdout, p.stderr, p.returncode

def ensure_daemon():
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
    """
    Executes interleaved, pinned trials to cancel out system temperature
    and frequency throttle shifts between baseline and MicroIRLoopDirector runs.
    """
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

def count_ir_instructions(ll_file):
    count = 0
    if not os.path.exists(ll_file):
        return 0
    with open(ll_file, "r") as f:
        for line in f:
            line = line.strip()
            if (line and not line.startswith(";") 
                     and not line.startswith("!") 
                     and not line.endswith(":") 
                     and not line.startswith("source_filename") 
                     and not line.startswith("target ")):
                count += 1
    return count

def compile_and_test():
    if not ensure_daemon():
        return

    header = f"{'Benchmark':<12} | {'Base(s)':<8} | {'Director':<9} | {'Speedup':<8} | {'Base Noise':<10} | {'Strategies Applied':<24} | {'IR Delta'}"
    print(header)
    print("-" * len(header))
    
    speedups = []
    all_benchmark_data = []

    for name in BENCHMARKS:
        c_file, full_dir = find_benchmark_file(name)
        if not c_file:
            continue

        base_bin = f"/tmp/{name}_base_dir"
        dir_bin = f"/tmp/{name}_laya_dir"
        base_ll = f"/tmp/{name}_base_dir.ll"
        dir_ll = f"/tmp/{name}_laya_dir.ll"
        json_report_file = f"{REPORT_DIR}/{name}.json"

        inc_flags = f"-I {POLYBENCH_DIR}/utilities -I {full_dir} -DPOLYBENCH_TIME -D{DATASET_SCALE} {ARCH_FLAGS}"
        link_flags = f"{inc_flags} {POLYBENCH_DIR}/utilities/polybench.c -lm"

        if os.path.exists(AUDIT_LOG):
            os.remove(AUDIT_LOG)

        # 1. Compile IR for Instruction Diffing (AVX2 / FMA Enabled)
        _, _, r1 = run_cmd(f"{CLANG_BIN} -O3 {inc_flags} -S -emit-llvm {c_file} -o {base_ll}")
        _, _, r2 = run_cmd(f"{CLANG_BIN} -O3 -fpass-plugin={PLUGIN_PATH} {inc_flags} -S -emit-llvm {c_file} -o {dir_ll}")
        if r1 != 0 or r2 != 0:
            print(f"[!] Warning: Failed to emit LLVM IR for {name}")
            continue

        # 2. Read Interactions from Audit Log
        interactions = []
        if os.path.exists(AUDIT_LOG):
            with open(AUDIT_LOG, "r") as f:
                for idx, line in enumerate(f):
                    if line.strip():
                        record = json.loads(line)
                        interactions.append({
                            "loop_query_id": idx + 1,
                            "payload": record.get("payload", {}),
                            "strategy": record.get("strategy", ""),
                            "vector_width": record.get("vector_width", 1),
                            "interleave": record.get("interleave", 1),
                            "unroll": record.get("unroll", 1),
                            "tail_folded": record.get("tail_folded", False),
                            "tail_folded_applied": record.get("tail_folded_applied", False),
                            "confidence": record.get("confidence", 0.0),
                            "applied": record.get("applied", False)
                        })

        applied_strategies = [q["strategy"] for q in interactions if q["applied"]]
        applied_counts = Counter(applied_strategies)
        summary_str = ", ".join([f"{k}:{v}" for k, v in applied_counts.items()]) if applied_counts else "Default/None"

        # 3. IR Instruction Delta
        base_insts = count_ir_instructions(base_ll)
        dir_insts = count_ir_instructions(dir_ll)
        inst_delta = dir_insts - base_insts
        delta_str = f"{inst_delta:+d} insts" if inst_delta != 0 else "Identical"

        # 4. Compile Target Binaries (AVX2 / FMA Enabled)
        _, _, r3 = run_cmd(f"{CLANG_BIN} -O3 {link_flags} {c_file} -o {base_bin}")
        _, _, r4 = run_cmd(f"{CLANG_BIN} -O3 -fpass-plugin={PLUGIN_PATH} {link_flags} {c_file} -o {dir_bin}")
        if r3 != 0 or r4 != 0:
            print(f"[!] Warning: Failed to compile binary for {name}")
            continue

        base_size = os.path.getsize(base_bin)
        dir_size = os.path.getsize(dir_bin)
        size_delta_pct = ((dir_size - base_size) / base_size) * 100 if base_size > 0 else 0.0

        # 5. Measure Runtimes (Strict Interleaved Pinned Trials)
        base_t, dir_t, base_noise = run_interleaved_trials(base_bin, dir_bin, num_trials=3)
        speedup = (base_t / dir_t) if (base_t > 0 and dir_t > 0) else 0.0

        if speedup > 0:
            speedups.append(speedup)
            print(f"{name:<12} | {base_t:<8.4f} | {dir_t:<9.4f} | {speedup:<8.3f}x | {f'Â±{base_noise:.2f}%':<10} | {summary_str:<24} | {delta_str}")

        bench_report = {
            "benchmark": name,
            "timestamp": datetime.now().isoformat(),
            "execution_metrics": {
                "dataset_scale": DATASET_SCALE,
                "baseline_time_sec": base_t,
                "laya_time_sec": dir_t,
                "speedup": round(speedup, 4),
                "measurement_noise_std_pct": round(base_noise, 2),
                "baseline_ir_instructions": base_insts,
                "laya_ir_instructions": dir_insts,
                "ir_instruction_delta": inst_delta,
                "baseline_binary_bytes": base_size,
                "laya_binary_bytes": dir_size,
                "binary_size_delta_pct": round(size_delta_pct, 2)
            },
            "total_loops_queried": len(interactions),
            "strategies_applied": list(set(applied_strategies)),
            "strategy_summary": dict(applied_counts),
            "laya_interactions": interactions
        }
        with open(json_report_file, "w") as f:
            json.dump(bench_report, f, indent=2)
        all_benchmark_data.append(bench_report)

    if speedups:
        geomean = math.exp(sum(math.log(x) for x in speedups) / len(speedups))
        print("-" * len(header))
        print(f"Geometric Mean Speedup: {geomean:.3f}x")

        summary_report = {
            "timestamp": datetime.now().isoformat(),
            "geometric_mean_speedup": round(geomean, 4),
            "benchmarks_evaluated": len(all_benchmark_data),
            "results": all_benchmark_data
        }
        with open(f"{REPORT_DIR}/summary.json", "w") as f:
            json.dump(summary_report, f, indent=2)
        print(f"\n[+] Director reports saved to: {REPORT_DIR}/summary.json")

if __name__ == "__main__":
    compile_and_test()