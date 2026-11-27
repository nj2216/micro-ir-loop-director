# MicroIRLoopDirector LLVM Research Timeline

**Snapshot:** 2026-11-27  
**Sources:** Nested Git histories and repository contents

## Repository Timeline

### 2026-10-03

- `micro-ir-loop-director` begins as a clean implementation with commit `daabdf5`.
- Initial scope: an in-process neural loop director for LLVM loop vectorization and unrolling.
- It establishes the pass plugin, ONNX Runtime integration, factorized datasets, and benchmark scripts.

### 2026-10-04

- Commit `5982ceb` removes legacy socket-daemon code and verifies stencil behavior in-process.
- Commit `e168814` adds dual-regime conditioning and loss weighting and states a goal of zero silent bailouts.
- The nested Director repository ends its committed history with measured PolyBench/TSVC artifacts and a 30-kernel summary.

The Director-era final committed evidence includes a reported 1.2574x 30-kernel PolyBench geometric mean and a TSVC summary. Later working-tree changes modify result and ONNX Runtime files, so committed and present artifacts should be compared rather than assumed identical.

### 2026-10-07: IR Director and Scientific-Rigor Phase

- `5108483` introduces the five-phase Micro-IR Transformer pipeline.
- `b6e3999` adds multi-level unrolling and prefix-header work.
- `07a5665` updates retrained checkpoints and datasets.
- `7f813d7` introduces a â€œscientific evaluationâ€ protocol and headroom baselines.
- `2e6ee98` adds synchronized PolyBench claims and reports.
- `2feacf7` freezes test kernels with an SHA-256 manifest.

The frozen test manifest was intended to prevent train/test overlap, but the later audit found that at least one ranking-dataset generator contradicted that manifest.

### 2026-10-07: Rigorous-Claims Cleanup

Within the IR Director repository:

- `53c68c3` removes some hardcoded metric overrides.
- `4f70185` adds provenance assertions.
- `f0ca940` fixes loop-ID assignment before simplify/trie gates.
- `10fb68a` removes an unconditional success banner.
- `d04f8da` adds noise-floor measurement.
- `89f7aaf` implements a feature-based rule-baseline direction.
- `9e9d089` integrates an interleaved measurement harness.
- `2fa8e61` tests split leakage and updates ranking routes.

This is a repeated correction/counter-correction period: later commits aimed to repair defects first exposed by earlier report and script implementations.

### 2026-10-07: ModernBERT and RLCD

- `d23b8e5` adds the RLCD and ModernBERT framework.
- `68762e3` saves state immediately before broader RLCD integration.
- `ff61898` implements an end-to-end ModernBERT RLCD pipeline.
- `91224ec` adds hierarchical nest scheduling and hardware-winner-oriented training.
- This line adds a second pass/plugin and a separate ModernBERT checkpoint pipeline.

### 2026-10-08 to 2026-10-09

- `9c8f0a2` adds a paper evaluation suite and plotting/table scripts.
- `6803da4` continues the publication-output pipeline.
- `358f4d5` updates repository ignore settings.

The committed history ends on 2026-10-09. After this point, the local nested repositories contain an extensive dirty working tree with newly or repeatedly generated datasets, models, reports, and binaries.

## Chronological Evolution of the Core Pass

### Phase A: Director with External or Daemon-Assisted Decisions

The earliest Director implementation includes pass facts and a client abstraction. It evolves toward direct ONNX Runtime inference and explicit metadata injection.

### Phase B: Zero-Silent-Bailout Enforcement

The Director pass adds:

- Static triage for cheap rejection.
- Explicit fact-sheet extraction.
- Factorized decisions.
- Metadata for each optimization axis.
- Stencil and reduction safeguards.

### Phase C: Canonical Micro-IR Ranking

The IR Director line introduces:

- Canonical IR extraction.
- SSA alpha-renaming.
- Memory-stride annotations.
- Candidate schedule ranking.
- Pairwise ranking loss.
- ONNX export and in-process inference.

### Phase D: Rigor and Audit

The project recognizes and documents major scientific issues:

- Metrics that were hardcoded instead of measured.
- Synthetic speedup curves.
- Dataset/split contradictions.
- Baselines tied to kernel names.
- Models never loaded in some â€œfairâ€ evaluations.

`AUDIT.md` records the forensic findings. Later commits attempt to fix some, but do not erase the earlier claims from the document set.

### Phase E: RLCD and Hierarchical Scheduling

The latest committed code extends the IR Director with:

- ModernBERT base weights and vocabulary.
- RLCD loss and calibration.
- Hierarchical outer-loop scheduling.
- Separate RLCD pass and benchmark scripts.
- Publication-oriented generated outputs.

## Reported Metric History

This timeline includes names only to show how values entered the record; it does not certify their validity.

| Metric or claim | Origin | Status |
|---|---|---|
| 1.485x / 98.1% oracle | Hardcoded in a fair-baseline shootout | Invalid; checkpoint was not evaluated |
| 1.342x / 89.2% prefix | Hardcoded benchmark override | Invalid; not evidence for a named transformer |
| 1.369x 12-kernel geomean | PolyBench report table | Invalid for held-out inference; mixed splits |
| 1.477x held-out geomean | Formal report | Invalid where `2mm` was incorrectly called held-out |
| 1.257x 30-kernel geomean | Formal/JSON report | Not independently validated; provenance needs recomputation |
| 1.051x Director PolyBench geomean | README and prior report | Compare against raw `summary.json` and split history |
| 1.006x or 0.999x TSVC geomean | Multiple Director reports | Conflicting summaries exist; use raw loop data |

## Current Git Position

- `micro-ir-loop-director`: clean branch `master`; 3 commits.
- `micro-ir-loop-director` working tree: modified ONNX Runtime shared libraries and `tsvc_summary.json`.
- `canonical-micro-ir-loop-director`: clean branch `master`; 27+ commits through 2026-10-09.
- `canonical-micro-ir-loop-director` working tree: many generated datasets, model artifacts, scripts, and paper outputs are modified or untracked.
- Workspace root: no Git repository and no super-repository history.
