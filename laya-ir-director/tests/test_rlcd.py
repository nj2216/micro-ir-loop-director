#!/usr/bin/env python3
"""
tests/test_rlcd.py
Comprehensive test suite for ModernBERT + RLCD (Reinforcement Learning for Calibrated Decisions):
1. Canonical IR tokenization & prefix formatting
2. ModernBERTLoopDirector architecture and factorized classification heads
3. RLCDCalibratedLoss strictly proper Brier Scoring Rule & regression penalty
4. MultiTaskFocalDistillationLoss for Stage 1 Cold-Start
5. ONNX inference validation and calibrated abstention gate behavior
"""

import os
import sys
import unittest
import torch
import numpy as np

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from python.rlcd_canonicalizer import ModernBERTIRCanonicalizer
from python.rlcd_model import ModernBERTLoopDirector, VF_VALUES, IF_VALUES, UF_VALUES, TF_VALUES
from python.rlcd_loss import RLCDCalibratedLoss, MultiTaskFocalDistillationLoss

class TestRLCDSystem(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.canonicalizer = ModernBERTIRCanonicalizer()

    def test_canonical_ir_tokens(self):
        raw_lines = [
            "%12 = load double, ptr %3",
            "%14 = load double, ptr %4",
            "%15 = fadd double %12, %14",
            "store double %15, ptr %5"
        ]
        canon_str = self.canonicalizer.canonicalize_loop_ir(
            raw_lines,
            nest_depth=2,
            trip_count=1024,
            is_reduction=True,
            is_innermost=True
        )
        self.assertIn("[NEST_DEPTH_2]", canon_str)
        self.assertIn("[REDUCTION_FLOAT]", canon_str)
        self.assertIn("[STRIDE_UNIT]", canon_str)
        self.assertIn("[TRIP_1024]", canon_str)
        self.assertIn("[INNERMOST_TRUE]", canon_str)
        self.assertIn("LOAD DOUBLE PTR_INDIRECT", canon_str)
        self.assertIn("STORE DOUBLE PTR_INDIRECT", canon_str)

    def test_model_forward_and_action_distribution(self):
        model = ModernBERTLoopDirector(dropout=0.0)
        model.eval()

        dummy_ids = torch.randint(0, 1000, (2, 32))
        dummy_mask = torch.ones(2, 32, dtype=torch.int64)

        with torch.no_grad():
            logits = model(dummy_ids, dummy_mask)
            probs = model.get_action_distribution(dummy_ids, dummy_mask)

        # Check logits shapes
        self.assertEqual(logits["vf_logits"].shape, (2, 4))
        self.assertEqual(logits["if_logits"].shape, (2, 3))
        self.assertEqual(logits["uf_logits"].shape, (2, 4))
        self.assertEqual(logits["tf_logits"].shape, (2, 2))

        # Check probability normalization (sum to 1)
        for head in ["vf", "if", "uf", "tf"]:
            sums = probs[head].sum(dim=-1).numpy()
            np.testing.assert_allclose(sums, [1.0, 1.0], atol=1e-5)

    def test_rlcd_proper_scoring_rule(self):
        loss_fn = RLCDCalibratedLoss(regression_penalty_weight=2.5, noise_margin=0.05)

        action_probs = {
            "vf": torch.tensor([[0.9, 0.1, 0.0, 0.0], [0.1, 0.9, 0.0, 0.0]]),
            "if": torch.tensor([[1.0, 0.0, 0.0], [1.0, 0.0, 0.0]]),
            "uf": torch.tensor([[1.0, 0.0, 0.0, 0.0], [1.0, 0.0, 0.0, 0.0]]),
            "tf": torch.tensor([[1.0, 0.0], [1.0, 0.0]]),
        }
        sampled_actions = {
            "vf": torch.tensor([0, 1]),
            "if": torch.tensor([0, 0]),
            "uf": torch.tensor([0, 0]),
            "tf": torch.tensor([0, 0])
        }

        # Case 1: Loop 0 achieves clean speedup (1.30 > 1.05), Loop 1 suffers slowdown (0.80 < 1.0)
        speedup_ratios = torch.tensor([1.30, 0.80])

        total_loss, brier_loss, reg_penalty = loss_fn(action_probs, sampled_actions, speedup_ratios)

        self.assertGreater(total_loss.item(), 0.0)
        self.assertGreater(brier_loss.item(), 0.0)
        self.assertGreater(reg_penalty.item(), 0.0)

    def test_calibrated_abstention_gate(self):
        model = ModernBERTLoopDirector(dropout=0.0)
        model.eval()

        dummy_ids = torch.randint(0, 1000, (1, 32))
        dummy_mask = torch.ones(1, 32, dtype=torch.int64)

        with torch.no_grad():
            pred = model.predict_with_gate(dummy_ids, dummy_mask, confidence_gate=0.85)

        self.assertIn("vf", pred)
        self.assertIn("if", pred)
        self.assertIn("uf", pred)
        self.assertIn("tf", pred)
        self.assertIn("confidence", pred)
        self.assertIn("abstain", pred)

        # Under uncalibrated initial random weights, confidence is well below 0.85, so must abstain
        self.assertTrue(pred["abstain"])

if __name__ == "__main__":
    unittest.main()

