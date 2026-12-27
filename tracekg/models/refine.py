"""Directed incoming-edge selection and cached, relation-grouped values."""

import numpy as np


def select(pool, edges, sources, fraction=0.05):
    if not 0 < fraction <= 1:
        raise ValueError("fraction must be in (0, 1]")
    inside = np.isin(edges[:, 0], pool)
    result = []
    for target in pool:
        ix = np.flatnonzero(edges[:, 2] == target)
        if not len(ix):
            raise ValueError("anchor has no incoming edges")
        quota = int(np.ceil(fraction * len(ix)))
        x = sources[ix].astype(float)
        rel = edges[ix, 1]
        freq = np.bincount(rel) / len(ix)
        center = x.sum(0)
        center /= max(np.linalg.norm(center), 1e-12)
        proj = x @ center
        sq = (x * x).sum(1)
        hist = np.zeros_like(freq)
        chosen, total = [], np.zeros(x.shape[1])
        cross = np.zeros(len(x))
        for k in range(1, quota + 1):
            cosine = (proj + total @ center) / np.maximum(
                sq + total @ total + 2 * cross, 1e-20
            ) ** 0.5
            diff = hist - k * freq
            tv = (abs(diff).sum() + abs(diff + 1) - abs(diff)) / (2 * k)
            cost = 0.5 * (1 - cosine.clip(-1, 1)) + tv[rel]
            cost[chosen] = np.inf
            j = cost.argmin()
            chosen.append(j)
            hist[rel[j]] += 1
            total += x[j]
            cross += x @ x[j]
        order = ix[chosen]
        protected = list(
            dict.fromkeys([*order[inside[order]], *ix[inside[ix]], *order])
        )
        result.extend(protected[:quota])
    return np.asarray(result)


def grouped(g, idx):
    edges = g["edges"][idx]
    src = g["sources"][idx]
    mu, owner, count = [], [], []
    for i, anchor in enumerate(g["pool"]):
        a = edges[:, 2] == anchor
        for r in np.unique(edges[a, 1]):
            take = a & (edges[:, 1] == r)
            mu.append(src[take].mean(0, dtype=float))
            count.append(take.sum())
            owner.append(i)
    membership = np.eye(len(g["pool"]))[owner]
    count = np.asarray(count)
    prior = count / (membership.T @ count)[owner]
    bank = g["prime"][owner] + 0.25 * np.stack(mu)
    return {
        k: np.asarray(x, dtype="f4")
        for k, x in dict(mu=mu, prior=prior, member=membership, bank=bank).items()
    }
