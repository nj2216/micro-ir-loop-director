#!/usr/bin/env python3
import os
import sys
import subprocess
import json
import math
import time
import argparse

POLYBENCH_DIR = os.path.expanduser("~/polybench")
PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
PLUGIN_PATH = os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorDirectorUnroll.so")
CLANG_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
DATA_DIR = os.path.join(PROJECT_ROOT, "data")
OUTPUT_FILE = os.path.join(DATA_DIR, "director_factorized_full.jsonl")
PROGRESS_FILE = os.path.join(DATA_DIR, ".completed_factorized.txt")
SMALL_CACHE_FILE = os.path.join(DATA_DIR, "director_factorized_small.jsonl")

os.makedirs(DATA_DIR, exist_ok=True)

# ---------------------------------------------------------------------------
# Classification Index Mappings
# ---------------------------------------------------------------------------
VF_TO_IDX = {1: 0, 2: 1, 4: 2, 8: 3}     # None/1 -> 0, 2 -> 1, 4 -> 2, 8 -> 3
IF_TO_IDX = {1: 0, 2: 1, 4: 2}           # 1 -> 0, 2 -> 1, 4 -> 2
UF_TO_IDX = {1: 0, 2: 1, 4: 2, 8: 3}     # 1 -> 0, 2 -> 1, 4 -> 2, 8 -> 3
TF_TO_IDX = {False: 0, True: 1, 0: 0, 1: 1}

# ---------------------------------------------------------------------------
# 30 Canonical PolyBench Benchmarks
# ---------------------------------------------------------------------------
ALL_BENCHMARKS = [
    # Linear Algebra - BLAS
    ("gemm", "linear-algebra/blas/gemm"),
    ("gemver", "linear-algebra/blas/gemver"),
    ("gesummv", "linear-algebra/blas/gesummv"),
    ("symm", "linear-algebra/blas/symm"),
    ("syr2k", "linear-algebra/blas/syr2k"),
    ("syrk", "linear-algebra/blas/syrk"),
    ("trmm", "linear-algebra/blas/trmm"),
    # Linear Algebra - Kernels
    ("2mm", "linear-algebra/kernels/2mm"),
    ("3mm", "linear-algebra/kernels/3mm"),
    ("atax", "linear-algebra/kernels/atax"),
    ("bicg", "linear-algebra/kernels/bicg"),
    ("doitgen", "linear-algebra/kernels/doitgen"),
    ("mvt", "linear-algebra/kernels/mvt"),
    # Linear Algebra - Solvers
    ("cholesky", "linear-algebra/solvers/cholesky"),
    ("durbin", "linear-algebra/solvers/durbin"),
    ("gramschmidt", "linear-algebra/solvers/gramschmidt"),
    ("lu", "linear-algebra/solvers/lu"),
    ("ludcmp", "linear-algebra/solvers/ludcmp"),
    ("trisolv", "linear-algebra/solvers/trisolv"),
    # Stencils
    ("adi", "stencils/adi"),
    ("fdtd-2d", "stencils/fdtd-2d"),
    ("heat-3d", "stencils/heat-3d"),
    ("jacobi-1d", "stencils/jacobi-1d"),
    ("jacobi-2d", "stencils/jacobi-2d"),
    ("seidel-2d", "stencils/seidel-2d"),
    # Datamining
    ("correlation", "datamining/correlation"),
    ("covariance", "datamining/covariance"),
    # Medley
    ("deriche", "medley/deriche"),
    ("floyd-warshall", "medley/floyd-warshall"),
    ("nussinov", "medley/nussinov"),
]

def run_cmd(cmd, env=None, timeout=60):
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    try:
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=merged_env, timeout=timeout)
        return p.stdout, p.stderr, p.returncode
    except subprocess.TimeoutExpired:
        return "", "TimeoutExpired", 124

def warm_cpu_frequency(core_id=2):
    cmd = f"taskset -c {core_id} python3 -c 'import time; t=time.time()+0.15; [x*x for x in range(100000) if time.time()<t]'"
    run_cmd(cmd)

