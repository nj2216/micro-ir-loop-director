#!/usr/bin/env python3
"""
Linpack Benchmark Experiment Runner for MicroIRLoopDirector LLVM Loop Director
Tests linear equation solving (Ax = b) via LU factorization (dgefa) 
and triangular back-substitution (dgesl).

Evaluates microarchitectural vectorization decisions across:
- daxpy unit-stride streaming math
- daxpy strided memory access
- idamax pivot searching
- matgen pseudo-random matrix generation
"""

import os
import sys
import subprocess
import math
import json
import time
from collections import Counter
from datetime import datetime
import argparse

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
LINPACK_SRC = os.path.join(PROJECT_ROOT, "benchmark/linpack/linpack.c")
PLUGIN_PATH = os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorDirectorUnroll.so")
REPORT_DIR = os.path.join(PROJECT_ROOT, "reports_director")
AUDIT_LOG = "/tmp/laya_director_audit.log"
SOCK_PATH = "/tmp/laya_director.sock"
DAEMON_SCRIPT = os.path.join(PROJECT_ROOT, "daemon/laya_director_bridge.py")

CLANG_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
if not os.path.exists(CLANG_BIN):
    CLANG_BIN = "clang"

PYTHON_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/python")
if not os.path.exists(PYTHON_BIN):
    PYTHON_BIN = sys.executable

# Hardware AVX2 / FMA3 target flags
ARCH_FLAGS = "-march=native -mavx2 -mfma"

os.makedirs(REPORT_DIR, exist_ok=True)

def run_cmd(cmd, timeout=60):
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired:
        return "", "Timeout", 1

def ensure_daemon(auto_start=True, timeout=25):
    print("[+] In-Process C++ Neural Director Active (Zero-IPC, embedded ONNX Runtime in build/MicroIRLoopDirectorDirectorUnroll.so).")
    return True

def warm_cpu_frequency(core_id=2):
    cmd = f"taskset -c {core_id} python3 -c 'import time; t=time.time()+0.15; [x*x for x in range(100000) if time.time()<t]'"
    run_cmd(cmd)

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

