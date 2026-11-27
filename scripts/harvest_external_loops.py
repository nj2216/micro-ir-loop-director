#!/usr/bin/env python3
"""
Batch Harvester Script for External Benchmark Loops (Parallelized)
Ingests 1,000+ diverse loop nests from llvm-test-suite (SingleSource Benchmarks,
MultiSource Benchmarks: TSVC, SciMark2-C, FreeBench, MiBench, Mediabench, Olden, NPB-serial)
to expand the ModernBERT training corpus from 372 affine PolyBench loops to 1,200-1,500 diverse non-polyhedral loops.
"""

import os
import re
import glob
import json
import argparse
import subprocess
from collections import Counter
from concurrent.futures import ThreadPoolExecutor, as_completed
from tqdm import tqdm

PROJECT_ROOT = os.path.abspath(os.path.dirname(os.path.dirname(__file__)))
PLUGIN_PATH = os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorDirectorUnroll.so")
CLANG_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
DISTILLED_FILE = os.path.join(PROJECT_ROOT, "data/director_factorized_distilled.jsonl")

VF_VALS = [1, 2, 4, 8]
IF_VALS = [1, 2, 4]
UF_VALS = [1, 2, 4, 8]

VF_TO_IDX = {1: 0, 2: 1, 4: 2, 8: 3}
IF_TO_IDX = {1: 0, 2: 1, 4: 2}
UF_TO_IDX = {1: 0, 2: 1, 4: 2, 8: 3}
TF_TO_IDX = {False: 0, True: 1}

EXTERNAL_SOURCES = [
    "~/llvm-test-suite/MultiSource/Benchmarks/TSVC/**/*.c",
    "~/llvm-test-suite/MultiSource/Benchmarks/SciMark2-C/*.c",
    "~/llvm-test-suite/MultiSource/Benchmarks/FreeBench/**/*.c",
    "~/llvm-test-suite/MultiSource/Benchmarks/Olden/**/*.c",
    "~/llvm-test-suite/MultiSource/Benchmarks/MiBench/**/*.c",
    "~/llvm-test-suite/MultiSource/Benchmarks/mediabench/**/*.c",
    "~/llvm-test-suite/MultiSource/Benchmarks/NPB-serial/**/*.c",
    "~/llvm-test-suite/SingleSource/Benchmarks/**/*.c",
    "benchmark/tsvc/tsvc_runner.c",
]

def parse_llvm_decisions(c_file, extra_inc=""):
    """
    Extracts LLVM native cost-model decisions via compiler remarks.
    """
    cmd = (
        f"{CLANG_BIN} -O3 -march=native -mavx2 -mfma -gline-tables-only "
        f"-Rpass='(loop-vectorize|loop-unroll)' {extra_inc} "
        f"-c {c_file} -o /dev/null"
    )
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

        mu = re_unroll.search(line)
        if mu:
            ln = int(mu.group(1))
            uf = int(mu.group(2))
            if ln not in decisions:
                decisions[ln] = {'vf': 1, 'if': 1, 'uf': 1, 'tf': False}
            decisions[ln]['uf'] = uf if uf in UF_TO_IDX else (4 if uf > 4 else 2)

        mcu = re_comp_unroll.search(line)
        if mcu:
            ln = int(mcu.group(1))
            uf = min(8, int(mcu.group(2)))
            if ln not in decisions:
                decisions[ln] = {'vf': 1, 'if': 1, 'uf': 1, 'tf': False}
            decisions[ln]['uf'] = uf if uf in UF_TO_IDX else (4 if uf > 4 else 2)

        mmv = re_missed_vec.search(line)
        if mmv:
            ln = int(mmv.group(1))
            if ln not in decisions:
                decisions[ln] = {'vf': 1, 'if': 1, 'uf': 1, 'tf': False}

    return decisions

def extract_manifests(c_file, extra_inc=""):
    """
    Invokes Clang with the MicroIRLoopDirectorDirectorPass plugin to extract microarchitectural manifests.
    Fast mode: skips ONNX inference using DIRECTOR_DUMP_ONLY=1.
    """
    cmd = (
        f"DIRECTOR_DUMP_MANIFESTS=1 DIRECTOR_DUMP_ONLY=1 {CLANG_BIN} -O3 "
        f"-fpass-plugin={PLUGIN_PATH} -gline-tables-only -march=native {extra_inc} "
        f"-c {c_file} -o /dev/null"
    )
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)

    manifests = []
    for line in p.stderr.splitlines():
        if "[DIRECTOR_LOOP_MANIFEST] ID: " in line:
            try:
                parts = line.split("[DIRECTOR_LOOP_MANIFEST] ID: ")[1].split(" | ")
                lid = int(parts[0])
                line_str = parts[1].replace("Line: ", "").strip()
                ln = int(line_str) if line_str.isdigit() else 0
                manifest_text = " | ".join(parts[2:])
                manifests.append({"loop_id": lid, "line": ln, "manifest": manifest_text})
            except Exception:
                continue

    return manifests

