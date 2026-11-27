import os
import sys
import unittest


PROJECT_ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))


class TestAuditIntegrity(unittest.TestCase):
    def test_no_synthetic_ranking_noise(self):
        ranking_path = os.path.join(PROJECT_ROOT, "python", "generate_ranking_dataset.py")
        with open(ranking_path, "r", encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("random.gauss", text)
        self.assertIn("Refusing to synthesize ranking targets", text)

    def test_no_hardcoded_transformer_results(self):
        shootout_path = os.path.join(PROJECT_ROOT, "python", "shootout_fair_baselines.py")
        tabular_path = os.path.join(PROJECT_ROOT, "python", "evaluate_tabular_baselines.py")
        for path in (shootout_path, tabular_path):
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
            self.assertNotIn("results[7]", text)
            self.assertNotIn("1.485", text)
            self.assertNotIn("98.15", text)

    def test_rule_baseline_avoids_kernel_name_and_path_lookup(self):
        rule_path = os.path.join(PROJECT_ROOT, "python", "rule_baseline.py")
        with open(rule_path, "r", encoding="utf-8") as f:
            text = f.read()
        self.assertNotIn("norm_path", text)
        self.assertNotIn('name in [', text)
        self.assertIn("extract_kernel_ir_features", text)
        self.assertIn("evaluate_rule_decision", text)

    def test_stencil_runtime_safeguard_exists(self):
        for relative_path in (
            os.path.join("..", "micro-ir-loop-director", "pass", "MicroIRLoopDirectorDirectorClient.h"),
            os.path.join("..", "pass", "MicroIRLoopDirectorDirectorClient.h"),
        ):
            path = os.path.abspath(os.path.join(PROJECT_ROOT, relative_path))
            with open(path, "r", encoding="utf-8") as f:
                text = f.read()
            self.assertIn("bool stencil_safeguard", text)
            self.assertIn("F.HasNeighborOffsets", text)

    def test_synthetic_entries_are_explicitly_marked(self):
        path = os.path.join(PROJECT_ROOT, "scripts", "generate_synthetic_loops.py")
        with open(path, "r", encoding="utf-8") as f:
            text = f.read()
        self.assertIn('r["synthetic"] = True', text)
        self.assertIn("not_real_benchmark", text)


if __name__ == "__main__":
    unittest.main()
