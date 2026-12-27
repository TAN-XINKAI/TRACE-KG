"""Optional graph-only relation fit for the BAT adapter, using the 30-relation snapshot."""

import argparse
import json
import math
from pathlib import Path

import numpy as np
import torch
from torch.nn import functional as F

from .prepare import COHORTS, config


def prepare(pool, z, ty, allowed, triples):
    e = triples[np.isin(triples[:, 2], pool)].astype("i8")
    assert set(map(tuple, e[:, ::-1])) == set(
        map(tuple, triples[np.isin(triples[:, 0], pool)])
    )
    h, r, t = e.T
    code = h * 30 + r
    keys = triples[:, 0] * 30 + triples[:, 1]
    sel = np.isin(keys, np.unique(code))
    # All true tails for each relevant (head, relation), including non-candidates.
    forb = {x: {int(x // 30)} for x in np.unique(code)}
    for key, tail in zip(keys[sel], triples[sel, 2]):
        forb[key].add(int(tail))
    assert all(x in forb[c] for c, x in zip(code, t))
    knn = np.empty((len(t), 32), np.int32)
    knn.fill(-1)
    shortlist = np.full((len(t), len(pool)), -1, np.int32)
    ck = np.zeros(len(t), int)
    cp = ck.copy()
    bags = {}
    for rel, tail in np.unique(e[:, 1:], axis=0):
        source = np.flatnonzero(allowed[rel] & (ty == ty[tail]))
        sim = z[source] @ z[tail]
        ranking = source[np.argsort(-sim, kind="stable")].tolist()
        small = pool[np.isin(pool, source)].tolist()
        ix = np.flatnonzero((r == rel) & (t == tail))
        bags[rel, tail] = (ix, source)
        for i in ix:
            bad = forb[code[i]]
            choices = []
            for u in ranking:
                if u not in bad:
                    choices.append(u)
                if len(choices) == 32:
                    break
            ck[i] = len(choices)
            knn[i, : len(choices)] = choices
            choices = [u for u in small if u not in bad]
            cp[i] = len(choices)
            shortlist[i, : len(choices)] = choices
    blocked = np.sort(
        np.fromiter(
            (int(c) * len(z) + u for c, bad in forb.items() for u in bad), dtype="i8"
        )
    )
    return pool, e, ck, cp, knn, shortlist, bags, blocked


def draws(info, seed, N):
    pool, e, ck, cp, knn, shortlist, bags, blocked = info
    h, r, t = e.T
    off = (h * 30 + r) * N
    gen = np.random.default_rng(71000 + seed)
    rnd = gen.random((56, len(t)))
    mix = gen.random(rnd.shape) < 0.5

    def valid(draw):
        loc = np.searchsorted(blocked, draw + off)
        return blocked[loc.clip(max=len(blocked) - 1)] != draw + off

    u = (rnd * N).astype(np.int32)
    for _ in range(80):
        bad = ~valid(u)
        if not bad.any():
            break
        u[bad] = gen.integers(N, size=bad.sum())
    assert valid(u).all()
    c = u.copy()
    for (rel, tail), (ix, src) in bags.items():
        ix = ix[ck[ix] > 0]
        if not len(ix):
            continue
        c[:, ix] = src[(rnd[:, ix] * len(src)).astype(int)]
        for _ in range(16):
            loc = np.searchsorted(blocked, c[:, ix] + off[ix])
            rr, jj = np.where(
                blocked[loc.clip(max=len(blocked) - 1)] == c[:, ix] + off[ix]
            )
            if not len(rr):
                break
            c[rr, ix[jj]] = src[gen.integers(len(src), size=len(rr))]
    a, b = np.where(~valid(c))
    # Rejection fallback, uniformly choose among all remaining legal tails.
    for j in np.unique(b):
        idx = a[b == j]
        src = bags[r[j], t[j]][1]
        legal = src[~np.isin(src + off[j], blocked)]
        c[idx, j] = gen.choice(legal, size=len(idx))

    def near(table, n, other):
        w = table[np.arange(len(t)), (rnd * n).astype(int)]
        return np.where(n > 0, w, other)

    hard = near(knn, ck, c)
    local = near(shortlist, cp, hard)
    assert valid(hard).all() and valid(c).all() and valid(local).all()
    return dict(
        U=u[:48],
        C=np.where(mix, c, u)[:48],
        H=np.where(mix, hard, u)[:48],
        P=np.where(mix, local, u)[:48],
    ), hard[48:]


def train(s, z, ty, allowed, info, dev):
    pool, e, ck, cp, *_ = info
    h, r, t = e.T
    samples, _ = draws(info, s, len(z))
    local = np.full(len(z), len(pool), np.int64)
    local[pool] = np.arange(len(pool))

    def ten(x):
        return torch.as_tensor(x, device=dev)

    base = ten(z)
    index = ten(local)
    rows = ten(pool)
    head, rel, tail = ten(e.T.copy())
    counts = np.bincount(local[t])
    assert counts.min() > 0
    weights = ten((1 / counts[local[t]] / len(pool)).astype("f4"))
    torch.manual_seed(7100 + s)
    init = torch.randn(30, 128, device=dev) * 0.01
    anchor = base[rows]

    samp = samples["H"]
    changed = (samp != samples["U"]) & (ck[None, :] > 0)
    assert ((ty[samp] == ty[t]) & allowed[r, samp])[changed].all()
    neg = ten(samp.astype("i8"))
    delta = torch.zeros_like(anchor, requires_grad=True)
    rr = init.clone().requires_grad_()
    opt = torch.optim.Adam([delta, rr], lr=0.03)

    def table():
        z1 = F.normalize(anchor + 0.1 * delta.tanh(), dim=1) * math.sqrt(128)
        return z1, F.pad(z1 - anchor, (0, 0, 0, 1))

    def gap(x, update):
        def at(a):
            return base[a] + update[index[a]]

        return ((at(head) * rr[rel]) * (at(tail) - at(x))).sum(-1) / math.sqrt(128)

    for x in neg:
        opt.zero_grad(set_to_none=True)
        _, update = table()
        diff = gap(x, update)
        loss = (F.relu(1 - diff) * weights).sum()
        loss.backward()
        opt.step()

    assert torch.isfinite(rr).all()
    return rr.detach().cpu().numpy()


def run(ds, root, seeds, device):
    src = root / "prime"
    ids = json.loads((src / "entities.json").read_text(encoding="utf-8-sig"))
    z = np.load(src / "embeddings.npy").astype("f4")
    z *= np.sqrt(128) / np.linalg.norm(z, axis=1, keepdims=True)
    pool = np.array([ids[x] for x in config(ds)["anchors"]])
    triples = np.load(src / "triples.npy", mmap_mode="r")
    if not np.array_equal(np.unique(triples[:, 1]), np.arange(30)):
        raise ValueError("Requires the 30-relation index of the study")
    types = np.load(src / "types.npy", allow_pickle=False)
    if types.shape != (len(ids),):
        raise ValueError("Expected one type per entity in ID order")
    ty = np.unique(types, return_inverse=True)[1]
    allowed = np.zeros((30, len(z)), bool)
    allowed[triples[:, 1], triples[:, 2]] = True
    info = prepare(pool, z, ty, allowed, triples)
    for seed in seeds:
        rel = train(seed, z, ty, allowed, info, device)
        with (root / ds / f"relations_{seed}.npy").open("xb") as f:
            np.save(f, rel)
        print(ds, seed, rel.shape)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cohort", choices=COHORTS)
    p.add_argument("--root", type=Path, default=Path("private"))
    p.add_argument("--seeds", type=int, nargs="+", default=[11, 23, 37])
    p.add_argument("--device", default="cpu")
    a = p.parse_args()
    run(a.cohort, a.root, a.seeds, a.device)
