# Reproducing the parking network experiments

[Open the offline explorer](index.html) in a browser. Choose a destination, then Benchmark, Archive, Paper or Replay where available. Select a row to highlight its path. The display uses precomputed trials. The schematic shows connectivity, with direction given by the route sequence. Keep trials.csv beside index.html for downloads.

## What could be verified

The [2023 paper](https://doi.org/10.26682/csjuod.2023.26.2.45), figures 2–7, reports six Q routes. Each matches the archived sequence and has minimum hop count. None minimizes the workbook's weighted cost. For example, going from 1 through 2 to 4 costs 6 in two hops. Going through 8 and 13 costs 3 in three hops. Both algorithms can be optimal on different objectives.

| Goal | Paper Q hops | Paper Q cost | Minimum cost | Exact paper Q sequence in new hop runs / 20 |
|---|---:|---:|---:|---:|
|4|2|6|3|15|
|7|3|10|6|10|
|18|3|8|4|6|
|20|3|7|4|12|
|22|3|7|4|7|
|25|4|8|5|3|

The online caption text has missing transitions relative to data/adj-matrix.xlsx. Dijkstra to 4 uses 8→14, to 7 uses 13→3 and 3→18, and to 20 uses 13→5 and 5→20. Random to 25 uses 20→27. Check the typeset figures before treating these as author errors. The archive uses different valid routes. The first 13 lines of results/results.txt use zero-based indices. We add one and retain this block separately because the later block has inconsistent transcription. All 39 archived paths are feasible. Dijkstra matches all 13 archived sequences. Archived Q uses 4 hops for both 23 and 27 where 3 suffice.

## Legacy replay

Base commit 2d9b90e. legacy_check.py executes the tracked local scripts in memory from data/, converts one-element NumPy results to scalars and substitutes the six goals at evaluation. Only run it with trusted source files. NumPy seed 42 resets per script. The post-training RNG state is restored for each goal. This paired experiment preserves starting states, action rules and step limits. Historical RNG states were unavailable.

* dijkstra-openpyxl reproduces all six archive paths. Three match the captions exactly.
* qlearning-final-v runs 500,000 updates. Its initial index is 1 (node 2), and its exploitation branch uses a position in the action list as the action ID. It cannot reproduce the node-1 routes as configured.
* ql-dql runs 3.2 million updates. Only goal 4 was reached by a valid route within five moves, in four hops. Its training reward was approximately 2,198,007.40.
* rdm-move runs 3.2 million updates. No valid node-1 path to the six targets was returned on this seed. It allows zero-reward transitions, including nonedges. Its training reward was 422,790.

The Q scripts train before specifying the goal. The reward workbook also lacks positive reverse edges 24→19, 25→20 and 26→21 present in the weighted graph. The cumulative reward plotting script sorts hard-coded values independently, and training totals have different horizons from single-route costs. The reward curves and runtime claims remain unreplicated. Results here cover the six captions and repository archive, without asserting a complete replication of every table.

## Modern benchmark

All methods use positive off-diagonal directed edges from adj-matrix.xlsx, starting at node 1. The two tabular policies independently minimize hops or weighted cost. For each goal and seed, start from zero, sample 5,000 legal nonterminal transitions uniformly with replacement, and update with learning rate 0.5, discount 1, negative step cost and zero continuation at the goal. Greedy ties use the first neighbor in ascending order. Evaluation stops after 26 moves. Random chooses uniformly among legal neighbors. Failures count against success and have blank costs.

Across 26 goals and seeds 0–19, each policy attained its own optimum in 520/520 trials. Random reached the target in 218/520. Unit and weighted Dijkstra provide exact references, independently checked with Bellman–Ford. Deterministic references repeat in the CSV for paired comparisons. These are in-sample results on one graph with full transition access and per-goal retraining. They do not establish superiority, speed or transfer. A follow-up study should hold out networks, measure training and query times separately, and compare equal objectives under changing closures or congestion.

## Rebuild from the repository root

Tested on Windows with Python 3.15.3. The pinned environment covers the replay and benchmark. Older plotting scripts may also need matplotlib.

```powershell
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt
.\.venv\Scripts\python legacy_check.py
.\.venv\Scripts\python benchmark.py
.\.venv\Scripts\python -m unittest -v
```

Skip the slower legacy command to reuse legacy.json. Edit explorer.html for presentation changes and regenerate index.html with benchmark.py. The CSV has 2,600 rows across five methods.
