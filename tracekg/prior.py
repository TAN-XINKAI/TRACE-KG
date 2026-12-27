"""Match additional project anchors on type, in-degree and refined budget."""

from pathlib import Path
import argparse, json
import numpy as np
from .prepare import COHORTS, config
from .models.refine import select


def matched(ds, ids, mapped, ty, deg, eligible, pick):
    i = COHORTS.index(ds)
    extra = ids[~np.isin(ids, mapped)]
    pools = {}
    arms = ["L", "M1", "M2", "M3", "M4", "M5"]
    if not all(ty[k] in (8, 27, 29) for k in ids):
        raise ValueError("Expected reference relation IDs 8, 27, 29")
    opts = [
        np.flatnonzero(eligible & (ty == ty[k]) & (abs(deg - deg[k]) * 20 <= deg[k]))
        for k in extra
    ]
    pools["L"] = mapped
    for j, arm in enumerate(arms[1:], 1):
        seed = 171011 + i * 10000 + j
        rng = np.random.default_rng(seed)
        for trial in range(1, 200001):
            picked = np.array([v[rng.integers(len(v))] for v in opts])
            if len(np.unique(picked)) != len(extra):
                continue
            p = np.sort(np.r_[mapped, picked])
            if abs(deg[p].sum() - deg[ids].sum()) * 100 > deg[ids].sum():
                continue
            if np.ceil(deg[p] * 0.05).sum() != len(pick):
                continue
            if any(np.array_equal(v, p) for v in pools.values()):
                continue
            break
        else:
            raise RuntimeError(ds)
        pools[arm] = p

    return pools


def build(root, ds):
    base = root / "prime"
    names = json.loads((base / "entities.json").read_text("utf-8-sig"))
    e = np.load(base / "triples.npy", mmap_mode="r")
    z = np.load(base / "embeddings.npy")
    z *= np.sqrt(128) / np.linalg.norm(z, axis=1, keepdims=True)
    deg = np.bincount(e[:, 2], minlength=len(z))
    ty = np.zeros(len(z), int)
    for r in [8, 27, 29]:
        ty[np.unique(e[e[:, 1] == r, 2])] += r
    eligible = ~np.isin(
        np.arange(len(z)), [names[n] for d in COHORTS for n in config(d)["anchors"]]
    )
    mapped = np.array(sorted({names[r["entity"]] for r in config(ds)["rules"]}))
    with np.load(root / ds / "graph.npz") as g:
        ids = g["pool"]
        np.testing.assert_array_equal(ids, [names[x] for x in config(ds)["anchors"]])
        choices = matched(ds, ids, mapped, ty, deg, eligible, g["P5"])
    for arm, pool in choices.items():
        edges = e[np.isin(e[:, 2], pool)]
        src = z[edges[:, 0]]
        pick = select(pool, edges, src)
        with (root / ds / f"{arm}.npz").open("xb") as stream:
            np.savez(
                stream, pool=pool, edges=edges, sources=src, prime=z[pool], P5=pick
            )
        print(ds, arm, len(pool), len(pick))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cohort", choices=COHORTS)
    p.add_argument("--root", type=Path, default=Path("private"))
    a = p.parse_args()
    build(a.root, a.cohort)
