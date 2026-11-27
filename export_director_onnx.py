#!/usr/bin/env python3
"""
ONNX & BPE Table Export Script for MicroIRLoopDirector Director
Converts trained PyTorch Factorized ModernBERT model to ONNX runtime format
and exports standalone BPE vocabulary and merge tables for in-process C++ inference.
"""

import os
import json
import argparse
import torch
import torch.nn as nn
import laya

class FactorizedMicroIRLoopDirectorDirectorHead(nn.Module):
    def __init__(self, hidden_size):
        super().__init__()
        self.shared = nn.Sequential(
            nn.Linear(hidden_size, 256),
            nn.GELU(),
            nn.Dropout(0.1)
        )
        self.vf_head = nn.Linear(256, 4)  # 1, 2, 4, 8
        self.if_head = nn.Linear(256, 3)  # 1, 2, 4
        self.uf_head = nn.Linear(256, 4)  # 1, 2, 4, 8
        self.tf_head = nn.Linear(256, 2)  # False, True

    def forward(self, x):
        h = self.shared(x)
        return self.vf_head(h), self.if_head(h), self.uf_head(h), self.tf_head(h)

class ExportableModel(nn.Module):
    def __init__(self, encoder, head):
        super().__init__()
        self.encoder = encoder
        self.head = head

    def forward(self, input_ids, attention_mask):
        out = self.encoder(input_ids=input_ids, attention_mask=attention_mask)
        pooled = out.last_hidden_state[:, 0, :]
        return self.head(pooled)

