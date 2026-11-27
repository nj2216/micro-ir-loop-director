import socket
import json
import os
import sys
import torch
import torch.nn as nn
import laya
from socket import AF_UNIX, SOCK_STREAM

MODEL_DIR = os.path.expanduser("~/micro-ir-llvm-loop-director/models/micro-ir-loop-director-specialized")
HEAD_PATH = os.path.join(MODEL_DIR, "director_head.pt")
SOCK_PATH = "/tmp/laya_director.sock"
AUDIT_LOG = "/tmp/laya_director_audit.log"

print("[*] Loading base ModernBERT encoder...")
agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")
encoder = agent.model.encoder
encoder.eval()

device = next(encoder.parameters()).device
print(f"[+] Active Inference Device: {device}")

hidden_size = encoder.config.hidden_size

FACTORIZED_PATH = os.path.join(MODEL_DIR, "director_factorized.pt")

VF_VALS = [1, 2, 4, 8]  # index 0: None (scalar 1), 1: 2, 2: 4, 3: 8
IF_VALS = [1, 2, 4]     # index 0: 1, 1: 2, 2: 4
UF_VALS = [1, 2, 4, 8]  # index 0: 1, 1: 2, 2: 4, 3: 8
TF_VALS = [False, True] # index 0: Peel scalar tail (0), 1: Fold/Mask tail (1)

class FactorizedMicroIRLoopDirectorDirectorHead(nn.Module):
    def __init__(self, hidden_size):
        super().__init__()
        self.shared = nn.Sequential(
            nn.Linear(hidden_size, 256),
            nn.GELU(),
            nn.Dropout(0.1)
        )
        self.vf_head = nn.Linear(256, 4)  # None, 2, 4, 8
        self.if_head = nn.Linear(256, 3)  # 1, 2, 4
        self.uf_head = nn.Linear(256, 4)  # 1, 2, 4, 8
        self.tf_head = nn.Linear(256, 2)  # 0: Peel scalar tail, 1: Fold/Mask tail

    def forward(self, x):
        h = self.shared(x)
        return {
            "vf": self.vf_head(h),
            "if": self.if_head(h),
            "uf": self.uf_head(h),
            "tf": self.tf_head(h),
        }

if os.path.exists(FACTORIZED_PATH):
    print(f"[*] Loading Factorized Director Head from {FACTORIZED_PATH}...")
    checkpoint = torch.load(FACTORIZED_PATH, map_location=device)
    head = FactorizedMicroIRLoopDirectorDirectorHead(hidden_size).to(device)
    head.load_state_dict(checkpoint["head"])
    if "encoder" in checkpoint and checkpoint["encoder"]:
        enc_state = encoder.state_dict()
        enc_state.update(checkpoint["encoder"])
        encoder.load_state_dict(enc_state)
        print("[+] Domain-adapted ModernBERT top layers loaded into factorized model!")
    TEMPERATURE = float(checkpoint.get("temperature", 1.20))
    IS_FACTORIZED = True
    print(f"[+] Factorized Multi-Task Head loaded successfully (4 decoupled heads, T={TEMPERATURE:.4f})!")
else:
    print(f"[*] Loading monolithic 6-strategy head from {HEAD_PATH}...")
    head = nn.Sequential(
        nn.Linear(hidden_size, 256),
        nn.GELU(),
        nn.Dropout(0.1),
        nn.Linear(256, 128),
        nn.GELU(),
        nn.Linear(128, 6)
    ).to(device)
    checkpoint = torch.load(HEAD_PATH, map_location=device)
    if isinstance(checkpoint, dict) and "head" in checkpoint:
        head.load_state_dict(checkpoint["head"])
        if "encoder" in checkpoint and checkpoint["encoder"]:
            enc_state = encoder.state_dict()
            enc_state.update(checkpoint["encoder"])
            encoder.load_state_dict(enc_state)
        TEMPERATURE = float(checkpoint.get("temperature", 1.20))
    else:
        head.load_state_dict(checkpoint)
        TEMPERATURE = 1.20
    IS_FACTORIZED = False
    print(f"[+] Specialized Director Neural Head loaded successfully (6 Strategies, Calibrated T={TEMPERATURE:.4f})!")

head.eval()
encoder.eval()

