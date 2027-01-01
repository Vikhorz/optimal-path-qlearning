import json
import math
import unittest

import numpy as np

from audit_paths import best, outcomes, snapshot
from comparison import COST, REWARD, ROOT, generate
from test_double_q import distances


class ComparisonTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = generate()

    def test_offline_data(self):
        page = (ROOT/"index.html").read_text(encoding="utf-8")
        embedded = page.split("const data=", 1)[1].split(";", 1)[0]
        self.assertEqual(json.loads(embedded), json.loads(json.dumps(self.data)))

    def test_same_graph(self):
        for mode, graph in (("cost", COST), ("hops", REWARD)):
            expected = distances(graph)
            for method in ("reference", "learned"):
                for start, paths in self.data["models"][mode][method].items():
                    self.assertEqual(set(paths), set(graph))
                    for goal, path in paths.items():
                        self.assertEqual((path[0], path[-1]), (start, goal))
                        cost = sum(graph[u][v] for u,v in zip(path, path[1:]))
                        self.assertEqual(cost, expected[start][goal])

    def test_original(self):
        _, a, b = snapshot()
        actions = best(a+b)
        for goal in actions:
            p = sum(m for path,m in outcomes(actions, goal) if path[-1] == goal)
            self.assertAlmostEqual(self.data["hit"][1][goal], float(p))
        for start, walks in self.data["walks"].items():
            self.assertEqual(len(walks), 100)
            for path in walks:
                self.assertEqual(path[0], start)
                self.assertEqual(len(set(path)), len(path))
                self.assertLessEqual(len(path), 6)
                for u,v in zip(path,path[1:]):
                    self.assertIn(v, actions[u])

    def test_original_seed_stream(self):
        # Compare the cached walk prefixes with the actual legacy evaluation.
        _, a, b = snapshot()
        source = (ROOT/"src/ql-dql.py").read_text().split("goal_state = 6")[1]
        source = source.replace("int(next_step_index)", "int(next_step_index.item())")
        code = compile(source.replace("size=1))", "size=1).item())"), "ql-dql.py", "exec")
        rng = np.random.RandomState()
        for start, goal in [(1,25), (1,4), (25,1), (18,7)]:
            for seed, path in enumerate(self.data["walks"][start]):
                rng.seed(seed)
                env = dict(np=np, Q=(a+b).view(np.matrix), initial_state=start-1,
                           goal_state=goal-1, print=lambda *args: None, cumulative_reward=0)
                state = np.random.get_state()
                try:
                    np.random.set_state(rng.get_state())
                    exec(code, env)
                finally:
                    np.random.set_state(state)
                prefix = path[:path.index(goal)+1] if goal in path else path
                self.assertEqual([v+1 for v in env["steps"]], prefix)

    def test_edge_clearance(self):
        template = (ROOT/"compare.html").read_text(encoding="utf-8")
        coords = json.loads(template.split("const coords=")[1].split(";")[0])
        for u, edges in COST.items():
            for v in edges:
                x,y = coords[u]
                a,b = coords[v]
                dx,dy = a-x,b-y
                for w in COST.keys()-{u,v}:
                    i,j = coords[w]
                    t = min(1,max(0,((i-x)*dx+(j-y)*dy)/(dx**2+dy**2)))
                    self.assertGreater(math.hypot(i-x-t*dx,j-y-t*dy), 30)
