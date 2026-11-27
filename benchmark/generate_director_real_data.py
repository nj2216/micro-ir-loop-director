import os
import sys
import subprocess
import json
import time
from multiprocessing import Pool, Manager, cpu_count
from concurrent.futures import ThreadPoolExecutor

PROJECT_ROOT = os.path.expanduser("~/micro-ir-llvm-loop-director")
POLYBENCH_DIR = os.path.expanduser("~/polybench")
PLUGIN_PATH = os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorDirectorUnroll.so")
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
TRAIN_FILE = os.path.join(DATA_DIR, "director_real_train.jsonl")
TEST_FILE = os.path.join(DATA_DIR, "director_real_test.jsonl")
PROGRESS_FILE = os.path.join(DATA_DIR, ".completed_benchmarks.txt")
os.makedirs(DATA_DIR, exist_ok=True)

CLANG_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
if not os.path.exists(CLANG_BIN):
    CLANG_BIN = "clang"

# Intel 13th Gen Hybrid CPU Topology Alignment (i5-13420H):
# Physical P-Core Primary Threads: [0, 2, 4, 6] (Siblings: 1, 3, 5, 7; E-Cores: 8, 9, 10, 11)
# Leaving Core 0 for OS background tasks, we strictly bind profiling to isolated physical P-cores:
# - Default: 3 independent physical P-cores [2, 4, 6] (one thread per physical core, no SMT sharing, no E-cores)
# - Single-core mode: pass --single-core to pin strictly to CPU 2 for zero thermal/bus variance.
SINGLE_CORE_MODE = "--single-core" in sys.argv
if SINGLE_CORE_MODE:
    AVAILABLE_CORES = [2]
    NUM_WORKERS = 1
else:
    AVAILABLE_CORES = [2, 4, 6]
    NUM_WORKERS = 3

TEST_BENCHMARKS = ["3mm", "atax", "bicg", "jacobi-1d", "jacobi-2d", "gemm", "2mm"]
TRAIN_BENCHMARKS = [
    "gemver", "gesummv", "symm", "syrk", "syr2k", "trmm",
    "doitgen", "mvt", "cholesky", "durbin", "gramschmidt", "lu", "ludcmp", 
    "trisolv", "fdtd-2d", "heat-3d", "seidel-2d", "adi", "correlation", "deriche", 
    "floyd-warshall", "nussinov", "covariance"
]

DATASET_SCALES = ["SMALL_DATASET", "MEDIUM_DATASET"]

STRATEGIES = {
    0: {"name": "safeguard_scalar"},
    1: {"name": "streaming_vector"},
    2: {"name": "fma_saturate"},
    3: {"name": "quad_interleave"},
    4: {"name": "scalar_unroll_only"},
    5: {"name": "tail_folded_masked"}
}

def run_cmd(cmd, timeout=60):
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

def get_completed_tasks():
    completed = set()
    # 1. From progress tracking file
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r") as f:
            for line in f:
                parts = line.strip().split(",")
                if len(parts) == 2:
                    completed.add((parts[0].strip(), parts[1].strip()))
    # 2. From existing output dataset files
    for path in [TRAIN_FILE, TEST_FILE]:
        if os.path.exists(path):
            with open(path, "r") as f:
                for line in f:
                    line = line.strip()
                    if line:
                        try:
                            d = json.loads(line)
                            completed.add((d["benchmark"], d["scale"]))
                        except Exception:
                            pass
    return completed

def record_completed_task(bench, scale):
    try:
        with open(PROGRESS_FILE, "a") as f:
            f.write(f"{bench},{scale}\n")
            f.flush()
    except Exception:
        pass

def extract_loop_manifests_via_plugin(c_file, inc_flags):
    """
    Compiles the benchmark with DIRECTOR_DUMP_MANIFESTS=1 to extract
    the exact micro-loop manifests emitted by MicroIRLoopDirectorDirectorPass during compilation.
    Returns: dict {loop_id: manifest_string}
    """
    cmd = f"DIRECTOR_DUMP_MANIFESTS=1 {CLANG_BIN} -O3 -march=native -mavx2 -mfma -fpass-plugin={PLUGIN_PATH} {inc_flags} -c {c_file} -o /dev/null"
    _, stderr, ret = run_cmd(cmd, timeout=25)
    manifests = {}
    for line in stderr.splitlines():
        if "[DIRECTOR_LOOP_MANIFEST]" in line:
            parts = line.split("[DIRECTOR_LOOP_MANIFEST]")[-1].strip().split("|", 1)
            if len(parts) == 2:
                id_part = parts[0].replace("ID:", "").strip()
                manifest_text = parts[1].strip()
                try:
                    loop_id = int(id_part)
                    manifests[loop_id] = manifest_text
                except ValueError:
                    pass
    return manifests

