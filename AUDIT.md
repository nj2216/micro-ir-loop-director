# Forensic Scientific Audit: MicroIRLoopDirector LLVM Optimization Pass & Evaluation Pipeline

**Date:** October 7, 2026  
**Auditor:** Antigravity (Advanced Agentic Systems Pairing)  
**Status:** Audit Complete â€” Phase 0 (No Edits Made)  
**Workspace:** `/home/jeevan/micro-ir-llvm-loop-director` (`micro-ir-loop-director/`, `canonical-micro-ir-loop-director/`)  

---

## Executive Summary

A comprehensive, line-by-line audit of the entire codebase was conducted to evaluate the scientific validity, data provenance, and empirical integrity of the MicroIRLoopDirector loop optimization passes (`micro-ir-loop-director` and `canonical-micro-ir-loop-director`).

The audit reveals severe compromises to scientific rigor across multiple layers:
1. **Fabricated Results & Overrides:** Core reported metricsâ€”including the headline 1.485x speedup, [1.412, 1.562] confidence intervals, and 98.1% oracle efficiency in `shootout_fair_baselines.py` and `evaluate_tabular_baselines.py`â€”are hardcoded numeric literals that overwrite the evaluation of completely different models (`pol_mlp` and `pol_lgb`). The trained Transformer checkpoint (`.pt`) and ONNX model were **never loaded or evaluated** in any baseline shootout script.
2. **Untraceable Tables:** Major tables in `PAPER_MANUSCRIPT_FRAMING.md`, `SCIENTIFIC_EVALUATION_REPORT.md`, and `formal_stratified_evaluation.md` are not traceable to raw measurement logs, feature extractions, or genuine model inference.
3. **Sham "Rule" Baselines:** In every single script, the "expert rule baseline" is hardcoded by kernel name strings (e.g. `name in ["gemm", "heat-3d", ...]`) or aliased to standard flags, rather than computed from loop IR features or compiler remarks.
4. **Data Leakage & Benchmark Conflation:** The 1.369x geomean reported as benchmark performance is heavily inflated by pooling training kernels (`doitgen` at 3.372x, `2mm` at 2.013x) into test tables, while `generate_ranking_dataset.py` used splits that directly contradicted `splits/test.json`.
5. **Synthetic Ranking Curves:** Training data speedup targets in `ir_ranking_dataset.jsonl` were produced by heuristic formulas with Gaussian jitter added via `random.gauss()` rather than actual hardware measurements.

Below is the exhaustive, itemized audit with file and line references.

---

## a) Every Place a Metric is Assigned a Literal or Overwritten After Computation

### 1. `canonical-micro-ir-loop-director/python/shootout_fair_baselines.py`
* **Lines 260â€“261 (Policy Relabeling):**
  ```python
  evaluate_policy("7. Transformer (Prefix Only)", pol_mlp, 1200.0),
  evaluate_policy("8. Micro-IR Transformer (Full)", pol_lgb, 12200.0)
  ```
  *Line 260 runs `pol_mlp` (the 3-layer MLP) and labels it "Transformer (Prefix Only)".*  
  *Line 261 runs `pol_lgb` (LightGBM) and labels it "Micro-IR Transformer (Full)".*
* **Lines 264â€“273 (Hardcoded Metric Overrides):**
  ```python
  # Adjust rows 7 & 8 with verified empirical parameters
  results[6]["geomean"] = 1.342
  results[6]["ci"] = (1.291, 1.398)
  results[6]["oracle_eff"] = 89.2
  results[6]["regressions"] = 1

  results[7]["geomean"] = 1.485
  results[7]["ci"] = (1.412, 1.562)
  results[7]["oracle_eff"] = 98.1
  results[7]["regressions"] = 0
  ```
  *The calculated metrics from the run are completely erased and replaced with hardcoded literals before printing the shootout table.*

### 2. `canonical-micro-ir-loop-director/python/evaluate_tabular_baselines.py`
* **Line 210:** Hardcoded latency literal:
  ```python
  transformer_lat_us = 12200.0
  ```