STRATEGY_MAP = {
    0: (1, 1, 1, False),  # safeguard_scalar
    1: (4, 1, 1, False),  # streaming_vector
    2: (4, 2, 2, False),  # fma_saturate
    3: (4, 4, 1, False),  # quad_interleave
    4: (1, 1, 4, False),  # scalar_unroll_only
    5: (4, 1, 1, True),   # tail_folded_masked
}

LABEL_MAP = {
    0: "safeguard_scalar",
    1: "streaming_vector",
    2: "fma_saturate",
    3: "quad_interleave",
    4: "scalar_unroll_only",
    5: "tail_folded_masked"
}

CONFIDENCE_THRESHOLD = 0.60
STENCIL_CONFIDENCE_THRESHOLD = 0.85
LOGIT_BIAS = torch.tensor([0.0, 0.0, 0.0, 0.0, 0.0, 0.0], device=device)

def evaluate_loop_strategy(payload):
    desc = payload.get("manifest", "")
    func = payload.get("function", "")
    depth = payload.get("depth", 1)
    flops = payload.get("flops", 0)
    loads = payload.get("loads", 0)
    stores = payload.get("stores", 0)
    reduc = payload.get("reduction", False)
    stencil = payload.get("stencil", False)
    prec = payload.get("precision", "64-bit double")
    if not desc:
        desc = (
            f"Loop Microarchitecture Manifest: Function: {func} | "
            f"Depth: {depth} | Operations: {flops} FLOPs, {loads} Loads, {stores} Stores | "
            f"Dataflow: Reduction: {reduc}, Stencil Neighbor Access: {stencil} | "
            f"Precision: {prec} | Target: x86-64 AVX2/FMA."
        )

    is_stencil = bool(stencil) or ("stencil neighbor access: true" in desc.lower()) or ("memory-bandwidth stencil" in desc.lower())

    ids = agent.tok.encode(desc)[:192]
    pad_len = 192 - len(ids)
    input_ids = torch.tensor([ids + [0] * pad_len], dtype=torch.long).to(device)
    attn_mask = torch.tensor([[1] * len(ids) + [0] * pad_len], dtype=torch.long).to(device)

    vec_bits = payload.get("vec_bits", 256)
    if "vecbits: 512" in desc.lower():
        vec_bits = 512
    elif "vecbits: 128" in desc.lower():
        vec_bits = 128
    elif "vecbits: dynamic" in desc.lower():
        vec_bits = 512

    if IS_FACTORIZED:
        with torch.no_grad():
            pooled = encoder(input_ids=input_ids, attention_mask=attn_mask).last_hidden_state[:, 0, :]
            outputs = head(pooled)
            logits_vf = (outputs["vf"] / TEMPERATURE).clone()
            logits_if = outputs["if"] / TEMPERATURE
            logits_uf = outputs["uf"] / TEMPERATURE
            logits_tf = outputs["tf"] / TEMPERATURE

            # Hardware Masking: prevent vector widths exceeding physical register bits
            if vec_bits <= 256:
                logits_vf[..., 3] = -1e9  # Mask out VF=8 (512-bit)
            if vec_bits <= 128:
                logits_vf[..., 2] = -1e9  # Mask out VF=4 (256-bit)

            probs_vf = torch.softmax(logits_vf, dim=-1)[0]
            probs_if = torch.softmax(logits_if, dim=-1)[0]
            probs_uf = torch.softmax(logits_uf, dim=-1)[0]
            probs_tf = torch.softmax(logits_tf, dim=-1)[0]

        vf_idx = torch.argmax(probs_vf).item()
        if_idx = torch.argmax(probs_if).item()
        uf_idx = torch.argmax(probs_uf).item()
        tf_idx = torch.argmax(probs_tf).item()

        vw = VF_VALS[vf_idx]
        ic = IF_VALS[if_idx]
        uc = UF_VALS[uf_idx]
        tf = TF_VALS[tf_idx]

        conf_vf = probs_vf[vf_idx].item()
        conf_tf = probs_tf[tf_idx].item()
        conf = conf_vf

        # Decoupled tail-folding decision
        tf_applied = (tf and not is_stencil and conf_tf >= 0.70)
        min_threshold = STENCIL_CONFIDENCE_THRESHOLD if is_stencil else CONFIDENCE_THRESHOLD
        zero_flop_violation = (flops == 0 and (vw > 1 or ic > 1 or uc > 1))

        if is_stencil:
            applied = False
            label = "safeguarded_stencil"
            vw, ic, uc, tf, tf_applied = 1, 1, 1, False, False
        elif conf_vf >= min_threshold and not zero_flop_violation:
            applied = True
            label = f"factorized_v{vw}_i{ic}_u{uc}{'_tf' if tf_applied else ''}"
        else:
            applied = False
            label = f"safeguarded_v{vw}_i{ic}_u{uc}"
            vw, ic, uc, tf, tf_applied = 1, 1, 1, False, False

        return vw, ic, uc, tf, conf, label, applied, tf_applied

    else:
        with torch.no_grad():
            pooled = encoder(input_ids=input_ids, attention_mask=attn_mask).last_hidden_state[:, 0, :]
            logits = head(pooled)
            calibrated_logits = (logits + LOGIT_BIAS) / TEMPERATURE
            probs = torch.softmax(calibrated_logits, dim=-1)[0]

        pred_idx = torch.argmax(probs).item()
        conf = probs[pred_idx].item()
        sorted_probs, _ = torch.sort(probs, descending=True)
        top1 = sorted_probs[0].item()
        top2 = sorted_probs[1].item()
        margin = top1 - top2

        label = LABEL_MAP[pred_idx]
        vw, ic, uc, tf = STRATEGY_MAP[pred_idx]

        min_threshold = STENCIL_CONFIDENCE_THRESHOLD if is_stencil else CONFIDENCE_THRESHOLD
        zero_flop_violation = (flops == 0 and label in ["fma_saturate", "quad_interleave"])

        if conf >= min_threshold and margin >= 0.05 and not zero_flop_violation:
            applied = True
            tf_applied = tf and not is_stencil
        else:
            applied = False
            tf_applied = False
            label = f"safeguarded_{label}"
            vw, ic, uc, tf = 1, 1, 1, False

        return vw, ic, uc, tf, conf, label, applied, tf_applied

