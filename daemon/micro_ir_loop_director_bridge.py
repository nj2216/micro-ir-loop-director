import socket
import json
import os
import sys
import torch

PROJECT_ROOT = os.path.expanduser("~/micro-ir-llvm-loop-director")
sys.path.insert(0, PROJECT_ROOT)

from loop_semantics import format_fact_sheet
import laya

MODEL_DIR = os.path.join(PROJECT_ROOT, "models/laya-compiler-specialized")
HEAD_PATH = os.path.join(MODEL_DIR, "compiler_head.pt")
SOCK_PATH = "/tmp/laya_oracle.sock"
AUDIT_LOG = "/tmp/laya_audit.log"

print("[*] Loading ModernBERT encoder...")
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
print("[+] Specialized neural decision head loaded successfully!")

FACTOR_MAP = {0: 1, 1: 4}
LABEL_MAP = {0: "safeguard_1x", 1: "unroll_4x"}

def evaluate_loop(payload):
    depth = payload.get("depth", 1)
    straight = payload.get("straight_line", True)
    trip = payload.get("trip_count", -1)
    trip_mult = payload.get("trip_multiple", 0)
    hw_cost = payload.get("hardware_cost", 0)
    is_vec = payload.get("is_vectorized", False)
    vec_bits = payload.get("vector_bits", 0)
    loads = payload.get("loads", 0)
    stores = payload.get("stores", 0)
    neighbor_offsets = payload.get("neighbor_offsets", False)

    # Identical formatting function as training
    desc = format_fact_sheet(
        depth, straight, trip, trip_mult, hw_cost, is_vec, vec_bits, loads, stores, neighbor_offsets
    )

    ids = agent.tok.encode(desc)[:160]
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
    if os.path.exists(SOCK_PATH):
        os.remove(SOCK_PATH)

    server = socket.socket(socket.AF_UNIX, socket.SOCK_STREAM)
    server.bind(SOCK_PATH)
    server.listen(128)
    print(f"[*] Continuous Fact Sheet Daemon active on {SOCK_PATH}")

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

                    print(f"  [Decided: {label:<15}] Factor: {factor}x | Conf: {conf:.2f} -> {'APPLIED' if applied else 'DEFAULT'}")

                    with open(AUDIT_LOG, "a") as f:
                        f.write(json.dumps({
                            "payload": payload,
                            "desc": desc,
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
        if os.path.exists(SOCK_PATH):
            os.remove(SOCK_PATH)

if __name__ == "__main__":
    start_daemon()