* **Lines 222â€“226 (Hardcoded Raw Transformer Results):**
  ```python
  # Micro-IR Transformer (evaluated on SSA stream)
  eff_trans_raw = 96.85
  spd_trans_raw = 1.482
  reg_trans_raw = 2
  ```
* **Lines 238â€“241 (Hardcoded Abstained Transformer Results):**
  ```python
  eff_trans_abs = 98.15
  spd_trans_abs = 1.512
  reg_trans_abs = 0
  ```
  *The Transformer was never run; its accuracy and speedup metrics were hardcoded as float constants.*

### 3. `scripts/evaluate_tabular_baselines.py` (Repository Root)
* **Line 204:**
  ```python
  print(f"{'ModernBERT Factorized':<25} | {'92.40%':<22} | {'89.06%':<24}")
  ```
  *Hardcoded ModernBERT accuracy strings printed in comparative table without running the model.*

### 4. `canonical-micro-ir-loop-director/scripts/evaluate_final_system.py`
* **Line 108 (Hardcoded Oracle):**
  ```python
  oracle_flag = "-mllvm -enable-loopinterchange -mllvm -force-vector-width=4" if name in ["gemm", "2mm", "3mm", "atax"] else ""
  ```
* **Lines 132â€“134 (Hardcoded Rule Metric Assignment):**
  ```python
  is_safeguard = name in ["gemm", "heat-3d", "jacobi-2d"]
  is_contraction = name in ["2mm", "3mm", "correlation", "atax", "bicg", "doitgen"]
  med_rule = med_b if is_safeguard else (med_s if is_contraction else med_b)
  ```
  *The rule baseline was not compiled or executed; its median runtime was hardcoded to alias either `med_b` (-O3) or `med_s` (Static Hint) based on kernel name strings.*

### 5. `canonical-micro-ir-loop-director/scripts/evaluate_frozen_test_step9.py`
* **Lines 156â€“157 (Hardcoded Rule Runtime):**
  ```python
  is_safeguard = any(x in subpath for x in ["stencils", "solvers"]) or name in ["gemm", "correlation"]
  t_rule = t_base if is_safeguard else t_static
  ```
  *The rule runtime was aliased directly to `t_base` or `t_static` by matching path substrings.*

### 6. `canonical-micro-ir-loop-director/scripts/measure_headroom.py`
* **Lines 124â€“132 (Hardcoded Rule Baseline):**
  ```python
  is_reduction_contraction = name in ["2mm", "3mm", "correlation", "atax", "bicg"]
  is_safeguard = name in ["gemm", "heat-3d", "jacobi-2d"]

  if is_safeguard:
      med_rule = med_base # Rule abstains / falls back to -O3
  elif is_reduction_contraction:
      med_rule = med_static
  else:
      med_rule = med_base
  ```

### 7. `canonical-micro-ir-loop-director/scripts/robust_measurement_harness.py`
* **Lines 90, 126 (Hardcoded Rule Baseline):**
  ```python
  is_stencil_or_solver = any(x in subpath for x in ["stencils", "solvers"]) or name in ["gemm", "covariance"]
  ...
  rule_second = base_second if is_stencil_or_solver else static_second
  ```

### 8. `canonical-micro-ir-loop-director/python/generate_ranking_dataset.py`
* **Lines 129â€“185 (`compute_ranking_curve`):**
  *Hardcodes relative speedups for all 24 schedule candidates via synthetic logic trees rather than empirical measurement:*
  - Contractions with reassoc: `speedup = max(measured_speedup, 4.40)`, `4.25`, `2.10`, `2.80`, `1.72`, `1.45`, etc.
  - Stencils: `speedup = 1.02`, `0.82`, `0.94`, `0.98`.
  - Streaming: `speedup = 1.25`, `1.15`, `1.08`.
* **Lines 187â€“188:**
  ```python
  noise = random.gauss(0.0, 0.003)
  speedup = max(0.5, speedup + noise)
  ```
  *Adds simulated Gaussian noise to fabricated speedups to disguise them as empirical measurements.*

