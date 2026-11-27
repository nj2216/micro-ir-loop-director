#!/usr/bin/env python3
"""
rlcd_export_onnx.py
Exports trained ModernBERTLoopDirector to optimized ONNX format for in-pass C++ LLVM execution.

Inputs:
- input_ids: int64 [batch_size, seq_len]
- attention_mask: int64 [batch_size, seq_len]

Outputs:
- best_actions: int64 [batch_size, 4]  (VF, IF, UF, TF values)
- confidence: float32 [batch_size]    (RLCD Calibrated Joint Probability)
- vf_probs: float32 [batch_size, 4]
- if_probs: float32 [batch_size, 3]
- uf_probs: float32 [batch_size, 4]
- tf_probs: float32 [batch_size, 2]
"""

import os
import sys

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
if PROJECT_ROOT not in sys.path:
    sys.path.insert(0, PROJECT_ROOT)

import torch
import torch.nn as nn
import torch.nn.functional as F
import onnxruntime as ort
from transformers import AutoTokenizer

from python.rlcd_model import ModernBERTLoopDirector, VF_VALUES, IF_VALUES, UF_VALUES, TF_VALUES

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
MODELS_DIR = os.path.join(PROJECT_ROOT, "models")

class RLCDInferenceWrapper(nn.Module):
    def __init__(self, model: ModernBERTLoopDirector):
        super().__init__()
        self.model = model
        self.register_buffer("vf_values", torch.tensor(VF_VALUES, dtype=torch.int64))
        self.register_buffer("if_values", torch.tensor(IF_VALUES, dtype=torch.int64))
        self.register_buffer("uf_values", torch.tensor(UF_VALUES, dtype=torch.int64))
        self.register_buffer("tf_values", torch.tensor([0, 1], dtype=torch.int64))

    def forward(self, input_ids: torch.Tensor, attention_mask: torch.Tensor):
        logits = self.model(input_ids, attention_mask)

        p_vf = F.softmax(logits["vf_logits"], dim=-1)
        p_if = F.softmax(logits["if_logits"], dim=-1)
        p_uf = F.softmax(logits["uf_logits"], dim=-1)
        p_tf = F.softmax(logits["tf_logits"], dim=-1)

        val_vf, idx_vf = torch.max(p_vf, dim=-1)
        val_if, idx_if = torch.max(p_if, dim=-1)
        val_uf, idx_uf = torch.max(p_uf, dim=-1)
        val_tf, idx_tf = torch.max(p_tf, dim=-1)

        # Calibrated joint probability: p_joint = P(v) * P(i) * P(u) * P(t)
        confidence = val_vf * val_if * val_uf * val_tf

        best_vf = self.vf_values[idx_vf]
        best_if = self.if_values[idx_if]
        best_uf = self.uf_values[idx_uf]
        best_tf = self.tf_values[idx_tf]
        best_actions = torch.stack([best_vf, best_if, best_uf, best_tf], dim=-1)

        return best_actions, confidence, p_vf, p_if, p_uf, p_tf

def export_onnx(output_path: str = None, checkpoint_path: str = None, seq_len: int = 64):
    if output_path is None:
        output_path = os.path.join(MODELS_DIR, "modernbert_rlcd.onnx")
    if checkpoint_path is None:
        checkpoint_path = os.path.join(MODELS_DIR, "modernbert_rlcd.pt")

    local_model_path = os.path.join(MODELS_DIR, "modernbert_base")
    model = ModernBERTLoopDirector(model_name=local_model_path, dropout=0.0)

    if os.path.exists(checkpoint_path):
        print(f"[*] Loading weights from {checkpoint_path}...")
        model.load_state_dict(torch.load(checkpoint_path, map_location="cpu"))
    else:
        print("[!] Warning: Checkpoint not found, exporting base architecture.")

    wrapper = RLCDInferenceWrapper(model)
    wrapper.eval()

    dummy_ids = torch.ones((1, seq_len), dtype=torch.int64)
    dummy_mask = torch.ones((1, seq_len), dtype=torch.int64)

    print(f"[*] Exporting ONNX model to {output_path} (seq_len={seq_len})...")
    torch.onnx.export(
        wrapper,
        (dummy_ids, dummy_mask),
        output_path,
        export_params=True,
        opset_version=14,
        do_constant_folding=True,
        input_names=["input_ids", "attention_mask"],
        output_names=["best_actions", "confidence", "vf_probs", "if_probs", "uf_probs", "tf_probs"],
        dynamic_axes={
            "input_ids": {0: "batch_size", 1: "seq_len"},
            "attention_mask": {0: "batch_size", 1: "seq_len"},
            "best_actions": {0: "batch_size"},
            "confidence": {0: "batch_size"},
            "vf_probs": {0: "batch_size"},
            "if_probs": {0: "batch_size"},
            "uf_probs": {0: "batch_size"},
            "tf_probs": {0: "batch_size"},
        }
    )

    print(f"[+] Successfully exported ONNX model to: {output_path}")

    # Validate with onnxruntime
    print("[*] Validating with ONNX Runtime...")
    sess_opts = ort.SessionOptions()
    sess_opts.intra_op_num_threads = 1
    sess_opts.inter_op_num_threads = 1
    session = ort.InferenceSession(output_path, sess_opts)

    ort_inputs = {
        "input_ids": dummy_ids.numpy(),
        "attention_mask": dummy_mask.numpy()
    }
    outputs = session.run(None, ort_inputs)
    best_actions, confidence = outputs[0], outputs[1]
    print(f"[+] Validation Passed! Output Actions: {best_actions}, Confidence: {confidence}")
    return output_path

if __name__ == "__main__":
    import argparse
    parser = argparse.ArgumentParser(description="Export ModernBERT RLCD to ONNX")
    parser.add_argument("--input", default=None, help="Input checkpoint path (.pt)")
    parser.add_argument("--output", default=None, help="Output ONNX path (.onnx)")
    parser.add_argument("--seq-len", type=int, default=64, help="Sequence length")
    args = parser.parse_args()

    export_onnx(output_path=args.output, checkpoint_path=args.input, seq_len=args.seq_len)
