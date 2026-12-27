"""Cross-check the public aggregate release without Torch or data access."""

import csv
from math import isclose
from pathlib import Path
from statistics import median, stdev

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

for (ds, arm), row in m.items():
    values = [float(x["acc"]) for x in s if (x["ds"], x["arm"]) == (ds, arm)]
    assert isclose(stdev(values), float(row["acc_sd"]), abs_tol=1e-8)

scores = {(r["ds"], r["arm"]): float(r["acc"]) for r in read("study_results")
          if r["split"] == "cv"}
scores.update({k: float(r["acc"]) for k, r in m.items()})
contrasts = read("verified_contrasts")
assert len(contrasts) == 24
for r in contrasts:
    ds = r["ds"]
    delta = scores[ds, r["left"]] - scores[ds, r["right"]]
    assert isclose(delta, float(r["delta_pp"]), abs_tol=1e-8)
    assert sum(int(r[k]) for k in ("wins", "ties", "losses")) == int(m[ds, "T5"]["n"])

cohorts = {r["ds"]: r for r in read("study_cohorts")}
assert sum(int(r["total"]) for r in cohorts.values()) == 4869
coverage = read("retrieval_summary")
assert sorted(x["cohort"] for x in coverage) == sorted(cohorts)
for row in coverage:
    ds = row["cohort"]
    x = cohorts[ds]
    parts = [v for v in read("study_splits") if v["ds"] == ds]
    assert len(parts) == 5 and sum(int(v["eval"]) for v in parts) == int(x["total"])
    assert x["total"] == row["n"] == m[ds, "T5"]["n"]
    assert x["none"] == row["empty"]
    assert int(x["total"]) == sum(int(x[k]) for k in ("nc", "mci", "third"))
    assert int(row["entity_diffs"]) <= int(row["group_diffs"]) <= int(row["pairs"])
    assert int(row["triggered"]) <= int(row["mapped"]) <= int(row["candidate"])
    assert int(row["selected"]) <= int(row["candidate"])

aibl = read("trigger_summary")
assert len(aibl) == 6
for arm in ("hardprime", "T5", "C5"):
    pair = [r for r in aibl if r["model"] == arm]
    assert sorted(r["trigger"] for r in pair) == ["empty", "nonempty"]
    assert sum(int(r["n"]) for r in pair) == int(cohorts["AIBL"]["total"])
    for r in pair:
        counts = [int(r["correct" + k]) for k in ("11", "23", "37")]
        rates = [100 * v / int(r["n"]) for v in counts]
        assert sum(counts) == int(r["total"])
        assert isclose(stdev(rates), float(r["sd"]), abs_tol=1e-8)
        assert isclose(sum(rates) / 3, float(r["mean"]))
    for v in s:
        if (v["ds"], v["arm"]) == ("AIBL", arm):
            correct = sum(int(r["correct" + v["seed"]]) for r in pair)
            assert isclose(correct * 100 / int(cohorts["AIBL"]["total"]), float(v["acc"]))
print("PASS | Seed SDs, 24 paired contrasts, cohort totals and AIBL strata.")

# The report rounds the three-draw structural summary to three decimals.
audit = read("refinement_audit")
assert sorted(r["cohort"] for r in audit) == sorted(cohorts)
for r in audit:
    ds = r["cohort"]
    b = next(v for v in read("study_banks") if v["ds"] == ds and v["arm"] == "T5")
    anchors = next(v["candidate"] for v in coverage if v["cohort"] == ds)
    assert int(r["cosine_wins"]) + int(r["cosine_ties"]) == int(r["anchors"]) == int(anchors)
    assert int(r["random_draws"]) == 3 and 0 < int(r["common_groups"]) <= int(b["groups"])
    for label, key in (("cosine", "cos"), ("tv", "tv")):
        assert isclose(float(r["refined_" + label]), float(b[key]), abs_tol=0.0005)
assert sum(int(r["cosine_wins"]) for r in audit) == 82

cases = read("aibl_entity_sets")
assert len(cases) == 15
counts = []
for fold in range(1, 6):
    block = [r for r in cases if int(r["fold"]) == fold]
    assert sorted(int(r["seed"]) for r in block) == [11, 23, 37]
    assert len({r["records"] for r in block}) == 1
    counts.append(int(block[0]["records"]))
    for r in block:
        assert 1 <= int(r["distinct_sets_after_filter"]) <= int(r["distinct_sets"]) <= counts[-1]
assert sum(counts) == 69 and (min(counts), max(counts)) == (11, 17)
sizes = [int(r["distinct_sets"]) for r in cases]
assert (min(sizes), median(sizes), max(sizes)) == (3, 5, 8)
print("PASS | Structural summary and AIBL entity-set counts.")
