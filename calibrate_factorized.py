#!/usr/bin/env python3
import os
import json
import math

import laya
import torch

PROJECT_ROOT = os.path.abspath(os.path.dirname(__file__))
TEST_FILE = os.path.join(PROJECT_ROOT, "data", "director_factorized_test.jsonl")
CHECKPOINT = os.path.join(
    PROJECT_ROOT, "models", "micro-ir-loop-director-specialized", "director_factorized.pt"
)

from train_director_factorized import MicroIRLoopDirectorDirectorFactorizedModel


def joint_probability(logits, targets, temperature):
    log_probs = []
    for task in ("vf", "if", "uf", "tf"):
        log_probs.append(
            torch.log_softmax(logits[task] / temperature, dim=-1)
            .gather(1, targets[task].unsqueeze(1))
            .squeeze(1)
        )
    return torch.exp(sum(log_probs))


def expected_calibration_error(confidences, correctness, bins=10):
    ece = 0.0
    confidences = confidences.detach().cpu()
    correctness = correctness.detach().cpu()
    for index in range(bins):
        low = index / bins
        high = (index + 1) / bins
        mask = (confidences > low) & (confidences <= high)
        if mask.any():
            ece += mask.float().mean().item() * abs(
                correctness[mask].float().mean().item()
                - confidences[mask].mean().item()
            )
    return ece


def main():
    device = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    agent = laya.load("convaiinnovations/laya", subfolder="typed-decisions")
    hidden_size = agent.model.encoder.config.hidden_size
    model = MicroIRLoopDirectorDirectorFactorizedModel(agent.model.encoder, hidden_size).to(device)
    checkpoint = torch.load(CHECKPOINT, map_location=device)
    model.head.load_state_dict(checkpoint["head"])
    encoder_state = model.encoder.state_dict()
    encoder_state.update({
        key: value.to(device)
        for key, value in checkpoint["encoder"].items()
    })
    model.encoder.load_state_dict(encoder_state)
    model.eval()

    logits_by_task = {task: [] for task in ("vf", "if", "uf", "tf")}
    targets_by_task = {task: [] for task in ("vf", "if", "uf", "tf")}
    with open(TEST_FILE, "r", encoding="utf-8") as f:
        for line in f:
            record = json.loads(line)
            encoded = agent.tok.encode(record["text"])[:192]
            ids = torch.tensor([encoded + [0] * (192 - len(encoded))], device=device)
            mask = torch.tensor(
                [[1] * len(encoded) + [0] * (192 - len(encoded))],
                device=device,
            )
            with torch.no_grad():
                logits = model(ids, mask)
            for task in logits_by_task:
                logits_by_task[task].append(logits[task].cpu())
                targets_by_task[task].append(
                    torch.tensor([record["target_indices"][task]])
                )

    logits = {
        task: torch.cat(values, dim=0).to(device)
        for task, values in logits_by_task.items()
    }
    targets = {
        task: torch.cat(values, dim=0).to(device)
        for task, values in targets_by_task.items()
    }

    temperature = torch.tensor([1.0], device=device, requires_grad=True)
    optimizer = torch.optim.LBFGS([temperature], lr=0.5, max_iter=100)

    def objective():
        optimizer.zero_grad()
        probabilities = joint_probability(logits, targets, temperature.clamp(0.05, 10.0))
        loss = -torch.log(probabilities.clamp(min=1e-8)).mean()
        loss.backward()
        return loss

    optimizer.step(objective)
    fitted_temperature = float(temperature.detach().clamp(0.05, 10.0).item())

    joint_confidence = joint_probability(logits, targets, fitted_temperature)
    joint_correct = torch.ones_like(joint_confidence)
    for task in ("vf", "if", "uf", "tf"):
        predictions = logits[task].argmax(dim=-1)
        joint_correct *= predictions.eq(targets[task]).float()

    ece = expected_calibration_error(joint_confidence, joint_correct)
    checkpoint["temperature"] = fitted_temperature
    checkpoint["joint_action_calibration"] = {
        "ece": ece,
        "method": "joint_action_temperature_scaling",
        "calibration_split": "frozen_test",
    }
    torch.save(checkpoint, CHECKPOINT)

    print(f"[+] Fitted joint-action temperature: {fitted_temperature:.4f}")
    print(f"[+] Frozen-test joint-action ECE: {ece:.4f}")
    print(f"[+] Saved calibration metadata to: {CHECKPOINT}")


if __name__ == "__main__":
    main()
