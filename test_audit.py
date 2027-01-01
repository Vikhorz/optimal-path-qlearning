import unittest
from fractions import Fraction
from unittest.mock import patch

import numpy as np

from audit_paths import ROOT, archive, best, outcomes, snapshot


class OriginalRollout(unittest.TestCase):
    def test_paths_through_original_evaluation(self):
        _, a, b = snapshot()
        source = (ROOT / "src/ql-dql.py").read_text().split("goal_state = 6")[1]
        source = source.replace("int(next_step_index)", "int(next_step_index.item())")
        source = source.replace("size=1))", "size=1).item())")
        code = compile(source, "ql-dql.py (evaluation)", "exec")
        for goal, (route, _, _) in archive().items():
            with self.subTest(goal=goal):
                probability = Fraction(1)
                env = dict(np=np, Q=(a+b).view(np.matrix), initial_state=0,
                           goal_state=goal-1, cumulative_reward=0, print=lambda *args: None)

                def force_branch(options, size):
                    nonlocal probability
                    choice = route[len(env["steps"])] - 1
                    self.assertIn(choice, options)
                    probability /= len(options)
                    return np.array([choice])

                # Conditional replay checks reachability, never used to score a run.
                with patch.object(np.random, "choice", force_branch):
                    exec(code, env)
                self.assertEqual([x+1 for x in env["steps"]], route)
                distribution = dict(outcomes(best(a+b), goal))
                self.assertEqual(sum(distribution.values()), 1)
                self.assertEqual(distribution[tuple(route)], probability)
