# Micro-IR LLVM Loop Director: Current Project State

**Date:** 2026-11-27

## Project Identity

- Public project name: Micro-IR LLVM Loop Director
- Repository: https://github.com/nj2216/micro-ir-loop-director
- Primary branch: `main`
- Latest cleanup commit: `7d147c7`

## Repository State

- Git remote `origin` is configured.
- Local `main` is synchronized with `origin/main`.
- The monorepo layout contains both implementation lines directly.
- Generated virtual environments, build directories, Python caches, and checkpoint `.ptc` files are excluded or removed.
- Two duplicate dataset backup files were removed.

## Implemented Components

### Factorized Loop Director

- ModernBERT-based encoder.
- Separate VF, IF, UF, and TF prediction heads.
- Mixed-precision CUDA training support.
- PyTorch checkpoint export.
- ONNX export.
- C++ ONNX Runtime integration.
- Vector-width, register-pressure, stencil, and indirect-stride safeguards.

### Canonical Micro-IR Director

- Canonical SSA representation.
- Microarchitectural loop-manifest representation.
- Candidate ranking model implementation.
- RLCD selective-prediction implementation.
- IR-feature-based rule baseline.
- Synthetic-data provenance guards.

### Data and Provenance

- Frozen test split SHA-256 validation.
- Train/validation/test disjointness tests.
- Paired-trial trial-ID requirements.
- Explicit synthetic-data marking.
- Synthetic targets excluded from hardware provenance validation.
- Hardcoded Transformer and ranking overrides removed.

## Verified Training State

The corrected frozen split contains:

- 1,240 training records.
- 96 frozen-test records.

Selected checkpoint:

- Epoch: 1
- Training exact match: 35.32%
- Frozen-test exact match: 25.00%
- Training loss: 0.6092

Per-task frozen-test accuracy:

| Factor | Accuracy |
|---|---:|
| VF | 64.0% |
| IF | 71.0% |
| UF | 68.0% |
| TF | 98.0% |

Per-family exact match:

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

## Calibration State

- Joint-action temperature: `0.5815305709838867`
- Frozen-test joint-action ECE: `0.17953065419997033`
- C++ inference computes joint temperature-scaled confidence across VF, IF, UF, and TF.

## Cross-Validation Diagnostic

The benchmark-group diagnostic produced a mean exact match of 23.1% across 168 benchmark groups.

This is diagnostic inference on an existing checkpoint; it is not a retraining-based leave-family cross-validation result.

## Exported Artifacts

- [Factorized PyTorch checkpoint](../models/micro-ir-loop-director-specialized/director_factorized.pt)
- [Factorized ONNX model](../models/micro-ir-loop-director-specialized/director_factorized.onnx)
- [Audit-clean evaluation report](./AUDIT_CLEAN_EVALUATION_REPORT.md)
- [Publication draft](../laya-ir-director/PUBLISHABLE_DRAFT.md)

ONNX validation:

- 1,693 graph nodes.
- ONNX checker passed.
- Maximum VF logit difference: `7.152557e-07`
- Maximum UF logit difference: `4.172325e-07`

## Integrity Verification

Passing:

- Frozen split hash test.
- Train/validation/test disjointness tests.
- No frozen test kernel in training or validation data.
- Audit hardcoded/synthetic/rule baseline guards.
- Stencil runtime safeguard guard.
- Synthetic-loop explicit provenance marker.
- Micro-IR ranking model shape tests.

## Evidence Boundaries

The following are not claimed:

- End-to-end LLVM speedup.
- Verified Transformer benchmark performance.
- Held-out hardware superiority.
- Publication-ready oracle efficiency.
- Synthetic ranking accuracy.
- Cross-architecture performance transfer.

Live LLVM performance evidence still requires:

1. A complete native LLVM/Clang build environment.
2. PolyBench or an equivalent benchmark source.
3. Pinned-core paired trials.
4. Randomized interleaved candidate execution.
5. Raw trial logs keyed by benchmark, candidate, and trial ID.
6. Rule/static/learned/oracle baselines.
7. Bootstrap confidence intervals.
8. True retraining-based leave-family cross-validation.

## Cleanup State

Removed:

- `.venv`
- `build`
- `__pycache__`
- `.pyc` and `.ptc` caches
- `data/director_real_train (copy 1).jsonl`
- `data/director_real_train asas.json`
