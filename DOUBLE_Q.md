# Goal-conditioned Double Q-learning

Run from the repository root with the environment described in REPRODUCTION.md. The new solver itself only needs Python and openpyxl. No retry loop, saved Q tables or reference paths are needed.

```powershell
python double_q.py --start 1 --goal 25
python double_q.py --start 1 --goal 25 --objective cost
```

The default minimizes hops along positive entries of data/reward-27x27.xlsx. Cost mode minimizes the positive directed weights in data/adj-matrix.xlsx. Both exclude self-loops. Cost mode also allows 24 → 19, 25 → 20 and 26 → 21, which are absent from the reward graph. For a controlled comparison on identical connectivity, pass a unit-weight copy of GRAPH to train for the hop objective.

## Changes from the 2023 experiment

The [paper](https://doi.org/10.26682/csjuod.2023.26.2.45) discusses two value tables on p. 494 and compares steps in figures 2–7. The archived script learned equal scores on all positive outgoing edges, chose randomly among ties and could exit after five moves without reaching the destination. See PATH_AUDIT.md and UNFORCED_REPLAY.md.

This is a new offline tabular variant for a known deterministic network. It trains once per destination using the complete set of legal transitions. It does not simulate online driving or use epsilon decay. It can answer multiple start queries after training.

1. Make the destination terminal with zero future value. Remove actions into states that cannot reach it using a connectivity check.
2. Charge one unit per move or the actual edge weight. With discount 1, maximizing return minimizes total cost. The new return cannot be compared directly with the historical cumulative training reward.
3. Initialize both tables to zero. Shuffle all legal transition/table combinations each sweep. Select the next action using the table being updated and evaluate that action in the opposite table. Use learning rate 1 for deterministic transitions.
4. Stop only when the two tables agree and every action satisfies the exact Bellman equation. Positive integer costs allow exact comparisons. An optimal greedy move strictly decreases the remaining cost, so it cannot cycle. Equal scores use the lowest node ID.
5. Return an explicit error if the goal is unreachable, input is invalid or the sweep budget expires. No shortest-path fallback or repeated training attempts are used.

## Results from node 1

| Destination | Returned route | Hops | Published hops |
|---|---|---:|---:|
|4|1 → 2 → 4|2|2|
|7|1 → 2 → 5 → 7|3|3|
|18|1 → 2 → 4 → 18|3|3|
|20|1 → 2 → 4 → 20|3|3|
|22|1 → 2 → 4 → 22|3|3|
|25|1 → 2 → 4 → 20 → 25|4|4|

For destination 25, minimum-hop mode reports workbook cost 8. Minimum-cost mode takes 1 → 8 → 13 → 4 → 20 → 25 with five hops and cost 5.

## Validation

```powershell
python -m unittest
python test_double_q.py
```

The second command trains from scratch for 27 destinations × 100 seeds × 2 objectives. Each policy serves 26 distinct starts plus its own goal. An independent Floyd–Warshall calculation checks the route costs and is used only in tests.

| Objective | Optimal nontrivial routes | Maximum sweeps |
|---|---:|---:|
|Minimum hops|70,200 / 70,200|7|
|Minimum cost|70,200 / 70,200|8|

All seeds 0–99 produced identical converged values for each destination and objective. These checks cover the two supplied graphs. They do not show generalization to unknown, changing or stochastic environments.
