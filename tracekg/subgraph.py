"""Fit the frozen entity table on the retained edges only, once per seed."""
import numpy as np
import torch
from torch.nn import functional as F


def fit_bank(g, seed):
    """Local DistMult. Full embeddings can guide edge selection but never initialize this fit."""
    edges = g["edges"][g["P5"]]
    pool = g["pool"]
    ids = np.unique(edges[:, [0, 2]])
    if not np.isin(pool, ids).all() or edges[:, 1].min() < 0:
        raise ValueError("Invalid anchor coverage or relation indices")
    h, r, t = [torch.as_tensor(a, dtype=torch.long) for a in (
        np.searchsorted(ids, edges[:, 0]), edges[:, 1], np.searchsorted(ids, edges[:, 2])
    )]
    torch.manual_seed(seed)
    rel = torch.nn.Parameter(torch.empty(max(30, int(r.max()) + 1), 128))
    ent = torch.nn.Parameter(torch.empty(len(ids), 128))
    torch.nn.init.xavier_uniform_(rel)
    torch.nn.init.xavier_uniform_(ent)
    opt = torch.optim.Adam([{"params": [ent]}, {"params": [rel]}], lr=0.005)
    rng = np.random.default_rng(seed)
    # Exclude self-loops and known positive tails using only the selected graph.
    mask = np.zeros((len(edges), len(ids)), dtype=bool)
    tails = {}
    for a, b, c in zip(h.tolist(), r.tolist(), t.tolist()):
        tails.setdefault((a, b), [a]).append(c)
    for j, pair in enumerate(zip(h.tolist(), r.tolist())):
        mask[j, tails[pair]] = True
    if mask.all(1).any():
        raise ValueError("No admissible negative tail")
    for _ in range(100):
        neg = rng.integers(len(ids), size=(len(edges), 8))
        bad = mask[np.arange(len(edges))[:, None], neg]
        while bad.any():
            neg[bad] = rng.integers(len(ids), size=bad.sum())
            bad = mask[np.arange(len(edges))[:, None], neg]
        q = ent[h] * rel[r]
        pos = (q * ent[t]).sum(1)
        scores = (q[:, None, :] * ent[torch.from_numpy(neg)]).sum(-1)
        loss = F.relu(1 + scores - pos[:, None]).mean()
        opt.zero_grad(set_to_none=True)
        loss.backward()
        opt.step()
    x = ent.detach().numpy().copy()
    x *= np.sqrt(128) / np.linalg.norm(x, axis=1, keepdims=True)
    if not np.isfinite(x).all():
        raise ValueError("Invalid subgraph embeddings")
    return dict(pool=pool, edges=edges, P5=np.arange(len(edges)),
                prime=x[np.searchsorted(ids, pool)], sources=x[h.numpy()])
