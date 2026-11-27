#!/usr/bin/env python3
"""
rlcd_loss.py
Reinforcement Learning for Calibrated Decisions (RLCD) Loss Functions.

Implements:
1. Strictly proper Brier Scoring Rule for Calibrated Speedup Probability.
2. Asymmetric Compiler Regression Penalty (penalizes high probability mass on actions with S(a) < 1.0).
3. Multi-Task Focal Distillation Loss for Stage 1 Cold-Start compiler distillation.
"""

import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Dict, Tuple

class RLCDCalibratedLoss(nn.Module):
    """
    Implements Reinforcement Learning for Calibrated Decisions (RLCD)
    using strictly proper Brier Scoring Rules with asymmetric regression penalties.
    """
    def __init__(self, regression_penalty_weight: float = 2.5, noise_margin: float = 0.05):
        super().__init__()
        self.reg_weight = regression_penalty_weight
        self.noise_margin = noise_margin

    def forward(
        self,
        action_probs: Dict[str, torch.Tensor],
        sampled_actions: Dict[str, torch.Tensor],
        speedup_ratios: torch.Tensor
    ) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """
        action_probs: dict containing probs for vf, if, uf, tf: [B, C]
        sampled_actions: dict with chosen indices: [B]
        speedup_ratios: tensor of measured speedup relative to -O3: [B]
        """
        # 1. Compute joint action probability under independent factor assumption
        p_joint = (
            action_probs["vf"].gather(1, sampled_actions["vf"].unsqueeze(1)).squeeze(1) *
            action_probs["if"].gather(1, sampled_actions["if"].unsqueeze(1)).squeeze(1) *
            action_probs["uf"].gather(1, sampled_actions["uf"].unsqueeze(1)).squeeze(1) *
            action_probs["tf"].gather(1, sampled_actions["tf"].unsqueeze(1)).squeeze(1)
        )

        # 2. Ground-truth verified outcome (Speedup > 1.0 + margin considering physical noise)
        ground_truth = (speedup_ratios > (1.0 + self.noise_margin)).float()

        # 3. Strictly Proper Brier Score: (p - y)^2
        brier_loss = F.mse_loss(p_joint, ground_truth)

        # 4. Asymmetric compiler regression penalty: penalize confident slowdowns
        slowdown_mask = (speedup_ratios < 1.0).float()
        slowdown_severity = (1.0 - speedup_ratios).clamp(min=0.0)
        regression_penalty = (slowdown_mask * slowdown_severity * p_joint).mean()

        total_loss = brier_loss + self.reg_weight * regression_penalty
        return total_loss, brier_loss, regression_penalty


class MultiTaskFocalDistillationLoss(nn.Module):
    """
    Stage 1: Compiler Distillation Cold-Start Loss.
    Multi-task focal loss across factorized heads (VF, IF, UF, TF) to distill
    safe baseline decisions (e.g., from Clang -O3 remarks or heuristic teacher).
    """
    def __init__(self, gamma: float = 2.0):
        super().__init__()
        self.gamma = gamma

    def _focal_ce(self, logits: torch.Tensor, targets: torch.Tensor) -> torch.Tensor:
        ce = F.cross_entropy(logits, targets, reduction="none")
        pt = torch.exp(-ce)
        focal = ((1.0 - pt) ** self.gamma) * ce
        return focal.mean()

    def forward(
        self,
        logits: Dict[str, torch.Tensor],
        targets: Dict[str, torch.Tensor]
    ) -> Tuple[torch.Tensor, Dict[str, torch.Tensor]]:
        losses = {}
        for head in ["vf", "if", "uf", "tf"]:
            key = f"{head}_logits"
            if key in logits and head in targets:
                losses[head] = self._focal_ce(logits[key], targets[head])
            else:
                losses[head] = torch.tensor(0.0, device=logits[list(logits.keys())[0]].device)

        total_loss = losses["vf"] + losses["if"] + losses["uf"] + losses["tf"]
        return total_loss, losses

