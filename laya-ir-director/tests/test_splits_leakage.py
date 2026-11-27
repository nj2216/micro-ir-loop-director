#!/usr/bin/env python3
"""
tests/test_splits_leakage.py
Unit test verifying split freezing and zero train/val/test leakage.
"""

import os
import json
import hashlib
import unittest

PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
SPLITS_DIR = os.path.join(PROJECT_ROOT, "splits")
TEST_JSON = os.path.join(SPLITS_DIR, "test.json")
TEST_SHA = os.path.join(SPLITS_DIR, "test.json.sha256")
TRAIN_JSON = os.path.join(SPLITS_DIR, "train.json")
VAL_JSON = os.path.join(SPLITS_DIR, "val.json")
DATA_DIR = os.path.join(PROJECT_ROOT, "data")

class TestSplitsLeakage(unittest.TestCase):
    def test_frozen_test_hash(self):
        """Assert that splits/test.json matches its frozen SHA-256 hash."""
        self.assertTrue(os.path.exists(TEST_JSON), "splits/test.json missing")
        with open(TEST_JSON, "rb") as f:
            computed_sha = hashlib.sha256(f.read()).hexdigest()
        
        with open(TEST_SHA, "r") as f:
            expected_sha = f.read().strip().split()[0]
        
        self.assertEqual(computed_sha, expected_sha, f"Hash mismatch on splits/test.json! Expected {expected_sha}, got {computed_sha}")
        self.assertEqual(computed_sha, "dccc7c9d95c86221b8c5ed6929423bba6c0c7bc549db7841a900de29db9dd0b1")

    def test_splits_disjoint(self):
        """Assert that train, val, and test kernel lists are strictly disjoint."""
        with open(TEST_JSON) as f:
            test_kernels = set(os.path.basename(k) for k in json.load(f)["kernels"])
        with open(TRAIN_JSON) as f:
            train_kernels = set(os.path.basename(k) for k in json.load(f)["kernels"])
        with open(VAL_JSON) as f:
            val_kernels = set(os.path.basename(k) for k in json.load(f)["kernels"])

        overlap_test_train = test_kernels.intersection(train_kernels)
        self.assertEqual(len(overlap_test_train), 0, f"Leakage detected between test and train: {overlap_test_train}")

        overlap_test_val = test_kernels.intersection(val_kernels)
        self.assertEqual(len(overlap_test_val), 0, f"Leakage detected between test and val: {overlap_test_val}")

        overlap_train_val = train_kernels.intersection(val_kernels)
        self.assertEqual(len(overlap_train_val), 0, f"Leakage detected between train and val: {overlap_train_val}")

    def test_no_test_kernel_in_datasets(self):
        """Assert that no frozen test kernel appears in train.jsonl or val.jsonl if they exist."""
        with open(TEST_JSON) as f:
            test_kernels = set(os.path.basename(k) for k in json.load(f)["kernels"])

        train_jsonl = os.path.join(DATA_DIR, "train.jsonl")
        val_jsonl = os.path.join(DATA_DIR, "val.jsonl")

        if os.path.exists(train_jsonl):
            with open(train_jsonl) as f:
                for line_idx, line in enumerate(f):
                    if line.strip():
                        item = json.loads(line)
                        bench = os.path.basename(item.get("benchmark", ""))
                        self.assertNotIn(
                            bench, test_kernels,
                            f"LEAKAGE: Frozen test kernel '{bench}' found in train.jsonl line {line_idx+1}!"
                        )

        if os.path.exists(val_jsonl):
            with open(val_jsonl) as f:
                for line_idx, line in enumerate(f):
                    if line.strip():
                        item = json.loads(line)
                        bench = os.path.basename(item.get("benchmark", ""))
                        self.assertNotIn(
                            bench, test_kernels,
                            f"LEAKAGE: Frozen test kernel '{bench}' found in val.jsonl line {line_idx+1}!"
                        )

if __name__ == "__main__":
    unittest.main()

