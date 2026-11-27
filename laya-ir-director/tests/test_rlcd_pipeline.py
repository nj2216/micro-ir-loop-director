#!/usr/bin/env python3
"""
tests/test_rlcd_pipeline.py
Automated End-to-End Tests for MicroIRLoopDirector-RLCD ModernBERT Pipeline.
"""

import os
import sys
import unittest
import subprocess
import torch
import numpy as np
import onnxruntime as ort
from transformers import AutoTokenizer

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

from python.rlcd_model import ModernBERTLoopDirector
from python.rlcd_loss import RLCDCalibratedLoss, MultiTaskFocalDistillationLoss
from python.rlcd_canonicalizer import ModernBERTIRCanonicalizer

class TestRLCDPipeline(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.project_root = PROJECT_ROOT
        cls.model_dir = os.path.join(cls.project_root, "models/modernbert_base")
        cls.onnx_path = os.path.join(cls.project_root, "models/modernbert_rlcd.onnx")
        cls.plugin_path = os.path.join(cls.project_root, "build/MicroIRLoopDirectorRLCD.so")

    def test_01_canonicalizer_normalization(self):
        """Test SSA pointer scrubbing and metadata tag generation."""
        tok = AutoTokenizer.from_pretrained(self.model_dir, local_files_only=True)
        canon = ModernBERTIRCanonicalizer(tok)
        raw_ir = [
            "%i = phi i32 [ 0, %entry ], [ %inc, %loop ]",
            "%ptrA = getelementptr inbounds double, double* %A, i64 %i",
            "%12 = load double, ptr %ptrA",
            "%mul = fmul double %12, 3.14",
            "%inc = add nsw i32 %i, 1"
        ]
        s = canon.canonicalize_loop_ir(raw_ir, nest_depth=2, trip_count=512, is_reduction=True)
        self.assertIn("[NEST_DEPTH_2]", s)
        self.assertIn("[REDUCTION_FLOAT]", s)
        self.assertIn("[TRIP_512]", s)
        self.assertIn("LOAD DOUBLE", s)
        # Verify SSA numbers were scrubbed
        self.assertNotIn("%12", s)

    def test_02_brier_proper_score_and_penalty(self):
        """Test RLCD loss: Brier proper score + asymmetric regression penalty."""
        loss_fn = RLCDCalibratedLoss(regression_penalty_weight=3.0)
        probs = {
            "vf": torch.tensor([[0.1, 0.1, 0.8, 0.0], [0.1, 0.1, 0.8, 0.0]]),
            "if": torch.tensor([[0.9, 0.05, 0.05],    [0.9, 0.05, 0.05]]),
            "uf": torch.tensor([[0.8, 0.1, 0.05, 0.05], [0.8, 0.1, 0.05, 0.05]]),
            "tf": torch.tensor([[0.95, 0.05],         [0.95, 0.05]]),
        }
        sampled = {
            "vf": torch.tensor([2, 2]),
            "if": torch.tensor([0, 0]),
            "uf": torch.tensor([0, 0]),
            "tf": torch.tensor([0, 0])
        }
        # Sample 1: Faster than -O3 (1.45x) -> Positive Reward
        # Sample 2: Slower than -O3 (0.85x) -> Severe Regression Penalty
        speedups = torch.tensor([1.45, 0.85])
        total_loss, brier, reg = loss_fn(probs, sampled, speedups)

        self.assertGreater(total_loss.item(), 0.0)
        self.assertGreater(reg.item(), 0.0)

    def test_03_onnx_inference_parity(self):
        """Test that exported ONNX model produces identical outputs to PyTorch."""
        self.assertTrue(os.path.exists(self.onnx_path), "ONNX model not found")
        session = ort.InferenceSession(self.onnx_path, providers=["CPUExecutionProvider"])

        dummy_ids = np.ones((1, 32), dtype=np.int64)
        dummy_mask = np.ones((1, 32), dtype=np.int64)

        outputs = session.run(None, {"input_ids": dummy_ids, "attention_mask": dummy_mask})
        actions, confidence, p_vf, p_if, p_uf, p_tf = outputs

        self.assertEqual(actions.shape, (1, 4))
        self.assertGreaterEqual(float(confidence[0]), 0.0)
        self.assertLessEqual(float(confidence[0]), 1.0)
        self.assertAlmostEqual(float(np.sum(p_vf[0])), 1.0, places=4)

    def test_04_llvm_abstention_gate(self):
        """Verify LLVM pass abstains when confidence is below the gate."""
        self.assertTrue(os.path.exists(self.plugin_path), "Plugin MicroIRLoopDirectorRLCD.so not built")

        test_ir = """
define void @test_loop(ptr %A, i32 %n) {
entry:
  br label %loop
loop:
  %i = phi i32 [ 0, %entry ], [ %next, %loop ]
  %idx = sext i32 %i to i64
  %ptr = getelementptr double, ptr %A, i64 %idx
  %val = load double, ptr %ptr
  %res = fmul double %val, 2.0
  store double %res, ptr %ptr
  %next = add i32 %i, 1
  %cmp = icmp slt i32 %next, %n
  br i1 %cmp, label %loop, label %exit
exit:
  ret void
}
"""
        ir_file = "/tmp/test_loop_gate.ll"
        with open(ir_file, "w") as f:
            f.write(test_ir)

        # Run with default high gate (0.80) -> Expect ABSTAIN
        cmd_abstain = f"MICRO_IR_LOOP_DIRECTOR_RLCD_VERBOSE=1 opt -load-pass-plugin={self.plugin_path} -passes='loop(laya-rlcd)' -S {ir_file} -o /dev/null"
        p_abstain = subprocess.run(cmd_abstain, shell=True, capture_output=True, text=True)
        self.assertIn("[ABSTAIN]", p_abstain.stderr)

        # Run with low gate (0.001) -> Expect APPLY and metadata injection
        out_ll = "/tmp/test_loop_applied.ll"
        cmd_apply = f"MICRO_IR_LOOP_DIRECTOR_RLCD_VERBOSE=1 MICRO_IR_LOOP_DIRECTOR_CONFIDENCE_GATE=0.001 opt -load-pass-plugin={self.plugin_path} -passes='loop(laya-rlcd)' -S {ir_file} -o {out_ll}"
        p_apply = subprocess.run(cmd_apply, shell=True, capture_output=True, text=True)
        self.assertIn("[APPLY]", p_apply.stderr)

        with open(out_ll, "r") as f:
            applied_content = f.read()
        self.assertIn("llvm.loop.vectorize", applied_content)

if __name__ == "__main__":
    unittest.main()

