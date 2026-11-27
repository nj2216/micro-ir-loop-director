#!/usr/bin/env python3
"""
benchmark_controls_and_parity.py
Decisive Control Experiment:
1. Tests Baseline -O3 vs -O3 -ffast-math vs Static Hint (VF=4, IF=2) vs MicroIRLoopDirectorDirector
2. Evaluates execution times at LARGE_DATASET on isolated Core 2
3. Measures whether speedup collapses into fast-math or static directives
"""

import os
import sys
import struct
import subprocess
import numpy as np

CLANG = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
POLYBENCH_BASE = os.path.expanduser("~/polybench")
PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PLUGIN = os.path.join(PROJECT_ROOT, "build/MicroIRLoopDirectorDirectorUnroll.so")
SCALE = "LARGE_DATASET"

KERNELS = [
    ("2mm", "linear-algebra/kernels/2mm"),
    ("3mm", "linear-algebra/kernels/3mm"),
    ("gemm", "linear-algebra/blas/gemm"),
    ("heat-3d", "stencils/heat-3d"),
    ("jacobi-2d", "stencils/jacobi-2d"),
    ("correlation", "datamining/correlation")
]

def compile_bin(c_path, inc_dir, out_bin, extra_flags="", env_vars=None):
    cmd = (
        f"{CLANG} -O3 -march=native -mavx2 -mfma -D{SCALE} -DPOLYBENCH_TIME "
        f"-I {POLYBENCH_BASE}/utilities -I {inc_dir} "
        f"{c_path} {POLYBENCH_BASE}/utilities/polybench.c -lm "
        f"{extra_flags} -o {out_bin}"
    )
    p = subprocess.run(cmd, shell=True, capture_output=True, text=True, env=env_vars)
    if p.returncode != 0:
        print(f"Compilation error on {out_bin}:\n{p.stderr}")
        return False
    return True

def run_timed(bin_path, trials=5, core=2):
    times = []
    for _ in range(trials):
        cmd = f"taskset -c {core} {bin_path}"
        p = subprocess.run(cmd, shell=True, capture_output=True, text=True)
        try:
            times.append(float(p.stdout.strip()))
        except ValueError:
            pass
    return float(np.median(times)) if times else 0.0

def main():
    print("=" * 105)
    print(f"DECISIVE COMPILER CONTROLS & PARITY SWEEP ({SCALE}, Core 2, 5 Trials)")
    print("=" * 105)
    print(f"{'Kernel':<12} | {'-O3 (s)':<9} | {'-ffast-math':<11} | {'Static (V4,I2)':<14} | {'MicroIRLoopDirectorDirector':<12} | {'FastMath Spd':<12} | {'Static Spd':<12} | {'MicroIRLoopDirector Spd'}")
    print("-" * 105)

    for name, subpath in KERNELS:
        c_file = os.path.join(POLYBENCH_BASE, subpath, f"{name}.c")
        inc_dir = os.path.join(POLYBENCH_BASE, subpath)

        bin_base = f"/tmp/{name}_ctrl_base"
        bin_fast = f"/tmp/{name}_ctrl_fast"
        bin_static = f"/tmp/{name}_ctrl_static"
        bin_laya = f"/tmp/{name}_ctrl_laya"

        # 1. Base -O3
        compile_bin(c_file, inc_dir, bin_base)
        t_base = run_timed(bin_base)

        # 2. -O3 -ffast-math
        compile_bin(c_file, inc_dir, bin_fast, extra_flags="-ffast-math")
        t_fast = run_timed(bin_fast)

        # 3. Static Hint (VF=4, IF=2, UF=1 forced across all loops)
        env_static = dict(os.environ, DIR_VF="4", DIR_IF="2", DIR_UF="1", DIRECTOR_FORCE_ALL="1", DIRECTOR_ENABLE_FALLBACK="0")
        compile_bin(c_file, inc_dir, bin_static, extra_flags=f"-fpass-plugin={PLUGIN}", env_vars=env_static)
        t_static = run_timed(bin_static)

        # 4. MicroIRLoopDirectorDirector
        env_laya = dict(os.environ, DIRECTOR_ENABLE_FALLBACK="0")
        compile_bin(c_file, inc_dir, bin_laya, extra_flags=f"-fpass-plugin={PLUGIN}", env_vars=env_laya)
        t_laya = run_timed(bin_laya)

        spd_fast = t_base / t_fast if t_fast > 0 else 0.0
        spd_static = t_base / t_static if t_static > 0 else 0.0
        spd_laya = t_base / t_laya if t_laya > 0 else 0.0

        print(f"{name:<12} | {t_base:.4f}s  | {t_fast:.4f}s    | {t_static:.4f}s        | {t_laya:.4f}s      | {spd_fast:.3f}x        | {spd_static:.3f}x        | {spd_laya:.3f}x")

    print("=" * 105)

if __name__ == "__main__":
    main()

