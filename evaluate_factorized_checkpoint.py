#!/usr/bin/env python3
import collections
import json
import os
import sys

import laya
import torch

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
sys.path.insert(0, PROJECT_ROOT)

from train_director_factorized import MicroIRLoopDirectorDirectorFactorizedModel


def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")
    hidden_size = agent.model.encoder.config.hidden_size
    model = MicroIRLoopDirectorDirectorFactorizedModel(agent.model.encoder, hidden_size).to(device)

    checkpoint_path = os.path.join(
        PROJECT_ROOT, "models", "micro-ir-loop-director-specialized", "director_factorized.pt"
    )
    checkpoint = torch.load(checkpoint_path, map_location=device)
    model.head.load_state_dict(checkpoint["head"])
    encoder_state = model.encoder.state_dict()
    encoder_state.update({
        key: value.to(device)
        for key, value in checkpoint["encoder"].items()
    })
    model.encoder.load_state_dict(encoder_state)
    model.eval()

    stats = collections.defaultdict(lambda: {
        "total": 0,
        "exact": 0,
        "vf": [0, 0],
        "if": [0, 0],
        "uf": [0, 0],
        "tf": [0, 0],
        "sources": collections.Counter(),
    })
    test_path = os.path.join(PROJECT_ROOT, "data", "director_factorized_test.jsonl")

    with open(test_path, "r", encoding="utf-8") as f:
        for line in f:
            record = json.loads(line)
            encoded = agent.tok.encode(record["text"])[:192]
            ids = torch.tensor([encoded + [0] * (192 - len(encoded))], device=device)
            mask = torch.tensor(
                [[1] * len(encoded) + [0] * (192 - len(encoded))],
                device=device,
            )

            with torch.no_grad():
                predictions = model(ids, mask)

            row = stats[record["benchmark"]]
            row["total"] += 1
            row["sources"][record.get("source", "unknown")] += 1
            exact = True
            for task in ("vf", "if", "uf", "tf"):
                predicted = predictions[task].argmax(dim=-1).item()
                target = record["target_indices"][task]
                row[task][1] += 1
                if predicted == target:
                    row[task][0] += 1
                else:
                    exact = False
            if exact:
                row["exact"] += 1

    print("=" * 88)
    print("PER-KERNEL FACTORIZED CHECKPOINT ACCURACY")
    print("=" * 88)
    for benchmark, row in sorted(
        stats.items(),
        key=lambda item: item[1]["exact"] / item[1]["total"],
    ):
        exact = 100.0 * row["exact"] / row["total"]
        task_accuracy = " ".join(
            f"{task.upper()}={100.0 * row[task][0] / row[task][1]:.0f}%"
            for task in ("vf", "if", "uf", "tf")
        )
        print(
            f"{benchmark:<18} exact={row['exact']:>2}/{row['total']:>2} "
            f"{exact:5.1f}%  {task_accuracy}"
        )


if __name__ == "__main__":
    main()
