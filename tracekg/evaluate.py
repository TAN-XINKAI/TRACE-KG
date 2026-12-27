"""Merge five disjoint validation folds before scoring each seed."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .metrics import holm, paired, score
from .prepare import COHORTS


def evaluate(folder, cohorts, arms, seeds):
    scores = []
    tests = []
    for ds in cohorts:
        reference = None
        votes = {}
        for arm in arms:
            votes[arm] = []
            for seed in seeds:
                chunks = []
                for f in range(1, 6):
                    with np.load(folder / f"{ds}_{arm}_{seed}_{f}.npz") as a:
                        chunks.append(
                            (
                                a["ids"],
                                a["y"],
                                a["p"],
                                int(a["n"]) + len(a["y"]),
                                int(a["params"]),
                                int(a["epochs"]),
                            )
                        )
                ids, y, p = [np.concatenate(col) for col in list(zip(*chunks))[:3]]
                if len(set(row[3:] for row in chunks)) != 1 or len(y) != chunks[0][3]:
                    raise ValueError(
                        "Mismatched sample counts, parameter counts or epochs"
                    )
                np.testing.assert_array_equal(np.sort(ids), np.arange(1, len(y) + 1))
                if p.shape != (len(y), 3) or not np.isfinite(p).all() or p.min() < 0:
                    raise ValueError("Bad probabilities")
                np.testing.assert_allclose(p.sum(1), 1, atol=1e-5)
                signature = np.stack(
                    [
                        ids,
                        y,
                        np.concatenate(
                            [np.full(len(c[0]), i) for i, c in enumerate(chunks)]
                        ),
                    ]
                )
                if reference is None:
                    reference = signature
                np.testing.assert_array_equal(signature, reference)
                scores.append(
                    dict(
                        ds=ds,
                        arm=arm,
                        seed=seed,
                        params=chunks[0][4],
                        epochs=chunks[0][5],
                        **score(y, p),
                    )
                )
                votes[arm].append((p.argmax(1) == y).astype(int))
        if "T5" in votes and len(seeds) == 3:
            for i, arm in enumerate(arms):
                if arm == "T5":
                    continue
                j = ["BAT", "TabICLv2"].index(arm) if arm in ["BAT", "TabICLv2"] else i
                rng = np.random.default_rng(23012 + 2 * COHORTS.index(ds) + j)
                diff = np.sum(votes["T5"], 0) - np.sum(votes[arm], 0)
                result, _ = paired(diff, y, rng)
                tests.append(
                    dict(
                        ds=ds,
                        contrast="T5-" + arm,
                        delta=100 * diff.mean() / 3,
                        **result,
                    )
                )
    df = pd.DataFrame(scores)
    avg = df.groupby(["ds", "arm"], sort=False).mean().drop(columns=["seed"])
    df.to_csv(folder / "seeds.csv", index=False)
    avg.to_csv(folder / "summary.csv")
    if tests:
        holm(tests)
        pd.DataFrame(tests).to_csv(folder / "paired.csv", index=False)
    print(avg[["params", "acc", "mf", "mci", "auc"]].round(3))
    return avg


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, default=Path("runs/main"))
    p.add_argument("--cohorts", nargs="+", choices=COHORTS, default=COHORTS)
    p.add_argument("--arms", nargs="+", default=["T5"])
    p.add_argument("--seeds", nargs="+", type=int, default=[11, 23, 37])
    a = p.parse_args()
    if len(set(a.seeds)) != len(a.seeds):
        p.error("Repeated seed")
    evaluate(a.out, a.cohorts, a.arms, a.seeds)