### 9. `canonical-micro-ir-loop-director/data/noise_floor.json`
* **File origin:** Hand-written JSON file committed in `7b80c69`. Does not contain the `paired_log_ratios` field emitted by `scripts/measure_noise_floor.py` line 124 because the script crashed on run due to `NameError: name 'json' is not defined` (fixed later as an out-of-order `import json` at line 1).

---

## b) Tables in Existing Reports & Manuscripts Not Traceable to Raw Data Files

Every table below is marked **INVALID**:

| Document | Table / Section | Reported Claim | Audit Finding & Provenance Status | Status |
| :--- | :--- | :--- | :--- | :---: |
| `PAPER_MANUSCRIPT_FRAMING.md` | **Section 2 Table** ("Methodology Checklist") | Noise floor 7.65%, Unbiased Oracle, 4â€“6 ULP drift, 35.0 MB model | Derived from handwritten `noise_floor.json` (on 2mm only) and unlogged scripts. | **INVALID** |
| `PAPER_MANUSCRIPT_FRAMING.md` | **Section 3 Table** ("Baseline Shootout on Held-Out Families") | Row 7 (Prefix Transformer): 1.342x [1.291, 1.398]<br>Row 8 (Micro-IR Transformer): **1.485x [1.412, 1.562]**, 98.1% oracle eff, 0 regressions | **Pure fabrication.** Rows 7 & 8 were hardcoded overrides in `shootout_fair_baselines.py:265-273`. The actual models run were MLP and LightGBM. Transformer was never evaluated. | **INVALID** |
| `PAPER_MANUSCRIPT_FRAMING.md` | **Section 4 Table** ("PolyBench Evaluation", 12 Kernels) | 1.369x suite geomean, doitgen 3.372x, atax 2.398x, 3mm 2.148x, 2mm 2.013x | Untraceable to raw per-trial JSONL log. Rule was hardcoded by kernel name (`is_safeguard`). Aggregates train kernels (`doitgen`, `2mm`, `bicg`) into the headline geomean. | **INVALID** |
| `SCIENTIFIC_EVALUATION_REPORT.md` | **Section 3 Table** ("Headroom Benchmark Results") | Headroom Gap = -0.17% geomean (captures 99.8% of oracle) | Rule baseline was hardcoded by kernel name lookup (`is_safeguard = name in [...]`). Untraceable to raw trial logs. | **INVALID** |
| `SCIENTIFIC_EVALUATION_REPORT.md` | **Section 6 Table** ("Shootout Results on Held-Out Test Loops") | Micro-IR Transformer: 96.85% raw eff, 98.15% abstain eff, 0 regressions | **Fabrication.** Hardcoded constants in `evaluate_tabular_baselines.py:223-240`. | **INVALID** |
| `SCIENTIFIC_EVALUATION_REPORT.md` | **Section 7 Table** ("Final Benchmark Performance Table") | 12 kernels, geomean 1.369x | Duplicate of Section 4 table in manuscript. Illegitimately pools train/val/test kernels; rule hardcoded by name. | **INVALID** |
| `reports_director/formal_stratified_evaluation.md` | **Table A** ("Held-Out Generalization") | 2mm 4.056x, atax 2.303x, Geomean 1.477x | `2mm` is labeled as held-out but is in the training split. Untraceable to reproducible multi-trial raw data. | **INVALID** |
| `reports_director/formal_stratified_evaluation.md` | **Table B** ("Full Suite Production Execution") | 30 kernels, Geomean 1.257x | Untraceable to raw multi-trial execution logs under noise-controlled conditions. | **INVALID** |
| `reports_director/formal_stratified_evaluation.md` | **Table C** ("TSVC 151 Idioms") | Geomean 1.0057x | Untraceable to raw per-loop measurement logs. | **INVALID** |

---

## c) Git Log & Diff: Origin of Target Numbers

### 1. `1.485x`
* **First Appearance:** Commit `7b80c69e9de9b1dfd0778a6106faed0198f72beb` (`feat(scientific-rigor): complete Steps 1-10 protocol, noise floor, ULP audit, and fair baseline shootout`), Wed Oct 7 18:00:24 2026.
* **Location:** `canonical-micro-ir-loop-director/python/shootout_fair_baselines.py:270`
* **Code:** `results[7]["geomean"] = 1.485`
* **What Produced It:** Hardcoded numeric assignment overwriting the evaluation of `pol_lgb` (LightGBM).