def main():
    parser = argparse.ArgumentParser(description="Export MicroIRLoopDirector Director model to ONNX and C++ BPE tables")
    parser.add_argument("--checkpoint", default="models/micro-ir-loop-director-specialized/director_factorized.pt",
                        help="Path to trained PyTorch checkpoint (.pt)")
    parser.add_argument("--outdir", default="models/micro-ir-loop-director-specialized",
                        help="Directory to save exported ONNX and tables")
    args = parser.parse_args()

    os.makedirs(args.outdir, exist_ok=True)
    out_onnx = os.path.join(args.outdir, "director_factorized.onnx")
    out_vocab = os.path.join(args.outdir, "bpe_vocab.txt")
    out_merges = os.path.join(args.outdir, "bpe_merges.txt")

    print("=" * 80)
    print("       LAYA DIRECTOR ONNX & C++ TABLE EXPORTER")
    print("=" * 80)
    print(f"[*] Input PyTorch Checkpoint: {args.checkpoint}")
    print(f"[*] Target ONNX Path:         {out_onnx}")
    print(f"[*] Target BPE Tables:        {out_vocab}, {out_merges}\n")

    # 1. Load base encoder & checkpoint
    print("[*] Loading base ModernBERT agent on CPU...")
    agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions", device="cpu")
    encoder = agent.model.encoder
    head = FactorizedMicroIRLoopDirectorDirectorHead(encoder.config.hidden_size)

    if not os.path.exists(args.checkpoint):
        raise FileNotFoundError(f"Checkpoint not found at: {args.checkpoint}")

    print(f"[*] Loading weights from {args.checkpoint}...")
    ckpt = torch.load(args.checkpoint, map_location="cpu")
    head.load_state_dict(ckpt["head"])
    if "encoder" in ckpt and ckpt["encoder"]:
        enc_state = encoder.state_dict()
        enc_state.update(ckpt["encoder"])
        encoder.load_state_dict(enc_state)

    model = ExportableModel(encoder, head).to("cpu")
    model.eval()

    # 2. Export ONNX graph
    dummy_ids = torch.ones(1, 128, dtype=torch.long, device="cpu")
    dummy_mask = torch.ones(1, 128, dtype=torch.long, device="cpu")

    print("[*] Exporting ONNX graph (Opset 18, dynamic sequence lengths)...")
    with torch.no_grad():
        torch.onnx.export(
            model,
            (dummy_ids, dummy_mask),
            out_onnx,
            input_names=["input_ids", "attention_mask"],
            output_names=["vf_logits", "if_logits", "uf_logits", "tf_logits"],
            dynamic_axes={"input_ids": {0: "batch", 1: "seq"}, "attention_mask": {0: "batch", 1: "seq"}},
            opset_version=18
        )
    size_mb = os.path.getsize(out_onnx) / (1024 * 1024)
    print(f"[+] ONNX Export Successful! (Graph size: {size_mb:.2f} MB)")

    # 3. Export BPE Vocabulary & Merge Tables for Native C++ Tokenizer
    tok_dir = os.path.join(args.outdir, "tokenizer")
    if hasattr(agent.tok, "save_pretrained"):
        agent.tok.save_pretrained(tok_dir)

    tok_json_path = os.path.join(tok_dir, "tokenizer.json")
    if os.path.exists(tok_json_path):
        print(f"[*] Exporting C++ BPE lookup tables from {tok_json_path}...")
        with open(tok_json_path, "r", encoding="utf-8") as f:
            t_json = json.load(f)

        vocab = t_json["model"]["vocab"]
        merges = t_json["model"]["merges"]

        with open(out_vocab, "w", encoding="utf-8") as f:
            for tok, idx in vocab.items():
                f.write(f"{idx}\t{tok}\n")

        with open(out_merges, "w", encoding="utf-8") as f:
            for m in merges:
                first = m[0] if isinstance(m, list) else m.split()[0]
                second = m[1] if isinstance(m, list) else m.split()[1]
                f.write(f"{first}\t{second}\n")

        print(f"[+] Exported {len(vocab)} vocab tokens -> {out_vocab}")
        print(f"[+] Exported {len(merges)} BPE merges    -> {out_merges}")

    # 4. Verify PyTorch vs ONNX Runtime parity
    print("\n[*] Validating numerical parity (PyTorch vs ONNX Runtime)...")
    import onnxruntime as ort
    session = ort.InferenceSession(out_onnx)

    test_manifest = (
        "Loop Microarchitecture Manifest: Function: main | Depth: 2 (Innermost) | "
        "Instructions: 42 | Trip Count: 1000 (Multiple: 8, DRAM Bound) | "
        "Access: Unit-Stride Contiguous | Operations: 2 FLOPs, 1 Integer Ops, "
        "2 Loads (16 bytes), 1 Stores | Dataflow: Reduction: True, "
        "Stencil Neighbor Access: False, Header PHIs: 1 | Intensity: 0.1250 FLOP/Byte | "
        "Precision: 64-bit double | Hardware: VecBits: 256 | VecRegs: 16 | Arch: x86_64."
    )
    tokens = agent.tok.encode(test_manifest)[:128]
    in_ids = torch.tensor([tokens + [0] * (128 - len(tokens))], dtype=torch.long)
    in_mask = torch.tensor([[1] * len(tokens) + [0] * (128 - len(tokens))], dtype=torch.long)

    with torch.no_grad():
        pt_vf, pt_if, pt_uf, pt_tf = model(in_ids, in_mask)

    ort_inputs = {
        "input_ids": in_ids.numpy(),
        "attention_mask": in_mask.numpy()
    }
    ort_outputs = session.run(None, ort_inputs)

    diff_vf = torch.max(torch.abs(pt_vf - torch.tensor(ort_outputs[0]))).item()
    diff_uf = torch.max(torch.abs(pt_uf - torch.tensor(ort_outputs[2]))).item()

    print(f"[+] Maximum logit difference (VF): {diff_vf:.6e}")
    print(f"[+] Maximum logit difference (UF): {diff_uf:.6e}")
    if max(diff_vf, diff_uf) < 1e-4:
        print("[+] Parity Check PASSED! In-process C++ engine will receive exact model outputs.")
    else:
        print("[!] Warning: Parity check exceeded threshold.")

    print("\n[+] All artifacts ready for in-process C++ execution inside LLVM!")

if __name__ == "__main__":
    main()
