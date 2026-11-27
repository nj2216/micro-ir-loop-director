#!/usr/bin/env python3
"""
rlcd_model.py
ModernBERT with Decoupled Factorized Heads for Compiler Loop Optimization.

Architecture:
- Loop IR (LLVM SSA) -> ModernBERT Encoder -> Latent Vector (h_loop)
- Decoupled Factorized Heads:
    - VF: 4-way ([1, 2, 4, 8])
    - IF: 3-way ([1, 2, 4])
    - UF: 4-way ([1, 2, 4, 8])
    - TF: 2-way ([False, True])
- Combined Action a = (VF, IF, UF, TF)
- Confidence = p(Speedup > 1.05 | IR) (RLCD Calibrated Joint Probability)
- Calibrated Abstention Gate:
    If confidence >= tau -> Apply custom pragmas
    If confidence < tau  -> Abstain (fallback to Clang -O3)
"""

import os
import torch
import torch.nn as nn
import torch.nn.functional as F
from transformers import AutoModel, AutoConfig

VF_VALUES = [1, 2, 4, 8]
IF_VALUES = [1, 2, 4]
UF_VALUES = [1, 2, 4, 8]
TF_VALUES = [False, True]

DEFAULT_MODEL_PATH = os.path.join(os.path.dirname(__file__), "../models/modernbert_base")
if not os.path.exists(DEFAULT_MODEL_PATH):
    DEFAULT_MODEL_PATH = "answerdotai/ModernBERT-base"

class ModernBERTLoopDirector(nn.Module):
    def __init__(self, model_name=DEFAULT_MODEL_PATH, dropout=0.1):
        super().__init__()
        self.config = AutoConfig.from_pretrained(model_name)
        self.encoder = AutoModel.from_pretrained(model_name)
        hidden_size = self.config.hidden_size

        # Decoupled projection layer
        self.proj = nn.Sequential(
            nn.Linear(hidden_size, 512),
            nn.GELU(),
            nn.Dropout(dropout)
        )

        # Factorized action classification heads
        self.vf_head = nn.Linear(512, 4)  # VF: [1, 2, 4, 8]
        self.if_head = nn.Linear(512, 3)  # IF: [1, 2, 4]
        self.uf_head = nn.Linear(512, 4)  # UF: [1, 2, 4, 8]
        self.tf_head = nn.Linear(512, 2)  # TF: [False, True]

    def forward(self, input_ids, attention_mask):
        outputs = self.encoder(input_ids=input_ids, attention_mask=attention_mask)
        # Use mean-pooled representation over unpadded tokens
        mask_exp = attention_mask.unsqueeze(-1).expand_as(outputs.last_hidden_state)
        pooled = (outputs.last_hidden_state * mask_exp).sum(dim=1) / mask_exp.sum(dim=1).clamp(min=1e-9)

        feat = self.proj(pooled)
        return {
            "vf_logits": self.vf_head(feat),
            "if_logits": self.if_head(feat),
            "uf_logits": self.uf_head(feat),
            "tf_logits": self.tf_head(feat),
        }

    def get_action_distribution(self, input_ids, attention_mask):
        logits = self.forward(input_ids, attention_mask)
        probs = {
            "vf": F.softmax(logits["vf_logits"], dim=-1),
            "if": F.softmax(logits["if_logits"], dim=-1),
            "uf": F.softmax(logits["uf_logits"], dim=-1),
            "tf": F.softmax(logits["tf_logits"], dim=-1),
        }
        return probs

    def predict_with_gate(self, input_ids, attention_mask, confidence_gate: float = 0.80):
        """
        Computes optimal directive a* and calibrated confidence.
        If confidence < confidence_gate -> ABSTAIN (preserve Clang -O3 defaults).
        """
        probs = self.get_action_distribution(input_ids, attention_mask)

        # Top indices and marginal probabilities
        vf_prob, vf_idx = torch.max(probs["vf"], dim=-1)
        if_prob, if_idx = torch.max(probs["if"], dim=-1)
        uf_prob, uf_idx = torch.max(probs["uf"], dim=-1)
        tf_prob, tf_idx = torch.max(probs["tf"], dim=-1)

        # Calibrated joint probability: p_joint = P(v) * P(i) * P(u) * P(t)
        calibrated_conf = vf_prob * if_prob * uf_prob * tf_prob

        results = []
        batch_size = input_ids.shape[0]
        for b in range(batch_size):
            conf = calibrated_conf[b].item()
            v_val = VF_VALUES[vf_idx[b].item()]
            i_val = IF_VALUES[if_idx[b].item()]
            u_val = UF_VALUES[uf_idx[b].item()]
            t_val = TF_VALUES[tf_idx[b].item()]

            abstain = (conf < confidence_gate)
            results.append({
                "vf": v_val,
                "if": i_val,
                "uf": u_val,
                "tf": t_val,
                "confidence": conf,
                "abstain": abstain,
                "vf_prob": vf_prob[b].item(),
                "if_prob": if_prob[b].item(),
                "uf_prob": uf_prob[b].item(),
                "tf_prob": tf_prob[b].item()
            })

        return results[0] if batch_size == 1 else results

