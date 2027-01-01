import csv
import json
import unittest

from audit_paths import ROOT, archive, best, outcomes, snapshot
from reward_audit import archived
from unforced_paths import TRIALS


class UnforcedResults(unittest.TestCase):
    def test_observed_paths(self):
        _, a, b = snapshot()
        with (ROOT/"unforced_paths.csv").open() as file:
            rows = list(csv.DictReader(file))
        self.assertEqual([int(row["goal"]) for row in rows], sorted(archive()))
        for row in rows:
            goal = int(row["goal"])
            target = tuple(archive()[goal][0])
            distribution = dict(outcomes(best(a+b), goal))
            self.assertIn(tuple(json.loads(row["first_draw"])), distribution)
            self.assertEqual(tuple(json.loads(row["reference"])), target)
            self.assertEqual(int(row["trials"]), TRIALS)
            self.assertLessEqual(int(row["exact"]), int(row["reached"]))
            self.assertLessEqual(int(row["reached"]), TRIALS)
            p = float(distribution[target])
            self.assertLess(abs(int(row["exact"]) - TRIALS*p), 6*(TRIALS*p*(1-p))**0.5)

    def test_replay_and_rewards(self):
        trace = json.loads((ROOT/"training_trace.json").read_text())
        legacy = json.loads((ROOT/"legacy.json").read_text())["ql-dql"]
        self.assertEqual(trace["original_path"], legacy["paths"][str(trace["goal"])])
        self.assertEqual(trace["checkpoints"]["3200000"]["total"], legacy["training_reward"])
        with (ROOT/"reward_audit.csv").open() as file:
            rows = list(csv.DictReader(file))
        self.assertEqual([float(row["archived"]) for row in rows], archived())
        for row in rows:
            self.assertEqual(row["sum_exact"], "True")
            self.assertEqual(float(row["seed42_total"]),
                             trace["checkpoints"][row["hypothesized_updates"]]["total"])
