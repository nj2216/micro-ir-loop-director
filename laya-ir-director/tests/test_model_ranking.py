#!/usr/bin/env python3
import unittest
import torch
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../python")))
from model import MicroIRTransformer, PairwiseRankingLoss

class TestModelRanking(unittest.TestCase):
    def setUp(self):
        self.model = MicroIRTransformer()
        self.loss_fn = PairwiseRankingLoss(margin=0.04)

    def test_forward_dimensions(self):
        B, L, K = 2, 64, 24
        input_ids = torch.randint(0, 200, (B, L))
        attn_mask = torch.ones(B, L)
        cands = torch.rand(B, K, 4)

        out = self.model(input_ids, attn_mask, cands)
        scores = out["predicted_scores"]
        self.assertEqual(scores.shape, (B, K))
        self.assertEqual(out["h_loop"].shape, (B, 384))

    def test_ranking_loss_direction(self):
        # When predictions match ground truth ranking, rank loss should be near zero
        targets = torch.tensor([[0.5, 0.2, -0.1]])
        preds_correct = torch.tensor([[0.6, 0.3, -0.2]])
        preds_inverted = torch.tensor([[-0.2, 0.3, 0.6]])

        _, rank_l_correct, _ = self.loss_fn(preds_correct, targets)
        _, rank_l_inverted, _ = self.loss_fn(preds_inverted, targets)

        self.assertLess(rank_l_correct.item(), rank_l_inverted.item())

if __name__ == "__main__":
    unittest.main()

