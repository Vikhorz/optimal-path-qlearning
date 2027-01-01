"""Separate full replay measurements from a distribution-only reward check."""
import ast
import csv
import json
import math

import numpy as np

from audit_paths import ROOT, snapshot

# Hypotheses in the original unsorted plotting order, not recovered metadata.
HORIZONS = (3200000,3200000,300000,300000,100000,200000,500000,700000,1000000,400000)
SAMPLES = 100000


def archived():
    tree = ast.parse((ROOT/"src/cumulative-rewards.py").read_text())
    return next(ast.literal_eval(node.value) for node in tree.body
                if isinstance(node, ast.Assign) and
                getattr(node.targets[0], "id", None) == "q_learning_rewards")


def run():
    matrix, _, _ = snapshot()
    degree = (matrix > 0).sum(axis=1)
    # With epsilon=1 the state is uniform, then all neighbors and self are uniform.
    p = float(np.mean(degree/(degree+1)))
    trace = json.loads((ROOT/"training_trace.json").read_text())["checkpoints"]
    targets = archived()
    counts = [round(v/0.95) for v in targets]
    sums = np.cumsum(np.full(max(counts), 0.95))
    rng = np.random.default_rng(2023)
    draws = {n:rng.binomial(n, p, SAMPLES) for n in sorted(set(HORIZONS))}
    with (ROOT/"reward_audit.csv").open("w", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["archived","positive_updates","sum_exact","hypothesized_updates",
                      "seed42_total","seed42_exact","z_score","binomial_trials","binomial_exact"])
        for target,k,n in zip(targets, counts, HORIZONS, strict=True):
            actual = trace[str(n)]["total"]
            z = (k-n*p)/math.sqrt(n*p*(1-p))
            same = sums[k-1] == target
            hits = int(np.count_nonzero(draws[n] == k)) if same else 0
            out.writerow([target,k,same,n,actual,target==actual,round(z,3),SAMPLES,hits])


if __name__ == "__main__":
    run()