def process_single_file(c_file):
    bname = os.path.basename(c_file).replace(".c", "")
    extra_inc = f"-I {os.path.dirname(c_file)}"

    manifests = extract_manifests(c_file, extra_inc)
    if not manifests:
        return []

    decisions = parse_llvm_decisions(c_file, extra_inc)
    file_records = []

    for m in manifests:
        ln = m["line"]
        choice = decisions.get(ln, {'vf': 1, 'if': 1, 'uf': 1, 'tf': False})
        if choice == {'vf': 1, 'if': 1, 'uf': 1, 'tf': False} and ln > 0:
            for off in [-2, -1, 1, 2]:
                if (ln + off) in decisions:
                    choice = decisions[ln + off]
                    break

        dist_vf = choice['vf'] if choice['vf'] in VF_TO_IDX else 1
        dist_if = choice['if'] if choice['if'] in IF_TO_IDX else 1
        dist_uf = choice['uf'] if choice['uf'] in UF_TO_IDX else 1
        dist_tf = choice['tf']

        file_records.append({
            "benchmark": bname,
            "scale": "EXTERNAL_LLVM_TEST_SUITE",
            "loop_id": m["loop_id"],
            "text": m["manifest"],
            "manifest": m["manifest"],
            "raw_factors": {
                "vf": dist_vf,
                "if": dist_if,
                "uf": dist_uf,
                "tf": dist_tf
            },
            "target_indices": {
                "vf": VF_TO_IDX[dist_vf],
                "if": IF_TO_IDX[dist_if],
                "uf": UF_TO_IDX[dist_uf],
                "tf": TF_TO_IDX[dist_tf]
            },
            "speedup": 1.0,
            "applied": False,
            "source": "llvm_test_suite_distilled"
        })

    return file_records

def main():
    parser = argparse.ArgumentParser(description="Harvest loops from llvm-test-suite and TSVC")
    parser.add_argument("--target", type=int, default=1400, help="Target total records in dataset (default: 1400)")
    parser.add_argument("--output", default=DISTILLED_FILE, help="Path to output jsonl")
    parser.add_argument("--workers", type=int, default=8, help="Parallel compiler workers (default: 8)")
    args = parser.parse_args()

    print("=" * 80)
    print("       EXTERNAL LOOP HARVESTER (LLVM-TEST-SUITE & TSVC)")
    print("=" * 80)
    print(f"[*] Clang binary:  {CLANG_BIN}")
    print(f"[*] Pass plugin:   {PLUGIN_PATH}")
    print(f"[*] Target corpus: {args.target} loop records")
    print(f"[*] Worker pool:   {args.workers} threads\n")

    # 1. Load existing records
    existing_records = []
    existing_texts = set()
    if os.path.exists(args.output):
        with open(args.output, "r") as f:
            for line in f:
                if line.strip():
                    r = json.loads(line)
                    existing_records.append(r)
                    existing_texts.add(r.get("text", r.get("manifest", "")))
    print(f"[*] Existing records loaded: {len(existing_records)}")

    if len(existing_records) >= args.target:
        print(f"[+] Dataset already meets target ({len(existing_records)} >= {args.target}). Nothing to do.")
        return

    # 2. Gather candidate C source files
    candidate_files = []
    for pat in EXTERNAL_SOURCES:
        full_pat = os.path.expanduser(pat)
        if not os.path.isabs(full_pat):
            full_pat = os.path.join(PROJECT_ROOT, pat)
        found = glob.glob(full_pat, recursive=True)
        candidate_files.extend(found)

    candidate_files = sorted(list(dict.fromkeys(candidate_files)))
    print(f"[*] Discovered {len(candidate_files)} external candidate C files.\n")

    harvested_records = []
    total_records = len(existing_records)

    pbar = tqdm(total=args.target, initial=total_records, desc="Harvesting Loops", unit="loop")

    with ThreadPoolExecutor(max_workers=args.workers) as executor:
        future_to_file = {executor.submit(process_single_file, f): f for f in candidate_files}
        for future in as_completed(future_to_file):
            if total_records >= args.target:
                break
            try:
                records = future.result()
                for r in records:
                    if total_records >= args.target:
                        break
                    if r["text"] not in existing_texts:
                        existing_texts.add(r["text"])
                        harvested_records.append(r)
                        total_records += 1
                        pbar.update(1)
            except Exception:
                continue

    pbar.close()

    # Save expanded dataset
    all_records = existing_records + harvested_records
    with open(args.output, "w") as f:
        for r in all_records:
            f.write(json.dumps(r) + "\n")

    print("\n" + "=" * 80)
    print("                     HARVEST SUMMARY")
    print("=" * 80)
    print(f"[+] Prior Records:                   {len(existing_records)}")
    print(f"[+] Newly Harvested External Loops:  {len(harvested_records)}")
    print(f"[+] Total Dataset Corpus Size:       {len(all_records)}")
    print(f"[+] Output Written to:               {args.output}\n")

    vf_counts = Counter(r["raw_factors"]["vf"] for r in all_records)
    if_counts = Counter(r["raw_factors"]["if"] for r in all_records)
    uf_counts = Counter(r["raw_factors"]["uf"] for r in all_records)
    tf_counts = Counter(r["raw_factors"]["tf"] for r in all_records)

    print(f"VF Distribution: {dict(sorted(vf_counts.items()))}")
    print(f"IF Distribution: {dict(sorted(if_counts.items()))}")
    print(f"UF Distribution: {dict(sorted(uf_counts.items()))}")
    print(f"TF Distribution: {dict(sorted(tf_counts.items()))}")

if __name__ == "__main__":
    main()