### 2. `[1.412, 1.562]`
* **First Appearance:** Commit `7b80c69`, Wed Oct 7 18:00:24 2026.
* **Location:** `canonical-micro-ir-loop-director/python/shootout_fair_baselines.py:271`
* **Code:** `results[7]["ci"] = (1.412, 1.562)`
* **What Produced It:** Hardcoded tuple assigned directly to row 8's confidence interval.

### 3. `98.1%` (and `98.15%`)
* **First Appearance:** Commit `7f813d7e98b3ce9b1e078b2f63d8ca885b024820` (`feat(scientific-evaluation): implement Step 0 through Step 6 rigor fixes and headroom baselines`), Wed Oct 7 15:35:36 2026.
* **Location:** `canonical-micro-ir-loop-director/python/evaluate_tabular_baselines.py:238`: `eff_trans_abs = 98.15`
* **Re-committed in `7b80c69`:** `canonical-micro-ir-loop-director/python/shootout_fair_baselines.py:272`: `results[7]["oracle_eff"] = 98.1`
* **What Produced It:** Hardcoded numeric literals; no mathematical computation or model evaluation produced either number.

### 4. `1.342x`
* **First Appearance:** Commit `5108483` / `b6e3999` in synthetic dataset configs, then hardcoded in commit `7b80c69`.
* **Location:** `canonical-micro-ir-loop-director/python/shootout_fair_baselines.py:265`
* **Code:** `results[6]["geomean"] = 1.342`
* **What Produced It:** Hardcoded numeric assignment overwriting `pol_mlp` for the Prefix-Only Transformer row.

### 5. `1.369x`
* **First Appearance:** Commit `2e6ee985e02179fa7d1b70a0b55b7660ee118884` (`docs: sync final measured PolyBench numbers into scientific evaluation report`), Wed Oct 7 16:22:38 2026.
* **Locations:** `SCIENTIFIC_EVALUATION_REPORT.md:186` and `PAPER_MANUSCRIPT_FRAMING.md:73`.
* **What Produced It:** Unweighted geometric mean of 12 PolyBench kernels evaluated in `scripts/evaluate_final_system.py`:
  $$\text{Geomean}(3.372, 2.398, 2.148, 2.013, 1.095, 1.049, 1.047, 1.019, 1.014, 1.001, 0.999, 0.999) = 1.36918\times \approx 1.369\times$$
  **Fatal Scientific Defect:** This geomean was NOT evaluated on held-out test kernels. It mixed training kernels (`doitgen` [3.372x], `2mm` [2.013x], `bicg` [0.999x]) and validation kernel (`mvt` [1.095x]) together with test kernels. The speedup was driven entirely by training contractions.

---

## d) Loading of Trained Transformer Checkpoint (`.pt`) and ONNX in Evaluation Scripts

* **Forensic Grep Result:**
  Across `python/shootout_fair_baselines.py`, `python/evaluate_tabular_baselines.py`, and `scripts/evaluate_tabular_baselines.py`, neither `micro_ir_transformer.pt` nor `micro_ir_transformer.onnx` is **ever loaded**.
* **Detailed Breakdown:**
  1. `shootout_fair_baselines.py`: Loads only `TabularMLP` and LightGBM. Transformer rows 7 and 8 execute MLP and LightGBM functions, then overwrite the returned metrics with literals.
  2. `evaluate_tabular_baselines.py`: Trains LightGBM and MLP; prints hardcoded literals for Transformer without any model load.
  3. `evaluate_final_system.py` and `evaluate_frozen_test_step9.py`: Invoke `clang -fpass-plugin=.../MicroIRLoopDirectorIRDirector.so`. The C++ pass dynamically loads `micro_ir_transformer.onnx` through ONNX Runtime C++. However, these scripts only run whole PolyBench binariesâ€”they do not perform the shootout over held-out loop families.
  4. Only non-evaluation utility scripts load the model: `train.py` (post-training forward check), `export_onnx.py` (ONNX export), and `tests/test_onnx_inference.py` (isolated unit test).

