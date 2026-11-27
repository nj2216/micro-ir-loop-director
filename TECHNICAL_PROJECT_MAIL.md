# Technical Project Explanation

## Ready-to-Send Email

**Subject:** MicroIRLoopDirector LLVM â€” final technical state and benchmark outputs

Hi \<Name\>,

I am sharing the current technical state of **MicroIRLoopDirector LLVM**, an LLVM loop-optimization research project.

The project builds LLVM pass plugins that use machine-learning models to predict compound loop directives at compile time:

- vector width
- interleave count
- unroll count
- tail folding or masking
- reassociation where safe

The final and more advanced line is `canonical-micro-ir-loop-director`. It uses canonical SSA LLVM IR, relative-cost ranking, and ONNX Runtime inference. The pass first performs static triage, then canonicalizes eligible loop IR and executes an embedded model. If the model has sufficient confidence, it adds LLVM loop metadata. If not, the pass leaves the native LLVM `-O3` decision unchanged.

The repository has two nested implementations:

| Repository | Role |
|---|---|
| `micro-ir-loop-director` | Factorized loop-director model with separate vector/interleave/unroll/tail heads |
| `canonical-micro-ir-loop-director` | Canonical Micro-IR/ModernBERT/RLCD implementation and the primary final line |

The current code contains compiled pass plugins, PyTorch/ONNX model artifacts, C++ LLVM integration, benchmark drivers, unit tests, frozen split manifests, and publication-output scripts.

### Final state

The root workspace is not a Git repository. Git history is maintained independently in:

- `micro-ir-loop-director`: branch `master`, commits through 2026-10-04
- `canonical-micro-ir-loop-director`: branch `master`, HEAD `358f4d5`, commits through 2026-10-09

Both nested repositories have modified generated/model/report files in the working tree. The IR Director repository additionally contains untracked image artifacts.

The primary implementation is present as:

- `canonical-micro-ir-loop-director/build/MicroIRLoopDirectorIRDirector.so`
- `canonical-micro-ir-loop-director/build/MicroIRLoopDirectorRLCD.so`
- `canonical-micro-ir-loop-director/models/micro_ir_transformer.onnx`
- `canonical-micro-ir-loop-director/models/modernbert_rlcd.onnx`

The pass implementation merges loop metadata instead of replacing existing loop hints. It also includes outer-loop contraction handling and static gates for tiny-trip or zero-arithmetic loops.

### Reported benchmark output

The Director repository's generated 30-kernel summary reports:

- **30 kernels evaluated**
- **1.2574x suite geometric mean**
- `3mm`: 4.4252x
- `2mm`: 4.0555x
- `atax`: 2.3028x
- `gemver`: 1.6265x
- `symm`: 1.3279x
- `syr2k`: 0.9554x

The generated TSVC summary reports:

- **151 loops**
- **0.999x geometric mean**
- 17 vector-speedup cases
- 124 safeguard/neutral cases
- 10 regressions

These figures are attached as repository output screenshots, but they are not currently acceptable as independently publication-ready evidence.

### Scientific evidence status

A repository-local audit found earlier report-generation defects, including:

- hardcoded performance overrides
- named Transformer results not backed by Transformer inference
- synthetic ranking targets
- rule baselines selected by kernel name or path
- train/validation/test split contradictions
- reports not fully traceable to raw paired trials

Therefore, the final result is a working research system with substantial infrastructure, but a clean benchmark rerun is still required before an external technical or conference publication. The rerun should use frozen splits, paired hardware trials, a real LLVM IR rule baseline, exact checkpoints, and raw result logs.

I attached one final-state visual and one benchmark-output visual.

Regards,
\<Name\>

## 90-Second Technical Version

MicroIRLoopDirector LLVM is an LLVM loop-optimization pass that uses ONNX inference to predict compound loop directives. The advanced implementation extracts canonical SSA IR, normalizes pointer and induction-variable names, adds loop-nest and memory-stride markers, and sends a compact token sequence to a ranking or classification model.

The model predicts vector width, interleave count, unroll count, and tail behavior. The pass then merges the corresponding LLVM metadata into the loop. A static triage gate and confidence abstention path protect the native compiler behavior.

The repository contains the passes, model artifacts, datasets, split manifests, benchmark scripts, and generated reports. The Director line has a 30-kernel generated geomean of 1.2574x and a generated TSVC geomean of 0.999x. However, earlier reports contain provenance defects, so those values must be treated as repository outputs rather than independently reproduced evidence.

## Key Technical Links

- [IR Director final state](canonical-micro-ir-loop-director/PROJECT_FINAL_STATE.md)
- [Workspace summary](PROJECT_SUMMARY.md)
- [Research timeline](PROJECT_TIMELINE.md)
- [Scientific audit](AUDIT.md)
- [IR pass](canonical-micro-ir-loop-director/pass/MicroIRLoopDirectorIRDirectorPass.cpp)
- [RLCD pass](canonical-micro-ir-loop-director/pass/MicroIRLoopDirectorRLCDPass.cpp)
- [Frozen test split](canonical-micro-ir-loop-director/splits/test.json)
