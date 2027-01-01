# Reproducing the parking network experiments

[Open Route Lab](index.html) in a browser. Choose a start, destination, objective and original evaluation seed. Click a card to isolate one route, then use Play or the slider to inspect each hop. Select Show all to restore the overlay. Export CSV saves the current comparison, including partial walks. On a hosted site, Copy link shares the selected nodes, objective and seed.

The comparison uses the original saved Double Q tables, the [improved Double Q solver](DOUBLE_Q.md) and Dijkstra. All three use the same positive directed reward edges. Costs come from the adjacency workbook, excluding the three reverse edges missing from the reward graph. Cost mode therefore uses a slightly different graph from the standalone cost benchmark. Original seeds 0–99 control evaluation draws only. The improved policies use training seed 42. The exact five-hop success probability comes from enumerating possible walks.

[Historical results](history.html) retains Benchmark, Archive, Paper and Replay views. Keep trials.csv alongside history.html for downloads.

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

Skip the slower legacy command to reuse legacy.json. Edit compare.html for the comparison or explorer.html for historical results. Run benchmark.py to regenerate index.html, history.html and trials.csv (2,600 historical benchmark rows). Run comparison.py for just the comparison page.

## Parking model

The 3D lot uses the layout of results/parking_blueprint_4.jpg, rotated with the entrance on the left. D1–D7 correspond to nodes 1–7. Select a bay or aisle to set the destination, drag to orbit, or switch to Network for the directed graph. Only the start and destination bays are cleared. Intermediate bay nodes are shown as aisle waypoints. Cars go around parking islands through a cross aisle. A longer detour can take more playback time within a single graph hop. Graph costs do not measure this visual distance. The model does not simulate vehicle dynamics or collisions between algorithms.

The build embeds aisles.js and parking.js in index.html. Regenerate with comparison.py after changing the model. The browser uses a projected 3D scene with no external dependencies. Share links preserve the selected view.

## Static hosting

Commit both generated pages and trials.csv with the source changes. Import the repository root into Vercel and deploy the branch containing these files. The included vercel.json selects Other, skips installation and runs `node build-site.mjs`. This copies only the two generated pages and the historical CSV to dist/. No hosted Python service or credentials are required. Regenerate the pages locally after changes to the algorithms, inputs or templates before committing.