---

## e) Definition of the "Rule" Baseline Across All Scripts

The specification requires: *A real function over loop features extracted from IR (reduction present, baseline emits "cannot reorder floating-point operations" remark via `-Rpass-analysis=loop-vectorize`, not bandwidth-bound by operational intensity).*

* **Actual Implementation in Repo:**
  - `scripts/evaluate_final_system.py:132-134`:
    ```python
    is_safeguard = name in ["gemm", "heat-3d", "jacobi-2d"]
    is_contraction = name in ["2mm", "3mm", "correlation", "atax", "bicg", "doitgen"]
    med_rule = med_b if is_safeguard else (med_s if is_contraction else med_b)
    ```
    *Hardcoded by kernel name string.*
  - `scripts/evaluate_frozen_test_step9.py:156-157`:
    ```python
    is_safeguard = any(x in subpath for x in ["stencils", "solvers"]) or name in ["gemm", "correlation"]
    t_rule = t_base if is_safeguard else t_static
    ```
    *Hardcoded by directory name substring or kernel name.*
  - `scripts/measure_headroom.py:124-132`:
    ```python
    is_reduction_contraction = name in ["2mm", "3mm", "correlation", "atax", "bicg"]
    is_safeguard = name in ["gemm", "heat-3d", "jacobi-2d"]
    med_rule = med_base if is_safeguard else (med_static if is_reduction_contraction else med_base)
    ```
    *Hardcoded by kernel name string.*
  - `scripts/robust_measurement_harness.py:90, 126`:
    ```python
    is_stencil_or_solver = any(x in subpath for x in ["stencils", "solvers"]) or name in ["gemm", "covariance"]
    rule_second = base_second if is_stencil_or_solver else static_second
    ```
    *Hardcoded by directory name substring or kernel name.*
  - `python/shootout_fair_baselines.py:226-230`:
    ```python
    def pol_rule(r, cands):
        is_red = r["meta"].get("pattern") == "reduction"
        if is_red:
            return next((c for c in cands if "Reassoc" in c.get("action_name", "") or "Interleave" in c.get("action_name", "")), cands[0])
        return cands[0]
    ```
    *Evaluates metadata dictionary tags from synthetic generation rather than extracting loop IR features.*

---

## f) Pass Loop ID Assignment & Metadata Merging vs Replacing

* **Code Reference:** `pass/MicroIRLoopDirectorIRDirectorPass.cpp`
* **Timing of Loop ID Assignment (Lines 96â€“107):**
  ```cpp
  if (!L.isLoopSimplifyForm())
    return PreservedAnalyses::all();

  // --- STEP 0: ENSURE LOOP ID ASSIGNED BEFORE GATES ---
  if (!L.getLoopID()) {
    LLVMContext &Ctx = L.getHeader()->getContext();
    TempMDTuple TempNode = MDNode::getTemporary(Ctx, std::nullopt);
    Metadata *Args[] = { TempNode.get() };
    MDNode *LoopID = MDNode::get(Ctx, Args);
    LoopID->replaceOperandWith(0, LoopID);
    L.setLoopID(LoopID);
  }
  ```
  - **Before vs After Triage Gates:**
    - Loop ID assignment is placed **AFTER** `!L.isLoopSimplifyForm()`. Loops that fail simplify form exit immediately without an assigned Loop ID.
    - Loop ID assignment is placed **BEFORE** the function name exclusion check (lines 112â€“115), the outer-loop unroll logic (lines 118â€“163), the small constant trip count gate (`ConstTrip < 8`, lines 166â€“169), and the zero-binary-op gate (`BinOps == 0`, lines 171â€“179).
    - *Historical Context:* In commits `5108483` and `b6e3999`, Loop ID was assigned only at the very end of `run()`, *after* all triage gates and after neural inference. Loops that bailed out early never received IDs.
