import json
import os

SUMMARY_FILE = os.path.expanduser("~/micro-ir-llvm-loop-director/reports/summary.json")
TRAIN_FILE = os.path.expanduser("~/micro-ir-llvm-loop-director/data/train.jsonl")

with open(SUMMARY_FILE, "r") as f:
    data = json.load(f)

loop_records = []

for bench in data["results"]:
    bench_name = bench["benchmark"]
    # Keep 3mm and atax strictly in held-out test set
    if bench_name in ["3mm", "atax"]:
        continue

    for interaction in bench["laya_interactions"]:
        f = interaction["input_features"]
        decision = interaction["output_decision"]["predicted_factor"]
        
        # Ground-truth loop-level label
        label = "unroll_4x" if decision == 4 else "safeguard_1x"

        record = {
            "state": {
                "loop_topology": f"Loop at depth {f['depth']} with {'straight-line' if f['blocks'] <= 2 else 'divergent'} body",
                "iteration_space": f"Trip count is {f['trip_count']}",
                "microarchitectural_cost": f"Instructions: {f['insts']}, FP ops: {f['fp_ops']}",
                "memory_profile": f"Memory loads: {f['loads']}, Stores: {f['stores']}",
                "hardware_limits": "x86-64 target with 16 vector registers"
            },
            "questions": {
                "decision": {
                    "type": "choice",
                    "answer": label
                }
            }
        }
        loop_records.append(record)

with open(TRAIN_FILE, "w") as out:
    for r in loop_records:
        out.write(json.dumps(r) + "\n")

print(f"[+] Successfully extracted {len(loop_records)} clean, loop-level training samples into {TRAIN_FILE}")
