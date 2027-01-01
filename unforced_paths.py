"""Repeat the original evaluation with a continuous random stream and no filtering."""
import csv

import numpy as np

from audit_paths import ROOT, archive, snapshot

TRIALS = 10000
SEED = 2023


def run():
    _, a, b = snapshot()
    source = (ROOT/"src/ql-dql.py").read_text().split("goal_state = 6")[1]
    source = source.replace("int(next_step_index)", "int(next_step_index.item())")
    source = source.replace("size=1))", "size=1).item())")
    code = compile(source, "ql-dql.py (evaluation)", "exec")
    env = dict(np=np, Q=(a+b).view(np.matrix), initial_state=0,
               cumulative_reward=0, print=lambda *args: None)
    np.random.seed(SEED)
    with (ROOT/"unforced_paths.csv").open("w", newline="") as f:
        writer = csv.writer(f, lineterminator="\n")
        writer.writerow(["goal","reference","trials","reached","exact","first_exact_trial","first_draw"])
        for goal, (target, _, _) in sorted(archive().items()):
            env["goal_state"] = goal-1
            matches = reached = 0
            first = None
            for i in range(1, TRIALS+1):
                exec(code, env)
                path = [int(v)+1 for v in env["steps"]]
                if i == 1:
                    first_draw = path
                reached += path[-1] == goal
                if path == target:
                    matches += 1
                    first = first or i
            writer.writerow([goal,target,TRIALS,reached,matches,first,first_draw])


if __name__ == "__main__":
    run()
