# MicroIRLoopDirector Director â€” Project Final State

**Assessment date:** 2026-11-27  
**Repository:** `d:\Projects\micro-ir-llvm-loop-director\micro-ir-loop-director`  
**Git branch:** `master`  
**Committed HEAD:** `e168814 feat(director): implement dual-regime conditioning and loss weighting with zero silent bailouts`

## 1. Final State

This repository is the earlier factorized/ModernBERT loop-director implementation. It contains an LLVM pass plugin, ONNX Runtime inference client, factorized training pipeline, PolyBench and TSVC benchmark runners, and generated performance reports.

The design predicts four loop-optimization decisions and injects corresponding LLVM loop metadata:

- Vector width
- Interleave count
- Unroll count
- Tail folding

## 2. Core Implementation

- `pass/MicroIRLoopDirectorDirectorPass.cpp`: pass entry point, static triage, loop fact extraction, and metadata injection
- `pass/MicroIRLoopDirectorDirectorClient.h`: in-process or fallback client interface
- `pass/MicroIRLoopDirectorTokenizer.h`: text tokenization support
- `train_director_factorized.py`: ModernBERT/factorized multi-task training
- `distill_llvm_compiler_decisions.py`: compiler-decision dataset generation
- `export_director_onnx.py`: PyTorch/ONNX export and verification
- `scripts/quantize_director_int8.py`: dynamic INT8 export
- `scripts/harvest_external_loops.py`: external-loop harvesting

The pass uses a cheap C++ gate before neural inference and refuses to continue for innermost or simplify-form conditions that are not applicable.

## 3. Benchmarks

- `benchmark/run_director_experiments.py`: 30-kernel PolyBench-style execution
- `benchmark/run_tsvc_experiments.py`: TSVC 151-loop suite
- `test_director_stencils.py`: stencil-specific verification
- `reports_director/summary.json`: committed PolyBench summary
- `reports_director/tsvc_summary.json`: committed TSVC summary
- `reports_director/zero_shot_breakdown.md`: held-out vs. in-domain report

The report files show a 30-kernel PolyBench geometric mean of 1.2574x and a test-suite file for 151 TSVC loops. Other Markdown and JSON summaries contain conflicting values and classifications, so raw per-benchmark files must be treated as the reconciliation source.

## 4. Working-Tree State

The branch is `master` but the working tree is modified:

- `reports_director/tsvc_summary.json`
- ONNX Runtime shared-library files under `third_party/onnxruntime-linux-x64-1.20.1/lib/`

These library modifications are likely generated/platform artifacts. Source files are otherwise not shown as modified in the current snapshot.

## 5. Relationship to the IR Director

This repository is an earlier or parallel line rather than an exact predecessor of every IR Director feature.

Shared concepts include:

- LLVM pass plugins
- In-process ONNX Runtime
- Static triage
- Loop metadata
- PolyBench and TSVC evaluation
- Safeguarding stencils and narrow loops

Later IR Director work replaces or supplements the fact-sheet approach with canonical SSA dataflow, relative-cost ranking, split freezing, and RLCD.

## 6. Use and Trust Guidance

Use this repository to study the first factorized Director architecture and benchmark harness. Before citing its speedups:

- Re-run against a documented LLVM/Clang version and CPU.
- Distinguish `-O3` from the exact pass-plugin baseline.
- Verify that each benchmark is out of or in its training set.
- Recompute suite geometric means from per-kernel raw times.
- Reconcile `summary.json`, `zero_shot_breakdown.md`, and individual kernel JSON files.
- Confirm which ONNX model and tokenizer were loaded.

The detailed latest-state and rigor analysis for the more advanced line is in [../canonical-micro-ir-loop-director/PROJECT_FINAL_STATE.md](../canonical-micro-ir-loop-director/PROJECT_FINAL_STATE.md).
