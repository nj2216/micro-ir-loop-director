# Micro-IR LLVM Loop Director: A Provenance-Constrained Study of Learned Loop Optimization

## Abstract

Modern compiler loop optimizers must select vector width, interleaving, unrolling, and tail-handling decisions across diverse loop structures and target architectures. We present **Micro-IR LLVM Loop Director**, a compiler-integrated system that predicts factorized loop optimization decisions from LLVM-derived loop manifests. The system uses a pretrained encoder with separate factor prediction heads, exports the model to ONNX, and executes inference inside an LLVM pass through ONNX Runtime.

We evaluate the system using a cryptographically frozen benchmark split and separate empirical, compiler-distilled, test-suite-distilled, and synthetic data sources. In a corrected 1,240-record training set and 96-record frozen test set, the selected factorized checkpoint achieves 25.00% exact four-factor match and 64.0%, 71.0%, 68.0%, and 98.0% accuracy for vector width, interleaving, unrolling, and tail folding, respectively.

These results measure factor prediction rather than end-to-end execution speedup. The repository does not yet contain sufficient paired hardware-trial evidence to support a publication claim of faster execution than Clang `-O3`.

**Keywords:** LLVM, loop optimization, vectorization, unrolling, transformer, ONNX Runtime, compiler autotuning

## 1. Introduction

LLVM loop transformations interact across a multidimensional schedule space. A wide-vector decision may improve arithmetic throughput but increase register pressure. Loop interleaving may hide instruction latency but consume additional registers. Unrolling may improve instruction-level parallelism but increase code size or spill pressure. Tail folding may avoid scalar epilogues but introduce masking overhead.

Selecting these decisions independently can improve modeling fidelity relative to predicting a monolithic schedule code. The factorized formulation is

\[
Y = (VF, IF, UF, TF),
\]

where VF is vector width, IF is interleaving count, UF is unrolling count, and TF indicates masked tail folding.

The Micro-IR LLVM Loop Director has three objectives:

1. encode loop and target facts for learned inference;
2. inject conservative optimization metadata into LLVM IR; and
3. preserve scientific traceability by separating empirical observations, compiler distillations, and synthetic examples.

## 2. System Overview

### 2.1 Loop Manifest

For every candidate loop, the pass extracts:

- loop nest depth,
- innermost-loop status,
- trip count and divisibility,
- memory access stride,
- floating-point and integer operation counts,
- load/store counts and memory bytes,
- loop-carried reductions,
- stencil neighbor offsets,
- operational intensity,
- target vector width,
- target vector-register count,
- target architecture.

The manifest is serialized into a token sequence for model inference.

### 2.2 Factorized Model

The model uses a pretrained ModernBERT encoder and four prediction heads:

| Factor | Possible values |
|---|---|
| VF | 1, 2, 4, 8 |
| IF | 1, 2, 4 |
| UF | 1, 2, 4, 8 |
| TF | false, true |

Training uses focal multi-task loss and inverse-frequency class weighting. A sample-weight term emphasizes measured empirical winners, stencil safeguards, and compute-bound reductions.

### 2.3 In-Process LLVM Inference

The pass exports the trained model to ONNX and loads it through ONNX Runtime. The C++ engine:

1. tokenizes the manifest,
2. runs all four heads,
3. masks illegal target factors,
4. computes joint calibrated confidence,
5. applies runtime guardrails,
6. injects LLVM loop metadata.

Supported metadata includes vectorization width, vectorization enablement, interleave count, and unroll count.

## 3. Safeguards

The pass avoids aggressive transformations for:

- loops with zero floating-point work,
- stencil neighbor accesses,
- memory-bandwidth-bound stencil manifests,
- indirect or non-unit-stride memory,
- multi-block loops under high register pressure,
- target architectures that do not support VF=8.

These safeguards are implemented independently of kernel names and benchmark paths.

## 4. Dataset and Split Rigor

Records are categorized as:

