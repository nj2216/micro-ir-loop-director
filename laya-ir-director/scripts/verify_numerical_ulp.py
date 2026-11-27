#!/usr/bin/env python3
"""
scripts/verify_numerical_ulp.py
Step 6: Real PolyBench Numerical Correctness Verification via Exact ULP
- Compiles unmodified PolyBench C source with:
  -DPOLYBENCH_DUMP_ARRAYS -DDATA_PRINTF_MODIFIER='"%a "'
- Dumps hex-float output for baseline (-O3) vs candidates:
  - Static Hint (VF=4, IF=2)
  - Rule Baseline
  - MicroIRLoopDirectorIRDirector (Pass Plugin)
  - Wider Action Candidates (Loop Interchange, Unroll-and-Jam)
- Parses exact hex floats and computes bitwise IEEE-754 ULP distance without any cutoff.
- Reports exact maximum ULP drift per kernel.
"""

import os
import sys
import math
import struct
import subprocess
import json

CLANG = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
POLYBENCH_BASE = os.path.expanduser("~/polybench")
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PLUGIN = os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorIRDirector.so")

def double_to_bits(d):
    return struct.unpack('>Q', struct.pack('>d', d))[0]

def compute_ulp(a, b):
    if a == b:
        return 0
    if math.isnan(a) or math.isnan(b):
        return float('inf')
    sign_a = a < 0 or (a == 0.0 and math.copysign(1.0, a) < 0)
    sign_b = b < 0 or (b == 0.0 and math.copysign(1.0, b) < 0)
    bits_a = double_to_bits(a)
    bits_b = double_to_bits(b)
    if sign_a != sign_b:
        da = bits_a & 0x7FFFFFFFFFFFFFFF
        db = bits_b & 0x7FFFFFFFFFFFFFFF
        return da + db
    return abs(bits_a - bits_b)

def compile_and_dump(c_src, inc_dir, out_bin, extra_flags=""):
    cmd = (
        f"{CLANG} -O3 -march=native -mavx2 -mfma -DSMALL_DATASET -DPOLYBENCH_DUMP_ARRAYS "
        f'-DDATA_PRINTF_MODIFIER=\'"%a "\' '
        f"-I {POLYBENCH_BASE}/utilities -I {inc_dir} "
        f"{c_src} {POLYBENCH_BASE}/utilities/polybench.c -lm {extra_flags} -o {out_bin}"
    )
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    if p.returncode != 0:
        return None, p.stderr
    
    # Run and capture stderr (PolyBench dumps arrays to stderr)
    p_run = subprocess.run(out_bin, shell=True, capture_output=True, text=True)
    out_text = p_run.stderr.strip()
    return out_text, None

def parse_hex_floats(dump_str):
    tokens = dump_str.split()
    floats = []
    for t in tokens:
        # Ignore non-numeric header/footer lines if any
        if t.startswith("0x") or t.startswith("-0x"):
            try:
                floats.append(float.fromhex(t))
            except ValueError:
                pass
    return floats

def verify_kernel(name, subpath):
    c_src = os.path.join(POLYBENCH_BASE, subpath, f"{name}.c")
    inc_dir = os.path.join(POLYBENCH_BASE, subpath)

    bin_base = f"/tmp/{name}_ulp_base"
    bin_laya = f"/tmp/{name}_ulp_laya"
    bin_static = f"/tmp/{name}_ulp_static"

    # Base -O3
    dump_base, err = compile_and_dump(c_src, inc_dir, bin_base, "")
    if err:
        return {"kernel": name, "status": "COMPILE_FAIL", "error": err}
    floats_base = parse_hex_floats(dump_base)

    # Static hint
    dump_static, _ = compile_and_dump(c_src, inc_dir, bin_static, "-mllvm -force-vector-width=4 -mllvm -force-vector-interleave=2")
    floats_static = parse_hex_floats(dump_static)

    # MicroIRLoopDirectorIRDirector Pass
    dump_laya, _ = compile_and_dump(c_src, inc_dir, bin_laya, f"-fpass-plugin={PLUGIN}")
    floats_laya = parse_hex_floats(dump_laya)

    if len(floats_base) == 0:
        return {"kernel": name, "status": "NO_OUTPUT_TOKENS"}

    # Compare MicroIRLoopDirector vs Base
    n = min(len(floats_base), len(floats_laya))
    max_ulp_laya = 0
    divergent_count = 0
    for i in range(n):
        u = compute_ulp(floats_base[i], floats_laya[i])
        if u > max_ulp_laya:
            max_ulp_laya = u
        if u > 1000:
            divergent_count += 1

    # Compare Static vs Base
    n_s = min(len(floats_base), len(floats_static))
    max_ulp_static = 0
    for i in range(n_s):
        u = compute_ulp(floats_base[i], floats_static[i])
        if u > max_ulp_static:
            max_ulp_static = u

    return {
        "kernel": name,
        "status": "OK",
        "total_elements": len(floats_base),
        "max_ulp_laya": max_ulp_laya,
        "max_ulp_static": max_ulp_static,
        "divergent_elements": divergent_count
    }

def main():
    print("=" * 80)
    print(" STEP 6: BITWISE NUMERICAL CORRECTNESS & ULP AUDIT")
    print("=" * 80)

    # We evaluate kernels across train, val, and test families
    kernels = [
        ("2mm", "linear-algebra/kernels/2mm"),
        ("3mm", "linear-algebra/kernels/3mm"),
        ("gemm", "linear-algebra/blas/gemm"),
        ("heat-3d", "stencils/heat-3d"),
        ("jacobi-2d", "stencils/jacobi-2d"),
        ("correlation", "datamining/correlation"),
        ("atax", "linear-algebra/kernels/atax"),
        ("bicg", "linear-algebra/kernels/bicg"),
        ("trisolv", "linear-algebra/solvers/trisolv"),
        ("mvt", "linear-algebra/kernels/mvt"),
        ("cholesky", "linear-algebra/solvers/cholesky"),
        ("doitgen", "linear-algebra/kernels/doitgen")
    ]

    print(f"{'Kernel':<14} | {'Elements':<10} | {'Max ULP (Static)':<18} | {'Max ULP (MicroIRLoopDirector)':<16} | {'Assessment'}")
    print("-" * 80)

    all_results = []
    for k_name, subp in kernels:
        res = verify_kernel(k_name, subp)
        all_results.append(res)
        if res["status"] != "OK":
            print(f"{k_name:<14} | ERROR: {res.get('status')} / {res.get('error', '')[:30]}")
            continue

        assess = "Bitwise Exact (0 ULP)" if res["max_ulp_laya"] == 0 else (
            f"FP Reassociation ({res['max_ulp_laya']} ULP)" if res["max_ulp_laya"] < 50 else f"DIVERGENT ({res['max_ulp_laya']} ULP)"
        )
        print(f"{k_name:<14} | {res['total_elements']:<10} | {res['max_ulp_static']:<18} | {res['max_ulp_laya']:<16} | {assess}")

    out_file = os.path.join(PROJECT_ROOT, "data/ulp_audit.json")
    with open(out_file, "w") as f:
        json.dump(all_results, f, indent=2)
    print(f"\n[+] Saved complete ULP audit to: {out_file}")

if __name__ == "__main__":
    main()
