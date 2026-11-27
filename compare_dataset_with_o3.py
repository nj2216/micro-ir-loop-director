#!/usr/bin/env python3
"""
Cross-Evaluation Script: Compare MicroIRLoopDirectorDirector Factorized Dataset against Native -O3 Decisions
Computes:
  1. Divergence Rate from Native -O3
  2. Microarchitectural Factor Shifts (VF, IF, UF, TF)
  3. Cost-Model Surrogate Fidelity on Distilled Subsets
"""

import json
import re
import subprocess
import os
import sys

CLANG = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
POLYBENCH_BASE = os.path.expanduser("~/polybench")
PLUGIN_PATH = os.path.abspath("./build/MicroIRLoopDirectorDirectorUnroll.so")

def get_llvm_o3_remarks(c_file, inc_dir, scale):
    """
    Extracts native -O3 Vectorization & Unroll decisions via LLVM remarks.
    """
    cmd = (
        f"{CLANG} -O3 -mavx2 -mfma -gline-tables-only "
        f"-Rpass=loop-vectorize -Rpass=loop-unroll -Rpass-missed=loop-vectorize "
        f"-I {POLYBENCH_BASE}/utilities -I {inc_dir} "
        f"-DPOLYBENCH_TIME -D{scale} -c {c_file} -o /dev/null"
    )
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)

    decisions = {}
    re_vec = re.compile(r':(\d+):\d+: remark: vectorized loop \(vectorization width: (\d+), interleaved count: (\d+)\)')
    re_unroll = re.compile(r':(\d+):\d+: remark: unrolled loop by a factor of (\d+)')
    re_comp_unroll = re.compile(r':(\d+):\d+: remark: completely unrolled loop with (\d+) iterations')

    for line in p.stderr.splitlines():
        mv = re_vec.search(line)
        if mv:
            ln = int(mv.group(1))
            if ln not in decisions:
                decisions[ln] = {'vf': 1, 'if': 1, 'uf': 1, 'tf': False}
            decisions[ln]['vf'] = int(mv.group(2))
            decisions[ln]['if'] = int(mv.group(3))

        mu = re_unroll.search(line)
        if mu:
            ln = int(mu.group(1))
            if ln not in decisions:
                decisions[ln] = {'vf': 1, 'if': 1, 'uf': 1, 'tf': False}
            decisions[ln]['uf'] = int(mu.group(2))

        mcu = re_comp_unroll.search(line)
        if mcu:
            ln = int(mcu.group(1))
            if ln not in decisions:
                decisions[ln] = {'vf': 1, 'if': 1, 'uf': 1, 'tf': False}
            decisions[ln]['uf'] = min(8, int(mcu.group(2)))

    return decisions

def extract_manifest_line_map(c_file, inc_dir, scale):
    """
    Extracts LoopID -> LineNumber mapping from the compiler pass manifest dump.
    """
    cmd = (
        f"DIRECTOR_DUMP_MANIFESTS=1 {CLANG} -O3 "
        f"-fpass-plugin={PLUGIN_PATH} -gline-tables-only "
        f"-I {POLYBENCH_BASE}/utilities -I {inc_dir} "
        f"-DPOLYBENCH_TIME -D{scale} -march=native "
        f"-c {c_file} -o /dev/null"
    )
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    loop_line_map = {}
    for line in p.stderr.splitlines():
        if "[DIRECTOR_LOOP_MANIFEST] ID: " in line:
            parts = line.split("[DIRECTOR_LOOP_MANIFEST] ID: ")[1].split(" | ")
            if len(parts) >= 2:
                lid = int(parts[0])
                line_str = parts[1].replace("Line: ", "").strip()
                try:
                    ln = int(line_str)
                    loop_line_map[lid] = ln
                except ValueError:
                    pass
    return loop_line_map

def find_c_file(bench_name):
    for root, _, files in os.walk(POLYBENCH_BASE):
        if f"{bench_name}.c" in files:
            return os.path.join(root, f"{bench_name}.c"), root
    return None, None

def match_o3_decision(line_num, bench_remarks):
    if not line_num or line_num <= 0:
        return {'vf': 1, 'if': 1, 'uf': 1, 'tf': False}
    if line_num in bench_remarks:
        return bench_remarks[line_num]
    # Check +/- 2 lines fuzzy offset for header/body line shifts
    for offset in [-1, 1, -2, 2]:
        if (line_num + offset) in bench_remarks:
            return bench_remarks[line_num + offset]
    return {'vf': 1, 'if': 1, 'uf': 1, 'tf': False}

import math
from tqdm import tqdm

def geomean(vals):
    if not vals:
        return 1.0
    return math.exp(sum(math.log(max(1e-6, v)) for v in vals) / len(vals))

