# Micro-IR LLVM Loop Director: An Audit-Clean Compiler Study

## Abstract

We present the Micro-IR LLVM Loop Director, a compiler-integrated system that predicts vector width, loop interleaving, unrolling, and tail-folding decisions from loop-level microarchitectural and LLVM IR features. The system combines a factorized transformer head with native ONNX Runtime inference inside an LLVM pass. We evaluate the implementation using a frozen benchmark split and separate measured, distilled, and synthetic data sources.

At the time of this draft, the verified scientific claim is limited to model-factor prediction and model artifact correctness. The repository does not contain enough paired raw hardware trials to claim an end-to-end speedup over Clang.

## 1. Introduction

Compiler loop optimization is determined by interactions among data dependence, memory access shape, trip count, operation type, register pressure, instruction latency, and target microarchitecture. Static heuristics must make decisions across a large schedule space while remaining conservative under uncertainty.

The Micro-IR LLVM Loop Director approaches this problem by encoding loop facts into a manifest and training a factorized model to predict:

- vector width,
- interleaving,
- unrolling, and
- tail folding.

The four outputs permit independent regularization and avoid a monolithic schedule-codebook representation.

## 2. Representation

Each loop is represented by a manifest containing:

- loop nest depth,
- trip count and divisibility,
- innermost-loop status,
- memory access stride,
- reduction or stencil status,
- floating-point operation count,
- memory load/store volume,
- operational intensity,
- target vector width,
- vector-register count,
- target architecture.

The factorized director derives the optimization factors:

\[
y = (VF, IF, UF, TF)
\]

with VF in `{1, 2, 4, 8}`, IF in `{1, 2, 4}`, UF in `{1, 2, 4, 8}`, and TF in `{false, true}`.

## 3. Model

The current factorized model uses a pretrained ModernBERT encoder followed by separate heads for VF, IF, UF, and TF. It is trained with focal multi-task loss and sample weighting.

The model is exported to ONNX and loaded directly by a C++ LLVM pass. The pass:

1. extracts loop facts,
2. creates the manifest,
3. encodes it with the BPE vocabulary,
4. executes ONNX Runtime,
5. applies hardware masks,
6. applies stencil and register-pressure safeguards,
7. injects LLVM loop metadata.

Joint confidence is temperature-scaled after the frozen-test split:

\[
P(VF,IF,UF,TF) =
\prod_k P_k(Y_k \mid x,T)
\]

The fitted joint temperature is `0.5815`; the frozen-test joint-action ECE is `0.1795`.

## 4. Data Integrity

The dataset distinguishes:

- empirical hardware winners,
- LLVM cost-model distillation,
- LLVM test-suite distillation,
- and synthetic parameterized loops.

Synthetic records are explicitly marked and are not valid evidence for real hardware results.

The factorized dataset is split using the immutable test manifest. The frozen split contains 96 test records across 3mm, atax, cholesky, correlation, gemm, heat-3d, jacobi-2d, and trisolv.

The old split contradiction in the repository has been removed; dataset generation now validates the manifest hash before splitting.

## 5. Corrected Training Results

The corrected run trained for 20 epochs on 1,240 samples and evaluated 96 frozen-test samples.

| Metric | Result |
|---|---:|
| Epoch-1 frozen-test exact match | 25.00% |
| Training exact match at selected epoch | 35.32% |
| VF accuracy | 64.0% |
| IF accuracy | 71.0% |
| UF accuracy | 68.0% |
| TF accuracy | 98.0% |

Frozen-family exact matches:

| Family | Result |
|---|---:|
| trisolv | 6/12 |
| cholesky | 7/18 |
| 3mm | 3/12 |
| correlation | 3/12 |
| gemm | 2/10 |
| atax | 1/16 |
| heat-3d | 1/8 |
| jacobi-2d | 1/8 |

These are factor-prediction results, not speedup claims.

## 6. Artifact Validation

The trained checkpoint exports to a 1,693-node ONNX graph. Numerical parity passed with maximum VF and UF logit differences below `8e-7`.

## 7. Safeguards

The runtime pass abstains for:

- zero-FLOP loops,
- stencil neighbor offsets,
- memory-bandwidth stencil manifests.

Additional guardrails control:

- wide unrolling under indirect or strided access,
- multi-block loop register pressure,
- vector-register availability,
- target-specific VF=8 restrictions.

## 8. Limitations

- Exact factor matching is substantially below a deployable production threshold.
- Hardware measurement remains incomplete.
- The factorized joint action is poorly calibrated on the frozen test split.
- 168-family diagnostic cross-validation produced 23.1% mean exact match.
- Historical speedups in reports and manuscripts are not valid evidence.
- The end-to-end pass has not been built or executed in a complete LLVM Linux environment.

## 9. Required Evaluation Before Submission

The final scientific result requires:

1. 30 or more paired trials per benchmark/candidate.
2. Randomized interleaved execution on a pinned core.
3. Raw trial logs keyed by kernel, candidate, and trial ID.
4. Independent -O3, static, rule, learned, and oracle baselines.
5. Kernel-level confidence intervals and suite bootstrap intervals.
6. Regression and safe-abstention analysis.
7. True leave-benchmark-family retraining and cross-validation.
8. External-suite and cross-architecture evaluation.
9. End-to-end compile-time and runtime overhead measurements.

## 10. Conclusion

The Micro-IR LLVM Loop Director contains a complete model, artifact, split, and compiler-integration architecture, but the current evidence supports implementation validation rather than a publication-ready performance claim. Results should be reported as software and factor-prediction metrics until paired hardware measurements are collected and provenance checks pass.
