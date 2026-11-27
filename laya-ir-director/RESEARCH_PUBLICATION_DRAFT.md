# Research Publication Draft

## Candidate Title

**Calibrated Factorized Loop Optimization in LLVM: Learning When to Apply, not Just What to Apply**

### Alternative Titles

- **Do No Harm: Calibrated Neural Directives for LLVM Loop Optimization**
- **MicroIRLoopDirector-RLCD: Risk-Aware In-Process Loop Optimization from Canonical IR**
- **Beyond Single-Label Loop Policies: Factorized and Calibrated Compiler Decisions**

## Candidate Venues

| Venue | Fit | Submission emphasis |
|---|---|---|
| PLDI | Best | Compiler/program-analysis novelty and implementation |
| CGO | Best | LLVM pass integration and measured code generation |
| ASPLOS | Strong | End-to-end systems architecture and hardware-aware behavior |
| PACT | Strong | Microarchitectural performance and loop optimization |
| OOPSLA | Strong | Language-level or compiler-engineering treatment |
| MLSys | Alternative | Training, deployment, calibration, and inference cost |

This work is strongest as a **compiler systems** paper, not only a machine-learning paper. The primary question should be:

> Can a compiler learn a low-latency, hardware-aware loop optimization policy that applies safe directives while abstaining from uncertain or potentially harmful decisions?

---

# Research Narrative and End-to-End Process

The project evolved through a sequence of compiler, machine-learning, deployment, and validation stages. Presenting the work as an end-to-end research trajectory makes the contribution clearer and avoids implying that the final model appeared without the corpus, distillation, and integration work that preceded it.

```text
Loop sources
    |
    v
LLVM IR mining and loop-manifest extraction
    |
    v
Canonical IR and microarchitectural feature extraction
    |
    v
Compiler-decision or hardware-outcome distillation
    |
    v
Factorized ModernBERT / Micro-IR training
    |
    v
Calibrated risk and abstention learning
    |
    v
ONNX export and in-process LLVM-pass integration
    |
    v
Paired hardware evaluation and publication artifact generation
    |
    v
Frozen-split and provenance audit
```

## Timeline of the Research

| Period | Research stage | Work completed | Primary artifacts |
|---|---|---|---|
| Oct. 3, 2026 | Initial Director prototype | Built the first LLVM loop pass, loop-fact extraction, and neural loop-director concept | `micro-ir-loop-director/pass/`, CMake plugin, initial training scripts |
| Oct. 4, 2026 | In-process and factorized integration | Removed daemon-based design in favor of ONNX inference; introduced factorized vector/interleave/unroll/tail decisions and dual-regime weighting | `MicroIRLoopDirectorDirectorUnroll.so`, factorized checkpoint, PolyBench/TSVC reports |
| Oct. 7, 2026 | Canonical Micro-IR phase | Reframed loop representation as canonical SSA dataflow, introduced relative-cost ranking, and implemented metadata merging | `CanonicalIRExtractor.h`, Micro-IR Transformer, ranking dataset |
| Oct. 7, 2026 | Scientific-rigor phase | Added frozen split manifests, provenance assertions, paired measurement scripts, noise-floor checks, and a test-split suite | `splits/`, `assert_provenance.py`, `test_splits_leakage.py`, robustness harness |
| Oct. 7, 2026 | RLCD and hierarchical scheduling | Added ModernBERT calibration, regression penalties, outer-loop scheduling, and a second LLVM pass | `rlcd_model.py`, `rlcd_loss.py`, `MicroIRLoopDirectorRLCD.so` |
| Oct. 8--9, 2026 | Publication-output phase | Added paper evaluation, table generation, and plotting pipelines | `paper_eval_suite.py`, LaTeX/PNG outputs |
| Oct. 9, 2026 onward | Local regeneration and audit | Generated and modified datasets, models, reports, and binaries while preserving the nested repositories as independent archives | Dirty working-tree artifacts in `canonical-micro-ir-loop-director/` |

## Step 1: Dataset Mining

The first stage collected loops and compiler-relevant loop characteristics rather than training only on source text. The process combined:

