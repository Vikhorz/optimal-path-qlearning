"""Run archived scripts in memory with scalar conversions for modern NumPy."""
import json
import os
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent
GOALS = (4, 7, 18, 20, 22, 25)


def replay(name, marker, path_name, seed=42):
    source = (ROOT / "src" / f"{name}.py").read_text(encoding="utf-8-sig")
    for var in ("max_index", "next_step_index"):
        source = source.replace(f"int({var})", f"int({var}.item())")
    source = source.replace(", size=1)", ")")
    train, evaluate = source.split(marker, 1)
    if name == "dijkstra-openpyxl":
        evaluate = "goal_node = target\n" + evaluate.split("\n", 1)[1]
    else:
        evaluate = "goal_state = target\n" + evaluate.split("\n", 1)[1]
    env = {"print": lambda *args: None}
    np.random.seed(seed)
    exec(train, env)
    state = np.random.get_state()
    paths = {}
    for goal in GOALS:
        np.random.set_state(state)
        env["target"] = goal - 1
        exec(evaluate, env)
        paths[goal] = [int(x) + 1 for x in env[path_name]]
    return dict(paths=paths, training_reward=float(env["cumulative_reward"]) if name in ("ql-dql", "rdm-move") else None)


if __name__ == "__main__":
    os.chdir(ROOT / "data")
    reports = {}
    for name, marker, path in [
        ("dijkstra-openpyxl", "goal_node =", "shortest_path"),
        ("qlearning-final-v", "goal_state =", "steps"),
        ("rdm-move", "goal_state =", "path"),
        ("ql-dql", "goal_state =", "steps"),
    ]:
        reports[name] = replay(name, marker, path)
        print(name, flush=True)
    (ROOT / "legacy.json").write_text(json.dumps(reports, indent=2) + "\n")
