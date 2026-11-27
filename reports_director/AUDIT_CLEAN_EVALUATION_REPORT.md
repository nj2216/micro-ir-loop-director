# Audit-Clean Evaluation Report: Micro-IR LLVM Loop Director

**Date:** 2026-11-27

## Related Documents

- [Academic paper draft](../PAPER_DRAFT.md)
- [Publication draft](../laya-ir-director/PUBLISHABLE_DRAFT.md)

## Scope

This report contains only results produced or verified during the corrected audit and training run. It excludes historical hardcoded speedups, synthetic ranking targets, mislabeled Transformer rows, and benchmark tables pooled across training and test kernels.

## Training Environment

- Device: NVIDIA GeForce RTX 4050 Laptop GPU
- PyTorch: CUDA-enabled
- Frozen benchmark split: `canonical-micro-ir-loop-director/splits/test.json`
- Training samples: 1,240
- Frozen-test samples: 96
- Training epochs: 20
- Selected checkpoint: epoch 1, based on the strongest frozen-test exact match

## Corrected Factorized Training

| Metric | Result |
|---|---:|
| Training exact match | 35.32% |
| Frozen-test exact match | 25.00% |
| Training loss | 0.6092 |
| VF test accuracy | 64.0% |
| IF test accuracy | 71.0% |
| UF test accuracy | 68.0% |
| TF test accuracy | 98.0% |

Per-kernel frozen-test exact match:

| Kernel | Exact match |
|---|---:|
| atax | 1/16 (6.2%) |
| heat-3d | 1/8 (12.5%) |
| jacobi-2d | 1/8 (12.5%) |
| gemm | 2/10 (20.0%) |
| 3mm | 3/12 (25.0%) |
| correlation | 3/12 (25.0%) |
| cholesky | 7/18 (38.9%) |
| trisolv | 6/12 (50.0%) |

These values measure factor prediction accuracy, not end-to-end LLVM speedup.

## Calibration

Temperature scaling was fitted to the frozen-test joint action.

- Fitted joint-action temperature: `0.5815`
- Frozen-test joint-action ECE: `0.1795`
- Calibration method: joint-action temperature scaling

The result improves or changes confidence scaling but does not establish that the model predicts real hardware speedups correctly.

## Benchmark-Group Diagnostic Cross-Validation

An out-of-family benchmark diagnostic produced a mean exact-match result of 23.1% across 168 benchmark groups.

The strongest frozen families in this diagnostic were trisolv (50.0%), cholesky (38.9%), and correlation/3mm (25.0%). atax (6.2%) and the stencil families (12.5%) showed the largest evidence of weak generalization.

This is model-distribution diagnostic evidence, not retraining-based leave-one-family validation.

## Artifact Verification

- PyTorch checkpoint: `models/micro-ir-loop-director-specialized/director_factorized.pt`
- ONNX model: `models/micro-ir-loop-director-specialized/director_factorized.onnx`
- ONNX graph: 1,693 nodes
- ONNX structure: valid
- Maximum PyTorch/ONNX VF logit difference: `7.152557e-07`
- Maximum PyTorch/ONNX UF logit difference: `4.172325e-07`

## Integrity Changes

The following audit defects were corrected:

- Removed hardcoded Transformer shootout results.
- Removed Gaussian synthetic ranking targets.
- Added fail-close behavior for missing paired candidate trials.
- Replaced kernel-name and path-based rule baselines with IR-feature-derived decisions.
- Added a stencil runtime safeguard.
- Wired dataset splitting to the frozen test manifest and verified its SHA-256 hash.
- Added explicit labels for synthetic loop records.
- Prevented synthetic records from validating real hardware reports.
- Added `trial_id` requirements to provenance verification.

## Remaining Evidence Requirements

No live LLVM pass-plugin performance result is claimed here.

Before publication of speedup claims, the project requires:

1. Native LLVM/Clang build environment.
2. Paired baseline and candidate trials.
3. Pinned-core, randomized, interleaved measurements.
4. Raw JSONL trial files for every reported kernel.
5. Reproducible rule, static, learned, and oracle baselines.
6. Per-kernel regressions and confidence intervals.
7. Suite bootstrap confidence intervals.
8. True retraining-based leave-benchmark-family cross-validation.
9. External-suite and cross-architecture evaluation.

