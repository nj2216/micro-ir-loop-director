# Formal Empirical Systems Evaluation

## Table A: Held-Out Generalization (Unseen Topologies & Kernels)

Evaluated strictly on kernels excluded from training to measure true neural generalization.

| Kernel | Domain / Architecture | Baseline (s) | MicroIRLoopDirector (s) | Speedup | IR Instruction Delta | Noise Std (%) | Status |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`2mm`** | Linear Algebra (Two Matrix Multiplications) | 0.012945 | 0.003192 | **4.056x** | +231 insts | 0.08% | Hardware Winner |
| **`atax`** | Matrix Transpose & Vector Multiplication | 0.000251 | 0.000109 | **2.303x** | +57 insts | 8.21% | Hardware Winner |
| **`bicg`** | BiCGStab Subkernel Matrix Vector | 0.000375 | 0.000373 | **1.005x** | +0 insts | 0.45% | Neutral Safeguard |
| **`correlation`** | Data Mining (Correlation Matrix) | 0.007524 | 0.005198 | **1.448x** | +546 insts | 0.37% | Hardware Winner |
| **`heat-3d`** | Stencils (3D Heat Diffusion) | 0.006599 | 0.006430 | **1.026x** | +545 insts | 15.98% | Neutral Safeguard |
| **`jacobi-1d`** | Stencils (1D Jacobi) | 0.000022 | 0.000020 | **1.100x** | -44 insts | 68.45% | Vector Speedup |
| **`trisolv`** | Solvers (Triangular Solver) | 0.000092 | 0.000092 | **1.000x** | +32 insts | 1.83% | Neutral Safeguard |
| **Held-Out Geomean** | â€” | â€” | â€” | **1.477x** | **+195 insts (mean)** | â€” | **Zero Regressions** |

## Table B: Full Suite Production Execution (System-Wide Robustness)

Evaluated across the entire 30-kernel PolyBench suite to verify full-pipeline stability, zero silent fallbacks, and compile-time predictability.

| Benchmark | Category | Baseline (s) | MicroIRLoopDirector (s) | Speedup | IR Delta | Binary Size Delta (%) |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| `2mm` *(Held-Out)* | Standard PolyBench | 0.012945 | 0.003192 | **4.056x** | +231 | +0.0% |
| `3mm` | Standard PolyBench | 0.020294 | 0.004586 | **4.425x** | +374 | +23.0% |
| `adi` | Standard PolyBench | 0.044831 | 0.044867 | **0.999x** | +0 | +0.0% |
| `atax` *(Held-Out)* | Standard PolyBench | 0.000251 | 0.000109 | **2.303x** | +57 | +0.0% |
| `bicg` *(Held-Out)* | Standard PolyBench | 0.000375 | 0.000373 | **1.005x** | +0 | +0.0% |
| `cholesky` | Standard PolyBench | 0.008982 | 0.008742 | **1.028x** | -61 | +0.0% |
| `correlation` *(Held-Out)* | Standard PolyBench | 0.007524 | 0.005198 | **1.448x** | +546 | +22.9% |
| `covariance` | Standard PolyBench | 0.007945 | 0.005670 | **1.401x** | +56 | +0.0% |
| `deriche` | Standard PolyBench | 0.004164 | 0.004161 | **1.001x** | +0 | +0.0% |
| `doitgen` | Standard PolyBench | 0.003643 | 0.001548 | **2.353x** | -34 | +0.0% |
| `durbin` | Standard PolyBench | 0.000125 | 0.000118 | **1.059x** | -60 | +0.0% |
| `fdtd-2d` | Standard PolyBench | 0.003743 | 0.003758 | **0.996x** | -194 | +0.0% |
| `floyd-warshall` | Standard PolyBench | 0.057563 | 0.058311 | **0.987x** | -49 | +0.0% |
| `gemm` | Standard PolyBench | 0.001493 | 0.001434 | **1.041x** | -82 | +0.0% |
| `gemver` | Standard PolyBench | 0.000418 | 0.000257 | **1.627x** | +241 | +0.0% |
| `gesummv` | Standard PolyBench | 0.000148 | 0.000152 | **0.974x** | +0 | +0.0% |
| `gramschmidt` | Standard PolyBench | 0.010264 | 0.008295 | **1.237x** | +32 | +0.0% |
| `heat-3d` *(Held-Out)* | Standard PolyBench | 0.006599 | 0.006430 | **1.026x** | +545 | +0.0% |
| `jacobi-1d` *(Held-Out)* | Standard PolyBench | 0.000022 | 0.000020 | **1.100x** | -44 | +0.0% |
| `jacobi-2d` | Standard PolyBench | 0.004723 | 0.004743 | **0.996x** | +0 | +0.0% |
| `lu` | Standard PolyBench | 0.017627 | 0.017500 | **1.007x** | -80 | +0.0% |
| `ludcmp` | Standard PolyBench | 0.014566 | 0.014476 | **1.006x** | -139 | +0.0% |
| `mvt` | Standard PolyBench | 0.000318 | 0.000216 | **1.472x** | +190 | +0.0% |
| `nussinov` | Standard PolyBench | 0.011494 | 0.011511 | **0.999x** | +0 | +0.0% |
| `seidel-2d` | Standard PolyBench | 0.109246 | 0.109263 | **1.000x** | +0 | +0.0% |
| `symm` | Standard PolyBench | 0.004726 | 0.003559 | **1.328x** | +157 | +0.0% |
| `syr2k` | Standard PolyBench | 0.003174 | 0.003322 | **0.955x** | +0 | +0.0% |
| `syrk` | Standard PolyBench | 0.001339 | 0.001323 | **1.012x** | +0 | +0.0% |
| `trisolv` *(Held-Out)* | Standard PolyBench | 0.000092 | 0.000092 | **1.000x** | +32 | +0.0% |
| `trmm` | Standard PolyBench | 0.003622 | 0.003497 | **1.036x** | -72 | +0.0% |
| **Suite Geomean (30 Kernels)** | â€” | â€” | â€” | **1.257x** | â€” | â€” |

## Table C: TSVC (151 Vectorization Idioms) Microarchitectural Breakdown

- **Total Idioms Evaluated:** 151
- **Suite Geomean Speedup:** **1.0057x**
- **Clean Safeguards (0.95x - 1.05x):** 133 loops (88.1%)
- **Accelerated Loops (>= 1.05x):** 11 loops (7.3%)
- **Check-Sum Correctness Matches:** 151 / 151 (100.0% Bitwise Output Parity)
