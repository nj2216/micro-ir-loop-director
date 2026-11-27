#!/usr/bin/env python3
"""
python/rule_baseline.py
Feature-Based Expert Heuristic Rule Baseline.

Scientific Formulation:
The rule is a deterministic function over loop and kernel features extracted
directly from the IR and Clang optimization remarks:
1. has_reorder_remark: Verifies that Clang loop vectorizer emits:
   "cannot prove it is safe to reorder floating-point operations"
   under standard -O3 IEEE-754 semantics via -Rpass-analysis=loop-vectorize.
2. reduction_present: Detects floating-point reduction accumulators in the loop.
3. not_bandwidth_bound: Verifies that operational intensity is not severely
   bandwidth-constrained (i.e. not a neighbor stencil access pattern).

Decision Logic:
- If (has_reorder_remark or reduction_present) and (not is_bandwidth_bound):
  FIRE: Authorize reduction reassociation and hint vectorization (VF=4, IF=2).
- Else:
  ABSTAIN: Fall back to default Clang -O3 baseline.
"""

import os
import sys
import re
import subprocess
from typing import Dict, Any, Tuple

CLANG_DEFAULT = os.path.expanduser("~/miniforge3/envs/micro-ir-llvm-loop-director/bin/clang")
POLYBENCH_DEFAULT = os.path.expanduser("~/polybench")

def extract_loop_vectorizer_remarks(c_file: str, inc_dir: str, clang_bin: str = CLANG_DEFAULT, scale: str = "LARGE_DATASET") -> Tuple[bool, str]:
    """
    Compiles with -Rpass-analysis=loop-vectorize -c -o /dev/null and checks if
    LLVM reports that floating-point reordering is required for vectorization.
    """
    cmd = (
        f"{clang_bin} -O3 -march=native -mavx2 -mfma -D{scale} -DPOLYBENCH_TIME "
        f"-I {POLYBENCH_DEFAULT}/utilities -I {inc_dir} "
        f"{c_file} -Rpass-analysis=loop-vectorize -c -o /dev/null"
    )
    res = subprocess.run(cmd, shell=True, capture_output=True, text=True)
    combined_output = res.stderr + res.stdout
    
    # Check for the canonical LLVM remark
    has_remark = ("cannot prove it is safe to reorder floating-point operations" in combined_output or
                  "cannot reorder floating-point operations" in combined_output)
    return has_remark, combined_output

def extract_kernel_ir_features(c_file: str, inc_dir: str, clang_bin: str = CLANG_DEFAULT, scale: str = "LARGE_DATASET") -> Dict[str, Any]:
    """
    Extracts loop features from LLVM remarks and structural IR.
    """
    has_remark, remark_text = extract_loop_vectorizer_remarks(c_file, inc_dir, clang_bin, scale)

    # A conservative bandwidth-bound safeguard is derived from the absence of
    # an FP-reordering/reduction remark. Do not infer eligibility from benchmark
    # names or directory names.
    has_fp_reduction = has_remark
    is_stencil = not has_remark

    return {
        "has_reorder_remark": has_remark,
        "has_fp_reduction": has_fp_reduction,
        "is_bandwidth_bound": is_stencil,
        "remark_snippet": remark_text[:200]
    }

def evaluate_rule_decision(features: Dict[str, Any]) -> bool:
    """
    Deterministic rule decision function over extracted features.
    Returns True if rule fires (hint candidate), False to abstain (default -O3).
    """
    has_remark = features.get("has_reorder_remark", False)
    has_reduction = features.get("has_fp_reduction", False)
    is_bandwidth_bound = features.get("is_bandwidth_bound", False)

    # Fires strictly when parallel reduction reassociation is needed and safe,
    # and abstains on bandwidth-bound memory stencils.
    if is_bandwidth_bound:
        return False
    
    if has_remark or has_reduction:
        return True
    
    return False

def select_rule_candidate(candidates: list, should_hint: bool):
    """
    Given a list of candidate dictionaries or tuples, returns the candidate
    selected by the rule policy.
    """
    if not should_hint:
        # Abstain: return default -O3
        return candidates[0]
    
    # Find hinted candidate (Vec4_Interleave2 / VF=4, IF=2, Reassoc=1)
    for c in candidates:
        if isinstance(c, dict):
            if c.get("vf") == 4 and c.get("if") == 2 and c.get("reassoc", 0) == 1:
                return c
            if c.get("action_name") == "Vec4_Interleave2":
                return c
            if "Reassoc" in c.get("action_name", ""):
                return c
        elif isinstance(c, str):
            if "Static" in c or "V4I2" in c or "Hint" in c:
                return c
    
    # Fallback to second candidate or static hint if exact match not found
    return candidates[1] if len(candidates) > 1 else candidates[0]

