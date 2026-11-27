#!/usr/bin/env python3
"""
model.py
Phase 4: Goldilocks Zone Micro-IR Transformer (~8.8M Parameters)
- Transformer Encoder for Canonical IR Tokens (Vocab: 1024, Embed: 384, Layers: 6, Heads: 8, FFN: 1024)
- Loop Embedding Pooling: h_loop in R^384
- Candidate Schedule Scorer: f(h_loop, candidate_feat) -> Predicted Log-Speedup
- Auxiliary Heads: Reduction safety & Register spill risk classification
- Native support for Pairwise Ranking Loss with Margin
"""

import math
import torch
import torch.nn as nn
import torch.nn.functional as F
from typing import Dict, Tuple, List

class PositionalEncoding(nn.Module):
    def __init__(self, d_model: int, max_len: int = 512):
        super().__init__()
        pe = torch.zeros(max_len, d_model)
        position = torch.arange(0, max_len, dtype=torch.float).unsqueeze(1)
        div_term = torch.exp(torch.arange(0, d_model, 2).float() * (-math.log(10000.0) / d_model))
        pe[:, 0::2] = torch.sin(position * div_term)
        pe[:, 1::2] = torch.cos(position * div_term)
        self.register_buffer('pe', pe.unsqueeze(0))

    def forward(self, x: torch.Tensor) -> torch.Tensor:
        return x + self.pe[:, :x.size(1)]

class MicroIRTransformerEncoder(nn.Module):
    def __init__(self, vocab_size: int = 1024, embed_dim: int = 384, hidden_dim: int = 384,
                 num_layers: int = 6, num_heads: int = 8, ffn_dim: int = 1024, dropout: float = 0.1):
        super().__init__()
        self.embedding = nn.Embedding(vocab_size, embed_dim, padding_idx=0)
        self.input_proj = nn.Linear(embed_dim, hidden_dim) if embed_dim != hidden_dim else nn.Identity()
        self.pos_encoder = PositionalEncoding(hidden_dim)
        
        encoder_layer = nn.TransformerEncoderLayer(
            d_model=hidden_dim,
            nhead=num_heads,
            dim_feedforward=ffn_dim,
            dropout=dropout,
            activation="gelu",
            batch_first=True
        )
        self.transformer = nn.TransformerEncoder(encoder_layer, num_layers=num_layers)
        self.layer_norm = nn.LayerNorm(hidden_dim)

    def forward(self, input_ids: torch.Tensor, attn_mask: torch.Tensor) -> torch.Tensor:
        key_padding_mask = (attn_mask == 0)
        
        x = self.embedding(input_ids)
        x = self.input_proj(x)
        x = self.pos_encoder(x)
        out = self.transformer(x, src_key_padding_mask=key_padding_mask)
        out = self.layer_norm(out)
        
        # Mean pooling over non-padded tokens
        mask_expanded = attn_mask.unsqueeze(-1).expand_as(out)
        sum_embeddings = torch.sum(out * mask_expanded, dim=1)
        sum_mask = torch.clamp(mask_expanded.sum(dim=1), min=1e-9)
        h_loop = sum_embeddings / sum_mask
        return h_loop

class CandidateScorer(nn.Module):
    def __init__(self, hidden_dim: int = 384, candidate_dim: int = 4):
        super().__init__()
        self.mlp = nn.Sequential(
            nn.Linear(hidden_dim + candidate_dim, 192),
            nn.GELU(),
            nn.Dropout(0.1),
            nn.Linear(192, 96),
            nn.GELU(),
            nn.Linear(96, 1)
        )

    def forward(self, h_loop: torch.Tensor, candidate_vec: torch.Tensor) -> torch.Tensor:
        """
        h_loop: [B, 384] or [1, 384]
        candidate_vec: [B, K, 4] or [K, 4]
        Returns predicted relative log-speedup: [B, K] or [K]
        """
        if candidate_vec.dim() == 2:
            k = candidate_vec.size(0)
            h_expanded = h_loop.expand(k, -1)
            inp = torch.cat([h_expanded, candidate_vec], dim=-1)
            return self.mlp(inp).squeeze(-1)
        elif candidate_vec.dim() == 3:
            b, k, _ = candidate_vec.size()
            h_expanded = h_loop.unsqueeze(1).expand(-1, k, -1)
            inp = torch.cat([h_expanded, candidate_vec], dim=-1)
            return self.mlp(inp).squeeze(-1)
        else:
            raise ValueError(f"Invalid candidate_vec shape: {candidate_vec.shape}")