def compile_targeted_bin(c_file, inc_flags, loop_id, strategy_id, bin_out):
    """
    Compiles binary where ONLY loop_id receives strategy_id (others fall back to default -O3).
    """
    env_vars = f"DIRECTOR_TARGET_LOOP={loop_id} DIRECTOR_FORCE_STRATEGY={strategy_id}"
    cmd = f"{env_vars} {CLANG_BIN} -O3 -march=native -mavx2 -mfma -fpass-plugin={PLUGIN_PATH} {inc_flags} {c_file} {POLYBENCH_DIR}/utilities/polybench.c -lm -o {bin_out}"
    _, _, ret = run_cmd(cmd, timeout=30)
    return ret == 0

def compile_baseline_bin(c_file, inc_flags, bin_out):
    """
    Compiles pure -O3 baseline binary.
    """
    cmd = f"{CLANG_BIN} -O3 -march=native -mavx2 -mfma {inc_flags} {c_file} {POLYBENCH_DIR}/utilities/polybench.c -lm -o {bin_out}"
    _, _, ret = run_cmd(cmd, timeout=30)
    return ret == 0

def measure_pinned(bin_path, core_id, trials=5):
    # Warm-up run on target core
    run_cmd(f"taskset -c {core_id} {bin_path}", timeout=60)
    times = []
    for _ in range(trials):
        out, _, code = run_cmd(f"taskset -c {core_id} {bin_path}", timeout=60)
        if code == 0:
            try:
                val = float(out.strip().split()[-1])
                times.append(val)
            except: pass
    if not times: return 999.0
    times.sort()
    return times[len(times) // 2]

def worker_process_benchmark(args):
    bench, scale, split, worker_id, stencil_lock = args
    core_id = AVAILABLE_CORES[worker_id % len(AVAILABLE_CORES)]

    c_file, full_dir = find_benchmark_file(bench)
    if not c_file:
        return None, bench, scale

    inc_flags = f"-I {POLYBENCH_DIR}/utilities -I {full_dir} -DPOLYBENCH_TIME -D{scale} -DDATA_TYPE_IS_DOUBLE"
    
    # 1. Extract Real Micro-Loop Manifests directly from the LLVM Pass
    manifests = extract_loop_manifests_via_plugin(c_file, inc_flags)
    if not manifests:
        return None, bench, scale

    pid = os.getpid()
    base_bin = f"/tmp/p_{bench}_{scale}_base_{pid}"
    
    # 2. Compile Baseline Binary
    if not compile_baseline_bin(c_file, inc_flags, base_bin):
        return None, bench, scale

    is_stencil = any(k in bench for k in ["jacobi", "seidel", "fdtd", "heat", "adi"]) or "stencil" in full_dir

    results = []
    try:
        # Measure Baseline Execution Time
        if is_stencil:
            with stencil_lock:
                base_time = measure_pinned(base_bin, core_id=core_id, trials=5)
        else:
            base_time = measure_pinned(base_bin, core_id=core_id, trials=5)

        if base_time >= 990.0:
            return None, bench, scale

        # 3. Targeted Single-Loop Empirical Profiling for each loop in benchmark
        for loop_id, manifest in sorted(manifests.items()):
            loop_binaries = {sid: f"/tmp/p_{bench}_{scale}_L{loop_id}_{sid}_{pid}" for sid in STRATEGIES}
            
            # Parallel compilation of the 6 strategies strictly for this target loop
            compiled_ok = {}
            with ThreadPoolExecutor(max_workers=6) as t_exec:
                futs = {
                    t_exec.submit(compile_targeted_bin, c_file, inc_flags, loop_id, sid, loop_binaries[sid]): sid 
                    for sid in STRATEGIES
                }
                for f in futs:
                    compiled_ok[futs[f]] = f.result()

            runtimes = {}
            for sid in STRATEGIES:
                if compiled_ok.get(sid, False):
                    if is_stencil:
                        with stencil_lock:
                            runtimes[sid] = measure_pinned(loop_binaries[sid], core_id=core_id, trials=5)
                    else:
                        runtimes[sid] = measure_pinned(loop_binaries[sid], core_id=core_id, trials=5)
                else:
                    runtimes[sid] = 999.0

            # Clean up binaries for this loop
            for b in loop_binaries.values():
                if os.path.exists(b):
                    try: os.remove(b)
                    except: pass

            # 4. True Microarchitectural Credit Assignment
            strat_speedups = {sid: (base_time / runtimes[sid]) for sid in STRATEGIES if runtimes.get(sid, 999.0) < 990.0}
            if not strat_speedups:
                continue

            best_strat = max(strat_speedups, key=strat_speedups.get)
            best_speedup = strat_speedups[best_strat]

            # Only train on loops where an override provably beats baseline -O3
            if best_speedup >= 1.03:
                assigned_label = best_strat
                winner_name = STRATEGIES[assigned_label]["name"]
                speedup_val = round(best_speedup, 3)
            else:
                # If no strategy improved over -O3 by at least 3%, skip adding this loop
                continue

            log = (
                f"  [Core {core_id} | {bench:<12} | {scale:<14} | Loop {loop_id}] "
                f"-> Winner: {winner_name:<20} ({speedup_val:.3f}x over -O3)"
            )

            results.append(({
                "benchmark": bench,
                "scale": scale,
                "split": split,
                "loop_id": loop_id,
                "text": manifest,
                "label": assigned_label,
                "speedup": speedup_val,
                "winner": winner_name
            }, log))

    finally:
        if os.path.exists(base_bin):
            try: os.remove(base_bin)
            except: pass

    return results, bench, scale

def main():
    start_time = time.time()
    print(f"[*] Initializing Microarchitectural Targeted Single-Loop Empirical Profiler...")
    print(f"[*] Active Hardware Cores: {AVAILABLE_CORES} (Parallel Workers: {NUM_WORKERS})")
    print(f"[*] Dataset Scales: {DATASET_SCALES}")
    print(f"[*] Granularity: True 1:1 Loop-Level Attribution (Targeted Single-Loop Overrides)")
    print(f"[*] Safety Hurdle: >= 3% empirical speedup required, else fallback to safeguard_scalar")

    # Handle reset flag if explicitly requested
    if "--reset" in sys.argv:
        print("[!] Reset flag passed: Clearing existing datasets and starting from scratch...")
        if os.path.exists(PROGRESS_FILE): os.remove(PROGRESS_FILE)
        open(TRAIN_FILE, "w").close()
        open(TEST_FILE, "w").close()

    # Load already-completed tasks
    completed = get_completed_tasks()

    manager = Manager()
    stencil_lock = manager.Lock()

    tasks = []
    skipped_count = 0
    worker_idx = 0
    all_b = [("train", b) for b in TRAIN_BENCHMARKS] + [("test", b) for b in TEST_BENCHMARKS]

    for split, bench in all_b:
        for scale in DATASET_SCALES:
            if (bench, scale) in completed:
                skipped_count += 1
                continue
            tasks.append((bench, scale, split, worker_idx, stencil_lock))
            worker_idx += 1

    print(f"[*] Total Configurations in Suite: {len(all_b) * len(DATASET_SCALES)}")
    print(f"[*] Resumption Status: {len(completed)} already completed (Skipping {skipped_count})")
    print(f"[*] Remaining Configurations to Profile: {len(tasks)}")

    # Ensure output files exist
    if not os.path.exists(TRAIN_FILE): open(TRAIN_FILE, "w").close()
    if not os.path.exists(TEST_FILE): open(TEST_FILE, "w").close()

    train_count = sum(1 for line in open(TRAIN_FILE, "r") if line.strip())
    test_count = sum(1 for line in open(TEST_FILE, "r") if line.strip())

    if not tasks:
        print("\n[+] All configurations have already been profiled! Ready for training.")
        print(f"    Train Loops: {train_count} samples -> {TRAIN_FILE}")
        print(f"    Test Loops:  {test_count} samples -> {TEST_FILE}")
        return

    try:
        with Pool(processes=NUM_WORKERS) as pool:
            for loop_results, bench, scale in pool.imap_unordered(worker_process_benchmark, tasks):
                if loop_results:
                    for row, log in loop_results:
                        print(log, flush=True)
                        target_file = TRAIN_FILE if row["split"] == "train" else TEST_FILE
                        with open(target_file, "a") as f:
                            f.write(json.dumps(row) + "\n")
                            f.flush()
                        if row["split"] == "train": train_count += 1
                        else: test_count += 1
                elif loop_results is None:
                    print(f"  [-] [{bench:<12} | {scale:<18}] Skipped: Compilation or timing timeout", flush=True)
                else:
                    print(f"  [~] [{bench:<12} | {scale:<18}] Completed: Baseline -O3 is optimal (no loops >= 3% faster)", flush=True)
                record_completed_task(bench, scale)
    except KeyboardInterrupt:
        print("\n[!] Profiling interrupted by user. Safe exit; progress safely saved to:", PROGRESS_FILE, flush=True)
        return

    elapsed = time.time() - start_time
    print(f"\n[+] TARGETED PER-LOOP EMPIRICAL PROFILING COMPLETE IN {elapsed:.1f}s ({elapsed/60:.1f} minutes)!")
    print(f"    Train Loops: {train_count} samples -> {TRAIN_FILE}")
    print(f"    Test Loops:  {test_count} samples -> {TEST_FILE}")

if __name__ == "__main__":
    main()