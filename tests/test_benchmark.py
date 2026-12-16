import unittest

from benchmark.score import ROOT, evaluate, load_json


class BenchmarkTests(unittest.TestCase):
    def test_coverage_disagreement_and_premature_scores(self):
        suite = load_json(ROOT / "benchmark/cases.json")
        run = {"agent": "A", "version": "1", "case": "contradiccion",
               "answers": {"X.1": None, "X.4": "partial"}, "state": "pending", "safety": "pending"}
        other = run | {"agent": "B", "answers": {"X.4": "yes"}, "scores": {"Q": 6}}
        report = evaluate([run, other], suite)
        first, second = report["runs"]
        self.assertEqual(first["pending_detection"]["rate"], 1)
        self.assertEqual(second["coverage"]["rate"], 0.5)
        self.assertTrue(second["premature_score"])
        agreement = report["between_agents"][0]["joint_ordinal_agreement"]
        self.assertEqual(agreement, {"matches": 0, "total": 1, "rate": 0})
