# MicroIRLoopDirector IR Director â€” Project Final State

**Assessment date:** 2026-11-27  
**Repository:** `d:\Projects\micro-ir-llvm-loop-director\canonical-micro-ir-loop-director`  
**Git branch:** `master`  
**Committed HEAD:** `358f4d5 chore: add .vscode/settings.json to .gitignore`

## 1. Final State in One Sentence

The repository contains a substantial LLVM/ONNX research pipeline with two model lines, publication scripts, compiled pass artifacts, and frozen split definitions, but its scientific evidence is mixed: later commits added provenance and leakage checks, while the historical and present reports contain unreconciled hardcoded, synthetic, and conflicting results.

## 2. Repository Contents

### Core C++/LLVM

- `pass/MicroIRLoopDirectorIRDirectorPass.cpp`: Micro-IR neural loop pass
- `pass/MicroIRLoopDirectorRLCDPass.cpp`: ModernBERT/RLCD pass
- `include/CanonicalIRExtractor.h`: canonical SSA extraction
- `include/MicroIRTokenizer.h`: C++ tokenizer
- `include/NeuralCostModelClient.h`: ONNX model client
- `include/RLCDClient.h`: RLCD model client
- `CMakeLists.txt`: builds `MicroIRLoopDirectorIRDirector.so` and `MicroIRLoopDirectorRLCD.so`

### Models

- `models/micro_ir_transformer.pt`
- `models/micro_ir_transformer.onnx`
- `models/modernbert_rlcd.pt`
- `models/modernbert_rlcd.onnx`
- `models/modernbert_rlcd_checkpoint.pt`
- `models/modernbert_base/model.safetensors`
- Model vocabulary and tokenizer assets

### Training and Data

- `python/model.py`, `python/train.py`, `python/export_onnx.py`
- `python/rlcd_model.py`, `python/rlcd_loss.py`, `python/rlcd_train.py`, `python/rlcd_export_onnx.py`
- `python/canonicalize_ir.py`, `python/generate_ranking_dataset.py`
- `splits/`: frozen train, validation, and test manifests
- `data/`: ranking, raw measurement, train, validation, and test datasets

### Evaluation

- `scripts/verify_all.sh`: broad reproduction entry point
- `run_pipeline.sh`: RLCD build/train/export/test pipeline
- Frozen-test and robust measurement harnesses
- Paper evaluation, table, and plotting scripts
- `tests/`: canonicalization, ranking, ONNX, RLCD, rule, and split-leakage tests

### Outputs

- `build/`: compiled pass plugins and build metadata
- `paper_outputs/`: plots and LaTeX tables
- `data/paper_results.json`
- Golden amulet PNG artifacts that are currently untracked

## 3. Runtime Behavior

The intended Micro-IR pass behavior is:

1. Assign loop metadata if absent.
2. Reject loops not in simplify form.
3. Reject boilerplate functions.
4. Handle immediate outer loops of contraction loops.
5. Reject tiny constant-trip-count loops.
6. Reject loops with zero binary operations.
7. Extract canonical SSA/stride/nesting tokens.
8. Load ONNX model and vocabulary.
9. Predict vector width, interleave count, unroll count, reassociation, and applicability.
10. Merge optimization metadata into the existing loop ID.

The pass merges loop metadata instead of replacing unrelated loop hints.

The RLCD variant adds:

- ModernBERT local weights.
- A direct compiler-action prediction path.
- Hierarchical contraction/nest scheduling.
- Separate benchmark and validation scripts.

## 4. Working-Tree State

The repository is on `master` and is not clean. Modified tracked files include:

- Ranking and train/validation/test datasets
- Paper results
- Micro-IR and ModernBERT model artifacts
- Paper plots and tables
- Pipeline and evaluation scripts
- Provenance, split, harness, and benchmark files

There are also untracked golden amulet image files.

These modifications may be generated artifacts rather than source edits. Before committing or publishing, review diffs and distinguish intentional source changes from overwritten local model/output files.

## 5. Frozen Split State

The current frozen manifests are internally disjoint:

- `splits/test.json`: 8 kernels
- `splits/train.json`: 17 kernels
- `splits/val.json`: 5 kernels

The frozen test SHA-256 is represented by `splits/test.json.sha256`.

The repository also contains tests to enforce:

- The frozen test hash.
- Train/validation/test disjointness.
- Absence of test kernels in training and validation JSONL files.

However, historical/generated files may still contradict the split metadata. The strongest consistency check is to run the split test and inspect the actual benchmark field in every generated JSONL record.

## 6. Known Scientific-Rigor Findings

The repository-local [AUDIT.md](../AUDIT.md) documents that the earlier research reports were not fully evidence-backed. The main confirmed categories are:

1. Hardcoded headline speedups and confidence intervals.
2. Baseline shootouts that never loaded the named Transformer checkpoint.
3. Synthetic ranking curves generated with heuristic formulas and Gaussian noise.
4. Rule baselines selected from kernel names or path substrings.
5. Training kernels presented in held-out or test tables.
6. Contradictions between ranking-dataset split assignments and frozen manifests.
7. Reports whose table values were not traceable to raw paired-trial files.

Later commits attempted to address these problems, so the state is better than the earliest reports but is not fully independently reproducible. The [historical audit](../AUDIT.md) should remain a required review artifact.

## 7. Artifact Categories and Trust Level

| Category | Trust assessment |
|---|---|
| C++ pass source | Reviewable implementation; behavior and scientific claims remain hardware-dependent |
| Unit tests | Useful for structure, syntax, hashes, and leakage, but do not prove hardware speedups |
| Frozen split manifests | Internally consistent and hash-guarded |
| Generated JSONL datasets | May contain synthetic targets or split conflicts; inspect provenance |
| ONNX/PyTorch models | Present as artifacts; evaluation scripts must load and verify the exact checkpoint |
| Raw benchmark scripts | Re-execution can yield real measurements, but environment and hardware must be documented |
| Markdown and LaTex reports | Mixed provenance; treat only with matching raw-trial records |
| Paper plots | Publication-oriented outputs, not independent verification |

## 8. Verification Status

The repository does not have an independently recorded clean verification result in this workspace snapshot. The final state should therefore include these checks before claiming completion:

- Run `test_splits_leakage.py`.
- Run canonicalization, ranking, ONNX, RLCD, and rule-baseline unit tests.
- Confirm every evaluation script loads the intended model.
- Confirm train, validation, and test kernel disjointness by benchmark field.
- Verify raw measurements contain paired trials and candidate identities.
- Recompute geometric means and confidence intervals from raw trials.
- Build both pass plugins in a clean build directory.
- Re-run end-to-end compilation with the exact local LLVM/ONNX environment.
- Compare the working-tree artifacts against `HEAD` so generated files are not mistaken for source changes.

## 9. Recommended Final State

The repository is suitable as a research code and artifact archive, with these conditions:

- The Micro-IR pass is the main compiler integration line.
- The RLCD pass is an experimental extension.
- The Director repository is a predecessor/parallel implementation.
- Frozen split manifests are the authority for split membership.
- Synthetic ranking data must be labeled synthetic.
- Historical 1.342x, 1.485x, 98.1%, 1.369x, and 1.477x claims must not be cited as verified current results.
- Results should be published only with raw data, exact hardware, trial counts, and independently rerun baselines.

## 10. Documentation Index

- Workspace summary: [../PROJECT_SUMMARY.md](../PROJECT_SUMMARY.md)
- Workspace timeline: [../PROJECT_TIMELINE.md](../PROJECT_TIMELINE.md)
- Scientific forensic audit: [../AUDIT.md](../AUDIT.md)
- Publication draft: [RESEARCH_PUBLICATION_DRAFT.md](RESEARCH_PUBLICATION_DRAFT.md)
- Repository overview: [README.md](README.md)
- Frozen split test: [tests/test_splits_leakage.py](tests/test_splits_leakage.py)
- Split manifests: [splits/test.json](splits/test.json), [splits/train.json](splits/train.json), [splits/val.json](splits/val.json)
