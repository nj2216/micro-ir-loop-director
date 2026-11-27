#!/usr/bin/env python3
"""
Knowledge Distillation Script: Distill LLVM Cost Model Decisions for Baseline Loops
Extracts LLVM's internal LoopVectorize and LoopUnroll decisions for loops where custom
empirical search does not beat baseline -O3, creating a complete neural compiler surrogate.
Includes comprehensive debug logging to trace remarks, line mappings, and factor updates.
"""

import os
import re
import json
import argparse
import subprocess
from collections import Counter
from signal import signal, SIGPIPE, SIG_DFL
try:
    signal(SIGPIPE, SIG_DFL)
except Exception:
    pass

from tqdm import tqdm

POLYBENCH_DIR = os.path.expanduser("~/polybench")
PLUGIN_PATH = os.path.abspath("./build/MicroIRLoopDirectorDirectorUnroll.so")
CLANG_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
INPUT_FILE = os.path.abspath("./data/director_factorized_full.jsonl")
OUTPUT_FILE = os.path.abspath("./data/director_factorized_distilled.jsonl")

VF_VALS = [1, 2, 4, 8]
IF_VALS = [1, 2, 4]
UF_VALS = [1, 2, 4, 8]

VF_TO_IDX = {1: 0, 2: 1, 4: 2, 8: 3}
IF_TO_IDX = {1: 0, 2: 1, 4: 2}
UF_TO_IDX = {1: 0, 2: 1, 4: 2, 8: 3}
TF_TO_IDX = {False: 0, True: 1}

def log_msg(msg):
    tqdm.write(str(msg))

def find_benchmark_file(name):
    for root, _, files in os.walk(POLYBENCH_DIR):
        if f"{name}.c" in files:
            return os.path.join(root, f"{name}.c"), root
    return None, None

def get_llvm_loop_decisions(c_file, inc_dir, scale, verbose=True):
    """
    Interrogates LLVM's internal cost model via -Rpass compiler remarks.
    Returns mapping: line_number -> {'vf': ..., 'if': ..., 'uf': ..., 'tf': ...}
    """
    cmd = (
        f"{CLANG_BIN} -O3 -march=native -mavx2 -mfma -gline-tables-only "
        f"-Rpass='(loop-vectorize|loop-unroll)' "
        f"-I {POLYBENCH_DIR}/utilities -I {inc_dir} "
        f"-DPOLYBENCH_TIME -D{scale} -c {c_file} -o /dev/null"
    )
    if verbose:
        log_msg(f"  [DEBUG-LLVM-CMD] {cmd}")

    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    
    decisions = {}
    re_vec = re.compile(r':(\d+):\d+: remark: vectorized loop \(vectorization width: (\d+), interleaved count: (\d+)\)')
    re_unroll = re.compile(r':(\d+):\d+: remark: unrolled loop by a factor of (\d+)')
    re_comp_unroll = re.compile(r':(\d+):\d+: remark: completely unrolled loop with (\d+) iterations')
    re_missed_vec = re.compile(r':(\d+):\d+: remark: loop not vectorized')
    
    for line in p.stderr.splitlines():
        mv = re_vec.search(line)
        if mv:
            ln = int(mv.group(1))
            vf = int(mv.group(2))
            ic = int(mv.group(3))
            if ln not in decisions:
                decisions[ln] = {'vf': 1, 'if': 1, 'uf': 1, 'tf': False}
            decisions[ln]['vf'] = vf if vf in VF_TO_IDX else 4
            decisions[ln]['if'] = ic if ic in IF_TO_IDX else 2
            if verbose:
                log_msg(f"    [DEBUG-REMARK] Line {ln}: Vectorized (VF={decisions[ln]['vf']}, IF={decisions[ln]['if']})")

        mu = re_unroll.search(line)
        if mu:
            ln = int(mu.group(1))
            uf = int(mu.group(2))
            if ln not in decisions:
                decisions[ln] = {'vf': 1, 'if': 1, 'uf': 1, 'tf': False}
            decisions[ln]['uf'] = uf if uf in UF_TO_IDX else (4 if uf > 4 else 2)
            if verbose:
                log_msg(f"    [DEBUG-REMARK] Line {ln}: Partial Unroll (UF={decisions[ln]['uf']})")

        mcu = re_comp_unroll.search(line)
        if mcu:
            ln = int(mcu.group(1))
            uf = min(8, int(mcu.group(2)))
            if ln not in decisions:
                decisions[ln] = {'vf': 1, 'if': 1, 'uf': 1, 'tf': False}
            decisions[ln]['uf'] = uf if uf in UF_TO_IDX else (4 if uf > 4 else 2)
            if verbose:
                log_msg(f"    [DEBUG-REMARK] Line {ln}: Complete Unroll (UF={decisions[ln]['uf']})")

        mmv = re_missed_vec.search(line)
        if mmv and verbose:
            ln = int(mmv.group(1))
            log_msg(f"    [DEBUG-REMARK] Line {ln}: Loop not vectorized (Preserving scalar VF=1)")

    if verbose:
        log_msg(f"  [DEBUG-LLVM-SUMMARY] Extracted compiler decisions for {len(decisions)} unique line locations.")
    return decisions

