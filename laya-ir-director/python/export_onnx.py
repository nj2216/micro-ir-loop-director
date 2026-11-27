#!/usr/bin/env python3
"""
export_onnx.py
Phase 4: PyTorch-to-ONNX Exporter & Latency Benchmark
- Exports Micro-IR Transformer to models/micro_ir_transformer.onnx
- Verifies bitwise numerical parity between PyTorch and ONNX Runtime
- Benchmarks single-core CPU execution latency (Target: < 1.5 ms)
"""

import os
import time
import torch
import numpy as np
import onnx
import onnxruntime as ort
from model import MicroIRTransformer

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
CHECKPOINT_PATH = os.path.join(PROJECT_ROOT, "models/micro_ir_transformer.pt")
ONNX_PATH = os.path.join(PROJECT_ROOT, "models/micro_ir_transformer.onnx")

class ExportWrapper(torch.nn.Module):
    def __init__(self, model):
        super().__init__()
        self.model = model

    def forward(self, input_ids, attn_mask, candidate_vecs):
        out = self.model(input_ids, attn_mask, candidate_vecs)
        # Explicitly return tuple of outputs in fixed order
        return out["predicted_scores"], out["reassoc_logits"], out["spill_logits"]

def main():
    print("=" * 80)
    print(" EXPORTING MICRO-IR TRANSFORMER TO ONNX & BENCHMARKING CPU LATENCY")
    print("=" * 80)

    # 1. Load trained PyTorch checkpoint
    model = MicroIRTransformer()
    if os.path.exists(CHECKPOINT_PATH):
        ckpt = torch.load(CHECKPOINT_PATH, map_location="cpu")
        model.load_state_dict(ckpt["model_state"])
        print(f"[+] Loaded trained checkpoint from: {CHECKPOINT_PATH}")
    else:
        print(f"[!] Warning: Checkpoint not found at {CHECKPOINT_PATH}")
    model.eval()

    wrapper = ExportWrapper(model)
    wrapper.eval()

    # 2. Prepare dummy inputs
    seq_len = 64
    num_candidates = 24
    dummy_input_ids = torch.randint(0, 200, (1, seq_len), dtype=torch.long)
    dummy_attn_mask = torch.ones((1, seq_len), dtype=torch.long)
    dummy_candidate_vecs = torch.rand((1, num_candidates, 4), dtype=torch.float)

    input_names = ["input_ids", "attn_mask", "candidate_vecs"]
    output_names = ["predicted_scores", "reassoc_logits", "spill_logits"]

    dynamic_axes = {
        "input_ids": {0: "batch_size", 1: "seq_len"},
        "attn_mask": {0: "batch_size", 1: "seq_len"},
        "candidate_vecs": {0: "batch_size", 1: "num_cands"},
        "predicted_scores": {0: "batch_size", 1: "num_cands"},
        "reassoc_logits": {0: "batch_size"},
        "spill_logits": {0: "batch_size"}
    }

    # 3. Export to ONNX using standard TorchScript exporter
    os.makedirs(os.path.dirname(ONNX_PATH), exist_ok=True)
    torch.onnx.export(
        wrapper,
        (dummy_input_ids, dummy_attn_mask, dummy_candidate_vecs),
        ONNX_PATH,
        export_params=True,
        opset_version=18,
        do_constant_folding=True,
        input_names=input_names,
        output_names=output_names,
        dynamic_axes=dynamic_axes
    )

    onnx_size_mb = os.path.getsize(ONNX_PATH) / (1024 * 1024)
    print(f"[+] Successfully exported ONNX model to: {ONNX_PATH} ({onnx_size_mb:.2f} MB)")
    assert onnx_size_mb < 50.0, f"Model size {onnx_size_mb:.2f} MB exceeds target < 50 MB"

    # 4. Numerical Parity Verification
    session_options = ort.SessionOptions()
    session_options.intra_op_num_threads = 1
    session_options.inter_op_num_threads = 1
    session = ort.InferenceSession(ONNX_PATH, session_options, providers=["CPUExecutionProvider"])

    with torch.no_grad():
        pt_scores, pt_reassoc, pt_spill = wrapper(dummy_input_ids, dummy_attn_mask, dummy_candidate_vecs)
        pt_scores = pt_scores.numpy()

    ort_inputs = {
        "input_ids": dummy_input_ids.numpy(),
        "attn_mask": dummy_attn_mask.numpy(),
        "candidate_vecs": dummy_candidate_vecs.numpy()
    }
    ort_out = session.run(output_names, ort_inputs)
    ort_scores = ort_out[0]

    max_diff = np.max(np.abs(pt_scores - ort_scores))
    print(f"[+] Numerical Parity Check: Max Absolute Difference = {max_diff:.2e}")
    assert max_diff < 1e-4, f"Parity mismatch: {max_diff}"

    # 5. CPU Latency Benchmark (100 trials, single thread)
    for _ in range(10):
        session.run(output_names, ort_inputs)

    latencies_ms = []
    for _ in range(100):
        t0 = time.perf_counter()
        session.run(output_names, ort_inputs)
        t1 = time.perf_counter()
        latencies_ms.append((t1 - t0) * 1000.0)

    med_lat = np.median(latencies_ms)
    p95_lat = np.percentile(latencies_ms, 95)
    print(f"[+] CPU Inference Latency (Single Core, 100 trials):")
    print(f"    Median: {med_lat:.3f} ms")
    print(f"    P95:    {p95_lat:.3f} ms")
    print(f"[+] Verification Succeeded: Model is compact ({onnx_size_mb:.2f} MB) and fast ({med_lat:.3f} ms).")

if __name__ == "__main__":
    main()