def run_interleaved_linpack(bin_base, bin_laya, n_size, core_id=2, num_trials=3):
    """
    Executes interleaved, pinned trials of Linpack binaries.
    Returns: (med_base_time, med_base_mflops, med_dir_time, med_dir_mflops, noise_pct, max_resid)
    """
    cmd_base = f"taskset -c {core_id} {bin_base} {n_size}"
    cmd_laya = f"taskset -c {core_id} {bin_laya} {n_size}"

    warm_cpu_frequency(core_id=core_id)
    # Warm-up runs
    run_cmd(cmd_base)
    run_cmd(cmd_laya)

    base_times, base_mflops = [], []
    laya_times, laya_mflops = [], []
    max_resid = 0.0

    for _ in range(num_trials):
        out1, _, c1 = run_cmd(cmd_base)
        out2, _, c2 = run_cmd(cmd_laya)

        if c1 == 0 and c2 == 0:
            try:
                # Extract numeric time and mflops from last line
                parts1 = out1.strip().splitlines()[-1].split()
                parts2 = out2.strip().splitlines()[-1].split()
                base_times.append(float(parts1[0]))
                base_mflops.append(float(parts1[1]))
                laya_times.append(float(parts2[0]))
                laya_mflops.append(float(parts2[1]))

                # Parse residual if available
                for line in out2.splitlines():
                    if "Resid=" in line:
                        r_str = line.split("Resid=")[-1].split()[0]
                        max_resid = max(max_resid, float(r_str))
            except Exception:
                pass

    if not base_times or not laya_times:
        return -1.0, 0.0, -1.0, 0.0, 0.0, 0.0

    # Sort to obtain medians
    base_times.sort()
    base_mflops.sort()
    laya_times.sort()
    laya_mflops.sort()

    med_base_t = base_times[len(base_times) // 2]
    med_base_mf = base_mflops[len(base_mflops) // 2]
    med_laya_t = laya_times[len(laya_times) // 2]
    med_laya_mf = laya_mflops[len(laya_mflops) // 2]

    mean_base = sum(base_times) / len(base_times)
    var = sum((x - mean_base) ** 2 for x in base_times) / len(base_times)
    std_pct = (math.sqrt(var) / mean_base) * 100 if mean_base > 0 else 0.0

    return med_base_t, med_base_mf, med_laya_t, med_laya_mf, std_pct, max_resid

def test_linpack_configuration(n_size, rolled=True, core_id=2, num_trials=3):
    variant_name = f"Linpack N={n_size} ({'Rolled' if rolled else 'Unrolled'})"
    roll_flag = "-DROLLED" if rolled else ""
    c_flags = f"-O3 {roll_flag} -DPREC=double {ARCH_FLAGS}"

    base_bin = f"/tmp/linpack_base_{n_size}_{'r' if rolled else 'ur'}"
    dir_bin = f"/tmp/linpack_dir_{n_size}_{'r' if rolled else 'ur'}"
    base_ll = f"/tmp/linpack_base_{n_size}.ll"
    dir_ll = f"/tmp/linpack_dir_{n_size}.ll"

    # Reset audit log before compilation
    if os.path.exists(AUDIT_LOG):
        os.remove(AUDIT_LOG)

    # 1. Compile LLVM IR for Instruction Diffing
    _, _, r1 = run_cmd(f"{CLANG_BIN} {c_flags} -S -emit-llvm {LINPACK_SRC} -o {base_ll}")
    _, _, r2 = run_cmd(f"{CLANG_BIN} {c_flags} -fpass-plugin={PLUGIN_PATH} -S -emit-llvm {LINPACK_SRC} -o {dir_ll}")
    if r1 != 0 or r2 != 0:
        print(f"[!] Compilation error while generating LLVM IR for {variant_name}")
        return None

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

    # 4. Compile Target Binaries
    _, _, r3 = run_cmd(f"{CLANG_BIN} {c_flags} {LINPACK_SRC} -lm -o {base_bin}")
    _, _, r4 = run_cmd(f"{CLANG_BIN} {c_flags} -fpass-plugin={PLUGIN_PATH} {LINPACK_SRC} -lm -o {dir_bin}")
    if r3 != 0 or r4 != 0:
        print(f"[!] Compilation error while building binaries for {variant_name}")
        return None

    base_size = os.path.getsize(base_bin)
    dir_size = os.path.getsize(dir_bin)
    size_delta_pct = ((dir_size - base_size) / base_size) * 100 if base_size > 0 else 0.0

    # 5. Measure Runtimes & MFLOPS (Pinned P-Core Interleaved Trials)
    base_t, base_mf, dir_t, dir_mf, base_noise, max_resid = run_interleaved_linpack(
        base_bin, dir_bin, n_size=n_size, core_id=core_id, num_trials=num_trials
    )

    speedup = (base_t / dir_t) if (base_t > 0 and dir_t > 0) else 0.0

    report = {
        "configuration": variant_name,
        "matrix_size_n": n_size,
        "is_rolled": rolled,
        "timestamp": datetime.now().isoformat(),
        "hardware_pinning": f"CPU Core {core_id} (AVX2/FMA3)",
        "execution_metrics": {
            "baseline_time_sec": round(base_t, 5),
            "baseline_mflops": round(base_mf, 2),
            "laya_time_sec": round(dir_t, 5),
            "laya_mflops": round(dir_mf, 2),
            "speedup": round(speedup, 4),
            "measurement_noise_std_pct": round(base_noise, 2),
            "numerical_residual": max_resid,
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

    return report, (variant_name, base_mf, dir_mf, base_t, dir_t, speedup, base_noise, summary_str, delta_str)

def main():
    parser = argparse.ArgumentParser(description="MicroIRLoopDirector LLVM Director Linpack Evaluation Runner")
    parser.add_argument("--sizes", type=str, default="200,500,1000", help="Comma-separated matrix sizes N (default: 200,500,1000)")
    parser.add_argument("--trials", type=int, default=3, help="Number of interleaved trials per size (default: 3)")
    parser.add_argument("--core", type=int, default=2, help="Physical P-core ID to pin execution (default: 2)")
    parser.add_argument("--both", action="store_true", help="Test both Rolled (-DROLLED) and Unrolled variants")
    parser.add_argument("--no-auto-daemon", action="store_true", help="Do not auto-start daemon if offline")
    args = parser.parse_args()

    print("=" * 90)
    print("       LAYA LLVM NEURAL LOOP DIRECTOR - LINPACK BENCHMARK EVALUATION")
    print("=" * 90)
    print(f"[*] Clang Compiler:    {CLANG_BIN}")
    print(f"[*] Plugin Library:    {PLUGIN_PATH}")
    print(f"[*] Target Hardware:   AVX2 256-bit + Dual FMA (Pinned to P-Core {args.core})")
    print(f"[*] Source Codelet:    {LINPACK_SRC}")
    print(f"[*] Interleaved Runs:  {args.trials} trials per configuration")
    print("=" * 90)

    if not ensure_daemon(auto_start=not args.no_auto_daemon):
        sys.exit(1)

    sizes = [int(s.strip()) for s in args.sizes.split(",") if s.strip()]
    rolled_variants = [True] if not args.both else [True, False]

    header = f"{'Configuration':<24} | {'Base MFLOPS':<11} | {'MicroIRLoopDirector MFLOPS':<11} | {'Base(s)':<8} | {'MicroIRLoopDirector(s)':<8} | {'Speedup':<8} | {'Noise':<8} | {'Strategies Applied':<22} | {'IR Delta'}"
    print("\n" + header)
    print("-" * len(header))

    all_reports = []
    speedups = []

    for n in sizes:
        for is_rolled in rolled_variants:
            result = test_linpack_configuration(n_size=n, rolled=is_rolled, core_id=args.core, num_trials=args.trials)
            if not result:
                continue
            rep, (name, base_mf, dir_mf, base_t, dir_t, speedup, noise, strat_str, delta_str) = result
            all_reports.append(rep)
            if speedup > 0:
                speedups.append(speedup)
            print(f"{name:<24} | {base_mf:<11.1f} | {dir_mf:<11.1f} | {base_t:<8.4f} | {dir_t:<8.4f} | {speedup:<8.3f}x | {f'Â±{noise:.2f}%':<8} | {strat_str:<22} | {delta_str}")

    print("-" * len(header))
    if speedups:
        geomean = math.exp(sum(math.log(x) for x in speedups) / len(speedups))
        print(f"Geometric Mean Speedup: {geomean:.3f}x")

    # Save summary report
    summary_path = os.path.join(REPORT_DIR, "linpack.json")
    with open(summary_path, "w") as f:
        json.dump({
            "timestamp": datetime.now().isoformat(),
            "target_hardware": f"P-Core {args.core} AVX2/FMA3",
            "evaluations": all_reports
        }, f, indent=2)

    print(f"\n[+] Full Linpack benchmark report saved to: {summary_path}")

    # Print Detailed Loop Attribution Audit
    print("\n" + "=" * 90)
    print("                    DETAILED LOOP-LEVEL DIRECTOR DECISION AUDIT")
    print("=" * 90)
    for rep in all_reports:
        print(f"\n--- {rep['configuration']} (N={rep['matrix_size_n']}) ---")
        interactions = rep.get("laya_interactions", [])
        if not interactions:
            print("  No loops queried.")
            continue
        for q in interactions:
            qid = q.get("loop_query_id", 0)
            strat = q.get("strategy", "unknown")
            conf = q.get("confidence", 0.0)
            applied = q.get("applied", False)
            vw = q.get("vector_width", 1)
            inter = q.get("interleave", 1)
            unroll = q.get("unroll", 1)
            fn = q.get("payload", {}).get("function", "unknown")
            flops = q.get("payload", {}).get("flops", 0)
            status_str = "APPLIED" if applied else "REJECTED (Fallback to -O3)"
            print(f"  [Loop {qid:02d} | Fn: {fn:<10}] Strat: {strat:<20} (Conf: {conf:.3f}, VF:{vw} IF:{inter} UF:{unroll}) -> {status_str}")

if __name__ == "__main__":
    main()
