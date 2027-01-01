# Which implementation fits the 2023 results?

**The best-supported candidate is the shaped Double Q-learning implementation in src/ql-dql.py.** Evidence is strongest for the training rewards. The exact historical source revision and provenance of each route remain undetermined.

## Evidence

- The [paper](https://www.researchgate.net/publication/376844220_Reinforcement_Learning_Model_for_Finding_Optimal_Path) describes combining Q-learning with Double Q-learning, reward shaping and decaying exploration. Page 494 describes two tables. The archived script fixes epsilon at 1, chooses the maximizing action in one table and evaluates it in the other. The displayed paper equations use a maximum in the other table. These distinctions matter before claiming exact implementation identity.
- Internal timestamps in UTC place the reward workbook modification on April 25, 2023 at 14:38, the Spyder arrays at 15:21 the same day, results.xlsx creation on April 27 and table.docx creation on May 14. These dates support a common experiment period. The Git source import was in 2025.
- The Spyder session contains two Q tables, their sum, a five-move evaluation budget, gamma 0.75, alpha 0.5 and a −0.05 penalty. The training replay matched both tables element by element at all nine sampled checkpoints from 100,000 through 3,200,000 updates.
- Of the tracked variants, only ql-dql.py implements both tables and this cumulative reward rule. qlearning-final-v.py starts at node 2 and uses one table. qlearning-Copy3.py references a missing workbook and greedily takes the first maximum at evaluation. dq-expr.py uses one table and deterministic evaluation. None of these three records the shaped cumulative total. The standalone q_matrix.csv also differs from the saved combined table.
- The published paths alone cannot identify a learner. The trained single-Q table also ties all positive neighbors. Correcting its start would make the reported routes possible. The saved Double Q policy behaves like a uniform walk on positive neighbors excluding visited nodes.

## Unforced path experiment

The original evaluation block ran against the saved combined table with NumPy seed 2023 set once, ascending goal order, and 10,000 draws per goal. Only scalar conversions were adapted. No branch overrides, seed search, early stopping across trials or rejection of failed trials. Targets were used for scoring after each evaluation. See unforced_paths.csv for every goal, including the first draw and first exact match.

|Figure goal|Exact matches|Any goal arrival|Trials|
|---|---:|---:|---:|
|4|348|8,704|10,000|
|7|105|1,099|10,000|
|18|99|1,067|10,000|
|20|35|657|10,000|
|22|38|1,175|10,000|
|25|31|624|10,000|

All 13 reference sequences in the first results.txt block appeared. None was the first draw for its goal. This is repeated policy evaluation, not 130,000 independent training runs. The five-step limit also explains why a successful route can be uncommon despite a converged table.

## Historical context and missing output

The researcher recalls possibly running the program repeatedly to record successful paths, as well as runs with no path displayed or with errors. No surviving log establishes how many attempts were made, whether training was repeated, or how examples were chosen. The frequencies above describe the new experiment only.

The archived Double Q script prints a selected path only after reaching the goal. Otherwise it prints “Finding optimal path....” followed by the cumulative reward and exits. It does not automatically retry. For node 25, 9,376 of 10,000 evaluations missed the goal and would have omitted the path. This explains one way to get no displayed path. The historical errors remain unidentified without tracebacks.

## Reward experiment

The full original training loop ran once with seed 42 and logged nine fixed checkpoints. Its original evaluation for goal 7 returned 1 → 12 → 17 → 3 → 4 → 2. Training totaled 2,198,007.3999472125 at 3.2 million updates. **Zero of the ten archived Q totals matched their hypothesized checkpoints.** The original plotting script sorts hard-coded totals independently. Its x-axis cannot recover training budgets, route pairings or seeds.

For the separate distribution check, each randomly selected state with d positive neighbors permits d moves earning 0.95 and one self-loop earning 0. With epsilon 1, the number of positive updates in n draws follows a binomial law with probability equal to the mean of d/(d+1) across the 27 states. The Q updates have no effect on that probability. Training reward therefore measures sampled moves and training duration, independently of navigation success.

All ten stored floats exactly equal repeated addition of 0.95 for integer counts. We estimated plausible round budgets from their magnitudes, so this is a compatibility check. Using a separate NumPy generator seeded 2023, we drew 100,000 counts per distinct hypothesized budget. All ten exact totals occurred in this count simulation, with the two largest occurring only once each. This simulation omits learning and cannot recover historical training runs. No evidence connects any particular total to a route. See reward_audit.csv and training_trace.json.

## Repeat

From the repository root with the pinned environment, run the following commands. The training script executes the trusted archived source in memory. The path experiment and reward model use independent streams. The two new tests check the recorded outputs without overriding choices.

```sh
python unforced_training.py
python unforced_paths.py
python reward_audit.py
python -m unittest test_unforced -v
```

The highest-value missing evidence is a 2023 source revision or run log pairing training counts, RNG states, paths and totals. Until then report frequency and uncertainty alongside example routes.
