"""Independent comparison against Floyd-Warshall. No reference routes enter training."""
import unittest

from benchmark import GRAPH, REWARD, PAPER
from double_q import train, update


def distances(graph):
    d = {u: {v: 0 if u == v else graph[u].get(v, float("inf"))
             for v in graph} for u in graph}
    for k in graph:
        for u in graph:
            for v in graph:
                d[u][v] = min(d[u][v], d[u][k]+d[k][v])
    return d


def evaluate(graph, seeds):
    reference = distances(graph)
    count = longest = 0
    for goal in graph:
        baseline = None
        for seed in seeds:
            policy = train(goal, graph=graph, seed=seed)
            longest = max(longest, policy.sweeps)
            if baseline is None:
                baseline = policy.q1
            if baseline != policy.q1:
                raise AssertionError((goal, seed, "values changed across seeds"))
            for start in graph:
                path = policy.route(start)
                cost = sum(graph[u][v] for u, v in zip(path, path[1:]))
                if (path[0] != start or path[-1] != goal or len(path) != len(set(path))
                        or cost != reference[start][goal]):
                    raise AssertionError((start, goal, seed, path, cost))
                count += start != goal
    return count, longest


class DoubleQTests(unittest.TestCase):
    def test_all_pairs(self):
        for graph in (GRAPH, REWARD):
            self.assertEqual(evaluate(graph, range(5))[0], 3510)

    def test_paper_hops(self):
        for goal, (published, _, _) in PAPER.items():
            path = train(goal).route(1)
            self.assertEqual(len(path), len(published))

    def test_cross_evaluation(self):
        a = {1: {2: 0}, 2: {3: -1, 4: -3}}
        b = {1: {2: 0}, 2: {3: -8, 4: -2}}
        update(a, b, 1, 2, 1)
        self.assertEqual(a[1][2], -9)
        self.assertEqual(b[1][2], 0)

    def test_terminal_and_unreachable(self):
        graph = {1: {2: 1, 3: 2}, 2: {}, 3: {1: 1}}
        policy = train(3, graph=graph)
        self.assertEqual(policy.route(1), [1, 3])
        self.assertEqual(policy.route(3), [3])
        self.assertEqual(policy.q1[3], {})
        with self.assertRaises(ValueError):
            policy.route(2)
        with self.assertRaises(ValueError):
            train(4, graph=graph)

    def test_no_partial_solution(self):
        with self.assertRaises(RuntimeError):
            train(25, max_sweeps=1)
        with self.assertRaises(ValueError):
            train(2, graph={1: {2: -1}, 2: {}})


if __name__ == "__main__":
    for name, graph in [("hops", REWARD), ("cost", GRAPH)]:
        print(name, "nontrivial routes and maximum sweeps:", evaluate(graph, range(100)))
    for goal in PAPER:
        print(goal, train(goal).route(1))
