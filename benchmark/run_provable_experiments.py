import os
import subprocess
import math
import json
import time
from collections import Counter
from datetime import datetime

POLYBENCH_DIR = os.path.expanduser("~/polybench")
PLUGIN_PATH = os.path.abspath("./build/MicroIRLoopDirectorProvableUnroll.so")
REPORT_DIR = os.path.abspath("./reports_provable")
AUDIT_LOG = "/tmp/laya_provable_audit.log"
SOCK_PATH = "/tmp/laya_provable.sock"

os.makedirs(REPORT_DIR, exist_ok=True)

# Held-Out Evaluation Suite (Strict Generalization)
BENCHMARKS = ["3mm", "atax", "bicg", "jacobi-1d", "jacobi-2d", "heat-3d", "covariance"]

def run_cmd(cmd):
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    return p.stdout, p.stderr, p.returncode

def wait_for_provable_daemon(timeout=20):
    import socket
    start = time.time()
    print("[*] Waiting for Provable MicroIRLoopDirector Daemon...", end="", flush=True)
    while time.time() - start < timeout:
        try:
            s = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
            s.connect(SOCK_PATH)
            s.close()
            print(" [READY!]")
            return True
        except (socket.error, FileNotFoundError):
            time.sleep(0.5)
            print(".", end="", flush=True)
    print("\n[!] Error: Timeout waiting for provable daemon.")
    return False

def find_benchmark_file(name):
    for root, _, files in os.walk(POLYBENCH_DIR):
        if f"{name}.c" in files:
            return os.path.join(root, f"{name}.c"), root
    return None, None

def warm_cpu_frequency():
    cmd = "taskset -c 1 python3 -c 'import time; t=time.time()+0.15; [x*x for x in range(100000) if time.time()<t]'"
    run_cmd(cmd)

def run_interleaved_trials(bin_base, bin_laya, num_trials=3):
    cmd_base = f"taskset -c 1 {bin_base}"
    cmd_laya = f"taskset -c 1 {bin_laya}"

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
            except: pass

    if not base_times or not laya_times: return -1.0, -1.0, 0.0

    base_times.sort()
    laya_times.sort()
    med_base = base_times[len(base_times) // 2]
    med_laya = laya_times[len(laya_times) // 2]

    mean_base = sum(base_times) / len(base_times)
    var = sum((x - mean_base) ** 2 for x in base_times) / len(base_times)
    std_pct = (math.sqrt(var) / mean_base) * 100

    return med_base, med_laya, std_pct

def count_ir_instructions(ll_file):
    count = 0
    if not os.path.exists(ll_file): return 0
    with open(ll_file, "r") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith(";") and not line.startswith("!") and not line.endswith(":") and not line.startswith("source_filename") and not line.startswith("target "):
                count += 1
    return count

def compile_and_test():
    if not wait_for_provable_daemon(): return

    header = f"{'Benchmark':<12} | {'Base(s)':<8} | {'MicroIRLoopDirector(s)':<8} | {'Speedup':<8} | {'Base Noise':<10} | {'Unrolls':<15} | {'IR Delta'}"
    print(header)
    print("-" * len(header))
    
    speedups = []
    all_benchmark_data = []

    for name in BENCHMARKS:
        c_file, full_dir = find_benchmark_file(name)
        if not c_file: continue

        base_bin = f"/tmp/{name}_base_p"
        laya_bin = f"/tmp/{name}_laya_p"
        base_ll = f"/tmp/{name}_base_p.ll"
        laya_ll = f"/tmp/{name}_laya_p.ll"
        json_report_file = f"{REPORT_DIR}/{name}.json"

        inc_flags = f"-I {POLYBENCH_DIR}/utilities -I {full_dir} -DPOLYBENCH_TIME -DLARGE_DATASET"
        link_flags = f"{inc_flags} {POLYBENCH_DIR}/utilities/polybench.c -lm"

        if os.path.exists(AUDIT_LOG): os.remove(AUDIT_LOG)

        # 1. Compile IR
        _, _, r1 = run_cmd(f"clang -O3 {inc_flags} -S -emit-llvm {c_file} -o {base_ll}")
        _, _, r2 = run_cmd(f"clang -O3 -fpass-plugin={PLUGIN_PATH} {inc_flags} -S -emit-llvm {c_file} -o {laya_ll}")
        if r1 != 0 or r2 != 0: continue

        # 2. Read Interactions
        interactions = []
        if os.path.exists(AUDIT_LOG):
            with open(AUDIT_LOG, "r") as f:
                for idx, line in enumerate(f):
                    if line.strip():
                        record = json.loads(line)
                        interactions.append({
                            "loop_query_id": idx + 1,
                            "manifest": record.get("manifest", ""),
                            "decision": record.get("decision", 1),
                            "confidence": record.get("confidence", 0.0),
                            "applied": record.get("applied", False)
                        })

        applied_factors = [q["decision"] for q in interactions if q["applied"]]
        applied_counts = Counter(applied_factors)
        unroll_summary = ", ".join([f"{k}x:{v}" for k, v in applied_counts.items()]) if applied_counts else "None"

        # 3. IR Instruction Delta
        base_insts = count_ir_instructions(base_ll)
        laya_insts = count_ir_instructions(laya_ll)
        inst_delta = laya_insts - base_insts
        delta_str = f"{inst_delta:+d} insts" if inst_delta != 0 else "Identical"

        # 4. Compile Binaries
        _, _, r3 = run_cmd(f"clang -O3 {link_flags} {c_file} -o {base_bin}")
        _, _, r4 = run_cmd(f"clang -O3 -fpass-plugin={PLUGIN_PATH} {link_flags} {c_file} -o {laya_bin}")
        if r3 != 0 or r4 != 0: continue

        base_size = os.path.getsize(base_bin)
        laya_size = os.path.getsize(laya_bin)
        size_bloat_pct = ((laya_size - base_size) / base_size) * 100

        # 5. Measure Runtimes
        base_t, laya_t, base_noise = run_interleaved_trials(base_bin, laya_bin, num_trials=3)
        speedup = (base_t / laya_t) if (base_t > 0 and laya_t > 0) else 0.0

        if speedup > 0:
            speedups.append(speedup)
            print(f"{name:<12} | {base_t:<8.4f} | {laya_t:<8.4f} | {speedup:<8.3f}x | {f'Â±{base_noise:.2f}%':<10} | {unroll_summary:<15} | {delta_str}")

        bench_report = {
            "benchmark": name,
            "timestamp": datetime.now().isoformat(),
            "execution_metrics": {
                "dataset_scale": "LARGE_DATASET",
                "baseline_time_sec": base_t,
                "laya_time_sec": laya_t,
                "speedup": round(speedup, 4),
                "measurement_noise_std_pct": round(base_noise, 2),
                "baseline_ir_instructions": base_insts,
                "laya_ir_instructions": laya_insts,
                "ir_instruction_delta": inst_delta,
                "binary_size_bloat_pct": round(size_bloat_pct, 2)
            },
            "total_loops_queried": len(interactions),
            "unroll_summary": dict(applied_counts),
            "laya_interactions": interactions
        }
        with open(json_report_file, "w") as f: json.dump(bench_report, f, indent=2)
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
        with open(f"{REPORT_DIR}/summary.json", "w") as f: json.dump(summary_report, f, indent=2)
        print(f"\n[+] Provable reports saved to: {REPORT_DIR}/summary.json")

if __name__ == "__main__":
    compile_and_test()
