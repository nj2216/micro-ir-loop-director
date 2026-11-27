#!/usr/bin/env python3
import os
import subprocess
import sys
import tempfile
import difflib

POLYBENCH_DIR = os.path.expanduser("~/polybench")
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PLUGIN_PATH = os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorDirectorUnroll.so")
CLANG_BIN = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
DATASET_SCALE = os.environ.get("DATASET_SCALE", "STANDARD_DATASET")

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
    merged = os.environ.copy()
    if env:
        merged.update(env)
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=merged, timeout=timeout)
    return p.stdout, p.stderr, p.returncode

def main():
    print("=" * 80)
    print(" STEP 1: POLYBENCH CORRECTNESS VERIFICATION (-DPOLYBENCH_DUMP_ARRAYS)")
    print("=" * 80)
    print(f"[*] Scale: {DATASET_SCALE}")
    print(f"[*] Plugin: {PLUGIN_PATH}")
    print(f"[*] Clang: {CLANG_BIN}\n")

    passed = 0
    failed = 0
    results = []

    with tempfile.TemporaryDirectory() as tmpdir:
        for name, subpath in ALL_BENCHMARKS:
            c_file = os.path.join(POLYBENCH_DIR, subpath, f"{name}.c")
            inc_dir = os.path.join(POLYBENCH_DIR, subpath)

            if not os.path.exists(c_file):
                print(f"[!] SKIP {name}: {c_file} not found")
                continue

            base_bin = os.path.join(tmpdir, f"{name}_base")
            dir_bin = os.path.join(tmpdir, f"{name}_director")

            # 1. Compile baseline -O3 with array dump
            cmd_base = (
                f"{CLANG_BIN} -O3 -march=native -mavx2 -mfma "
                f"-I {POLYBENCH_DIR}/utilities -I {inc_dir} "
                f"-DPOLYBENCH_DUMP_ARRAYS -D{DATASET_SCALE} "
                f"{c_file} {POLYBENCH_DIR}/utilities/polybench.c -lm -o {base_bin}"
            )
            _, err_base, rc_base = run_cmd(cmd_base)
            if rc_base != 0:
                print(f"[-] FAIL compile base {name}: {err_base[:100]}")
                failed += 1
                continue

            # 2. Compile MicroIRLoopDirectorDirector with array dump and fallback disabled
            cmd_dir = (
                f"{CLANG_BIN} -O3 -march=native -mavx2 -mfma "
                f"-fpass-plugin={PLUGIN_PATH} "
                f"-I {POLYBENCH_DIR}/utilities -I {inc_dir} "
                f"-DPOLYBENCH_DUMP_ARRAYS -D{DATASET_SCALE} "
                f"{c_file} {POLYBENCH_DIR}/utilities/polybench.c -lm -o {dir_bin}"
            )
            env_dir = {"DIRECTOR_ENABLE_FALLBACK": "0"}
            _, err_dir, rc_dir = run_cmd(cmd_dir, env=env_dir)
            if rc_dir != 0:
                print(f"[-] FAIL compile director {name}: {err_dir[:100]}")
                failed += 1
                continue

            # 3. Run both and capture output (stderr/stdout)
            out_base, err_base, rc_r1 = run_cmd(f"{base_bin}", timeout=30)
            out_dir, err_dir, rc_r2 = run_cmd(f"{dir_bin}", timeout=30)

            dump_base = (out_base + err_base).strip()
            dump_dir = (out_dir + err_dir).strip()

            if rc_r1 != 0 or rc_r2 != 0:
                print(f"[-] FAIL execution error {name}: rc1={rc_r1}, rc2={rc_r2}")
                failed += 1
                continue

            # 4. Compare outputs
            if dump_base == dump_dir:
                num_lines = len(dump_base.splitlines())
                print(f"[+] PASS: {name:<16} - Bitwise identical dump ({num_lines} lines)")
                passed += 1
                results.append((name, "MATCH", num_lines))
            else:
                # Check line by line diff
                diff = list(difflib.unified_diff(
                    dump_base.splitlines()[:10], dump_dir.splitlines()[:10], lineterm=""
                ))
                print(f"[!] MISMATCH: {name:<16}")
                for d in diff[:10]:
                    print(f"    {d}")
                failed += 1
                results.append((name, "MISMATCH", 0))

    print("\n" + "=" * 80)
    print(f" VERIFICATION SUMMARY: {passed}/{passed+failed} Passed, {failed} Mismatches")
    print("=" * 80)

if __name__ == "__main__":
    main()
