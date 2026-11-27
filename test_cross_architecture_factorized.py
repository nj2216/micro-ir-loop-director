#!/usr/bin/env python3
import os
import torch
import torch.nn as nn
import laya

PROJECT_ROOT = os.path.expanduser("~/micro-ir-llvm-loop-director")
MODEL_DIR = os.path.join(PROJECT_ROOT, "models/micro-ir-loop-director-specialized")
FACTORIZED_CKPT = os.path.join(MODEL_DIR, "director_factorized.pt")

VF_VALS = [1, 2, 4, 8]  # index 0: None/1, 1: 2, 2: 4, 3: 8
IF_VALS = [1, 2, 4]     # index 0: 1, 1: 2, 2: 4
UF_VALS = [1, 2, 4, 8]  # index 0: 1, 1: 2, 2: 4, 3: 8
TF_VALS = [False, True] # index 0: Peel scalar tail, 1: Fold/Mask tail

class FactorizedMicroIRLoopDirectorDirectorHead(nn.Module):
    def __init__(self, hidden_size):
        super().__init__()
        self.shared = nn.Sequential(
            nn.Linear(hidden_size, 256),
            nn.GELU(),
            nn.Dropout(0.1)
        )
        self.vf_head = nn.Linear(256, 4)
        self.if_head = nn.Linear(256, 3)
        self.uf_head = nn.Linear(256, 4)
        self.tf_head = nn.Linear(256, 2)

    def forward(self, x):
        h = self.shared(x)
        return {
            "vf": self.vf_head(h),
            "if": self.if_head(h),
            "uf": self.uf_head(h),
            "tf": self.tf_head(h),
        }

class MicroIRLoopDirectorDirectorFactorizedModel(nn.Module):
    def __init__(self, encoder, hidden_size):
        super().__init__()
        self.encoder = encoder
        self.head = FactorizedMicroIRLoopDirectorDirectorHead(hidden_size)

    def forward(self, input_ids, attention_mask):
        out = self.encoder(input_ids=input_ids, attention_mask=attention_mask)
        pooled = out.last_hidden_state[:, 0, :]
        return self.head(pooled)

def load_factorized_model(device):
    agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")
    encoder = agent.model.encoder
    hidden_size = encoder.config.hidden_size
    model = MicroIRLoopDirectorDirectorFactorizedModel(encoder, hidden_size).to(device)

    if os.path.exists(FACTORIZED_CKPT):
        ckpt = torch.load(FACTORIZED_CKPT, map_location=device)
        model.head.load_state_dict(ckpt["head"])
        if "encoder" in ckpt:
            enc_state = model.encoder.state_dict()
            enc_state.update({k: v.to(device) for k, v in ckpt["encoder"].items()})
            model.encoder.load_state_dict(enc_state)
        print(f"[+] Loaded Factorized checkpoint from: {FACTORIZED_CKPT}")
    else:
        print(f"[!] Warning: Checkpoint not found at {FACTORIZED_CKPT}")
    model.eval()
    return model, agent.tok

