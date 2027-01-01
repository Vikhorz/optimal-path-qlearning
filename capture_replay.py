"""Instrument the archived training loops without modifying their files."""
import os
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parent


def capture(name, marker, output):
    source = (ROOT / "src" / f"{name}.py").read_text().split(marker)[0]
    # Keep the exact choice size and random stream, even for one-element draws.
    source = source.replace("int(max_index)", "int(max_index.item())")
    source = source.replace("max_index, size=1))", "max_index, size=1).item())")
    env = {"print": lambda *args: None}
    if name == "ql-dql":
        line = "    update(current_state, action, gamma)"
        assert source.count(line) == 1
        source = source.replace(line, line + """
    if i in (1999999, 3199999):
        record(i+1, Q1, Q2, cumulative_reward)
""")
        def record(n, a, b, reward):
            np.savez(output / f"double-{n}.npz", q1=a, q2=b, reward=reward)
        env["record"] = record
    np.random.seed(42)
    exec(source, env)
    if name == "qlearning-final-v":
        np.save(output / "single.npy", env["Q"])


if __name__ == "__main__":
    folder = ROOT / ".replay"
    folder.mkdir(exist_ok=True)
    os.chdir(ROOT / "data")
    capture("qlearning-final-v", "# Set goal state", folder)
    capture("ql-dql", "# Set goal state", folder)
