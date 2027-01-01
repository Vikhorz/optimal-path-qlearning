"""Goal-conditioned Double Q-learning for the repository's deterministic graphs."""
import argparse
from dataclasses import dataclass
from random import Random

from benchmark import GRAPH, REWARD


@dataclass
class Policy:
    goal: int
    q1: dict
    q2: dict
    sweeps: int

    def route(self, start):
        if start not in self.q1:
            raise ValueError(f"Node {start} cannot reach {self.goal} or is unknown")
        path = [start]
        while path[-1] != self.goal:
            u = path[-1]
            # Stable node-ID tie break among equally valuable moves.
            v = min(self.q1[u], key=lambda x: (-(self.q1[u][x] + self.q2[u][x]), x))
            if v in path:
                raise RuntimeError("Cycle in learned policy")
            path.append(v)
        return path


def reachable(graph, goal):
    """Mask dead ends using connectivity only. No costs or routes are calculated."""
    if goal not in graph:
        raise ValueError(f"Unknown destination {goal}")
    incoming = {u: [] for u in graph}
    for u, edges in graph.items():
        for v, cost in edges.items():
            if v not in graph or not isinstance(cost, int) or cost <= 0:
                raise ValueError("Expected known nodes and positive integer costs")
            incoming[v].append(u)
    seen, stack = {goal}, [goal]
    while stack:
        for u in incoming[stack.pop()]:
            if u not in seen:
                seen.add(u)
                stack.append(u)
    return seen


def update(active, other, u, v, cost):
    """Select with the active table, evaluate with the opposite table."""
    if active[v]:
        action = max(active[v], key=active[v].get)
        active[u][v] = -cost + other[v][action]
    else:
        active[u][v] = -cost


def converged(q1, q2, transitions):
    if q1 != q2:
        return False
    values = {u: max(row.values(), default=0) for u, row in q1.items()}
    return all(q1[u][v] == -cost + values[v] for u, v, cost in transitions)


def train(goal, *, graph=REWARD, seed=42, max_sweeps=1000):
    """One training run per destination, reusable from every reachable source.

    Each full sweep samples every legal transition once per table in shuffled
    order. Unit learning rate and no discount suit deterministic integer costs.
    """
    nodes = reachable(graph, goal)
    q1 = {u: {v: 0 for v in sorted(graph[u]) if v in nodes and u != goal}
          for u in sorted(nodes)}
    q2 = {u: row.copy() for u, row in q1.items()}
    transitions = [(u, v, graph[u][v]) for u, row in q1.items() for v in row]
    samples = [(u, v, cost, swap) for u, v, cost in transitions for swap in (False, True)]
    rng = Random(seed)
    for sweep in range(1, max_sweeps+1):
        rng.shuffle(samples)
        for u, v, cost, swap in samples:
            if swap:
                update(q2, q1, u, v, cost)
            else:
                update(q1, q2, u, v, cost)
        if converged(q1, q2, transitions):
            return Policy(goal, q1, q2, sweep)
    raise RuntimeError(f"Double Q did not converge within {max_sweeps} sweeps")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--start", type=int, default=1)
    parser.add_argument("--goal", type=int, required=True)
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--objective", choices=["hops", "cost"], default="hops")
    args = parser.parse_args()
    graph = REWARD if args.objective == "hops" else GRAPH
    try:
        policy = train(args.goal, graph=graph, seed=args.seed)
        path = policy.route(args.start)
    except (ValueError, RuntimeError) as error:
        parser.error(str(error))
    print("Route:", " -> ".join(map(str, path)))
    print("Hops:", len(path)-1)
    print("Workbook cost:", sum(GRAPH[u][v] for u,v in zip(path, path[1:])))
    print("Objective:", args.objective, "| Training sweeps:", policy.sweeps)


if __name__ == "__main__":
    main()
