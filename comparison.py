"""Build the self-contained route comparison from the archived and new policies."""
import heapq
import json

import numpy as np

from audit_paths import best, snapshot
from benchmark import GRAPH, REWARD, ROOT
from double_q import train

COST = {u: {v: GRAPH[u][v] for v in edges} for u, edges in REWARD.items()}


def dijkstra(graph, start):
    queue = [(0, start)]
    distances, paths = {start: 0}, {start: [start]}
    while queue:
        cost, u = heapq.heappop(queue)
        if distances[u] != cost:
            continue
        for v, weight in graph[u].items():
            candidate = cost + weight
            if candidate < distances.get(v, float("inf")):
                paths[v] = paths[u] + [v]
                distances[v] = candidate
                heapq.heappush(queue, (candidate, v))
    return paths


def walk(actions, start, seed):
    """The legacy policy is goal-blind. The viewer stops at first goal arrival."""
    rng = np.random.RandomState(seed)
    path = [start]
    for _ in range(5):
        neighbors = actions[path[-1]]
        choices = [v for v in neighbors if v not in path]
        if not choices:
            break
        path.append(int(rng.choice(choices, size=1)[0]) if len(neighbors)>1 else choices[0])
    return path


def probabilities(actions, start):
    # No revisits, so the probability of visiting each node equals its hit rate.
    hit = dict.fromkeys(actions, 0.0)

    def visit(path, mass):
        u = path[-1]
        hit[u] += mass
        if len(path) < 6:
            choices = [v for v in actions[u] if v not in path]
            for v in choices:
                visit(path + [v], mass / len(choices))

    visit([start], 1.0)
    return hit


def generate():
    _, a, b = snapshot()
    actions = best(a+b)
    if actions != {u: tuple(edges) for u, edges in REWARD.items()}:
        raise ValueError("Archived policy and valid actions disagree")
    data = dict(cost=COST, walks={}, hit={}, models={})
    for start in actions:
        data["walks"][start] = [walk(actions, start, s) for s in range(100)]
        data["hit"][start] = probabilities(actions, start)
    for objective, graph in [("hops", REWARD), ("cost", COST)]:
        policies = {g: train(g, graph=graph, seed=42) for g in graph}
        data["models"][objective] = dict(
            sweeps={g: p.sweeps for g, p in policies.items()},
            learned={s: {g: p.route(s) for g, p in policies.items()} for s in graph},
            reference={s: dijkstra(graph, s) for s in graph})
    return data


def build():
    template = (ROOT/"compare.html").read_text(encoding="utf-8")
    template = template.replace("/*PARKING*/", (ROOT/"parking.js").read_text(encoding="utf-8"))
    template = template.replace("/*AISLES*/", (ROOT/"aisles.js").read_text(encoding="utf-8"))
    payload = json.dumps(generate(), separators=(",", ":"))
    (ROOT/"index.html").write_text(template.replace("/*DATA*/", payload), encoding="utf-8")


if __name__ == "__main__":
    build()
