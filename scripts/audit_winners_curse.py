#!/usr/bin/env python3
import os
import sys
import subprocess
import json
import numpy as np
import tempfile
import argparse

POLYBENCH_DIR = os.path.expanduser("~/polybench")
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PLUGIN_PATH = os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorDirectorUnroll.so")
CLANG_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
DATASET_FILE = os.path.join(PROJECT_ROOT, "data/director_factorized_distilled.jsonl")
REPORT_FILE = os.path.join(PROJECT_ROOT, "reports_director/winners_curse_audit.json")

def find_benchmark_file(name):
    for root, _, files in os.walk(POLYBENCH_DIR):
        if f"{name}.c" in files:
            return os.path.join(root, f"{name}.c"), root
    return None, None

def run_cmd(cmd, env=None, timeout=60):
    merged = os.environ.copy()
    if env:
        merged.update(env)
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=merged, timeout=timeout)
    return p.stdout, p.stderr, p.returncode

def measure_trials(bin_path, core=2, num_trials=10, timeout=30):
    cmd = f"taskset -c {core} {bin_path}"
    # Warmup
    run_cmd(cmd, timeout=timeout)
    times = []
    for _ in range(num_trials):
        out, _, rc = run_cmd(cmd, timeout=timeout)
        if rc == 0:
            try:
                times.append(float(out.strip().split()[-1]))
            except (ValueError, IndexError):
                pass
    if not times:
        return None, None, []
    times.sort()
    med = float(np.median(times))
    q25, q75 = float(np.percentile(times, 25)), float(np.percentile(times, 75))
    iqr = q75 - q25
    return med, iqr, times

