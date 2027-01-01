"""One seed, unchanged training choices, predeclared checkpoints, no early stopping."""
import json
import os

import numpy as np

from audit_paths import ROOT, snapshot

CHECKPOINTS = (100000, 200000, 300000, 400000, 500000, 700000, 1000000, 2000000, 3200000)


def run():
    original = (ROOT/"src/ql-dql.py").read_text()
    train, evaluate = original.split("# Set goal state")
    train = train.replace("int(max_index)", "int(max_index.item())")
    train = train.replace("max_index, size=1))", "max_index, size=1).item())")
    line = "    update(current_state, action, gamma)"
    assert train.count(line) == 1
    train = train.replace(line, line + """
    if i+1 in checkpoints:
        record(i+1, cumulative_reward, Q1, Q2)
""")
    evaluate = evaluate.replace("int(next_step_index)", "int(next_step_index.item())")
    evaluate = evaluate.replace("size=1))", "size=1).item())")
    _, a, b = snapshot()
    history = {}

    def record(n, reward, first, second):
        history[n] = dict(total=float(reward), tables_match=bool(
            np.array_equal(a, first) and np.array_equal(b, second)))
        print(n, history[n], flush=True)

    env = dict(print=lambda *args: None, checkpoints=set(CHECKPOINTS), record=record)
    np.random.seed(42)
    os.chdir(ROOT/"data")
    exec(train + evaluate, env)
    result = dict(seed=42, checkpoints=history, goal=int(env["goal_state"])+1,
                  original_path=[int(x)+1 for x in env["steps"]])
    (ROOT/"training_trace.json").write_text(json.dumps(result, indent=2)+"\n")


if __name__ == "__main__":
    run()
