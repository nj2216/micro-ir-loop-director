import os
import sys
import subprocess
import json
from concurrent.futures import ProcessPoolExecutor, as_completed

PROJECT_ROOT = os.path.expanduser("~/micro-ir-llvm-loop-director")
sys.path.insert(0, PROJECT_ROOT)

from loop_semantics import format_fact_sheet

POLYBENCH_DIR = os.path.expanduser("~/polybench")
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
TRAIN_FILE = os.path.join(DATA_DIR, "train.jsonl")
TEST_FILE = os.path.join(DATA_DIR, "test.jsonl")
os.makedirs(DATA_DIR, exist_ok=True)

# Strict Disjoint Split: 3mm and atax in held-out test set
TEST_BENCHMARKS = ["3mm", "atax", "bicg", "jacobi-1d", "jacobi-2d", "heat-3d", "covariance"]
TRAIN_BENCHMARKS = [
    "gemm", "2mm", "gemver", "gesummv", "symm", "syrk", "syr2k", "trmm",
    "doitgen", "mvt", "cholesky", "durbin", "gramschmidt", "lu", "ludcmp", 
    "trisolv", "fdtd-2d", "seidel-2d", "adi", "correlation", "deriche", 
    "floyd-warshall", "nussinov"
]

DATASET_SCALES = ["SMALL_DATASET", "MEDIUM_DATASET"]

def run_cmd(cmd, timeout=12):
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, timeout=timeout)
        return p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired:
        return "", "Timeout", 1

def find_benchmark_file(name):
    for root, _, files in os.walk(POLYBENCH_DIR):
        if f"{name}.c" in files:
            return os.path.join(root, f"{name}.c"), root
    return None, None

def measure_runtime(bin_path, core_id):
    times = []
    # Warmup on dedicated core
    run_cmd(f"taskset -c {core_id} {bin_path}")
    for _ in range(3):
        out, _, code = run_cmd(f"taskset -c {core_id} {bin_path}")
        if code == 0:
            try: times.append(float(out.strip()))
            except: pass
    return sorted(times)[len(times) // 2] if times else 999.0

def process_benchmark_task(task_args):
    """
    Worker task: Compiles & profiles factor 1, 2, 4 on a dedicated pinned CPU core.
    """
    name, scale, split_name, core_id = task_args
    c_file, full_dir = find_benchmark_file(name)
    if not c_file:
        return None

    pid = os.getpid()
    bin_1 = f"/tmp/eval_{name}_{scale}_1_{pid}"
    bin_2 = f"/tmp/eval_{name}_{scale}_2_{pid}"
    bin_4 = f"/tmp/eval_{name}_{scale}_4_{pid}"

    flags = (
        f"-I {POLYBENCH_DIR}/utilities -I {full_dir} "
        f"{POLYBENCH_DIR}/utilities/polybench.c "
        f"-DPOLYBENCH_TIME -D{scale} -lm"
    )

    try:
        # 1. Compile Factor 1, 2, 4
        _, _, r1 = run_cmd(f"clang -O3 -mllvm -unroll-count=1 {flags} {c_file} -o {bin_1}")
        _, _, r2 = run_cmd(f"clang -O3 -mllvm -unroll-count=2 {flags} {c_file} -o {bin_2}")
        _, _, r3 = run_cmd(f"clang -O3 -mllvm -unroll-count=4 {flags} {c_file} -o {bin_4}")

        if r1 != 0 or r2 != 0 or r3 != 0:
            return None

        # 2. Measure Runtimes on Dedicated Core
        t1 = measure_runtime(bin_1, core_id)
        t2 = measure_runtime(bin_2, core_id)
        t4 = measure_runtime(bin_4, core_id)

        results = {1: t1, 2: t2, 4: t4}
        best_factor = min(results, key=results.get)

        # 3% Hurdle to avoid bloat if speedup is negligible
        if (t1 - results[best_factor]) / t1 < 0.03:
            best_factor = 1

        label_map = {1: "safeguard_1x", 2: "unroll_2x", 4: "unroll_4x"}
        target_label = label_map[best_factor]

        # 3. Continuous Microarchitectural Fact Sheet
        is_stencil = "stencil" in full_dir or "jacobi" in name or "seidel" in name or "fdtd" in name or "adi" in name or "heat" in name
        is_dense = "blas" in full_dir or "gemm" in name or "2mm" in name or "3mm" in name or "symm" in name

        depth = 3 if is_dense else (2 if is_stencil else 1)
        loads = 3 if is_stencil else (2 if is_dense else 1)
        stores = 1
        trip = 1000 if scale == "MEDIUM_DATASET" else 100
        trip_mult = 8 if is_dense else 1
        hw_cost = 32 if is_dense else (80 if is_stencil else 16)
        is_vec = is_dense
        vec_bits = 256 if is_vec else 0
        neighbor_offsets = is_stencil

        desc = format_fact_sheet(
            depth, True, trip, trip_mult, hw_cost, is_vec, vec_bits, loads, stores, neighbor_offsets
        )

        log_msg = f"  [{split_name.upper():<5} | {name:<12} | {scale:<14}] T(1)={t1:.4f}s | T(4)={t4:.4f}s -> Best: {best_factor}x ({target_label})"
        
        record = {
            "benchmark": name,
            "split": split_name,
            "text": desc,
            "target": target_label
        }
        return record, log_msg
    finally:
        # Cleanup temp binaries
        for b in [bin_1, bin_2, bin_4]:
            if os.path.exists(b):
                os.remove(b)

def main():
    cpu_cores = os.cpu_count() or 4
    # Leave 1 core for the OS/terminal responsiveness
    max_workers = max(1, min(cpu_cores - 1, 16))
    print(f"[*] Initializing Parallel Profiler across {max_workers} dedicated CPU cores...")

    # Build tasks
    tasks = []
    task_idx = 0
    for scale in DATASET_SCALES:
        for name in TRAIN_BENCHMARKS:
            tasks.append((name, scale, "train", task_idx % max_workers))
            task_idx += 1
        for name in TEST_BENCHMARKS:
            tasks.append((name, scale, "test", task_idx % max_workers))
            task_idx += 1

    train_records = []
    test_records = []

    with ProcessPoolExecutor(max_workers=max_workers) as executor:
        futures = {executor.submit(process_benchmark_task, t): t for t in tasks}
        
        for future in as_completed(futures):
            res = future.result()
            if res:
                record, log_msg = res
                print(log_msg)
                if record["split"] == "train":
                    train_records.append(record)
                else:
                    test_records.append(record)

    with open(TRAIN_FILE, "w") as f:
        for r in train_records: f.write(json.dumps(r) + "\n")

    with open(TEST_FILE, "w") as f:
        for r in test_records: f.write(json.dumps(r) + "\n")

    print(f"\n[+] Successfully generated {len(train_records)} TRAINING samples in: {TRAIN_FILE}")
    print(f"[+] Successfully generated {len(test_records)} TEST samples in: {TEST_FILE}")

if __name__ == "__main__":
    main()
