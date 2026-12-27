"""Cross-check the public aggregate release without Torch or data access."""

import csv
from math import isclose
from pathlib import Path

root = Path(__file__).resolve().parents[1] / "results"


def read(name):
    with (root / (name + ".csv")).open(encoding="utf-8-sig") as fp:
        return list(csv.DictReader(fp))


m = {(r["ds"], r["arm"]): r for r in read("main")}
s = read("seeds")
folds = read("folds")
assert len(m) == 30 and len(s) == 90 and len(folds) == 450
for (ds, arm), r in m.items():
    rows = [v for v in s if (v["ds"], v["arm"]) == (ds, arm)]
    assert sorted(int(v["seed"]) for v in rows) == [11, 23, 37]
    for k in ["acc", "mf", "mci", "auc", "nc", "third"]:
        assert isclose(float(r[k]), sum(float(v[k]) for v in rows) / 3, abs_tol=1e-8)
    for v in rows:
        f = [x for x in folds if (x["ds"], x["arm"], x["seed"]) == (ds, arm, v["seed"])]
        assert len(f) == 5 and sum(int(x["n"]) for x in f) == int(r["n"])
        assert isclose(
            sum(int(x["n"]) * float(x["acc"]) for x in f) / int(r["n"]), float(v["acc"])
        )
for x in read("paired"):
    ds = x["ds"]
    assert isclose(
        float(m[ds, "T5"]["acc"]) - float(m[ds, x["contrast"][3:]]["acc"]),
        float(x["delta"]),
    )
for ds, count in [("ADNI", 433), ("AIBL", 231), ("NACC", 686)]:
    b = next(x for x in read("study_banks") if x["ds"] == ds and x["arm"] == "T5")
    assert int(b["retained"]) == count
    print(ds, "edges", count, "accuracy", round(float(m[ds, "T5"]["acc"]), 2))
print("PASS | 30 means, 90 seed-level and 450 fold-level rows. No patient data needed.")
