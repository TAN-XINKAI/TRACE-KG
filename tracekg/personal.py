"""Count different top-five sets within equal nonempty triggers. No individual exports."""

import argparse
from pathlib import Path
from collections import Counter
import numpy as np
from .train import fit, graph_for, seed_graph, COHORTS


def compare(hits, groups):
    if len(hits) != len(groups):
        raise ValueError("Row count mismatch")
    pairs = Counter()
    same = Counter()
    for x, g in zip(hits, groups):
        if not np.any(x):
            continue
        mask = tuple(x)
        pairs[mask] += 1
        same[mask, tuple(sorted(g))] += 1

    def count(c):
        return sum(n * (n - 1) // 2 for n in c.values())

    total = count(pairs)
    return total, total - count(same)


def replay(root, ds):
    raw = graph_for(root, ds, "T5")
    banks = {s: seed_graph(raw, "T5", s) for s in (11, 23, 37)}
    g = banks[11]
    totals = np.zeros(2, int)
    for f in range(1, 6):
        with np.load(root / ds / f"fold{f}.npz") as z:
            data = dict(z)
        n = int(data["n"])
        for seed in (11, 23, 37):
            collect = []
            fit(ds, "T5", banks[seed], data, seed, collect=collect)
            totals += compare(data["hard"][n:], np.vstack(collect))
    print(ds, "pairs x seeds", totals[0], "different", totals[1])


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cohort", choices=COHORTS)
    p.add_argument("--root", type=Path, default=Path("private"))
    a = p.parse_args()
    replay(a.root, a.cohort)
