# Why the original routes vary

**The saved Double Q values were reproduced exactly. The historical random choices remain unknown.** This investigation uses the archived scripts and Spyder session. The 5,000-update benchmark in benchmark.py is a separate experiment.

## Evidence from the session

The arrays embedded in src/python-codes.spydata contain the reward matrix from reward-27x27.xlsx, Q1, Q2 and their sum. The metadata records a final loop index of 1,999,999, gamma 0.75, alpha 0.5, epsilon 1, step penalty −0.05 and a five-move limit. The stored steps convert to 1 → 12 → 3 → 6 → 7 → 25 while the saved goal_state converts to 23. A workspace can mix variables from different runs. It does not identify the precise execution behind each figure.

Seed 42 reproduced every entry of Q1 and Q2 at both 2,000,000 and 3,200,000 updates. Training totals were 1,374,323.20 and 2,198,007.40 respectively. More updates changed the total without changing the learned policy. The original random stream and historical reward curves remain unverified.

## Why this happens

In ql-dql.py each physical move earns 0.95. The destination enters only after training. Every state has an outgoing positive move. The constant continuing value satisfies V = 0.95 + 0.75 V, giving 3.8 per table. Staying in place earns zero and has value 2.85. Both saved tables agree with these values. Their sum assigns 7.6 to **every positive outgoing edge**. This provides no preference for getting closer to a particular destination.

The evaluation excludes visited nodes and chooses uniformly among tied maxima. At node 1, each of seven neighbors has the same chance regardless of destination. To follow 1 → 3 → 4 → 20 → 25 the successive choice counts are 7, 4, 13 and 1. Their product is 364. The destination is a stopping condition only.

## Exact probabilities from the saved policy

Each row enumerates all branches of one rollout, including dead ends and timeouts. Success and minimum-hop rates are unconditional. The six reference paths are from [figures 2–7](https://doi.org/10.26682/csjuod.2023.26.2.45).

|Goal|Exact published route|Reach within five moves|Any minimum-hop route|
|---|---:|---:|---:|
|4|1/28|87.277%|7.143%|
|7|1/112|11.291%|1.786%|
|18|1/112|11.021%|1.442%|
|20|1/364|6.678%|0.549%|
|22|1/364|11.021%|1.442%|
|25|1/364|5.936%|0.847%|

All 13 archived Q paths are possible. The test supplies the necessary tie choices to the original evaluation and checks their probabilities independently. This demonstrates reachability only. There is no evidence identifying the historical seed, number of retries, selection procedure or which Q variant generated each row.

## Other causes

- qlearning-final-v.py starts at matrix[1,0] = 1, the second node. Even when only the rollout start is corrected, the 500,000-update table ties on the same positive neighbors at all 27 states. This script allows revisits. Its exploitation branch also uses the index within the filtered list as a node ID. The Double Q script contains the same indexing issue, but epsilon 1 bypasses that branch.
- rdm-move.py samples nonnegative entries, including zero-valued nonedges. From node 1 it can select all 27 nodes, including itself. Evaluation ignores its trained table. The archived random path to 25 has probability 1/8,340,725,952 under this code. This does not establish how historical runs were selected.
- Dijkstra deterministically recovers all 13 routes in the first block of results.txt. The archived results-sheet.png has different entries, including a Q route ending at 25 in the row for 24. The two tables in table.docx disagree on the random route to 20. Preserve each source separately when reconciling transcription differences.

## Repeat from the repository root

Use the pinned environment described in REPRODUCTION.md. Run the following in order. The capture executes the trusted project training loops with NumPy scalar compatibility fixes and instrumentation, caching arrays under .replay/. The audit loads only numeric arrays from the Spyder archive, without executing its pickle.

```sh
python capture_replay.py
python audit_paths.py
python -m unittest -v
```

The audit prints all 13 cases. The single-Q column assumes a corrected rollout start, leaving the trained table untouched. Random probabilities refer to the first archive block. The original scripts, application and datasets remain unchanged.
