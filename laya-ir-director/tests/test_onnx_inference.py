#!/usr/bin/env python3
import unittest
import os
import onnxruntime as ort
import numpy as np

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
ONNX_PATH = os.path.join(PROJECT_ROOT, "models/micro_ir_transformer.onnx")

class TestONNXInference(unittest.TestCase):
    def test_onnx_session(self):
        self.assertTrue(os.path.exists(ONNX_PATH), f"ONNX file not found at {ONNX_PATH}")
        session = ort.InferenceSession(ONNX_PATH, providers=["CPUExecutionProvider"])
        
        inputs = {
            "input_ids": np.random.randint(0, 200, (1, 64), dtype=np.int64),
            "attn_mask": np.ones((1, 64), dtype=np.int64),
            "candidate_vecs": np.random.rand(1, 24, 4).astype(np.float32)
        }
        outputs = session.run(["predicted_scores"], inputs)
        scores = outputs[0]
        self.assertEqual(scores.shape, (1, 24))

if __name__ == "__main__":
    unittest.main()

