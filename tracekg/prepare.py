"""Turn aligned clinical visits and keyed MRI features into five private folds."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedKFold

from .features import clinical
from .models.rules import trigger

COHORTS = ("ADNI", "AIBL", "NACC")


def config(ds):
    if ds not in COHORTS:
        raise ValueError(ds)
    return json.loads(
        (Path(__file__).resolve().parents[1] / "configs" / f"{ds}.json").read_text(
            "utf8"
        )
    )


def decode(frame, spec):
    """Decode supplied tokens, preserving the historical observation mask separately."""
    data, mask = {}, []
    mapping = spec["replacements"]
    for field in spec["fields"]:
        key = field["name"]
        missing = set(map(float, field["explicit_missing_codes"]))
        categories = field.get("category_values", {})
        vals, seen = [], []
        for raw in frame[key]:
            raw = str(raw)
            a = raw.strip()
            if a.lower() in ("", "nan", "none", "na", "n/a", "<na>"):
                vals.append(np.nan)
                seen.append(False)
                continue
            try:
                v = float(categories.get(a, mapping.get(raw, raw)))
                flag = float(mapping.get(a.lower(), a)) if a not in categories else v
            except ValueError as e:
                raise ValueError(
                    f"Unmapped token in {key}. Check case and encoding."
                ) from e
            vals.append(v if np.isfinite(v) and v not in missing | {-1, -4} else np.nan)
            seen.append(np.isfinite(flag) and flag >= 0 and flag not in missing)
        data[key] = vals
        mask.append(seen)
    return pd.DataFrame(data, dtype=float), np.array(mask, bool).T


def standardized(values, types, n):
    a = values.copy().astype(float)
    inactive = []
    for j, t in enumerate(types):
        v = a[:n, j]
        v = v[np.isfinite(v)]
        if not len(v):
            inactive.append(j)
            fill = 0.0
        elif t == "continuous":
            fill = np.median(v)
        else:
            vals, counts = np.unique(v, return_counts=True)
            fill = vals[counts.argmax()]
        a[~np.isfinite(a[:, j]), j] = fill
    # Match the training-only mean and population standard deviation.
    train = a[:n].copy()
    scale = train.std(0)
    scale[scale == 0] = 1
    z = (a - train.mean(0)) / scale
    z[:, inactive] = 0
    return z.astype("f4")


def split(y, img):
    if set(y) != {0, 1, 2} or np.bincount(y).min() < 5:
        raise ValueError("Need at least five rows in each of three classes")
    part = np.zeros(len(y), int)
    for fold, (_, va) in enumerate(
        StratifiedKFold(5, shuffle=True, random_state=2026).split(img, y), 1
    ):
        part[va] = fold
    _, ix, counts = np.unique(img, axis=0, return_inverse=True, return_counts=True)
    ix = ix.ravel()
    for g in np.where(counts > 1)[0]:
        rows = np.flatnonzero(ix == g)
        dest = np.bincount(part[rows]).argmax()
        for i in rows:
            if part[i] != dest:
                options = np.flatnonzero(
                    (counts[ix] == 1) & (y == y[i]) & (part == dest)
                )
                if not len(options):
                    raise ValueError(
                        "Cannot group repeated MRI features while preserving counts"
                    )
                swap = options[0]
                part[swap], part[i] = part[i], part[swap]
    for f in range(1, 6):
        tr, va = np.flatnonzero(part != f), np.flatnonzero(part == f)
        if np.intersect1d(ix[tr], ix[va]).size:
            raise ValueError("MRI overlap")
        yield f, np.r_[tr, va], len(tr)


def prepare(ds, folder):
    folder = Path(folder)
    frame = pd.read_csv(folder / "clinical.csv", dtype=str, keep_default_na=False)
    spec = config(ds)
    for col in ["subject", "record"]:
        if not frame[col].is_unique or frame[col].str.strip().eq("").any():
            raise ValueError(
                f"{col} must be nonempty and unique. Use one row per participant."
            )
    y = frame.label.to_numpy("i8")
    with np.load(folder / "mri.npz", allow_pickle=False) as m:
        ids = pd.Index(m["record"].astype(str))
        if not ids.is_unique or set(ids) != set(frame.record):
            raise ValueError("MRI keys differ")
        img = m["features"][ids.get_indexer(frame.record)]
    if img.shape != (len(y), 64) or not np.isfinite(img).all():
        raise ValueError("Invalid MRI features")
    data, o = decode(frame, spec)
    if not o.any(1).all():
        raise ValueError("Missing all measurements for at least one participant")
    types = [f["type"] for f in spec["fields"]]
    ordered = [t in ("continuous", "ordered_score") for t in types]
    w = spec["ehr_width"]
    p = len(types)
    allx = np.column_stack([data, img])
    for f, order, n in split(y, img):
        z = standardized(allx[order], types + ["continuous"] * 64, n)
        x = np.column_stack([z[:, :w], z[:, p:], z[:, w:p]])
        train_y = y[order[:n]]
        hard = trigger(ds, pd.DataFrame(spec["rules"]), data, order, n, train_y)
        h = clinical(z[:, :p], o[order], train_y, ordered, ds, f)
        np.savez(
            folder / f"fold{f}.npz",
            ids=order + 1,
            n=n,
            x=x,
            y=y[order],
            o=o[order],
            h=h,
            hard=hard,
        )
        print(
            ds,
            f,
            "train",
            n,
            "validation",
            len(order) - n,
            "counts",
            np.bincount(y[order[n:]]),
        )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cohort", choices=COHORTS)
    p.add_argument("--root", type=Path, default=Path("private"))
    args = p.parse_args()
    prepare(args.cohort, args.root / args.cohort)