def measure_runtime(bin_path, core_id=2, trials=5):
    warm_cpu_frequency(core_id)
    times = []
    # Warmup
    run_cmd(f"taskset -c {core_id} {bin_path}", timeout=30)
    for _ in range(trials):
        out, _, rc = run_cmd(f"taskset -c {core_id} {bin_path}", timeout=30)
        if rc == 0:
            try:
                times.append(float(out.strip().split()[-1]))
            except (ValueError, IndexError):
                pass
    if not times:
        return float("inf")
    times.sort()
    return times[len(times) // 2]  # median

def extract_manifests(c_file, inc_dir, scale):
    cmd = (
        f"DIRECTOR_DUMP_MANIFESTS=1 {CLANG_BIN} -O3 "
        f"-fpass-plugin={PLUGIN_PATH} "
        f"-I {POLYBENCH_DIR}/utilities -I {inc_dir} "
        f"-DPOLYBENCH_TIME -D{scale} -march=native "
        f"-c {c_file} -o /dev/null"
    )
    _, stderr, rc = run_cmd(cmd, timeout=30)
    manifests = {}
    for line in stderr.splitlines():
        if "[DIRECTOR_LOOP_MANIFEST]" in line:
            parts = line.split("[DIRECTOR_LOOP_MANIFEST] ID: ")
            if len(parts) > 1:
                sub = parts[1].split(" | ", 1)
                lid = int(sub[0])
                mtext = sub[1].strip()
                # Skip DCE print loops with 0 FLOPs and 0 stores
                if "Operations: 0 FLOPs" in mtext and "Loads: 0" not in mtext and "Stores: 0" in mtext:
                    continue
                manifests[lid] = mtext
    return manifests

def generate_pruned_candidates(manifest_text):
    is_unit = "Access: Unit-Stride Contiguous" in manifest_text
    is_gather = "Access: Mixed Strided/Gather" in manifest_text or "Access: Non-Unit Strided" in manifest_text
    is_stencil = "Stencil Neighbor Access: True" in manifest_text or "Memory-Bandwidth Stencil" in manifest_text
    is_compute = "Compute-Bound Accumulation" in manifest_text

    vec_bits = 256
    if "VecBits: 512" in manifest_text:
        vec_bits = 512
    elif "VecBits: 128" in manifest_text:
        vec_bits = 128

    trip_multiple = 1
    if "Multiple: " in manifest_text:
        try:
            part = manifest_text.split("Multiple: ")[1].split(",")[0].strip()
            trip_multiple = int(part)
        except Exception:
            trip_multiple = 1

    candidates = set()
    # Always include baseline scalar configuration
    candidates.add((1, 1, 1, False))

    if is_stencil:
        # Avoid AVX2 tail-folding penalties and high unroll register spills on stencils
        candidates.add((4, 1, 1, False))
        candidates.add((4, 2, 1, False))
        candidates.add((4, 1, 2, False))
        candidates.add((1, 1, 2, False))
        candidates.add((1, 1, 4, False))
    elif is_gather:
        # Non-contiguous gather loads saturate execution ports
        candidates.add((1, 1, 2, False))
        candidates.add((1, 1, 4, False))
        candidates.add((2, 1, 1, False))
        candidates.add((2, 1, 2, False))
        candidates.add((4, 1, 1, False))
        candidates.add((4, 1, 2, False))
    elif is_compute and is_unit:
        # Compute-bound unit stride: maximize FMA pipeline utilization & memory latency hiding
        candidates.add((4, 1, 1, False))
        candidates.add((4, 2, 2, False))  # fma_saturate
        candidates.add((4, 4, 1, False))  # quad_interleave
        candidates.add((4, 2, 1, False))
        candidates.add((4, 1, 2, False))
        candidates.add((4, 1, 4, False))
        if trip_multiple % 4 != 0:
            candidates.add((4, 1, 1, True))
    else:
        # Streaming unit stride
        candidates.add((4, 1, 1, False))
        candidates.add((4, 2, 1, False))
        candidates.add((4, 1, 2, False))
        candidates.add((4, 2, 2, False))
        candidates.add((4, 4, 1, False))
        candidates.add((1, 1, 4, False))
        if trip_multiple % 4 != 0:
            candidates.add((4, 1, 1, True))

    allowed_vf = [1, 2, 4] if vec_bits <= 256 else [1, 2, 4, 8]
    pruned = [c for c in candidates if c[0] in allowed_vf]
    return sorted(pruned)

def load_completed_tasks():
    completed = set()
    # 1. From progress tracking file
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r") as f:
            for line in f:
                parts = line.strip().split(",")
                if len(parts) >= 2:
                    completed.add((parts[0].strip(), parts[1].strip()))

    # 2. From existing output dataset files
    if os.path.exists(OUTPUT_FILE):
        with open(OUTPUT_FILE, "r") as f:
            for line in f:
                line = line.strip()
                if line:
                    try:
                        d = json.loads(line)
                        if "benchmark" in d and "scale" in d:
                            completed.add((d["benchmark"], d["scale"]))
                    except Exception:
                        pass
    return completed

def record_completed_task(name, scale):
    with open(PROGRESS_FILE, "a") as f:
        f.write(f"{name},{scale}\n")
        f.flush()

def seed_from_small_dataset():
    if not os.path.exists(OUTPUT_FILE) and os.path.exists(SMALL_CACHE_FILE):
        print(f"[*] Seeding initial full dataset from existing small run ({SMALL_CACHE_FILE})...")
        with open(SMALL_CACHE_FILE, "r") as sf, open(OUTPUT_FILE, "w") as of:
            for line in sf:
                of.write(line)
        # Mark seeded tasks as completed in progress file
        with open(SMALL_CACHE_FILE, "r") as sf:
            for line in sf:
                try:
                    d = json.loads(line.strip())
                    record_completed_task(d["benchmark"], d["scale"])
                except Exception:
                    pass

def main():
    parser = argparse.ArgumentParser(description="Full PolyBench Factorized Data Mining Pipeline")
    parser.add_argument("--scales", nargs="+", default=["SMALL_DATASET", "MEDIUM_DATASET"],
                        help="PolyBench dataset scales to sweep (e.g. SMALL_DATASET MEDIUM_DATASET)")
    parser.add_argument("--core", type=int, default=2, help="P-Core ID to pin execution (default: 2)")
    parser.add_argument("--force", action="store_true", help="Ignore completed checkpoint and force re-mining")
    args = parser.parse_args()

    print("=" * 80)
    print("       FACTORIZED COMPILER DATA MINING PIPELINE (FULL SUITE)")
    print("=" * 80)
    print(f"[*] Clang: {CLANG_BIN}")
    print(f"[*] Plugin: {PLUGIN_PATH}")
    print(f"[*] Output: {OUTPUT_FILE}")
    print(f"[*] Progress Checkpoint: {PROGRESS_FILE}")
    print(f"[*] Target Scales: {args.scales}")
    print(f"[*] Hardware Execution Pin: Core {args.core} (taskset -c {args.core})\n")

    if not args.force:
        seed_from_small_dataset()
        completed_tasks = load_completed_tasks()
        print(f"[*] Resuming from checkpoint: {len(completed_tasks)} tasks already completed.")
    else:
        completed_tasks = set()
        if os.path.exists(PROGRESS_FILE):
            os.remove(PROGRESS_FILE)
        if os.path.exists(OUTPUT_FILE):
            os.remove(OUTPUT_FILE)
        print("[!] Force flag set. Starting fresh mining run.")

    total_tasks = len(ALL_BENCHMARKS) * len(args.scales)
    task_idx = 0
    total_loops_mined = 0

    # Open output file in append mode so results are persisted immediately
    out_f = open(OUTPUT_FILE, "a")

    try:
        for name, subpath in ALL_BENCHMARKS:
            c_file = os.path.join(POLYBENCH_DIR, subpath, f"{name}.c")
            inc_dir = os.path.join(POLYBENCH_DIR, subpath)

            if not os.path.exists(c_file):
                print(f"[!] Warning: C source file not found: {c_file}. Skipping.")
                continue

            for scale in args.scales:
                task_idx += 1
                if (name, scale) in completed_tasks:
                    print(f"[{task_idx}/{total_tasks}] [-] Skipping already completed benchmark: {name} [{scale}]")
                    continue

                print(f"\n[{task_idx}/{total_tasks}] >>> Mining Benchmark: {name} [{scale}] <<<")

                # 1. Compile and measure clean -O3 baseline
                pid = os.getpid()
                base_bin = f"/tmp/{name}_{scale}_base_{pid}"
                cmd_base = (
                    f"{CLANG_BIN} -O3 -I {POLYBENCH_DIR}/utilities -I {inc_dir} "
                    f"-DPOLYBENCH_TIME -D{scale} -march=native "
                    f"{c_file} {POLYBENCH_DIR}/utilities/polybench.c -lm -o {base_bin}"
                )
                _, _, rc = run_cmd(cmd_base, timeout=45)
                if rc != 0:
                    print(f"[!] Baseline compilation failed for {name} ({scale})")
                    continue

                t_base = measure_runtime(base_bin, core_id=args.core, trials=5)
                if os.path.exists(base_bin):
                    try: os.remove(base_bin)
                    except: pass

                if t_base == float("inf"):
                    print(f"[!] Baseline execution failed or timed out for {name} ({scale})")
                    continue

                print(f"[*] Baseline -O3 Runtime: {t_base:.6f}s")

                # 2. Extract real microarchitecture loop manifests
                manifests = extract_manifests(c_file, inc_dir, scale)
                print(f"[*] Found {len(manifests)} candidate computational loops to profile")

                bench_records = []
                for lid, mtext in sorted(manifests.items()):
                    candidates = generate_pruned_candidates(mtext)
                    print(f"  [Loop {lid}] Evaluating {len(candidates)} pruned candidates on Core {args.core}...")

                    best_time = t_base
                    best_config = (1, 1, 1, False)

                    for (vf, ic, uc, tf) in candidates:
                        cand_bin = f"/tmp/{name}_{scale}_L{lid}_v{vf}_i{ic}_u{uc}_t{int(tf)}_{pid}"
                        env = {
                            "DIRECTOR_FORCE_LOOP": str(lid),
                            "DIR_VF": str(vf),
                            "DIR_IF": str(ic),
                            "DIR_UF": str(uc),
                            "DIR_TF": "1" if tf else "0"
                        }
                        cmd_cand = (
                            f"{CLANG_BIN} -O3 -fpass-plugin={PLUGIN_PATH} "
                            f"-I {POLYBENCH_DIR}/utilities -I {inc_dir} "
                            f"-DPOLYBENCH_TIME -D{scale} -march=native "
                            f"{c_file} {POLYBENCH_DIR}/utilities/polybench.c -lm -o {cand_bin}"
                        )
                        _, _, rc_cand = run_cmd(cmd_cand, env=env, timeout=45)
                        if rc_cand != 0:
                            continue

                        t_cand = measure_runtime(cand_bin, core_id=args.core, trials=5)
                        if os.path.exists(cand_bin):
                            try: os.remove(cand_bin)
                            except: pass

                        if t_cand < best_time:
                            best_time = t_cand
                            best_config = (vf, ic, uc, tf)

                    # Noise margin check: 2% threshold (speedup >= 1.020x)
                    overall_speedup = (t_base / best_time) if best_time > 0 else 1.0
                    applied = (overall_speedup >= 1.020 and best_config != (1, 1, 1, False))
                    final_config = best_config if applied else (1, 1, 1, False)
                    final_speedup = overall_speedup if applied else 1.0000

                    vf_raw, if_raw, uf_raw, tf_raw = final_config
                    record = {
                        "benchmark": name,
                        "scale": scale,
                        "loop_id": lid,
                        "text": mtext,
                        "raw_factors": {
                            "vf": vf_raw,
                            "if": if_raw,
                            "uf": uf_raw,
                            "tf": bool(tf_raw)
                        },
                        "target_indices": {
                            "vf": VF_TO_IDX[vf_raw],
                            "if": IF_TO_IDX[if_raw],
                            "uf": UF_TO_IDX[uf_raw],
                            "tf": TF_TO_IDX[bool(tf_raw)]
                        },
                        "speedup": round(final_speedup, 4),
                        "applied": applied,
                        "baseline_sec": round(t_base, 7),
                        "winner_sec": round(best_time, 7)
                    }

                    out_f.write(json.dumps(record) + "\n")
                    out_f.flush()
                    os.fsync(out_f.fileno())

                    total_loops_mined += 1
                    bench_records.append(record)

                    print(f"  [Loop {lid} RESULT] Winner: (VF={vf_raw}, IF={if_raw}, UF={uf_raw}, TF={tf_raw}) | "
                          f"Speedup: {final_speedup:.3f}x | Applied: {applied}")

                # Mark benchmark scale completed
                record_completed_task(name, scale)
                completed_tasks.add((name, scale))

        print("\n" + "=" * 80)
        print(f"[+] Full factorized mining completed successfully!")
        print(f"[+] Total new loops mined: {total_loops_mined}")
        print(f"[+] Dataset saved to: {OUTPUT_FILE}")
        print("=" * 80)

    finally:
        out_f.close()

if __name__ == "__main__":
    main()
