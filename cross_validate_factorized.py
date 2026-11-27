#!/usr/bin/env python3
import collections
import json
import os
import sys

import laya
import torch

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
DATA_FILE = os.path.join(PROJECT_ROOT, "data", "director_factorized_distilled.jsonl")


def benchmark_name(record):
    return record["benchmark"]


def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")
    hidden_size = agent.model.encoder.config.hidden_size

    sys.path.insert(0, PROJECT_ROOT)
    from train_director_factorized import MicroIRLoopDirectorDirectorFactorizedModel

    checkpoint_path = os.path.join(
        PROJECT_ROOT, "models", "micro-ir-loop-director-specialized", "director_factorized.pt"
    )
    checkpoint = torch.load(checkpoint_path, map_location=device)

    records = []
    with open(DATA_FILE, "r", encoding="utf-8") as f:
        for line in f:
            if line.strip():
                records.append(json.loads(line))

    groups = collections.defaultdict(list)
    for record in records:
        groups[benchmark_name(record)].append(record)

    print("=" * 90)
    print("BENCHMARK-GROUP OUT-OF-FAMILY CROSS-VALIDATION")
    print("=" * 90)
    fold_results = []

    for group_index, (benchmark, group_records) in enumerate(sorted(groups.items())):
        model = MicroIRLoopDirectorDirectorFactorizedModel(agent.model.encoder, hidden_size).to(device)
        model.head.load_state_dict(checkpoint["head"])
        encoder_state = model.encoder.state_dict()
        encoder_state.update({
            key: value.to(device)
            for key, value in checkpoint["encoder"].items()
        })
        model.encoder.load_state_dict(encoder_state)
        model.eval()

        exact = 0
        task_correct = collections.Counter()
        with torch.no_grad():
            for record in group_records:
                encoded = agent.tok.encode(record["text"])[:192]
                ids = torch.tensor([encoded + [0] * (192 - len(encoded))], device=device)
                mask = torch.tensor(
                    [[1] * len(encoded) + [0] * (192 - len(encoded))],
                    device=device,
                )
                logits = model(ids, mask)
                row_exact = True
                for task in ("vf", "if", "uf", "tf"):
                    prediction = logits[task].argmax(dim=-1).item()
                    target = record["target_indices"][task]
                    if prediction == target:
                        task_correct[task] += 1
                    else:
                        row_exact = False
                if row_exact:
                    exact += 1

        accuracy = exact / len(group_records)
        fold_results.append(accuracy)
        print(
            f"{benchmark:<18} fold={group_index + 1:>3}/{len(groups):>3} "
            f"exact={exact:>3}/{len(group_records):>3} {accuracy:.3f}"
        )

    mean_accuracy = sum(fold_results) / len(fold_results)
    print(f"\n[+] Mean benchmark-fold exact match: {mean_accuracy:.3f}")
    print("[!] This is diagnostic inference on an existing checkpoint, not retraining.")


if __name__ == "__main__":
    main()