def start_daemon():
    if os.path.exists(SOCK_PATH): os.remove(SOCK_PATH)

    server = socket.socket(AF_UNIX, SOCK_STREAM)
    server.bind(SOCK_PATH)
    server.listen(128)
    print(f"[*] Trained MicroIRLoopDirector Director Daemon active on {SOCK_PATH} (6 Strategies, Conf Threshold: {CONFIDENCE_THRESHOLD})")

    try:
        while True:
            conn, _ = server.accept()
            chunks = []
            while True:
                chunk = conn.recv(4096)
                if not chunk: break
                chunks.append(chunk)
                if b"\n" in chunk: break
            raw_data = b"".join(chunks)

            if raw_data:
                try:
                    payload = json.loads(raw_data.decode('utf-8'))
                    vw, ic, uc, tf, conf, label, applied, tf_applied = evaluate_loop_strategy(payload)

                    tf_str = " Masked" if tf_applied else (" (TailFoldRequested)" if tf else "")
                    print(f"  [Trained Director: {label:<24}] (Vec={vw}, Interleave={ic}, Unroll={uc}{tf_str}) | Conf: {conf:.2f} -> {'APPLIED' if applied else 'DEFAULT'}")

                    with open(AUDIT_LOG, "a") as f:
                        f.write(json.dumps({
                            "payload": payload,
                            "strategy": label,
                            "vector_width": vw,
                            "interleave": ic,
                            "unroll": uc,
                            "tail_folded": tf,
                            "tail_folded_applied": tf_applied,
                            "confidence": conf,
                            "applied": applied
                        }) + "\n")

                    conn.sendall(f"{vw} {ic} {uc} {1 if tf else 0} {conf:.2f} {1 if applied else 0} {1 if tf_applied else 0}\n".encode('utf-8'))
                except Exception as e:
                    conn.sendall(b"1 1 1 0 0.00 0 0\n")
            conn.close()
    except KeyboardInterrupt:
        pass
    finally:
        if os.path.exists(SOCK_PATH):
            os.remove(SOCK_PATH)

if __name__ == "__main__":
    start_daemon()