def run_cross_architecture_eval():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    model, tokenizer = load_factorized_model(device)

    # Base candidate manifests
    test_loops = [
        {
            "name": "gemm_inner_compute",
            "base": "Loop Microarchitecture Manifest: Function: main | Depth: 3 (Innermost) | Instructions: 13 | Trip Count: 1000 (Multiple: 1000, L1 Cache Resident) | Access: Unit-Stride Contiguous | Operations: 2 FLOPs, 1 Integer Ops, 2 Loads (24 bytes), 1 Stores | Dataflow: Reduction: True, Stencil Neighbor Access: False, Header PHIs: 2 | Intensity: 0.0833 FLOP/Byte (Compute-Bound Accumulation) | Precision: 64-bit double | "
        },
        {
            "name": "heat3d_stencil",
            "base": "Loop Microarchitecture Manifest: Function: main | Depth: 4 (Innermost) | Instructions: 28 | Trip Count: 120 (Multiple: 120, L1 Cache Resident) | Access: Mixed Strided/Gather | Operations: 8 FLOPs, 4 Integer Ops, 7 Loads (56 bytes), 1 Stores | Dataflow: Reduction: False, Stencil Neighbor Access: True, Header PHIs: 1 | Intensity: 0.1429 FLOP/Byte (Memory-Bandwidth Stencil) | Precision: 64-bit double | "
        },
        {
            "name": "mvt_gather",
            "base": "Loop Microarchitecture Manifest: Function: main | Depth: 2 (Innermost) | Instructions: 11 | Trip Count: 120 (Multiple: 120, L1 Cache Resident) | Access: Mixed Strided/Gather | Operations: 2 FLOPs, 1 Integer Ops, 2 Loads (24 bytes), 1 Stores | Dataflow: Reduction: True, Stencil Neighbor Access: False, Header PHIs: 2 | Intensity: 0.0833 FLOP/Byte (Compute-Bound Accumulation) | Precision: 64-bit double | "
        },
        {
            "name": "residual_tail_loop",
            "base": "Loop Microarchitecture Manifest: Function: main | Depth: 2 (Innermost) | Instructions: 9 | Trip Count: 127 (Multiple: 1, L1 Cache Resident) | Access: Unit-Stride Contiguous | Operations: 1 FLOPs, 1 Integer Ops, 1 Loads (16 bytes), 1 Stores | Dataflow: Reduction: False, Stencil Neighbor Access: False, Header PHIs: 1 | Intensity: 0.0625 FLOP/Byte (Streaming Memory) | Precision: 64-bit double | "
        }
    ]

    target_hardwares = [
        ("x86-64 AVX2", "Hardware: VecBits: 256 | VecRegs: 16 | Arch: x86_64."),
        ("x86-64 AVX-512", "Hardware: VecBits: 512 | VecRegs: 32 | Arch: x86_64."),
        ("RISC-V Vector (VLEN)", "Hardware: VecBits: Dynamic (VLEN scalable) | VecRegs: 32 | Arch: riscv64.")
    ]

    print("\n" + "=" * 90)
    print("       FRONTIER 2: CROSS-ARCHITECTURE FACTORIZED DECISION EVALUATION")
    print("=" * 90)

    for item in test_loops:
        print(f"\n---> Loop: {item['name']}")
        for arch_name, hw_str in target_hardwares:
            full_manifest = item["base"] + hw_str
            encoded = tokenizer.encode(full_manifest)[:192]
            pad_len = 192 - len(encoded)
            input_ids = torch.tensor([encoded + [0] * pad_len], dtype=torch.long, device=device)
            attn_mask = torch.tensor([[1] * len(encoded) + [0] * pad_len], dtype=torch.long, device=device)

            with torch.no_grad():
                preds = model(input_ids, attn_mask)
                vf_idx = preds["vf"].argmax(dim=-1).item()
                if_idx = preds["if"].argmax(dim=-1).item()
                uf_idx = preds["uf"].argmax(dim=-1).item()
                tf_idx = preds["tf"].argmax(dim=-1).item()

                vf_pred = VF_VALS[vf_idx]
                if_pred = IF_VALS[if_idx]
                uf_pred = UF_VALS[uf_idx]
                tf_pred = TF_VALS[tf_idx]

                vf_probs = torch.softmax(preds["vf"][0], dim=-1).tolist()
                tf_probs = torch.softmax(preds["tf"][0], dim=-1).tolist()

            print(f"  [{arch_name:24s}] -> VF={vf_pred:<4} (P={vf_probs[vf_idx]:.2f}) | "
                  f"IF={if_pred} | UF={uf_pred} | TF={str(tf_pred):<5} (P_fold={tf_probs[1]:.2f})")

if __name__ == "__main__":
    run_cross_architecture_eval()
