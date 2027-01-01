"""Build the offline experiment explorer and per-trial CSV."""
import csv
import heapq
import json
import random
import re
from pathlib import Path

from openpyxl import load_workbook

ROOT = Path(__file__).resolve().parent
# Figure captions 2–7, DOI 10.26682/csjuod.2023.26.2.45, one-based IDs.
PAPER = {
    4: [[1,2,4], [1,8,14,4], [1,3,6,4]],
    7: [[1,3,6,7], [1,8,13,3,18,23,7], [1,2,5,18,23,7]],
    18: [[1,2,5,18], [1,8,13,4,18], [1,3,12,17,4,5,18]],
    22: [[1,3,4,22], [1,8,13,4,22], [1,2,13,4,6,27,22]],
    25: [[1,3,4,20,25], [1,8,13,4,20,25], [1,2,13,4,20,27,7,25]],
    20: [[1,2,4,20], [1,8,13,5,20], [1,8,2,5,18,4,20]],
}


def matrix(name):
    rows = list(load_workbook(ROOT / "data" / (name + ".xlsx"), data_only=True).active.values)
    if name.startswith("reward"):
        rows = rows[1:]
    if len(rows) != 27 or any(len(row) != 27 for row in rows):
        raise ValueError("Expected 27 nodes")
    return {i: {j: w for j, w in enumerate(row, 1) if w > 0 and i != j}
            for i, row in enumerate(rows, 1)}


GRAPH = matrix("adj-matrix")
REWARD = matrix("reward-27x27")


def shortest(goal, weighted):
    queue = [(0, 1)]
    dist, parent = {1: 0}, {}
    while queue:
        cost, u = heapq.heappop(queue)
        if cost != dist[u]:
            continue
        if u == goal:
            path = [goal]
            while path[-1] != 1:
                path.append(parent[path[-1]])
            return path[::-1]
        for v, w in GRAPH[u].items():
            score = cost + (w if weighted else 1)
            if score < dist.get(v, float("inf")):
                dist[v], parent[v] = score, u
                heapq.heappush(queue, (score, v))
    raise ValueError("Unreachable destination")


def rollout(goal, choose, limit=26):
    path = [1]
    while path[-1] != goal and len(path) <= limit:
        path.append(choose(path[-1]))
    return path


def learn(goal, seed, weighted, updates=5000):
    """Tabular Q-learning with uniform transition sampling and terminal goal."""
    rng = random.Random(seed)
    q = {u: dict.fromkeys(edges, 0.0) for u, edges in GRAPH.items()}
    transitions = [(u, v, w if weighted else 1) for u, edges in GRAPH.items()
                   if u != goal for v, w in edges.items()]
    for _ in range(updates):
        u, v, cost = rng.choice(transitions)
        target = -cost + (0 if v == goal else max(q[v].values()))
        q[u][v] += 0.5 * (target - q[u][v])
    return rollout(goal, lambda u: max(q[u], key=q[u].get))


def metrics(path, goal):
    bad = [f"{u}->{v}" for u, v in zip(path, path[1:]) if v not in GRAPH[u]]
    valid = not bad and path[0] == 1 and path[-1] == goal
    return dict(path=path, steps=len(path)-1, valid=valid, missing=bad,
                cost=sum(GRAPH[u][v] for u, v in zip(path, path[1:])) if valid else None)


def archive():
    rows = (ROOT / "results/results.txt").read_text().splitlines()[:13]
    return {int(row.split()[0]): [[x+1 for x in json.loads(p)]
                                  for p in re.findall(r"\[[^\]]+\]", row)] for row in rows}


def build():
    legacy = json.loads((ROOT / "legacy.json").read_text())
    saved = archive()
    data = {}
    with (ROOT / "trials.csv").open("w", newline="") as file:
        writer = csv.writer(file)
        writer.writerow(["goal","seed","model","path","reached","steps_taken","cost"])
        for goal in range(2, 28):
            refs = {"Fewest hops": shortest(goal, False), "Least cost": shortest(goal, True)}
            record = data[goal] = {"runs": [], "sources": {}}
            for label, source in [("Paper", PAPER), ("Archive", saved)]:
                if goal in source:
                    record["sources"][label] = {k: metrics(p, goal) for k,p in
                        zip(["Q-learning","Dijkstra","Random"], source[goal])}
            if goal in PAPER:
                record["sources"]["Replay"] = {k: metrics(v["paths"][str(goal)], goal)
                                               for k,v in legacy.items()}
            for seed in range(20):
                rng = random.Random(seed)
                paths = {"Q · hops": learn(goal, seed, False),
                         "Q · cost": learn(goal, seed, True), **refs,
                         "Random": rollout(goal, lambda u: rng.choice(list(GRAPH[u])))}
                run = {k: metrics(p, goal) for k,p in paths.items()}
                record["runs"].append(run)
                for k, m in run.items():
                    writer.writerow([goal, seed, k, m["path"], m["valid"], m["steps"], m["cost"]])
    template = (ROOT / "explorer.html").read_text(encoding="utf-8-sig")
    payload = json.dumps([GRAPH, data], separators=(",", ":"))
    (ROOT / "history.html").write_text(template.replace("/*DATA*/", payload), encoding="utf-8")
    from comparison import build as build_comparison
    build_comparison()


if __name__ == "__main__":
    build()