- LLVM loop IR and loop-simplify-form loops
- ScalarEvolution trip counts and memory-stride information
- arithmetic and memory-operation counts
- stencil-neighbor and reduction indicators
- loop nesting and target-tranform characteristics
- external loop and benchmark sources used for broader corpus coverage

The Director line reports harvesting loops from LLVM test-suite families and PolyBench/TSVC-style workloads. This corpus-construction step established the central question that the final system addresses:

> Given a loop's canonical structure and target characteristics, which compound optimization action is likely to be profitable, neutral, or harmful?

The published method must state the exact source corpus, source hash, benchmark split, compiler version, target architecture, and extraction date. Merely reporting the number of loops is insufficient.

## Step 2: Dataset Distillation

The project used two kinds of target construction.

### Compiler-decision distillation

The Director dataset distillation step generated factorized training labels for:

- vector width
- interleave count
- unroll count
- tail folding

The intended teacher signal was LLVM compiler behavior or an empirical compiler-decision rule. In the final paper, this stage must use a documented teacher and retain separate hardware-winner labels for performance-aware calibration.

### Relative-cost ranking and RLCD distillation

The IR Director line created candidate schedules and assigned relative log-speedup targets. Pairwise ranking loss was used so that the model learned whether one candidate should be preferred over another rather than predicting an absolute runtime.

The later RLCD stage combines:

- multi-task compiler-distillation targets
- measured or verified speedup ratios
- asymmetric regression penalties
- calibrated abstention probabilities

This progression is important: the repository begins with compiler-guided cold-start targets and progresses toward hardware-outcome-aware calibration.

**Publication caution:** the repository contains synthetic ranking entries and historical hardcoded measurements. Only measured, paired, and provenance-traceable targets may be used for the final paper.

## Step 3: Data Partitioning

The IR Director repository introduced explicit frozen train, validation, and test manifests. The split is intended to prevent a benchmark kernel from appearing in both training and evaluation.

The final experiment should publish:

- a hash of the frozen split
- benchmark and loop-level leakage checks
- the exact membership of train, validation, and test sets
- a statement of any cross-architecture or cross-family holdout

A group or benchmark-family holdout is preferred to a random row-level split.

## Step 4: Representation and Model Construction

The representation evolved in three steps:

1. **Loop fact sheet:** arithmetic density, trip count, memory traffic, stencil and reduction indicators.
2. **Micro-IR canonicalization:** SSA alpha-renaming, stride markers, nest markers, and C++ tokenization.
3. **ModernBERT/RLCD encoding:** shared loop representation followed by decoupled action heads.

The factorized action representation is a core methodological contribution:

\[
a=(VF, IF, UF, TF)
\]

Training does not force the model to select one opaque schedule class. Instead, it learns four smaller decision dimensions.

## Step 5: Model Export and Compiler Deployment

The training pipeline exports PyTorch models to ONNX and verifies them through a C++ or Python inference interface. The compiler pass then:

1. performs a static triage gate
2. extracts canonical loop information
3. runs ONNX inference inside the compiler process
4. tests the calibrated threshold
5. attaches or merges LLVM loop metadata
6. permits LLVM to compile the final IR normally

This sequence makes the deployment artifact directly observable in the compiler pass rather than a separate external tuning service.

## Step 6: Measurement and Evaluation

Evaluation progressed from unit and model checks to hardware benchmarking:

- PyTorch/ONNX parity
- canonicalizer and split-leakage tests
- rule-baseline execution
- native `-O3` comparison
- PolyBench kernel execution
- TSVC loop-id execution
- confidence-gate sweeps
- IR and binary-size deltas
- paper table and plot generation

The final evidence must use paired measurements and frozen splits. The project should not reuse earlier report values without raw logs.

## Step 7: Scientific Correction and Audit

The later stage of the project explicitly searched for metric and provenance defects. A repository-local audit found and documented:

- hardcoded metric overrides
- unexecuted named model baselines
- synthetic ranking targets
- kernel-name rule baselines
- split contradictions
- held-out labels for training kernels
- reports not directly traceable to raw measurements

This is a substantive reproducibility process, but it is not evidence that the historical numbers are valid. The final paper must present a newly executed, clean protocol. This chronology also gives a stronger publication narrative: the project not only asked whether ML improves loop optimization, but also investigated whether the compiler experiments and conclusions were scientifically trustworthy.

