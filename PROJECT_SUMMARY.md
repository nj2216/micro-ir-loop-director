# Micro-IR LLVM Loop Director Project Summary

**Snapshot:** 2026-11-27  
**Primary workspace:** `d:\Projects\micro-ir-llvm-loop-director`

## 1. Executive Summary

This workspace is a research implementation of machine-learning-guided LLVM loop optimization. Its central idea is to analyze loops during compilation and attach LLVM loop metadata controlling vector width, interleaving, unrolling, reassociation, and tail handling.

The work has two major lines:

1. **Factorized Loop Director** (`micro-ir-loop-director/`) is the ModernBERT/factorized-head implementation. It predicts vectorization, interleaving, unrolling, and tail-folding decisions.
2. **Canonical Micro-IR Director** (`canonical-micro-ir-loop-director/`) is the later and more technically advanced line. It canonicalizes LLVM IR, ranks candidate schedules with a compact transformer or ModernBERT RLCD model, and injects loop metadata in-process through ONNX Runtime.

A third, unversioned collection exists at the workspace root. It contains the original pass implementation, benchmark data, reports, model copies, and common scripts. The root is not a Git repository; two nested repositories are independently versioned.

## 2. Repository Map

| Location | Git state | Purpose |
|---|---|---|
| `micro-ir-loop-director/` | Nested Git repo, branch `master`, commits 2026-10-03 to 2026-10-04 | Factorized ModernBERT-style loop director, ONNX pass, PolyBench and TSVC evaluation |
| `canonical-micro-ir-loop-director/` | Nested Git repo, branch `master`, commits 2026-10-07 to 2026-10-09 | Canonical IR transformer, RLCD/ModernBERT extensions, provenance and scientific-rigor work |
| Workspace root | No `.git` found | Shared/earlier implementation, data, passes, reports, and copies associated with the nested projects |

The nested repositories should be treated as separate projects for Git operations. The root contains duplicated and related implementations rather than a top-level super-repository.

## 3. Architectures

### 3.1 Factorized Loop Director

The main implementation in `micro-ir-loop-director/pass/MicroIRLoopDirectorDirectorPass.cpp`:

- Runs only for innermost, loop-simplify-form loops.
- Applies a static triage gate to reject tiny-trip-count or low-arithmetic-density loops.
- Extracts loop facts: depth, trip count, floating-point/integer operations, loads, stores, stencil neighbors, reductions, precision, and register-relevant properties.
- Sends a text manifest or fact sheet to an in-process neural client.
- Predicts factorized decisions:
  - Vector width: 1, 2, 4, or 8
  - Interleave count: 1, 2, or 4
  - Unroll count: 1, 2, 4, or 8
  - Tail folding: enabled or disabled
- Adds LLVM loop metadata instead of modifying the loop body directly.

The training side uses `train_director_factorized.py`, with factorized task heads for each decision. `distill_llvm_compiler_decisions.py` generates compiler-decision training targets. ONNX export and quantization are handled by `export_director_onnx.py` and `scripts/quantize_director_int8.py`.

### 3.2 Canonical Micro-IR Director

The main implementation in `canonical-micro-ir-loop-director/pass/MicroIRLoopDirectorIRDirectorPass.cpp`:

- Assigns a loop ID before triage and then merges existing loop metadata.
- Extracts canonical SSA dataflow from LLVM IR.
- Alpha-renames pointer and temporary values to reduce register-name and function-name leakage.
- Tags memory strides and loop nesting in a token stream.
- Scores candidate schedules using an embedded ONNX model.
- Can apply outer-loop register-tiling/unrolling for contraction loops.
- Falls back to LLVM defaults when the model predicts no meaningful gain.

The two model families in this repository are:

- A compact Micro-IR Transformer trained with pairwise ranking loss.
- A ModernBERT RLCD model trained from compiler decisions and calibration targets.

The later pipeline adds explicit split freezing, rule-baseline infrastructure, noise-floor measurement, provenance assertions, and publication tables/plots.

## 4. Build and Execution Model

Both nested projects use CMake LLVM pass plugins and ONNX Runtime:

