"""Degree-matched random samples and relation-stratified source shuffling."""

from pathlib import Path
import argparse
import numpy as np
from .prepare import COHORTS


def permutation(g, seed):
    idx = g["P5"]
    e = g["edges"]
    a = e[idx]
    # The supplied PrimeKG dictionary has 29=protein-protein, 27=phenotype-phenotype and 8=disease-disease.
    kind = {}
    for key in g["pool"]:
        types = set(e[e[:, 2] == key, 1]) & {8, 27, 29}
        assert len(types) == 1
        kind[key] = types.pop()
    strata = np.array([int(r) * 100 + kind[i] for u, r, i in a])
    rng = np.random.default_rng(seed)
    order = np.arange(len(idx))
    for v in np.unique(strata):
        ix = np.where(strata == v)[0]
        tgt = a[ix, 2]
        buckets = [
            rng.permutation(ix[tgt == j]) for j in rng.permutation(np.unique(tgt))
        ]
        slots = np.concatenate(buckets)
        order[slots] = np.roll(slots, max(map(len, buckets)))
    assert np.array_equal(np.sort(order), np.arange(len(idx)))
    np.testing.assert_array_equal(strata[order], strata)
    return order


def draw(pool, edges, idx, rep):
    inside = np.isin(edges[:, 0], pool)
    sample = []
    for target in pool:
        keep = idx[edges[idx, 2] == target]
        fixed = keep[inside[keep]]
        other = np.flatnonzero((edges[:, 2] == target) & ~inside)
        rng = np.random.default_rng([123001, int(target), rep])
        sample.extend(fixed)
        sample.extend(rng.permutation(other)[: len(keep) - len(fixed)])

    return np.asarray(sample, dtype=int)


def cosines(g):
    e, src, pool, pick = (g[x] for x in ("edges", "sources", "pool", "P5"))
    draws = [draw(pool, e, pick, r) for r in range(3)]
    np.testing.assert_array_equal(draws[0], g["R5_0"])
    rows = []
    for a in pool:
        ref = src[e[:, 2] == a].mean(0, dtype=float)

        def cosine(indices):
            x = src[indices[e[indices, 2] == a]].mean(0, dtype=float)
            return (ref @ x) / (np.linalg.norm(ref) * np.linalg.norm(x))

        rows.append((cosine(pick), np.mean([cosine(z) for z in draws])))
    return np.array(rows)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--root", type=Path, default=Path("private"))
    args = p.parse_args()
    for ds in COHORTS:
        with np.load(args.root / ds / "graph.npz") as z:
            g = dict(z)
        r = cosines(g)
        delta = r[:, 0] - r[:, 1]
        print(
            ds,
            "anchors",
            len(r),
            "higher",
            int(sum(delta > 1e-10)),
            "ties",
            int(sum(abs(delta) <= 1e-10)),
            "means",
            r.mean(0),
        )