def main():
    parser = argparse.ArgumentParser(description="Winner's Curse Audit: 10-Trial Re-profiling")
    parser.add_argument("--limit", type=int, default=50, help="Maximum number of winners to re-profile (default: 50)")
    parser.add_argument("--core", type=int, default=2, help="Isolated CPU core (default: 2)")
    parser.add_argument("--threshold", type=float, default=1.03, help="Minimum speedup threshold (default: 1.03)")
    parser.add_argument("--scales", nargs="+", default=["SMALL_DATASET", "MEDIUM_DATASET"], help="Target scales")
    args = parser.parse_args()

    print("=" * 80)
    print(" STEP 2: WINNER'S CURSE AUDIT (10-TRIAL RE-PROFILING & IQR ANALYSIS)")
    print("=" * 80)
    print(f"[*] Target Core: {args.core}")
    print(f"[*] Trials: 10 fresh runs per candidate")
    print(f"[*] Speedup Threshold: {args.threshold}x")

    winners = []
    with open(DATASET_FILE, "r") as f:
        for line in f:
            d = json.loads(line)
            if d.get("source") == "empirical_hardware_winner":
                scale = d.get("scale", "SMALL_DATASET")
                if scale in args.scales:
                    winners.append(d)

    print(f"[*] Total matching empirical winners available: {len(winners)}")
    if args.limit and len(winners) > args.limit:
        # Sample evenly across benchmarks
        stride = len(winners) // args.limit
        sampled_winners = winners[::stride][:args.limit]
    else:
        sampled_winners = winners

    print(f"[*] Auditing {len(sampled_winners)} winners...\n")

    baseline_cache = {}
    audit_results = []
    validated_count = 0
    jitter_count = 0

    with tempfile.TemporaryDirectory() as tmpdir:
        for idx, w in enumerate(sampled_winners, 1):
            name = w["benchmark"]
            scale = w.get("scale", "SMALL_DATASET")
            lid = w.get("loop_id", 1)
            orig_speedup = w.get("speedup", 1.0)
            rf = w["raw_factors"]
            vf, ic, uc, tf = rf.get("vf", 1), rf.get("if", 1), rf.get("uf", 1), rf.get("tf", False)

            c_file, inc_dir = find_benchmark_file(name)
            if not c_file:
                continue

            # Baseline profiling (cached per benchmark+scale)
            cache_key = (name, scale)
            if cache_key not in baseline_cache:
                base_bin = os.path.join(tmpdir, f"base_{name}_{scale}")
                cmd_base = (
                    f"{CLANG_BIN} -O3 -march=native -mavx2 -mfma "
                    f"-I {POLYBENCH_DIR}/utilities -I {inc_dir} "
                    f"-DPOLYBENCH_TIME -D{scale} "
                    f"{c_file} {POLYBENCH_DIR}/utilities/polybench.c -lm -o {base_bin}"
                )
                _, _, rc = run_cmd(cmd_base)
                if rc != 0:
                    continue
                med_base, iqr_base, _ = measure_trials(base_bin, core=args.core, num_trials=10)
                baseline_cache[cache_key] = (med_base, iqr_base)
            else:
                med_base, iqr_base = baseline_cache[cache_key]

            if not med_base or med_base <= 0:
                continue

            # Candidate profiling
            cand_bin = os.path.join(tmpdir, f"cand_{name}_{scale}_{lid}")
            env_cand = {
                "DIRECTOR_FORCE_LOOP": str(lid),
                "DIR_VF": str(vf),
                "DIR_IF": str(ic),
                "DIR_UF": str(uc),
                "DIR_TF": "1" if tf else "0"
            }
            cmd_cand = (
                f"{CLANG_BIN} -O3 -march=native -mavx2 -mfma "
                f"-fpass-plugin={PLUGIN_PATH} "
                f"-I {POLYBENCH_DIR}/utilities -I {inc_dir} "
                f"-DPOLYBENCH_TIME -D{scale} "
                f"{c_file} {POLYBENCH_DIR}/utilities/polybench.c -lm -o {cand_bin}"
            )
            _, _, rc_cand = run_cmd(cmd_cand, env=env_cand)
            if rc_cand != 0:
                continue

            med_cand, iqr_cand, _ = measure_trials(cand_bin, core=args.core, num_trials=10)
            if not med_cand or med_cand <= 0:
                continue

            re_speedup = med_base / med_cand
            is_valid = (re_speedup >= args.threshold)
            status_str = "VALIDATED" if is_valid else "JITTER/NOISE"

            if is_valid:
                validated_count += 1
            else:
                jitter_count += 1

            audit_results.append({
                "benchmark": name,
                "scale": scale,
                "loop_id": lid,
                "factors": rf,
                "original_speedup": orig_speedup,
                "remeasured_speedup": round(re_speedup, 4),
                "baseline_median_sec": round(med_base, 7),
                "baseline_iqr_sec": round(iqr_base, 7),
                "winner_median_sec": round(med_cand, 7),
                "winner_iqr_sec": round(iqr_cand, 7),
                "is_validated": is_valid
            })

            print(f"[{idx:2d}/{len(sampled_winners)}] {name:<12} [{scale[:5]}] L{lid} "
                  f"(VF={vf}, IF={ic}, UF={uc}, TF={int(tf)}): "
                  f"Orig={orig_speedup:.3f}x -> Re-profiled={re_speedup:.3f}x "
                  f"[Base IQR: {iqr_base*1e6:.1f}us] -> {status_str}")

    os.makedirs(os.path.dirname(REPORT_FILE), exist_ok=True)
    with open(REPORT_FILE, "w") as rf_out:
        json.dump(audit_results, rf_out, indent=2)

    total_audited = validated_count + jitter_count
    val_rate = (validated_count / total_audited * 100) if total_audited > 0 else 0
    orig_geomean = np.exp(np.mean([np.log(r["original_speedup"]) for r in audit_results])) if audit_results else 1.0
    remeasured_geomean = np.exp(np.mean([np.log(r["remeasured_speedup"]) for r in audit_results])) if audit_results else 1.0

    print("\n" + "=" * 80)
    print(" WINNER'S CURSE AUDIT RESULTS")
    print("=" * 80)
    print(f"[*] Total Loops Audited:      {total_audited}")
    print(f"[*] Robust Empirical Winners:  {validated_count} ({val_rate:.1f}%) [Speedup >= {args.threshold}x]")
    print(f"[*] Statistical Jitter Filtered: {jitter_count} ({100-val_rate:.1f}%) [Speedup < {args.threshold}x]")
    print(f"[*] Original Reported Geomean: {orig_geomean:.3f}x")
    print(f"[*] Re-measured 10-Trial Geomean: {remeasured_geomean:.3f}x")
    print(f"[*] Saved Full Audit Data:     {REPORT_FILE}")
    print("=" * 80)

if __name__ == "__main__":
    main()
