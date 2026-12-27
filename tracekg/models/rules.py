"""Fold-local hard trigger baseline, independent from the TRACE reader."""

import numpy as np
from scipy.special import expit

LOW = "boston mint animal Fwords lm_imm craft_imm lm_del craft_del digitB digitBL digitF digitFL numberB numberBL numberF numberFL".split()
HIGH = ["trailA", "trailB"]


def rule_score(field, decoded):
    scores = decoded.copy()
    if field == "cdrSum":
        scores[(scores < 0) | (scores > 18)] = np.nan
    if field.startswith("faq_"):
        good = np.isfinite(decoded)
        assert np.isin(decoded[good], np.arange(6)).all()
        scores[good] = np.array([0, 0, 1, 1, 2, 3])[decoded[good].astype(int)]
    return scores


def trigger(ds, inv, decoded, order, n, y):
    a = []
    decoded = decoded.iloc[order].reset_index(drop=True)
    mids = dict(
        mmse=24.5,
        cdr=0.25,
        lm_imm=8.5,
        lm_del=6.5 if ds == "AIBL" else 8.5,
        trailA=78.5,
        trailB=273.5,
        gds=4.5,
    )
    if ds == "NACC":
        strata = [
            (
                None
                if not np.isfinite(age + edu)
                else ((age > 65) + (int(age > 75)), int(edu > 12))
            )
            for age, edu in zip(decoded.age, decoded.education)
        ]
    for row in inv.itertuples():
        f = row.field
        score = decoded[f].to_numpy(copy=True)
        if ds == "ADNI":
            score = rule_score(f, score)
            vals = score[:n][np.isfinite(score[:n])]
            mid = row.midpoint if np.isfinite(row.midpoint) else 0.5
            if not len(vals):
                v = np.full_like(score, np.nan)
            elif np.array_equal(np.unique(vals), [0.0, 1.0]):
                v = score
            else:
                width = max(0.5, np.subtract(*np.percentile(vals, [75, 25])) / 4)
                v = expit(row.direction * (score - mid) / width)
        else:
            vals = score[:n][np.isfinite(score[:n])]
            if not len(vals):
                v = np.full_like(score, np.nan)
            elif np.isin(vals, [0.0, 1.0]).all():
                v = np.clip(score, 0, 1)
            elif f.startswith("his_"):
                # History status codes 1 and 2 are both positive under the supplied rule.
                v = np.where(np.isfinite(score), (score > 0).astype(float), np.nan)
            else:
                mid = mids.get(
                    f,
                    4.5
                    if f.startswith(("digit", "number"))
                    else 14.5
                    if f in ["boston", "mint", "animal", "Fwords"]
                    else 8.5
                    if f.startswith("craft")
                    else 0.5,
                )
                sign = -1 if f in LOW + ["mmse"] else 1
                width = max(0.5, float(np.subtract(*np.percentile(vals, [75, 25]))) / 4)
                center = np.full(len(score), mid, dtype=float)
                if ds == "NACC" and f in LOW + HIGH:
                    ctrl = (y[:n] == 0) & np.isfinite(score[:n])
                    for key in set(strata) - {None}:
                        match = np.array([s == key for s in strata])
                        values = score[:n][ctrl & match[:n]]
                        if len(values) < 30:
                            values = score[:n][ctrl]
                        if len(values) > 1 and np.std(values, ddof=1) > 0:
                            center[match] = np.mean(values) + sign * 1.5 * np.std(
                                values, ddof=1
                            )
                v = expit(sign * (score - center) / width)
        a.append(v)
    a = np.column_stack(a)

    hits = np.isfinite(a) & (a.astype("f4") > 0.5)
    return np.column_stack(
        [
            hits[:, ix].any(1)
            for ix in inv.groupby("entity", sort=False).indices.values()
        ]
    )
