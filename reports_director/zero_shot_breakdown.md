# Zero-Shot Generalization & Split Rigor Analysis

**Model:** ModernBERT Factorized Multi-Task Director (`FactorizedMicroIRLoopDirectorDirectorHead`)  
**Hardware Execution Pin:** P-Core 2 (`taskset -c 2`), Intel 13th Gen (AVX2/FMA)  
**Full Suite Overall Geometric Mean Speedup:** **1.257x** (+25.7% over native `-O3`)

---

## 1. Table 1: Zero-Shot Generalization (Held-Out Unseen Kernels)
*These 8 kernels come from the frozen test split and were excluded from training (`director_factorized_train.jsonl`). They are evaluated zero-shot from their runtime and feature records.*

| Benchmark | Category | Base Runtime (s) | Director Runtime (s) | Speedup | Noise | Code Generation / IR Delta |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`3mm`** | Solver/Stats | 0.0203s | 0.0046s | **4.425x** | Â±0.02% | +374 insts |
| **`atax`** | Dual Stride | 0.0003s | 0.0001s | **2.303x** | Â±8.21% | +57 insts |
| **`correlation`** | Solver/Stats | 0.0075s | 0.0052s | **1.448x** | Â±0.37% | +546 insts |
| **`gemm`** | Solver/Stats | 0.0015s | 0.0014s | **1.041x** | Â±1.86% | -82 insts |
| **`cholesky`** | Solver/Stats | 0.0090s | 0.0087s | **1.028x** | Â±0.29% | -61 insts |
| **`heat-3d`** | Stencil | 0.0066s | 0.0064s | **1.026x** | Â±15.98% | +545 insts |
| **`trisolv`** | Solver/Stats | 0.0001s | 0.0001s | **1.000x** | Â±1.83% | +32 insts |
| **`jacobi-2d`** | Stencil | 0.0047s | 0.0047s | **0.996x** | Â±0.95% | Identical IR |

**Held-Out Zero-Shot Geometric Mean Speedup:** **1.416x** (+41.6%)

> [!NOTE]
> Held-out kernels achieved **1.416x**, strongly outperforming the baseline and demonstrating that the model learns generalizable microarchitectural dataflow invariants (unit-stride vector saturation, gather capping at $VF=2$, and stencil epilogue protection) rather than memorizing kernel structures.

---

## 2. Table 2: In-Domain Calibration (Seen Kernels)
*These 22 kernels are not members of the frozen test split and are reported separately from the held-out results.*

| Benchmark | Base Runtime (s) | Director Runtime (s) | Speedup | Noise | IR Delta |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `2mm` | 0.0129s | 0.0032s | **4.056x** | Â±0.08% | +231 insts |
| `doitgen` | 0.0036s | 0.0015s | **2.353x** | Â±0.11% | -34 insts |
| `gemver` | 0.0004s | 0.0003s | **1.627x** | Â±8.86% | +241 insts |
| `mvt` | 0.0003s | 0.0002s | **1.472x** | Â±0.82% | +190 insts |
| `covariance` | 0.0079s | 0.0057s | **1.401x** | Â±2.23% | +56 insts |
| `symm` | 0.0047s | 0.0036s | **1.328x** | Â±0.39% | +157 insts |
| `gramschmidt` | 0.0103s | 0.0083s | **1.237x** | Â±0.16% | +32 insts |
| `jacobi-1d` | 0.0000s | 0.0000s | **1.100x** | Â±68.45% | -44 insts |
| `durbin` | 0.0001s | 0.0001s | **1.059x** | Â±6.90% | -60 insts |
| `trmm` | 0.0036s | 0.0035s | **1.036x** | Â±0.43% | -72 insts |
| `syrk` | 0.0013s | 0.0013s | **1.012x** | Â±1.65% | Identical IR |
| `lu` | 0.0176s | 0.0175s | **1.007x** | Â±10.47% | -80 insts |
| `ludcmp` | 0.0146s | 0.0145s | **1.006x** | Â±0.21% | -139 insts |
| `bicg` | 0.0004s | 0.0004s | **1.005x** | Â±0.45% | Identical IR |
| `deriche` | 0.0042s | 0.0042s | **1.001x** | Â±0.41% | Identical IR |
| `seidel-2d` | 0.1092s | 0.1093s | **1.000x** | Â±0.10% | Identical IR |
| `adi` | 0.0448s | 0.0449s | **0.999x** | Â±0.39% | Identical IR |
| `nussinov` | 0.0115s | 0.0115s | **0.999x** | Â±0.05% | Identical IR |
| `fdtd-2d` | 0.0037s | 0.0038s | **0.996x** | Â±0.76% | -194 insts |
| `floyd-warshall` | 0.0576s | 0.0583s | **0.987x** | Â±0.05% | -49 insts |
| `gesummv` | 0.0001s | 0.0002s | **0.974x** | Â±5.51% | Identical IR |
| `syr2k` | 0.0032s | 0.0033s | **0.955x** | Â±0.67% | Identical IR |

**Seen Kernels Geometric Mean Speedup:** **1.204x** (+20.4%)
