"""Compare prepared dimensions, class counts, graph sizes and split counts with the study."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd

from .models.refine import grouped
from .prepare import COHORTS, config


def check(root, ds):
    ref = Path(__file__).resolve().parents[1] / "results"
    meta = pd.read_csv(ref / "study_cohorts.csv").set_index("ds").loc[ds]
    splits = pd.read_csv(ref / "study_splits.csv").set_index(["ds", "fold"])
    b = pd.read_csv(ref / "study_banks.csv").set_index(["ds", "arm"]).loc[(ds, "T5")]
    folder = root / ds
    w = len(config(ds)["fields"])
    seen = []
    for fold in range(1, 6):
        with np.load(folder / f"fold{fold}.npz") as z:
            n = int(z["n"])
            nrow = len(z["ids"])
            r = splits.loc[(ds, fold)]
            np.testing.assert_array_equal(
                [nrow, n, nrow - n], [meta.total, r.train, r["eval"]]
            )
            np.testing.assert_array_equal(
                np.bincount(z["y"][n:]), r[["NC", "MCI", "third"]].values
            )
            np.testing.assert_array_equal(z["x"].shape, [nrow, w + 64])
            np.testing.assert_array_equal(z["h"].shape, [nrow, w, 3])
            np.testing.assert_array_equal(np.sort(z["ids"]), np.arange(1, nrow + 1))
            seen.extend(z["ids"][n:])
    np.testing.assert_array_equal(sorted(seen), np.arange(1, meta.total + 1))
    with np.load(folder / "graph.npz") as g:
        count = len(grouped(g, g["P5"])["bank"])
        np.testing.assert_array_equal(
            [len(g["edges"]), len(g["P5"]), count], [b.total, b.retained, b.groups]
        )
    print(
        ds,
        "matches reference counts and dimensions. Patient identity and numerical parity require separate checks.",
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cohort", choices=COHORTS)
    p.add_argument("--root", type=Path, default=Path("private"))
    a = p.parse_args()
    check(a.root, a.cohort)
