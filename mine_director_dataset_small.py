#!/usr/bin/env python3
import os
import sys
import subprocess
import json
import math
import time

POLYBENCH_DIR = os.path.expanduser("~/polybench")
PLUGIN_PATH = os.path.abspath("./build/MicroIRLoopDirectorDirectorUnroll.so")
CLANG_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
OUTPUT_FILE = os.path.abspath("./data/director_factorized_small.jsonl")
os.makedirs(os.path.dirname(OUTPUT_FILE), exist_ok=True)

# ---------------------------------------------------------------------------
# Classification Index Mappings
# ---------------------------------------------------------------------------
VF_TO_IDX = {1: 0, 2: 1, 4: 2, 8: 3}     # None/1 -> 0, 2 -> 1, 4 -> 2, 8 -> 3
IF_TO_IDX = {1: 0, 2: 1, 4: 2}           # 1 -> 0, 2 -> 1, 4 -> 2
UF_TO_IDX = {1: 0, 2: 1, 4: 2, 8: 3}     # 1 -> 0, 2 -> 1, 4 -> 2, 8 -> 3
TF_TO_IDX = {False: 0, True: 1, 0: 0, 1: 1}

TARGET_BENCHMARKS = [
    ("mvt", "linear-algebra/kernels/mvt", ["SMALL_DATASET", "MEDIUM_DATASET"]),
    ("gemm", "linear-algebra/blas/gemm", ["SMALL_DATASET", "MEDIUM_DATASET"])
]

def run_cmd(cmd, env=None):
    merged_env = os.environ.copy()
    if env:
        merged_env.update(env)
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=merged_env)
    return p.stdout, p.stderr, p.returncode

def warm_cpu_frequency():
    cmd = "taskset -c 2 python3 -c 'import time; t=time.time()+0.15; [x*x for x in range(100000) if time.time()<t]'"
    run_cmd(cmd)

def measure_runtime(bin_path, trials=5):
    warm_cpu_frequency()
    times = []
    # Warmup
    run_cmd(f"taskset -c 2 {bin_path}")
    for _ in range(trials):
        out, _, rc = run_cmd(f"taskset -c 2 {bin_path}")
        if rc == 0:
            try:
                times.append(float(out.strip()))
            except ValueError:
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
    _, stderr, rc = run_cmd(cmd)
    manifests = {}
    for line in stderr.splitlines():
        if "[DIRECTOR_LOOP_MANIFEST]" in line:
            parts = line.split("[DIRECTOR_LOOP_MANIFEST] ID: ")
            if len(parts) > 1:
                sub = parts[1].split(" | ", 1)
                lid = int(sub[0])
                mtext = sub[1].strip()
                # Skip DCE print loops with 0 FLOPs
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

def main():
    print("=" * 80)
    print("       FACTORIZED COMPILER DATA MINING PIPELINE (SMALL DRY RUN)")
    print("=" * 80)
    print(f"[*] Clang: {CLANG_BIN}")
    print(f"[*] Plugin: {PLUGIN_PATH}")
    print(f"[*] Output: {OUTPUT_FILE}")
    print(f"[*] Hardware Execution Pin: Core 2 (P-Core, taskset -c 2)\n")

    total_loops_mined = 0
    mined_records = []

    for name, subpath, scales in TARGET_BENCHMARKS:
        c_file = os.path.join(POLYBENCH_DIR, subpath, f"{name}.c")
        inc_dir = os.path.join(POLYBENCH_DIR, subpath)

        for scale in scales:
            print(f"\n--- Mining Benchmark: {name} [{scale}] ---")

            # 1. Compile and measure clean -O3 baseline
            base_bin = f"/tmp/{name}_{scale}_baseline"
            cmd_base = (
                f"{CLANG_BIN} -O3 -I {POLYBENCH_DIR}/utilities -I {inc_dir} "
                f"-DPOLYBENCH_TIME -D{scale} -march=native "
                f"{c_file} {POLYBENCH_DIR}/utilities/polybench.c -lm -o {base_bin}"
            )
            _, _, rc = run_cmd(cmd_base)
            if rc != 0:
                print(f"[!] Baseline compilation failed for {name} ({scale})")
                continue

            t_base = measure_runtime(base_bin, trials=5)
            print(f"[*] Baseline -O3 Runtime: {t_base:.6f}s")

            # 2. Extract real microarchitecture loop manifests
            manifests = extract_manifests(c_file, inc_dir, scale)
            print(f"[*] Found {len(manifests)} candidate computational loops to profile")

            for lid, mtext in manifests.items():
                candidates = generate_pruned_candidates(mtext)
                print(f"\n  [Loop {lid}] Manifest: {mtext[:110]}...")
                print(f"  [Loop {lid}] Evaluating {len(candidates)} pruned candidates: {candidates}")

                best_time = t_base
                best_config = (1, 1, 1, False)

                for (vf, ic, uc, tf) in candidates:
                    cand_bin = f"/tmp/{name}_{scale}_L{lid}_v{vf}_i{ic}_u{uc}_t{int(tf)}"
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
                    _, _, rc_cand = run_cmd(cmd_cand, env=env)
                    if rc_cand != 0:
                        continue

                    t_cand = measure_runtime(cand_bin, trials=5)
                    speedup_cand = (t_base / t_cand) if t_cand > 0 else 0.0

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

                mined_records.append(record)
                total_loops_mined += 1

                print(f"  [Loop {lid} RESULT] Winner: (VF={vf_raw}, IF={if_raw}, UF={uf_raw}, TF={tf_raw}) | "
                      f"Speedup: {final_speedup:.3f}x | Applied: {applied}")

    # Write out JSONL dataset
    with open(OUTPUT_FILE, "w") as f:
        for r in mined_records:
            f.write(json.dumps(r) + "\n")

    print(f"\n[+] Successfully mined and validated {total_loops_mined} loops!")
    print(f"[+] Output JSONL saved to: {OUTPUT_FILE}")

    # Print sample output row
    if mined_records:
        print("\n--- Sample Output Record (First Mined Row) ---")
        print(json.dumps(mined_records[0], indent=2))

if __name__ == "__main__":
    main()