---

# Abstract

Modern optimizing compilers combine many mutually interacting loop transformations, making loop tuning a high-dimensional and architecture-sensitive decision problem. We present MicroIRLoopDirector-RLCD, an in-process LLVM loop-optimization framework that predicts factorized vectorization, interleaving, unrolling, and tail-handling directives from canonical loop IR.

Unlike a single-class loop-policy model, MicroIRLoopDirector-RLCD separates the decision into independent factor heads and combines performance-aware calibration with an explicit abstention gate. A loop action is injected into LLVM as loop metadata only when the model's calibrated confidence exceeds a configurable threshold; below that threshold, the pass preserves native Clang/LLVM `-O3` behavior exactly.

The implementation performs lightweight static triage, canonical SSA dataflow extraction, ONNX inference inside the compiler process, and metadata merging without replacing unrelated loop hints. We evaluate the approach on held-out PolyBench kernels and TSVC loop idioms against native `-O3`, with paired hardware trials and frozen benchmark splits.

> **Draft claim boundary:** The repository contains implementation and working artifacts, but the final manuscript must not cite the historical 1.342x, 1.485x, 98.1%, 1.369x, or 1.477x claims without independent reruns and raw paired-trial data.

---

# 1. Introduction

LLVM's loop optimizers rely on static heuristics and target-dependent cost models. These models must answer several coupled questions:

- Is vectorization profitable?
- Which vector width should be used?
- Should loop iterations be interleaved?
- How much should the loop be unrolled?
- Should a scalar or masked tail be used?
- Is reassociation permitted under the kernel's semantics?

Existing policies may make these decisions independently, but errors compound: an aggressive vector width or interleave factor can increase register pressure, defeat cache locality, or trigger expensive epilogues.

The central research gap is not merely â€œcan we predict a compiler action?â€ It is:

> **How can an ML-guided compiler make a compound action while controlling the probability of runtime regressions?**

This draft proposes two linked contributions:

1. **Factorized directive prediction:** separate the optimization action into small, interpretable prediction heads.
2. **Calibrated abstention:** apply only actions whose joint confidence and empirical outcome distribution cross a measured threshold.

---

# 2. Contributions

## 2.1 Canonical LLVM IR as a Hardware-Aware Policy Input

We extract a compact loop representation containing:

- SSA-normalized pointer roots and induction variables
- Alpha-renamed temporary values
- ScalarEvolution-derived memory-stride annotations
- Loop-nest depth and inner-loop delimiters
- Reduction and stencil indicators
- Binary operation and arithmetic density
- TargetTransformInfo-derived characteristics

The representation is designed to limit benchmark memorization and expose optimization-relevant invariants.

**Innovation:** The compiler representation is neither a raw loop function name nor a fixed feature vector. It is a canonical, model-readable SSA/dataflow description that preserves structure while reducing identifier leakage.

## 2.2 Factorized Loop-Directive Prediction

The action is:

\[
a = (w_v,\ w_i,\ w_u,\ t_f)
\]

where:

- \(w_v \in \{1,2,4,8\}\) is vector width
- \(w_i \in \{1,2,4\}\) is interleave count
- \(w_u \in \{1,2,4,8\}\) is unroll count
- \(t_f \in \{false,true\}\) controls folded/masked tails

A ModernBERT encoder produces a shared loop representation, followed by separate heads for each factor.

**Innovation:** Factorization reduces the action class from a potentially large compound set to a sum of small categorical outputs. It improves interpretability and allows subsets of the model to make or abstain from decisions at fine granularity.

## 2.3 RLCD Calibration and Regression Penalty

We calibrate action confidence using a proper Brier objective and apply an asymmetric regression penalty:

\[
\mathcal{L}_{RLCD}
= (p(a)-y)^2
+ \lambda\,
\mathbb{I}[S(a)<1]\,(1-S(a))\,p(a)
\]

where \(S(a)\) is measured speedup over `-O3` and \(y=\mathbb{I}[S(a)>1+\delta]\).

The loss rewards correct positive prediction of meaningful gains and penalizes confident decisions that regress performance.

**Innovation:** The policy optimization target is not accuracy alone. It explicitly prices compiler regressions more heavily than missed opportunities.