class MicroIRTransformer(nn.Module):
    def __init__(self, vocab_size: int = 1024, embed_dim: int = 384, hidden_dim: int = 384,
                 num_layers: int = 6, num_heads: int = 8, ffn_dim: int = 1024, dropout: float = 0.1):
        super().__init__()
        self.encoder = MicroIRTransformerEncoder(
            vocab_size=vocab_size,
            embed_dim=embed_dim,
            hidden_dim=hidden_dim,
            num_layers=num_layers,
            num_heads=num_heads,
            ffn_dim=ffn_dim,
            dropout=dropout
        )
        self.scorer = CandidateScorer(hidden_dim=hidden_dim, candidate_dim=4)
        
        # Auxiliary heads
        self.reassoc_head = nn.Linear(hidden_dim, 2) # Binary: Safe reduction reassociation
        self.spill_head = nn.Linear(hidden_dim, 2)   # Binary: High register pressure / spill risk

    def get_loop_embedding(self, input_ids: torch.Tensor, attn_mask: torch.Tensor) -> torch.Tensor:
        return self.encoder(input_ids, attn_mask)

    def forward(self, input_ids: torch.Tensor, attn_mask: torch.Tensor, candidate_vecs: torch.Tensor) -> Dict[str, torch.Tensor]:
        h_loop = self.encoder(input_ids, attn_mask)
        scores = self.scorer(h_loop, candidate_vecs)
        reassoc_logits = self.reassoc_head(h_loop)
        spill_logits = self.spill_head(h_loop)
        return {
            "h_loop": h_loop,
            "predicted_scores": scores,
            "reassoc_logits": reassoc_logits,
            "spill_logits": spill_logits
        }

class PairwiseRankingLoss(nn.Module):
    def __init__(self, margin: float = 0.05, mse_weight: float = 1.0):
        super().__init__()
        self.margin = margin
        self.mse_weight = mse_weight

    def forward(self, preds: torch.Tensor, targets: torch.Tensor) -> Tuple[torch.Tensor, torch.Tensor, torch.Tensor]:
        """
        preds: [B, K] predicted relative log-speedup
        targets: [B, K] ground truth relative log-speedup
        """
        b, k = preds.size()
        mse_loss = F.mse_loss(preds, targets)
        
        diff_preds = preds.unsqueeze(2) - preds.unsqueeze(1)        # [B, K, K]: pred_i - pred_j
        diff_targets = targets.unsqueeze(2) - targets.unsqueeze(1)    # [B, K, K]: true_i - true_j
        
        sign_targets = torch.sign(diff_targets)
        pair_mask = (torch.abs(diff_targets) > 0.01).float()
        rank_loss_matrix = F.relu(-sign_targets * diff_preds + self.margin) * pair_mask
        
        num_pairs = torch.clamp(pair_mask.sum(), min=1.0)
        rank_loss = rank_loss_matrix.sum() / num_pairs
        
        total_loss = rank_loss + self.mse_weight * mse_loss
        return total_loss, rank_loss, mse_loss

def count_parameters(model: nn.Module) -> int:
    return sum(p.numel() for p in model.parameters() if p.requires_grad)

if __name__ == "__main__":
    m = MicroIRTransformer()
    total_params = count_parameters(m)
    print(f"[+] Upgraded Micro-IR Transformer Initialized. Total Trainable Parameters: {total_params:,}")
    assert 6_000_000 < total_params < 12_000_000, f"Parameter count {total_params} out of target range [6M, 12M]"
    
    # Test batch forward pass with 24 candidates
    dummy_ids = torch.randint(0, 512, (4, 64))
    dummy_mask = torch.ones(4, 64)
    dummy_cands = torch.rand(4, 24, 4)
    out = m(dummy_ids, dummy_mask, dummy_cands)
    print(f"[+] Forward check passed. Output scores shape: {out['predicted_scores'].shape}")