def main():
    dataset_path = sys.argv[1] if len(sys.argv) > 1 else "data/director_factorized_distilled.jsonl"
    if not os.path.exists(dataset_path):
        print(f"[!] Error: File not found: {dataset_path}")
        sys.exit(1)

    print(f"[*] Analyzing Dataset: {dataset_path}")

    with open(dataset_path) as f:
        records = [json.loads(line) for line in f]

    total = len(records)
    identical_to_o3 = 0
    divergent_from_o3 = 0
    vf_boosted = 0
    uf_boosted = 0
    if_boosted = 0
    tf_boosted = 0
    conservative_shifts = 0

    all_speedups = []
    divergent_speedups = []
    identical_speedups = []
    vf_boosted_speedups = []
    uf_boosted_speedups = []
    if_boosted_speedups = []
    tf_boosted_speedups = []

    cached_o3 = {}
    cached_line_maps = {}

    print("=" * 96)
    print(f"{'Benchmark':<12} | {'Scale':<14} | {'Source':<12} | {'Dataset (V,I,U,T)':<18} | {'Native -O3':<18} | {'Speedup'}")
    print("-" * 96)

    sample_divergences = 0

    pbar = tqdm(records, desc="Comparing with -O3", unit="loop", dynamic_ncols=True)
    for r in pbar:
        bench = r.get("benchmark")
        scale = r.get("scale", "MEDIUM_DATASET")
        source = r.get("source", "empirical_winner" if r.get("applied") else "llvm_distilled")
        lid = r.get("loop_id", 0)
        speedup = float(r.get("speedup", 1.0))
        all_speedups.append(speedup)

        # Raw dataset factors
        d_raw = r.get("raw_factors", {})
        d_tuple = (
            int(d_raw.get("vf", 1)),
            int(d_raw.get("if", 1)),
            int(d_raw.get("uf", 1)),
            bool(d_raw.get("tf", False))
        )

        cache_key = (bench, scale)
        if cache_key not in cached_o3:
            c_file, inc_dir = find_c_file(bench)
            if c_file:
                cached_o3[cache_key] = get_llvm_o3_remarks(c_file, inc_dir, scale)
                cached_line_maps[cache_key] = extract_manifest_line_map(c_file, inc_dir, scale)
            else:
                cached_o3[cache_key] = {}
                cached_line_maps[cache_key] = {}

        bench_remarks = cached_o3.get(cache_key, {})
        line_map = cached_line_maps.get(cache_key, {})
        
        line_num = r.get("line_num") or line_map.get(lid, 0)
        o3_data = match_o3_decision(line_num, bench_remarks)
        o3_tuple = (o3_data['vf'], o3_data['if'], o3_data['uf'], o3_data['tf'])

        is_same = (d_tuple == o3_tuple)
        if is_same:
            identical_to_o3 += 1
            identical_speedups.append(speedup)
        else:
            divergent_from_o3 += 1
            divergent_speedups.append(speedup)
            if d_tuple[0] > o3_tuple[0]:
                vf_boosted += 1
                vf_boosted_speedups.append(speedup)
            if d_tuple[1] > o3_tuple[1]:
                if_boosted += 1
                if_boosted_speedups.append(speedup)
            if d_tuple[2] > o3_tuple[2]:
                uf_boosted += 1
                uf_boosted_speedups.append(speedup)
            if d_tuple[3] and not o3_tuple[3]:
                tf_boosted += 1
                tf_boosted_speedups.append(speedup)
            if d_tuple[0] < o3_tuple[0] or d_tuple[2] < o3_tuple[2]:
                conservative_shifts += 1

            if sample_divergences < 25:
                sample_divergences += 1
                d_str = f"({d_tuple[0]}, {d_tuple[1]}, {d_tuple[2]}, {int(d_tuple[3])})"
                o3_str = f"({o3_tuple[0]}, {o3_tuple[1]}, {o3_tuple[2]}, {int(o3_tuple[3])})"
                src_short = "empirical" if "winner" in source else "distilled"
                pbar.write(f"{bench:<12} | {scale:<14} | {src_short:<12} | {d_str:<18} | {o3_str:<18} | {speedup:6.3f}x")

    print("\n" + "=" * 86)
    print("                    MICROARCHITECTURAL COMPARISON SUMMARY")
    print("=" * 86)
    print(f"Total Loops Analyzed:              {total}")
    print(f"Identical to Native -O3:           {identical_to_o3:<4} ({identical_to_o3/total*100:5.1f}%) | Geomean Speedup: {geomean(identical_speedups):.3f}x")
    print(f"Divergent Directives (Overrides):  {divergent_from_o3:<4} ({divergent_from_o3/total*100:5.1f}%) | Geomean Speedup: {geomean(divergent_speedups):.3f}x (Max: {max(divergent_speedups, default=1.0):.3f}x)")
    print(f"  â”œâ”€ SIMD Width Increased (VF):    {vf_boosted:<4} ({vf_boosted/total*100:5.1f}%) | Geomean: {geomean(vf_boosted_speedups):.3f}x (Max: {max(vf_boosted_speedups, default=1.0):.3f}x)")
    print(f"  â”œâ”€ Unroll Factor Increased (UF): {uf_boosted:<4} ({uf_boosted/total*100:5.1f}%) | Geomean: {geomean(uf_boosted_speedups):.3f}x (Max: {max(uf_boosted_speedups, default=1.0):.3f}x)")
    print(f"  â”œâ”€ Interleaving Increased (IF):  {if_boosted:<4} ({if_boosted/total*100:5.1f}%) | Geomean: {geomean(if_boosted_speedups):.3f}x (Max: {max(if_boosted_speedups, default=1.0):.3f}x)")
    print(f"  â”œâ”€ Tail-Folding Activated (TF):  {tf_boosted:<4} ({tf_boosted/total*100:5.1f}%) | Geomean: {geomean(tf_boosted_speedups):.3f}x (Max: {max(tf_boosted_speedups, default=1.0):.3f}x)")
    print(f"  â””â”€ Conservative Throttle:        {conservative_shifts:<4} ({conservative_shifts/total*100:5.1f}%)")
    print("-" * 86)
    print(f"Overall Dataset Geometric Mean Speedup: {geomean(all_speedups):.3f}x (Max: {max(all_speedups, default=1.0):.3f}x)")
    print("=" * 86)

if __name__ == "__main__":
    main()