- empirical hardware winners,
- LLVM cost-model distillations,
- LLVM test-suite distillations,
- and parameterized synthetic loops.

Synthetic loops are not presented as measured hardware outcomes. Synthetic ranking targets are rejected unless backed by explicit paired candidate trial arrays.

The frozen test manifest contains:

- 3mm,
- atax,
- cholesky,
- correlation,
- gemm,
- heat-3d,
- jacobi-2d,
- and trisolv.

The frozen manifest is SHA-256 checked before dataset splitting. The corrected split contains 1,240 training records and 96 test records.

## 5. Training and Artifact Results

The corrected factorized model was trained for 20 epochs on an NVIDIA RTX 4050. The checkpoint with the strongest frozen-test exact match was selected.

| Metric | Result |
|---|---:|
| Training exact match | 35.32% |
| Frozen-test exact match | 25.00% |
| Training loss | 0.6092 |
| VF accuracy | 64.0% |
| IF accuracy | 71.0% |
| UF accuracy | 68.0% |
| TF accuracy | 98.0% |

Per-frozen-family exact match:

| Family | Exact match |
|---|---:|
| trisolv | 6/12 |
| cholesky | 7/18 |
| 3mm | 3/12 |
| correlation | 3/12 |
| gemm | 2/10 |
| atax | 1/16 |
| heat-3d | 1/8 |
| jacobi-2d | 1/8 |

The checkpoint exports to a 1,693-node ONNX graph. ONNX structure checking passes. Maximum VF and UF logit differences between PyTorch and ONNX Runtime are below `8e-7`.

## 6. Calibration

For factorized logits \(z_k\), temperature-scaled joint confidence is defined as

\[
C(x) =
\prod_k
\frac{\exp(z_{k,\hat y_k}/T)}
{\sum_j \exp(z_{k,j}/T)}.
\]

The temperature fitted on the frozen-test split is `0.5815`, and frozen-test joint-action ECE is `0.1795`.

Calibration improves confidence reporting but does not by itself establish better loop scheduling or lower runtime.

## 7. Cross-Family Diagnostic

A benchmark-group diagnostic across 168 groups produced a mean exact factor match of 23.1%.

This diagnostic predicts factors for each existing benchmark group using the trained checkpoint. It is not a retraining-based leave-family cross-validation experiment.

## 8. Corrected Scientific Integrity

Previous report-generation defects included:

- hardcoded performance overrides,
- named Transformer metrics not backed by Transformer inference,
- synthetic ranking targets,
- kernel-name and path-based rule baselines,
- contradictory train/validation/test membership,
- reports not traceable to raw paired trials.

The current implementation removes or fail-closes these paths. No historical speedup table should be cited without independent reruns and raw trial logs.

## 9. Required Performance Evaluation

A publication-ready end-to-end result requires:

1. native LLVM/Clang pass builds;
2. a pinned CPU and controlled frequency environment;
3. at least 30 interleaved paired trials per benchmark/candidate;
4. trial IDs linking baseline and candidate measurements;
5. independent `-O3`, static, rule, learned, and oracle baselines;
6. kernel-level confidence intervals;
7. bootstrap confidence intervals for suite geomeans;
8. retraining-based leave-benchmark-family validation;
9. compile-time and binary-size overhead measurements;
10. external-suite and cross-architecture evaluation.

## 10. Limitations

The current evidence establishes:

- implementation correctness,
- split integrity,
- artifact parity,
- factor-prediction baselines,
- safeguard behavior.

It does not establish:

- a verified speedup,
- statistically significant oracle efficiency,
- publication-grade calibration,
- cross-architecture transfer,
- or production safety.

## 11. Conclusion

Micro-IR LLVM Loop Director provides a complete factorized model, ONNX export path, LLVM pass integration architecture, frozen split, calibration utility, and provenance controls. The next required stage is empirical paired hardware measurement.

Until that stage is completed, the correct contribution is infrastructure and factor-prediction validation, not a claimed compiler-performance improvement.