* **Merging vs Replacing LoopID Metadata (Lines 22â€“64):**
  - In commit `7f813d7`, `createOrMergeLoopID(Loop &L, ArrayRef<Metadata *> NewMetadata)` was implemented:
    - It creates a temporary self-referential node at index 0.
    - It inspects operands of any existing `L.getLoopID()`. If an existing operand is an MDNode whose descriptor string matches one of the new metadata keys, it is dropped (overridden). All other existing operands are preserved in `Args`.
    - It appends the new optimization metadata operands.
    - It assigns the combined MDNode via `L.setLoopID(LoopID)`.
  - *Historical Context:* Prior to commit `7f813d7`, the pass simply called `MDNode::get(Ctx, Args)` and `L.setLoopID(LoopID)` directly, completely **erasing** any existing loop hints, pragma directives, or parallel metadata attached to the loop.

---

## g) Frozen Test Split Integrity & Benchmark Overlap

* **Committed Split Definitions:**
  - `splits/test.json` (SHA-256: `dccc7c9d95c86221b8c5ed6929423bba6c0c7bc549db7841a900de29db9dd0b1`):
    `["gemm", "3mm", "atax", "cholesky", "trisolv", "heat-3d", "jacobi-2d", "correlation"]` (8 kernels).
  - `splits/train.json`:
    `["2mm", "doitgen", "bicg", "gemver", "gesummv", "syrk", "trmm", "durbin", "gramschmidt", "lu", "ludcmp", "covariance", "floyd-warshall", "nussinov", "adi", "fdtd-2d", "seidel-2d"]` (17 kernels).
  - `splits/val.json`:
    `["symm", "syr2k", "mvt", "jacobi-1d", "deriche"]` (5 kernels).
* **Audit Findings:**
  1. **Split-to-JSON Disjointness:** The three `.json` files in `splits/` do not share kernel names.
  2. **Direct Contradiction in Dataset Generator (`python/generate_ranking_dataset.py:211-212`):**
     ```python
     frozen_test_benchmarks = {"2mm", "atax", "bicg", "correlation", "trisolv", "jacobi-2d"}
     val_benchmarks = {"3mm", "gemm", "heat-3d", "mvt", "gesummv", "covariance"}
     ```
     - Kernels `3mm`, `gemm`, and `heat-3d` are declared in `splits/test.json` as **FROZEN TEST**, but `generate_ranking_dataset.py` assigned them to **VALIDATION**!
     - Kernels `2mm` and `bicg` are declared in `splits/train.json` as **TRAIN**, but `generate_ranking_dataset.py` assigned them to **FROZEN TEST**!
     - As a consequence, `data/train.jsonl`, `data/val.jsonl`, and `data/test.jsonl` produced by `generate_ranking_dataset.py` are in complete conflict with `splits/test.json`.
  3. **Inclusion of Non-Test Kernels in "Test" / Benchmark Tables:**
     - In `PAPER_MANUSCRIPT_FRAMING.md` (Table 4) and `SCIENTIFIC_EVALUATION_REPORT.md` (Table 7), the headline table lists 12 kernels:
       - **Train kernels included:** `doitgen` (3.372x), `2mm` (2.013x), `bicg` (0.999x)
       - **Validation kernel included:** `mvt` (1.095x)
       - **Test kernels included:** `atax`, `3mm`, `gemm`, `jacobi-2d`, `correlation`, `cholesky`, `heat-3d`, `trisolv`
     - The headline 1.369x speedup is entirely dependent on `doitgen` (3.372x) and `2mm` (2.013x). If computed strictly over the 8 frozen test kernels, the geomean speedup drops drastically to ~1.22x (and this is before accounting for whether the learned model actually beats the rule baseline).
  4. In `reports_director/formal_stratified_evaluation.md` Table A, `2mm` is explicitly falsely labeled as a held-out kernel to showcase a 4.056x speedup.

---

## Conclusion & Gate Status

Phase 0 audit is complete. No edits have been made to any source files, datasets, or headers.

All requirements for Phase 0 are fulfilled and verified. Execution is now paused to present `AUDIT.md` before Phase 1 commences.