def extract_manifest_line_map(c_file, inc_dir, scale, verbose=True):
    """
    Extracts LoopID -> LineNumber mapping from the compiler pass manifest dump.
    """
    cmd = (
        f"DIRECTOR_DUMP_MANIFESTS=1 {CLANG_BIN} -O3 "
        f"-fpass-plugin={PLUGIN_PATH} -gline-tables-only "
        f"-I {POLYBENCH_DIR}/utilities -I {inc_dir} "
        f"-DPOLYBENCH_TIME -D{scale} -march=native "
        f"-c {c_file} -o /dev/null"
    )
    if verbose:
        log_msg(f"  [DEBUG-MANIFEST-CMD] {cmd}")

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

    if verbose:
        log_msg(f"  [DEBUG-MANIFEST-MAP] Mapped {len(loop_line_map)} Loop IDs: {loop_line_map}")
    return loop_line_map

def main():
    parser = argparse.ArgumentParser(description="Distill LLVM cost model decisions for baseline loops")
    parser.add_argument("--verbose", "-v", action="store_true", default=True,
                        help="Enable detailed debug logs (default: True)")
    parser.add_argument("--quiet", "-q", action="store_true", default=False,
                        help="Disable verbose debug logs")
    parser.add_argument("--progress", action="store_true", default=True,
                        help="Show interactive progress bar (default: True)")
    parser.add_argument("--no-progress", action="store_false", dest="progress",
                        help="Disable progress bar")
    parser.add_argument("--input", default=INPUT_FILE, help="Path to input jsonl")
    parser.add_argument("--output", default=OUTPUT_FILE, help="Path to output jsonl")
    args = parser.parse_args()

    verbose = args.verbose and not args.quiet

    log_msg("=" * 80)
    log_msg("     LLVM COST MODEL KNOWLEDGE DISTILLATION PIPELINE")
    log_msg("=" * 80)
    log_msg(f"[*] Input Dataset:  {args.input}")
    log_msg(f"[*] Output Dataset: {args.output}")
    log_msg(f"[*] Verbose Debug:  {verbose}")
    log_msg(f"[*] Progress Bar:   {args.progress}\n")

    if not os.path.exists(args.input):
        log_msg(f"[!] Error: Input file not found: {args.input}")
        return

    with open(args.input, "r") as f:
        records = [json.loads(line) for line in f]
    log_msg(f"[*] Loaded {len(records)} records from {args.input}\n")

    # Cache decisions by (benchmark, scale)
    cached_llvm_decisions = {}
    cached_line_maps = {}

    distilled_records = []
    distilled_count = 0
    preserved_winners = 0

    pbar = tqdm(
        total=len(records),
        desc="Distilling Cost Model",
        unit="loop",
        dynamic_ncols=True,
        disable=not args.progress
    )

    for idx, r in enumerate(records, 1):
        pct = (idx / len(records)) * 100.0
        bname = r["benchmark"]
        scale = r["scale"]
        lid = r["loop_id"]
        applied = r.get("applied", False)

        if applied:
            # Keep empirical winner!
            r["source"] = "empirical_hardware_winner"
            distilled_records.append(r)
            preserved_winners += 1
            raw = r["raw_factors"]
            speedup = r.get("speedup", 1.0)
            if verbose:
                log_msg(f"[{idx:03d}/{len(records):03d} ({pct:5.1f}%)] [DEBUG-WINNER] {bname:<14} ({scale:<14}) Loop {lid:02d} -> "
                        f"PRESERVE ARGMIN: VF={raw['vf']} IF={raw['if']} UF={raw['uf']} TF={raw['tf']} "
                        f"(Speedup: {speedup:.3f}x)")
            pbar.update(1)
            pbar.set_postfix({"winners": preserved_winners, "distilled": distilled_count})
            continue

        # Needs LLVM compiler ground truth distillation
        key = (bname, scale)
        if key not in cached_llvm_decisions:
            # log_msg(f"\n---> [DEBUG-INTERROGATE] Interrogating LLVM for {bname} ({scale})...")
            c_file, inc_dir = find_benchmark_file(bname)
            if not c_file:
                log_msg(f"  [!] Warning: C source file not found for {bname}. Skipping distillation.")
                distilled_records.append(r)
                pbar.update(1)
                pbar.set_postfix({"winners": preserved_winners, "distilled": distilled_count})
                continue
            cached_llvm_decisions[key] = get_llvm_loop_decisions(c_file, inc_dir, scale, verbose=verbose)
            cached_line_maps[key] = extract_manifest_line_map(c_file, inc_dir, scale, verbose=verbose)

        line_map = cached_line_maps[key]
        llvm_decisions = cached_llvm_decisions[key]

        ln = line_map.get(lid, 0)
        llvm_choice = llvm_decisions.get(ln, {'vf': 1, 'if': 1, 'uf': 1, 'tf': False})

        # Check if line had an unroll or vectorization remark within +/- 2 lines
        fuzzy_matched = False
        matched_ln = ln
        if llvm_choice == {'vf': 1, 'if': 1, 'uf': 1, 'tf': False} and ln > 0:
            for offset in [-2, -1, 1, 2]:
                if (ln + offset) in llvm_decisions:
                    llvm_choice = llvm_decisions[ln + offset]
                    matched_ln = ln + offset
                    fuzzy_matched = True
                    break

        # Ensure values fit within discrete head mappings
        dist_vf = llvm_choice['vf'] if llvm_choice['vf'] in VF_TO_IDX else 1
        dist_if = llvm_choice['if'] if llvm_choice['if'] in IF_TO_IDX else 1
        dist_uf = llvm_choice['uf'] if llvm_choice['uf'] in UF_TO_IDX else 1
        dist_tf = llvm_choice['tf']

        r["raw_factors"] = {
            "vf": dist_vf,
            "if": dist_if,
            "uf": dist_uf,
            "tf": dist_tf
        }
        r["target_indices"] = {
            "vf": VF_TO_IDX[dist_vf],
            "if": IF_TO_IDX[dist_if],
            "uf": UF_TO_IDX[dist_uf],
            "tf": TF_TO_IDX[dist_tf]
        }
        r["source"] = "llvm_cost_model_distilled"
        distilled_records.append(r)
        distilled_count += 1

        if verbose:
            fuzzy_info = f" [fuzzy-matched Line {matched_ln}]" if fuzzy_matched else ""
            log_msg(f"[{idx:03d}/{len(records):03d} ({pct:5.1f}%)] [DEBUG-DISTILL] {bname:<14} ({scale:<14}) Loop {lid:02d} (Line {ln:>3}{fuzzy_info}) -> "
                    f"DISTILLED LLVM: VF={dist_vf} IF={dist_if} UF={dist_uf} TF={dist_tf}")

        pbar.update(1)
        pbar.set_postfix({"winners": preserved_winners, "distilled": distilled_count})

    pbar.close()

    with open(args.output, "w") as f:
        for r in distilled_records:
            f.write(json.dumps(r) + "\n")

    log_msg("\n" + "=" * 80)
    log_msg("                     DISTILLATION SUMMARY")
    log_msg("=" * 80)
    log_msg(f"[+] Total Mined Records Mapped:                {len(distilled_records)}")
    log_msg(f"[*] Preserved Empirical Acceleration Winners: {preserved_winners} ({preserved_winners/len(distilled_records)*100:.1f}%)")
    log_msg(f"[*] Distilled LLVM Compiler Decisions:        {distilled_count} ({distilled_count/len(distilled_records)*100:.1f}%)")
    log_msg(f"[+] Output Written to:                        {args.output}\n")

    # Print label distribution
    log_msg("=" * 60)
    log_msg("      DISTILLED DATASET FACTOR DISTRIBUTION")
    log_msg("=" * 60)
    vf_counts = Counter(r["raw_factors"]["vf"] for r in distilled_records)
    if_counts = Counter(r["raw_factors"]["if"] for r in distilled_records)
    uf_counts = Counter(r["raw_factors"]["uf"] for r in distilled_records)
    tf_counts = Counter(r["raw_factors"]["tf"] for r in distilled_records)

    log_msg(f"VF Distribution: {dict(sorted(vf_counts.items()))}")
    log_msg(f"IF Distribution: {dict(sorted(if_counts.items()))}")
    log_msg(f"UF Distribution: {dict(sorted(uf_counts.items()))}")
    log_msg(f"TF Distribution: {dict(sorted(tf_counts.items()))}")

if __name__ == "__main__":
    main()
