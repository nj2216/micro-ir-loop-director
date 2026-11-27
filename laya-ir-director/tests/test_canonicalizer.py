#!/usr/bin/env python3
import unittest
import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "../python")))
from canonicalize_ir import IRCanonicalizer

class TestIRCanonicalizer(unittest.TestCase):
    def setUp(self):
        self.canonicalizer = IRCanonicalizer()

    def test_alpha_renaming(self):
        sample_ir = [
            "%i.0 = phi i32 [ 0, %entry ], [ %inc, %loop ]",
            "%ptr = getelementptr inbounds double, double* %A, i64 %i.0",
            "%val = load double, double* %ptr, align 8",
            "%mul = fmul double %val, 2.0",
            "%acc = fadd double %prev, %mul",
            "%inc = add nsw i32 %i.0, 1"
        ]
        tokens = self.canonicalizer.canonicalize_loop_ir(sample_ir, nest_depth=2, is_reduction=True)
        token_str = " ".join(tokens)
        
        self.assertIn("<LOOP_NEST>", tokens)
        self.assertIn("<DEPTH_2>", tokens)
        self.assertIn("%iv0", tokens)
        self.assertIn("<REASSOC_CANDIDATE>", tokens)
        self.assertIn("</LOOP_NEST>", tokens)

    def test_encoding_shapes(self):
        sample_ir = ["%v = load double, double* %p, align 8"]
        tokens = self.canonicalizer.canonicalize_loop_ir(sample_ir, nest_depth=1)
        ids, mask = self.canonicalizer.encode(tokens, max_len=64)
        self.assertEqual(len(ids), 64)
        self.assertEqual(len(mask), 64)
        self.assertEqual(ids[0], 2) # <CLS>

if __name__ == "__main__":
    unittest.main()

