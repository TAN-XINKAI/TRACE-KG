"""Recreate the paper's pre-defined table layout from authorized out-of-fold files."""

import argparse
from pathlib import Path
import numpy as np
import pandas as pd
from .metrics import paired, holm
from .prepare import COHORTS

INTERNAL = ("hardprime", "Full", "Random", "C5", "X", "ShuffleLocal", "Frozen", "StaticLocal")
EXTERNAL = ("BAT", "TabICLv2")
INTERNAL += ("D", "T1", "T10", "T25")
FAMILIES = {"internal": INTERNAL, "external": EXTERNAL, "mci": INTERNAL, "external-mci": EXTERNAL}


def load_votes(path, ds, arm, ref=None):
    votes = 0
    for seed in (11, 23, 37):
        pieces = []
        for f in range(1, 6):
            with np.load(path / f"{ds}_{arm}_{seed}_{f}.npz") as z:
                ids, y, p = z["ids"], z["y"], z["p"]
            if (
                p.shape != (len(y), 3)
                or ids.shape != y.shape
                or y.ndim != 1
                or not np.isfinite(p).all()
                or p.min() < 0
            ):
                raise ValueError("Invalid fold output")
            np.testing.assert_allclose(p.sum(1), 1, atol=1e-5)
            pieces.append(np.column_stack((ids, y, np.full(len(y), f), p.argmax(1))))
        a = np.vstack(pieces)
        a = a[a[:, 0].argsort()]
        np.testing.assert_array_equal(a[:, 0], np.arange(1, len(a) + 1))
        if ref is not None:
            np.testing.assert_array_equal(a[:, :3], ref)
        ref = a[:, :3]
        votes = votes + (a[:, 1] == a[:, 3]).astype(int)
    return ref, votes


def summarize(folder, family):
    arms = FAMILIES[family]
    rows = []
    for ds in COHORTS:
        ref, v = load_votes(folder, ds, "T5")
        mask = ref[:, 1] == 1 if family.endswith("mci") else np.ones(len(v), dtype=bool)
        for arm in arms:
            _, w = load_votes(folder, ds, arm, ref)
            left, right, a, b = ("X", "T5", w, v) if arm == "X" else ("T5", arm, v, w)
            diff = (a - b)[mask]
            stats, _ = paired(diff, ref[mask, 1].astype(int), np.random.default_rng(2026))
            rows.append(
                dict(
                    ds=ds,
                    left=left,
                    right=right,
                    n=len(diff),
                    left_pct=a[mask].mean() * 100 / 3,
                    right_pct=b[mask].mean() * 100 / 3,
                    delta_pp=diff.mean() * 100 / 3,
                    **stats,
                )
            )
    if not family.startswith("external"):
        for group in [("Full", "Random"), *((k,) for k in arms if k not in ("Full", "Random"))]:
            holm([r for r in rows if r["right"] in group or r["left"] in group])
    else:
        holm(rows)
    return pd.DataFrame(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("family", choices=tuple(FAMILIES))
    p.add_argument("--folder", type=Path, default=Path("runs/main"))
    a = p.parse_args()
    print(summarize(a.folder, a.family).to_csv(index=False), end="")
