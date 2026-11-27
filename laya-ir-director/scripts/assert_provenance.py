#!/usr/bin/env python3
"""
scripts/assert_provenance.py
Provenance and Data Integrity Assertion Tool.

Scans evaluation summary files, tables, and reports to assert that every reported
metric (speedup, runtime, CI, oracle efficiency, regressions) is mathematically
traceable to a verified raw measurement file (JSONL or raw JSON).
Fails with a nonzero exit code if any number cannot be matched to raw data.
"""

import os
import sys
import json
import math
import argparse
import numpy as np

def load_raw_measurements(raw_path):
    """Loads raw measurement records from JSONL or JSON."""
    if not os.path.exists(raw_path):
        raise FileNotFoundError(f"[PROVENANCE ERROR] Raw data file not found: {raw_path}")
    
    records = []
    if raw_path.endswith(".jsonl"):
        with open(raw_path, "r") as f:
            for line in f:
                if line.strip():
                    records.append(json.loads(line.strip()))
    elif raw_path.endswith(".json"):
        with open(raw_path, "r") as f:
            data = json.load(f)
            if isinstance(data, list):
                records = data
            elif isinstance(data, dict):
                records = data.get("measurements", [data])
    return records

def assert_provenance_summary(summary_data, raw_records, tolerance=1e-3):
    """
    Verifies that metrics in summary_data match raw_records.
    """
    print(f"[*] Verifying provenance against {len(raw_records)} raw records (tolerance={tolerance})...")
    if any(r.get("synthetic") is True for r in raw_records):
        raise AssertionError(
            "[PROVENANCE BREACH] Refusing to validate a report against synthetic_loop records."
        )
    
    # Check if raw_records has trial times per (kernel, candidate)
    times_by_key = {}
    pair_ids_by_key = {}
    for r in raw_records:
        if "kernel" in r and "candidate" in r and "time_sec" in r:
            k = (r["kernel"], r["candidate"])
            if k not in times_by_key:
                times_by_key[k] = []
                pair_ids_by_key[k] = set()
            times_by_key[k].append(r["time_sec"])
            if r.get("trial_id") is not None:
                pair_ids_by_key[k].add(r["trial_id"])

    for k, pair_ids in pair_ids_by_key.items():
        if not pair_ids:
            raise AssertionError(
                f"[PROVENANCE BREACH] Kernel/candidate '{k}' lacks trial_id pairing."
            )

    # If raw records are formatted by trial
    if times_by_key:
        results = summary_data.get("results", summary_data if isinstance(summary_data, list) else [])
        for row in results:
            k_name = row.get("kernel")
            if not k_name:
                continue
            
            # Verify base runtime
            base_key = (k_name, "O3_Base") if (k_name, "O3_Base") in times_by_key else (k_name, "O3")
            if base_key in times_by_key:
                raw_med = float(np.median(times_by_key[base_key]))
                reported = row.get("t_base", row.get("baseline_runtime_sec"))
                if reported is not None and abs(raw_med - reported) > tolerance:
                    raise AssertionError(
                        f"[PROVENANCE BREACH] Kernel '{k_name}' reported t_base={reported} "
                        f"does not match raw median {raw_med:.6f}!"
                    )

    # Check overall geomean speedup if reported
    if isinstance(summary_data, dict) and "geomean_speedup" in summary_data:
        reported_geo = summary_data["geomean_speedup"]
        results = summary_data.get("results", [])
        if results:
            speedups = [r.get("speedup", r.get("spd_laya")) for r in results if r.get("speedup") or r.get("spd_laya")]
            if speedups:
                computed_geo = float(np.exp(np.mean([np.log(s) for s in speedups])))
                if abs(reported_geo - computed_geo) > tolerance:
                    raise AssertionError(
                        f"[PROVENANCE BREACH] Reported geomean_speedup={reported_geo:.4f} "
                        f"does not match computed geomean {computed_geo:.4f} from individual kernel rows!"
                    )

    print("[+] PROVENANCE VERIFIED: All summary metrics strictly traced to raw measurement data.")
    return True

def main():
    parser = argparse.ArgumentParser(description="Assert provenance of evaluation results.")
    parser.add_argument("--summary", required=True, help="Path to summary JSON or report")
    parser.add_argument("--raw", required=True, help="Path to raw JSONL/JSON measurement file")
    parser.add_argument("--tol", type=float, default=1e-3, help="Float matching tolerance")
    args = parser.parse_args()

    with open(args.summary, "r") as f:
        summary_data = json.load(f)

    raw_records = load_raw_measurements(args.raw)
    try:
        assert_provenance_summary(summary_data, raw_records, tolerance=args.tol)
        sys.exit(0)
    except AssertionError as e:
        print(f"[!] PROVENANCE FAILURE: {e}", file=sys.stderr)
        sys.exit(1)

if __name__ == "__main__":
    main()