## 2.4 Explicit Safe Abstention

The pass does not replace LLVM behavior unless:

\[
p_{\text{joint}}(a) \ge \tau
\]

Otherwise, it emits no optimization metadata and LLVM continues with native `-O3` decisions.

**Innovation:** Abstention is first-class compilation semantics. It is not merely a post-hoc performance filter.

## 2.5 In-Process Inference and Metadata Merging

The LLVM pass:

- loads ONNX Runtime in the compiler process
- scores loops in-process
- attaches loop metadata for vectorization, interleaving, unrolling, reassociation, and tail policy
- merges known metadata keys instead of replacing the complete loop-ID metadata tuple

**Innovation:** No external daemon or socket is needed during compilation. Existing loop hints, pragmas, and compiler metadata can coexist with model-produced directives.

## 2.6 Hierarchical Nest Scheduling

For immediate outer loops with contraction children, the pass identifies a register-tiled/unrolled outer-loop opportunity and can attach a conservative unroll directive.

**Innovation:** The system moves beyond predicting only innermost loops and exposes selected multi-level loop-nest behavior.

---

# 3. System Design

## 3.1 Static Triage

Before model inference, the pass removes loops that are:

- not in loop-simplify form
- below an arithmetic density threshold
- too small to amortize optimization
- lacking binary operations
- associated with benchmark boilerplate functions

The triage gate is intended to reduce both compile-time cost and model false positives.

## 3.2 Canonicalization

For each eligible loop:

1. Extract loop control and memory operations.
2. Alpha-rename pointer roots, induction variables, and temporaries.
3. Add loop-nest and stride markers.
4. Detect reductions and stencil-like neighbor offsets.
5. Serialize tokens for model consumption.

## 3.3 Factorized Prediction

The shared encoder maps canonical IR to a latent representation. Separate heads predict:

- vector width
- interleave count
- unroll count
- tail folding

The implementation should also report marginal and joint probability distributions for every applied or abstained action.

## 3.4 Metadata Construction

The pass builds LLVM metadata for the approved factors and invokes existing loop-ID merging logic. This preserves unrelated loop hints and replaces only directives with the same metadata key.

## 3.5 Abstention

At inference threshold \(\tau\):

- \(\tau=0\): no abstention
- Intermediate \(\tau\): balanced risk/coverage
- High \(\tau\): conservative operation with lower oracle coverage

The paper should report the full risk/coverage curve rather than a single threshold.

---

# 4. Experimental Methodology

## 4.1 Baselines

The minimum baseline set is:

1. Native `clang -O3`
2. LLVM best observed static rule baseline
3. Aggressive fixed vector/interleave/unroll policy
4. Tabular MLP
5. LightGBM or equivalent tabular model
6. The same factorized model without calibration/abstention

The rule baseline must be computed from loop IR features or LLVM remarks. Kernel-name matching is not acceptable.

## 4.2 Benchmarks

The final experiment should use:

- frozen, group-disjoint PolyBench splits
- TSVC loops
- at least one external suite or architecture
- held-out benchmark families, not merely held-out kernels from seen suites

The repository currently freezes eight test kernels in `splits/test.json`. Any final headline metric must be reported over that exact frozen set, then separately report full-suite and seen-family figures.

## 4.3 Hardware Protocol

For every result:

- record CPU model, core count, turbo state, SMT setting, compiler version, and LLVM commit
- pin execution to a single P-core or documented core
- use identical CPU-frequency settings
- warm both binaries before recorded trials
- interleave baseline and policy executions
- collect at least 30 paired trials
- report median, geometric mean, bootstrap confidence intervals, and paired significance tests
- include jitter and noise-floor values

## 4.4 Leakage Protocol

Before each run:

- derive the benchmark split once and hash it
- verify train/validation/test kernel disjointness
- exclude all loop sources from a held-out benchmark from training
- verify that synthetic and measured data are never pooled in one table
- release raw trial files and result-generation scripts

## 4.5 Reproducibility

A successful artifact should:

- build from a clean CMake directory
- identify the exact ONNX checkpoint
- verify model/IR/schema parity
- emit every loop decision and confidence
- write raw paired timings
- recompute all summaries from raw files
- fail closed if provenance assertions fail

