import socket
import json
import os
import sys
import torch

PROJECT_ROOT = os.path.expanduser("~/micro-ir-llvm-loop-director")
sys.path.insert(0, PROJECT_ROOT)

from loop_semantics_v2 import format_provable_fact_sheet
import laya

MODEL_DIR = os.path.join(PROJECT_ROOT, "models/laya-compiler-provable")
HEAD_PATH = os.path.join(MODEL_DIR, "compiler_head.pt")
SOCK_PATH = "/tmp/laya_provable.sock"
AUDIT_LOG = "/tmp/laya_provable_audit.log"

print("[*] Loading base ModernBERT encoder...")
agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")
encoder = agent.model.encoder
encoder.eval()

device = next(encoder.parameters()).device
print(f"[+] Active Inference Device: {device}")

hidden_size = encoder.config.hidden_size
head = torch.nn.Sequential(
    torch.nn.Linear(hidden_size, 128),
    torch.nn.GELU(),
    torch.nn.Dropout(0.1),
    torch.nn.Linear(128, 2)
).to(device)

head.load_state_dict(torch.load(HEAD_PATH, map_location=device))
head.eval()
print("[+] Provable neural decision head loaded successfully!")

FACTOR_MAP = {0: 1, 1: 4}
LABEL_MAP = {0: "safeguard_1x", 1: "unroll_4x"}

def evaluate_loop(p):
    depth = p.get("nest_depth", 1)
    straight = p.get("straight_line", True)
    trip = p.get("trip_count", -1)
    trip_mult = p.get("trip_multiple", 0)
    phi_count = p.get("phi_count", 1)
    flop_count = p.get("flop_count", 0)
    mem_bytes = p.get("memory_bytes", 8)
    op_intensity = p.get("operational_intensity", 0.0)
    has_dep = p.get("has_loop_carried_dep", False)
    native_thresh = p.get("native_threshold", 300)
    native_count = p.get("native_default_count", 1)
    hw_cost = p.get("hardware_cost", 0)
    is_vec = p.get("is_vectorized", False)
    vec_bits = p.get("vector_bits", 0)
    loads = p.get("loads", 0)
    stores = p.get("stores", 0)

    desc = format_provable_fact_sheet(
        depth, straight, trip, trip_mult, phi_count, flop_count, mem_bytes,
        op_intensity, has_dep, native_thresh, native_count, hw_cost,
        is_vec, vec_bits, loads, stores
    )

    ids = agent.tok.encode(desc)[:192]
    input_ids = torch.tensor([ids], dtype=torch.long).to(device)
    attn_mask = torch.tensor([[1] * len(ids)], dtype=torch.long).to(device)

    with torch.no_grad():
        pooled = encoder(input_ids=input_ids, attention_mask=attn_mask).last_hidden_state[:, 0, :]
        logits = head(pooled)
        probs = torch.softmax(logits, dim=-1)[0]

    pred_idx = torch.argmax(probs).item()
    conf = probs[pred_idx].item()
    factor = FACTOR_MAP[pred_idx]
    label = LABEL_MAP[pred_idx]

    return factor, conf, label, desc

def start_daemon():
    if os.path.exists(SOCK_PATH): os.remove(SOCK_PATH)

    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server.bind(SOCK_PATH)
    server.listen(128)
    print(f"[*] Provable 4-Pillar Daemon active on {SOCK_PATH}")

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
                    factor, conf, label, desc = evaluate_loop(payload)
                    applied = (factor > 1 and conf >= 0.50)

                    print(f"  [Provable Head: {label:<15}] Factor: {factor}x | Conf: {conf:.2f} -> {'APPLIED' if applied else 'DEFAULT'}")

                    with open(AUDIT_LOG, "a") as f:
                        f.write(json.dumps({
                            "payload": payload,
                            "manifest": desc,
                            "label": label,
                            "decision": factor,
                            "confidence": conf,
                            "applied": applied
                        }) + "\n")

                    effective_factor = factor if applied else 1
                    conn.sendall(f"{effective_factor} {conf:.2f}".encode('utf-8'))
                except Exception as e:
                    conn.sendall(b"1 0.00")
            conn.close()
    except KeyboardInterrupt:
        pass
    finally:
        if os.path.exists(SOCK_PATH): os.remove(SOCK_PATH)

if __name__ == "__main__":
    start_daemon()
