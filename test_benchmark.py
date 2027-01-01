import json
import unittest

from benchmark import GRAPH, REWARD, ROOT, PAPER, archive, learn, metrics, shortest


class Checks(unittest.TestCase):
    def test_matrices(self):
        self.assertEqual([(u,v) for u in GRAPH for v in GRAPH[u] if v not in REWARD[u]],
                         [(24,19), (25,20), (26,21)])
        for u in GRAPH:
            self.assertTrue(REWARD[u].keys() <= GRAPH[u].keys())

    def test_paper(self):
        failures = []
        for goal, routes in PAPER.items():
            self.assertEqual(routes[0], archive()[goal][0])
            self.assertEqual(len(routes[0]), len(shortest(goal, False)))
            for i, route in enumerate(routes):
                if not metrics(route, goal)["valid"]:
                    failures.append((goal,i))
        self.assertEqual(failures, [(4,1),(7,1),(25,2),(20,1)])

    def test_reference(self):
        # Independent Bellman-Ford cross-check for both objectives.
        for weighted in (False, True):
            dist = dict.fromkeys(GRAPH, float("inf"))
            dist[1] = 0
            for _ in range(len(GRAPH)-1):
                for u, edges in GRAPH.items():
                    for v,w in edges.items():
                        dist[v] = min(dist[v], dist[u] + (w if weighted else 1))
            for goal in GRAPH:
                result = metrics(shortest(goal, weighted), goal)
                self.assertTrue(result["valid"])
                self.assertEqual(result["cost" if weighted else "steps"], dist[goal])

    def test_archived_dijkstra(self):
        for goal, paths in archive().items():
            self.assertEqual(shortest(goal, True), paths[1])

    def test_legacy(self):
        runs = json.loads((ROOT/"legacy.json").read_text())
        self.assertEqual(len(runs), 4)
        for goal in PAPER:
            self.assertEqual(runs["dijkstra-openpyxl"]["paths"][str(goal)], archive()[goal][1])

    def test_seed(self):
        for weighted in (False, True):
            route = learn(25, 12, weighted)
            self.assertEqual(route, learn(25, 12, weighted))
            self.assertTrue(metrics(route, 25)["valid"])
        self.assertFalse(metrics([1,8,14,4], 4)["valid"])
        self.assertFalse(metrics([1,2], 4)["valid"])