---

# 5. Required Evaluation Tables

## Table 1: Main Held-Out Performance

| Policy | Speedup GMean | Bootstrap 95% CI | Regressions | Oracle Efficiency | Compile overhead |
|---|---:|---:|---:|---:|---:|
| `-O3` | 1.000 | â€” | baseline | â€” | baseline |
| LLVM rule | TBR | TBR | TBR | TBR | TBR |
| Factorized no gate | TBR | TBR | TBR | TBR | TBR |
| MicroIRLoopDirector-RLCD | TBR | TBR | TBR | TBR | TBR |
| Oracle | TBR | TBR | 0 | 100% | â€” |

â€œTBRâ€ means to be recomputed from raw measurements. No number should enter this table solely from a report or a hardcoded constant.

## Table 2: Ablation

| Variant | Canonical IR | Factorized heads | Calibration | Abstention | Regressions | Speedup |
|---|---:|---:|---:|---:|---:|---:|
| Direct classifier | TBR | no | no | no | TBR | TBR |
| Factorized | TBR | yes | no | no | TBR | TBR |
| Calibrated | TBR | yes | yes | no | TBR | TBR |
| MicroIRLoopDirector-RLCD | TBR | yes | yes | yes | TBR | TBR |

## Table 3: Risk/Coverage

| Confidence threshold | Coverage | Applied loops | Speedup GMean | Regressions | Oracle efficiency |
|---:|---:|---:|---:|---:|---:|
| 0.50 | TBR | TBR | TBR | TBR | TBR |
| 0.60 | TBR | TBR | TBR | TBR | TBR |
| 0.70 | TBR | TBR | TBR | TBR | TBR |
| 0.80 | TBR | TBR | TBR | TBR | TBR |
| 0.90 | TBR | TBR | TBR | TBR | TBR |

## Table 4: Architecture Generalization

Report at least:

- same suite on a second CPU architecture
- cross-compiler or LLVM-version robustness
- cross-workload suite
- TSVC regression and speedup distribution

---

# 6. Strongest Publication Claims

The draft may make the following claims only after experimental validation:

1. A canonical SSA representation can support in-process compound loop-directive prediction.
2. Factorized heads provide a compact policy that is easier to interpret than a monolithic schedule class.
3. Asymmetric calibration can reduce compiler regressions while preserving opportunity.
4. Explicit abstention can bound risk under unseen workloads.
5. Metadata merging allows ML directives to compose with existing LLVM loop hints.
6. In-process ONNX inference incurs low compile-time overhead.
7. Hierarchical outer-loop scheduling can recover opportunities missed by an innermost-only pass.

The strongest A-tier framing is:

> **MicroIRLoopDirector-RLCD is a risk-aware compiler policy that learns not only loop directives, but also when not to issue them.**

---

# 7. Claims to Remove or Reframe

The following current repository narratives are not acceptable for a publication without repair:

- claims that a Transformer or ModernBERT was evaluated when only MLP/tabular models ran
- hardcoded speedups or confidence intervals
- synthetic ranking speedups treated as measured data
- rule baselines based on kernel names or directory paths
- held-out claims for kernels used in training
- pooled train/validation/test headline geometric means
- oracle efficiency derived from labels rather than real candidate runs
- any binary/table that cannot be regenerated from raw paired trials

The project should disclose historical audit findings in an internal reproducibility appendix, but the final paper should present only a clean, independently rerun protocol.

---

# 8. Threats to Validity

## 8.1 Leakage

Benchmark-family leakage can cause inflated generalization claims. Frozen splits must be enforced for kernels, loops, source generators, and model distillation labels.

## 8.2 Measurement Noise

Small PolyBench kernels may be dominated by timer resolution, system noise, or OS effects. The paper must use noise floors and paired trials.

## 8.3 Calibration

The factorized joint probability currently assumes independence among factor marginals. A high-product confidence does not itself establish true calibration. Future work should calibrate the complete action or use Platt/isotonic/HAC calibration on held-out measured outcomes.

## 8.4 Baseline Selection

The native LLVM baseline may change after source or pass metadata is injected. The study must distinguish vectorization, interleaving, unrolling, and reassociation effects with single-factor ablations.

