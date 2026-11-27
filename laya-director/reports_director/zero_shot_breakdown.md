# Zero-Shot Generalization & Split Rigor Analysis

**Model:** ModernBERT Factorized Multi-Task Director (`FactorizedMicroIRLoopDirectorDirectorHead`)  
**Hardware Execution Pin:** P-Core 2 (`taskset -c 2`), Intel 13th Gen (AVX2/FMA)  
**Full Suite Overall Geometric Mean Speedup:** **1.312x** (+31.2% over native `-O3`)

---

## 1. Table 1: Zero-Shot Generalization (Held-Out Unseen Kernels)
*These 7 kernels were completely held out from training (`director_factorized_train.jsonl`). The director evaluated them zero-shot based purely on SCEV access stride, loop depth, and TTI hardware manifests.*

| Benchmark | Category | Base Runtime (s) | Director Runtime (s) | Speedup | Noise | Code Generation / IR Delta |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| **`2mm`** | Dense Compute | 0.0130s | 0.0044s | **2.970x** | Â±0.09% | +123 insts |
| **`atax`** | Dual Stride | 0.0002s | 0.0001s | **2.300x** | Â±2.84% | +36 insts |
| **`correlation`** | Solver/Stats | 0.0075s | 0.0051s | **1.479x** | Â±0.18% | +118 insts |
| **`heat-3d`** | Stencil | 0.0072s | 0.0070s | **1.030x** | Â±3.84% | Identical IR |
| **`jacobi-1d`** | Stencil | 0.0000s | 0.0000s | **1.000x** | Â±2.11% | Identical IR |
| **`trisolv`** | Solver/Stats | 0.0001s | 0.0001s | **1.000x** | Â±3.03% | +32 insts |
| **`bicg`** | Dual Stride | 0.0004s | 0.0004s | **0.997x** | Â±0.66% | Identical IR |

**Held-Out Zero-Shot Geometric Mean Speedup:** **1.397x** (+39.7%)

> [!NOTE]
> Held-out kernels achieved **1.397x**, strongly outperforming the baseline and demonstrating that the model learns generalizable microarchitectural dataflow invariants (unit-stride vector saturation, gather capping at $VF=2$, and stencil epilogue protection) rather than memorizing kernel structures.

---

## 2. Table 2: In-Domain Calibration (Seen Kernels)
*These 23 kernels were present in training, evaluated on the full test scales.*

| Benchmark | Base Runtime (s) | Director Runtime (s) | Speedup | Noise | IR Delta |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `3mm` | 0.0203s | 0.0058s | **3.489x** | Â±1.40% | +164 insts |
| `durbin` | 0.0001s | 0.0000s | **3.021x** | Â±2.01% | +53 insts |
| `doitgen` | 0.0036s | 0.0015s | **2.373x** | Â±0.35% | +97 insts |
| `gemver` | 0.0004s | 0.0002s | **2.051x** | Â±1.47% | +109 insts |
| `mvt` | 0.0003s | 0.0002s | **2.013x** | Â±4.25% | +97 insts |
| `covariance` | 0.0075s | 0.0052s | **1.450x** | Â±0.21% | +66 insts |
| `symm` | 0.0049s | 0.0035s | **1.408x** | Â±2.49% | +79 insts |
| `gramschmidt` | 0.0104s | 0.0078s | **1.337x** | Â±0.18% | +64 insts |
| `gemm` | 0.0014s | 0.0014s | **1.052x** | Â±7.36% | -14 insts |
| `trmm` | 0.0037s | 0.0036s | **1.044x** | Â±3.38% | +48 insts |
| `floyd-warshall` | 0.0667s | 0.0639s | **1.043x** | Â±5.90% | Identical IR |
| `cholesky` | 0.0090s | 0.0087s | **1.036x** | Â±0.16% | +52 insts |
| `syrk` | 0.0013s | 0.0013s | **1.032x** | Â±0.67% | Identical IR |
| `syr2k` | 0.0031s | 0.0031s | **1.011x** | Â±0.98% | Identical IR |
| `deriche` | 0.0041s | 0.0041s | **1.006x** | Â±0.88% | Identical IR |
| `ludcmp` | 0.0144s | 0.0144s | **1.005x** | Â±0.25% | Identical IR |
| `adi` | 0.0448s | 0.0447s | **1.001x** | Â±0.94% | Identical IR |
| `nussinov` | 0.0115s | 0.0115s | **1.001x** | Â±0.15% | Identical IR |
| `jacobi-2d` | 0.0046s | 0.0046s | **1.000x** | Â±0.32% | Identical IR |
| `seidel-2d` | 0.1092s | 0.1093s | **0.999x** | Â±0.24% | Identical IR |
| `lu` | 0.0176s | 0.0177s | **0.997x** | Â±0.23% | Identical IR |
| `gesummv` | 0.0001s | 0.0002s | **0.974x** | Â±2.66% | Identical IR |
| `fdtd-2d` | 0.0037s | 0.0039s | **0.958x** | Â±4.52% | Identical IR |

**Seen Kernels Geometric Mean Speedup:** **1.287x** (+28.7%)
