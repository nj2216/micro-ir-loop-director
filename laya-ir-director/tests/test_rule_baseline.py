#!/usr/bin/env python3
"""
tests/test_rule_baseline.py
Unit test verifying that the feature-based rule baseline correctly fires on
reduction contractions (2mm, atax) and abstains on stencils (jacobi-2d, heat-3d).
"""

import os
import sys
import unittest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
sys.path.insert(0, os.path.join(PROJECT_ROOT, "python"))

from rule_baseline import (
    extract_kernel_ir_features,
    evaluate_rule_decision,
    select_rule_candidate
)

POLYBENCH_BASE = os.path.expanduser("~/polybench")

class TestRuleBaseline(unittest.TestCase):
    def test_rule_on_2mm(self):
        """Rule must fire on 2mm (reduction contraction)."""
        c_file = os.path.join(POLYBENCH_BASE, "linear-algebra/kernels/2mm/2mm.c")
        inc_dir = os.path.join(POLYBENCH_BASE, "linear-algebra/kernels/2mm")
        feats = extract_kernel_ir_features(c_file, inc_dir)
        
        self.assertTrue(feats["has_reorder_remark"], "2mm must emit reorder floating-point operations remark")
        self.assertFalse(feats["is_bandwidth_bound"], "2mm is compute contraction, not bandwidth bound")
        
        decision = evaluate_rule_decision(feats)
        self.assertTrue(decision, "Rule baseline must FIRE on 2mm")

    def test_rule_on_atax(self):
        """Rule must fire on atax (matrix-vector reduction)."""
        c_file = os.path.join(POLYBENCH_BASE, "linear-algebra/kernels/atax/atax.c")
        inc_dir = os.path.join(POLYBENCH_BASE, "linear-algebra/kernels/atax")
        feats = extract_kernel_ir_features(c_file, inc_dir)
        
        self.assertTrue(feats["has_reorder_remark"], "atax must emit reorder floating-point operations remark")
        self.assertFalse(feats["is_bandwidth_bound"], "atax is not bandwidth bound")
        
        decision = evaluate_rule_decision(feats)
        self.assertTrue(decision, "Rule baseline must FIRE on atax")

    def test_rule_on_jacobi_2d(self):
        """Rule must abstain on jacobi-2d (memory stencil)."""
        c_file = os.path.join(POLYBENCH_BASE, "stencils/jacobi-2d/jacobi-2d.c")
        inc_dir = os.path.join(POLYBENCH_BASE, "stencils/jacobi-2d")
        feats = extract_kernel_ir_features(c_file, inc_dir)
        
        self.assertFalse(feats["has_reorder_remark"], "jacobi-2d must NOT emit FP reorder remark")
        self.assertTrue(feats["is_bandwidth_bound"], "jacobi-2d must be classified as bandwidth bound")
        
        decision = evaluate_rule_decision(feats)
        self.assertFalse(decision, "Rule baseline must ABSTAIN on jacobi-2d")

    def test_rule_on_heat_3d(self):
        """Rule must abstain on heat-3d (3D memory stencil)."""
        c_file = os.path.join(POLYBENCH_BASE, "stencils/heat-3d/heat-3d.c")
        inc_dir = os.path.join(POLYBENCH_BASE, "stencils/heat-3d")
        feats = extract_kernel_ir_features(c_file, inc_dir)
        
        self.assertFalse(feats["has_reorder_remark"], "heat-3d must NOT emit FP reorder remark")
        self.assertTrue(feats["is_bandwidth_bound"], "heat-3d must be classified as bandwidth bound")
        
        decision = evaluate_rule_decision(feats)
        self.assertFalse(decision, "Rule baseline must ABSTAIN on heat-3d")

    def test_candidate_selection(self):
        """Verify candidate object selection based on decision."""
        cands = [
            {"name": "O3", "vf": 1, "if": 1, "reassoc": 0},
            {"name": "Static", "vf": 4, "if": 2, "reassoc": 1}
        ]
        chosen_fire = select_rule_candidate(cands, should_hint=True)
        self.assertEqual(chosen_fire["name"], "Static")
        
        chosen_abstain = select_rule_candidate(cands, should_hint=False)
        self.assertEqual(chosen_abstain["name"], "O3")

if __name__ == "__main__":
    unittest.main()