## 8.5 Distribution Shift

Hardware-specific measurements do not transfer automatically across CPU microarchitectures. The model should report architecture-specific confidence and require retraining or recalibration per target.

## 8.6 Overfitting to Compiler Targets

Distillation from a compiler can reproduce static compiler bias. The final system must retain measured hardware outcomes as targets or penalties.

---

# 9. Implementation Work Needed Before Submission

## Priority 0: Scientific Correctness

- remove hardcoded performance constants
- remove synthetic values from measured result tables
- implement real IR-feature rule baseline
- ensure every shootout loads the exact published checkpoint
- enforce frozen split membership in all dataset and report scripts
- produce raw trial records for every reported benchmark

## Priority 1: Core Evaluation

- rerun 30+ paired trials for all baselines and variants
- bootstrap suite geomeans and kernel-level differences
- add held-out external suite
- add cross-architecture validation
- add compile-time and memory-overhead measurements

## Priority 2: Statistical and ML Rigor

- replace product confidence with a calibrated joint-action model
- publish reliability diagrams and ECE
- compare calibration methods
- conduct conformal or conservative risk-bounded abstention analysis
- report confidence and abstention distribution

## Priority 3: Systems Completeness

- remove hard-coded Linux/HOME/LLVM paths
- add clean-container reproducibility
- distinguish pass-plugin build time from compile-time inference
- support binary distribution or model fingerprinting
- test on LLVM and C++ versions used in the artifact

---

# 10. Related Work Positioning

The paper should compare against and clearly separate itself from:

- learned cost models
- learned loop-vectorization decisions
- learned loop unrolling
- Bayesian or Pareto compiler tuning
- auto-tuning and iterative compilation
- ML compiler pipelines that require external services
- uncertainty-aware ML and selective classification
- code-optimization language models

The key distinction is the combination of:

- structured compiler IR
- factorized action prediction
- hardware outcome calibration
- risk-aware abstention
- in-process LLVM integration

No one element alone should be presented as unprecedented. The claimed novelty is the integrated policy and the system-level safety guarantee.

---

# 11. Reviewer-Ready Framing

## What a Reviewer Will Ask

1. Did the model see any loop from the test benchmark during training or calibration?
2. Was the rule baseline real or a kernel-name shortcut?
3. Were timings paired and interleaved?
4. Is the confidence genuinely calibrated?
5. Does abstention produce exactly the original `-O3` binary?
6. Does the model improve beyond a simpler tabular or one-factor policy?
7. Is the compile-time overhead acceptable?
8. Do gains transfer across hardware?

## How to Answer

- Add source hashes and benchmark-family split hashes.
- Release raw logs and confidence records.
- Use independent `-O3`, rule, and oracle implementations.
- Add a bitwise-output correctness check.
- Provide a binary-identical abstention proof or IR/ELF diff.
- Report ablations and cross-architecture results.
- Separate compile-time inference from end-to-end build time.

---

# 12. Recommended Paper Outline

1. Introduction
2. Motivation and LLVM Loop Decision Problem
3. Canonical IR and Loop-Representation Design
4. Factorized and Calibrated Policy
5. Safe Abstention and Metadata Integration
6. Implementation
7. Experimental Setup
8. Main Results
9. Ablations
10. Risk/Coverage and Calibration
11. Cross-Architecture Generalization
12. Compile-Time and Binary-Size Overhead
13. Threats and Limitations
14. Related Work
15. Conclusion

---

# 13. Honest Publication Verdict

The current repository is **not submission-ready** as a A-tier systems or ML-for-compilers paper. It is strong enough to support a viable research prototype and an eventual publication, but the earlier measured claims must be replaced by a clean experimental run.

The most publishable immediate narrative is:

> **A systems-constrained, risk-aware loop optimization policy that combines canonical IR, factorized decisions, calibrated abstention, and in-process LLVM metadata injection.**

The publication should emphasize **regression control and reproducibility** rather than large headline speedups. That framing is more defensible, more novel, and more likely to survive reviewer scrutiny.

## Key Source Documents

- [Project final state](PROJECT_FINAL_STATE.md)
- [Repository README](README.md)
- [Scientific audit](../AUDIT.md)
