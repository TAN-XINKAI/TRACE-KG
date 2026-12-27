"""Build compact task banks from indexed embeddings and graph triples."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd

from .models.refine import select
from .prepare import COHORTS, config


def save_graph(ds, folder, ids, raw, edges, dem=False):
    spec = config(ds)
    pool = np.asarray([ids[n] for n in spec["anchors"]], dtype=np.int64)
    hard = list(dict.fromkeys(r["entity"] for r in spec["rules"]))
    if len(set(pool)) != len(pool) or raw.shape != (len(ids), 128):
        raise ValueError("Check graph index and embedding width")
    if set(edges[:, 2]) != set(pool) or not np.isfinite(raw).all():
        raise ValueError("Missing incoming edges or invalid embeddings")
    if not dem and np.any(np.diff(pool) <= 0):
        # Different PrimeKG snapshots may renumber entities. Always keep the config order.
        print("Index order differs from the reference graph.")
    z = raw.astype("f4", copy=True)
    norm = np.linalg.norm(z, axis=1, keepdims=True)
    if (norm == 0).any():
        raise ValueError("Zero-length entity vector")
    if dem:
        z = (z * (128**0.5 / norm)).astype("f4")
    else:
        z *= np.sqrt(128) / norm
    src = z[edges[:, 0]]
    idx = np.arange(len(edges)) if dem else select(pool, edges, src)
    out = dict(pool=pool, edges=edges, sources=src, prime=z[pool], P5=idx)
    out["harddem" if dem else "hardprime"] = raw[[ids[n] for n in hard]]
    if not dem:
        out["ad_id"] = ids["Alzheimer disease"]
        inside = np.isin(edges[:, 0], pool)
        sample = []
        for target in pool:
            keep = idx[edges[idx, 2] == target]
            fixed = keep[inside[keep]]
            other = np.flatnonzero((edges[:, 2] == target) & ~inside)
            rng = np.random.default_rng([123001, int(target), 0])
            sample.extend(fixed)
            sample.extend(rng.permutation(other)[: len(keep) - len(fixed)])
        out["R5_0"] = np.array(sample)
    folder.mkdir(exist_ok=True, parents=True)
    np.savez(folder / ("dem.npz" if dem else "graph.npz"), **out)
    print(ds, "anchors", len(pool), "incoming", len(edges), "retained", len(idx))
    return out


def from_files(ds, folder, source, dem=False):
    ids = json.loads((source / "entities.json").read_text("utf-8-sig"))
    if sorted(ids.values()) != list(range(len(ids))):
        raise ValueError("Expected contiguous IDs")
    raw = np.load(source / "embeddings.npy")
    if not dem and (source / "triples.npy").exists():
        e = np.load(source / "triples.npy", mmap_mode="r")
        pool = [ids[n] for n in config(ds)["anchors"]]
        e = e[np.isin(e[:, 2], pool)]
    else:
        kg = source / "kg.csv"
        cols = list(pd.read_csv(kg, nrows=0))
        names = ["x_name", "relation", "y_name"] if "x_name" in cols else cols[:3]
        parts = []
        labels = set()
        for chunk in pd.read_csv(
            kg, usecols=names, dtype=str, chunksize=150000, keep_default_na=False
        ):
            labels.update(chunk[names[1]])
            parts.append(chunk.loc[chunk[names[2]].isin(config(ds)["anchors"]), names])
        small = pd.concat(parts)
        rel = {r: i for i, r in enumerate(sorted(labels))}
        e = np.column_stack([small[c].map(m) for c, m in zip(names, [ids, rel, ids])])
        if pd.isna(e).any():
            raise ValueError("Unmapped graph endpoint")
    if e.min() < 0 or e[:, 0].max() >= len(raw):
        raise ValueError("Invalid graph indices")
    return save_graph(ds, folder, ids, raw, e.astype("i8" if dem else "i4"), dem)


def transfer(root, ds):
    """Use only the two other cohorts' anchor lists and their full neighborhoods."""
    entries = {}
    for other in COHORTS:
        if other == ds:
            continue
        with np.load(root / other / "graph.npz") as src:
            pool, z, e, s = (src[k] for k in ["pool", "prime", "edges", "sources"])
            for target, vec in zip(pool, z):
                mask = e[:, 2] == target
                item = (vec, e[mask], s[mask])
                if target in entries:
                    for a, b in zip(entries[target], item):
                        np.testing.assert_array_equal(a, b)
                entries[target] = item
    pool = np.array(sorted(entries))
    z, e, s = [np.vstack(x) for x in zip(*(entries[t] for t in pool))]
    return dict(pool=pool, prime=z, edges=e, sources=s, P5=select(pool, e, s))


if __name__ == "__main__":
    a = argparse.ArgumentParser(description=__doc__)
    a.add_argument("cohort", choices=COHORTS)
    a.add_argument("--root", type=Path, default=Path("private"))
    a.add_argument("--dem", action="store_true")
    args = a.parse_args()
    folder = args.root / args.cohort
    from_files(
        args.cohort,
        folder,
        folder / "dem" if args.dem else args.root / "prime",
        args.dem,
    )