- The pass plugins are shared objects built with `add_llvm_pass_plugin`.
- Clang loads them with `-fpass-plugin=build/<plugin>.so`.
- ONNX Runtime is linked in-process; the current design does not use a background compiler daemon.
- Environment variables control fallback behavior, verbose output, model paths, and forced loop analysis.

Typical build pattern:

```bash
cmake -B build -S . -DCMAKE_BUILD_TYPE=Release
cmake --build build -j
```

The pass is then loaded from the nested repository's `build/` directory. The root and nested `CMakeLists.txt` files contain hard-coded Linux toolchain and environment paths, including `/home/jeevan/...`, so portability requires editing or parameterizing those paths.

## 5. Data and Evaluation Method

### Director

The Director repository uses a factorized loop dataset, PolyBench, TSVC 151 idioms, a stencil verification harness, and pre-generated JSON reports. The committed evidence includes:

- `reports_director/summary.json`: 30 PolyBench kernels
- `reports_director/tsvc_summary.json`: 151 TSVC loops
- `reports_director/zero_shot_breakdown.md`: held-out and in-domain summaries

### IR Director

The IR Director repository has frozen splits under `splits/`:

- Test: gemm, 3mm, atax, cholesky, trisolv, heat-3d, jacobi-2d, correlation
- Train: 17 named kernels
- Validation: symm, syr2k, mvt, jacobi-1d, deriche

The pipeline includes ranking-data generation, training, ONNX export, frozen-test evaluation, noise measurement, provenance checks, unit tests, and paper-table generation.

## 6. How the Workflow Is Organized

The intended end-to-end sequence is:

1. Harvest or generate loop manifests/IR samples.
2. Convert samples into canonical text or factorized training records.
3. Distill or synthesize optimization targets.
4. Train the selected model.
5. Export model and tokenizer to ONNX.
6. Build the LLVM pass plugin.
7. Compile baseline and candidate binaries.
8. Interleave or repeat hardware measurements.
9. Compare against native LLVM or a separately defined rule baseline.
10. Generate JSON, Markdown, tables, and plots.

Scripts and reports do not consistently implement this full workflow with the same rigor. Reviewers must distinguish:

- Actual code and raw model artifacts
- Reproducible scripts
- Handwritten or committed summaries
- Historical reported values that were later superseded or disproven

## 7. Scientific-Rigor Status

The repository history and a repository-local forensic audit document severe validity issues in earlier IR Director reports. [AUDIT.md](AUDIT.md) is the most useful record of these defects.

Key issues include:

- Hardcoded headline metrics and overwritten baseline/model results.
- Synthetic ranking targets described as though derived from hardware measurements.
- Rule baselines selected by kernel-name or path-name shortcuts instead of IR features.
- Dataset-generator split definitions that conflicted with frozen `splits/test.json`.
- Held-out claims that reused training kernels.
- Reports not fully traceable to raw per-trial data.
- Several scripts failing to load or evaluate the named Transformer checkpoint in their baseline shootouts.

The later commits attempted to add provenance, frozen splits, real-rule work, and tests. Nonetheless, the final state remains mixed and must not be interpreted as a publication-ready benchmark suite without independent recomputation.

## 8. Documentation

- Timeline: [PROJECT_TIMELINE.md](PROJECT_TIMELINE.md)
- Detailed final state: [canonical-micro-ir-loop-director/PROJECT_FINAL_STATE.md](canonical-micro-ir-loop-director/PROJECT_FINAL_STATE.md)
- Research publication draft: [canonical-micro-ir-loop-director/RESEARCH_PUBLICATION_DRAFT.md](canonical-micro-ir-loop-director/RESEARCH_PUBLICATION_DRAFT.md)
- Personal/family explanation: [BROTHER_PROJECT_EXPLANATION.md](BROTHER_PROJECT_EXPLANATION.md)
- Earlier forensic audit: [AUDIT.md](AUDIT.md)
- Director documentation: [micro-ir-loop-director/README.md](micro-ir-loop-director/README.md)
- IR Director documentation: [canonical-micro-ir-loop-director/README.md](canonical-micro-ir-loop-director/README.md)
