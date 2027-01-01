"""Exact probabilities from the saved Double Q table and original rollout rules."""
import io
import tarfile
from fractions import Fraction
from math import prod

import numpy as np

from benchmark import ROOT, PAPER, REWARD, archive, shortest


def snapshot():
    with tarfile.open(ROOT / "src/python-codes.spydata") as bundle:
        def array(i):
            raw = bundle.extractfile(f"python-codes_{i:04d}.npy").read()
            return np.load(io.BytesIO(raw), allow_pickle=False)
        matrix, a, b, total = map(array, [0, 2, 3, 5])
    np.testing.assert_array_equal(a+b, total)
    return matrix, a, b


def best(q):
    return {u: tuple(map(int, np.flatnonzero(row == row.max()) + 1))
            for u, row in enumerate(q, 1)}


def outcomes(actions, goal, path=(1,), probability=Fraction(1)):
    """Enumerate every tie branch, stopping exactly as in ql-dql.py."""
    choices = [v for v in actions[path[-1]] if v not in path[:-1]]
    if path[-1] == goal or len(path) == 6 or not choices:
        yield path, probability
        return
    for v in choices:
        yield from outcomes(actions, goal, path+(v,), probability/len(choices))


def verify_training(a, b):
    folder = ROOT / ".replay"
    actions = best(a+b)
    assert best(np.load(folder / "single.npy")) == actions
    for n in [2000000, 3200000]:
        with np.load(folder / f"double-{n}.npz") as run:
            for key, saved in [("q1",a), ("q2",b)]:
                np.testing.assert_array_equal(run[key], saved)
            print(n, "updates, both arrays match. Training total", float(run["reward"]))


def main():
    matrix, a, b = snapshot()
    actions = best(a+b)
    assert actions == {u: tuple(v) for u,v in REWARD.items()}
    verify_training(a,b)
    print("Goal | Exact Double Q | Goal within 5 | Minimum hops | Single Q start fixed | Random exact archive")
    for goal, (route, _, random_route) in archive().items():
        paths = dict(outcomes(actions, goal))
        assert sum(paths.values()) == 1
        success = sum(p for path,p in paths.items() if path[-1] == goal)
        length = len(shortest(goal, False))
        optimal = sum(p for path,p in paths.items() if path[-1] == goal and len(path)==length)
        single = Fraction(1, prod(len(actions[u]) for u in route[:-1]))
        random = Fraction(1, prod(int((matrix[u-1]>=0).sum()) for u in random_route[:-1]))
        assert all(matrix[u-1,v-1]>=0 for u,v in zip(random_route, random_route[1:]))
        if goal in PAPER:
            assert PAPER[goal][0] == route
        print(goal, paths[tuple(route)], f"{success:.3%}", f"{optimal:.3%}", single, random, sep=" | ")


if __name__ == "__main__":
    main()
