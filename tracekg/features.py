"""Construct fold-local clinical evidence and candidate banks from authorized arrays."""

import numpy as np


def clinical(v, observed, y_train, ordered, cohort, fold):
    """Training rows precede test rows. No test labels accepted. See docs/DATA.md."""
    n = len(y_train)
    assert v.shape == observed.shape and v.shape[1] == len(ordered) and 5 <= n < len(v)
    offset = ["AIBL", "ADNI", "NACC"].index(cohort)
    group = np.random.default_rng(8500 + 100 * offset + fold).permutation(n) % 5
    h = np.zeros((*v.shape, 3), dtype="f4")
    h[..., 0] = np.where(observed, v, 0)
    for part in range(6):
        source = np.flatnonzero(group != part)
        dest = np.flatnonzero(group == part) if part < 5 else np.arange(n, len(v))
        for j, is_ordered in enumerate(ordered):
            train = source[observed[source, j]]
            apply = dest[observed[dest, j]]
            x = v[train, j]
            vals = np.unique(x)
            if not len(vals):
                continue
            discrete = not is_ordered or len(vals) <= 10
            if discrete:
                cuts = vals
            else:
                cuts = np.unique(
                    np.quantile(x, np.arange(1, 10) / 10, method="nearest")
                )
                cuts = cuts[cuts < x.max()]
            bins = np.searchsorted(cuts, x)
            size = len(cuts) + int(not discrete)
            count = np.bincount(3 * bins + y_train[train], minlength=3 * size).reshape(
                size, 3
            )
            prevalence = count.sum(0)
            if not np.all(prevalence):
                continue
            pi = prevalence / prevalence.sum()
            evidence = np.diff(np.log((count + 20 * pi) / pi), axis=1)
            key = np.searchsorted(cuts, v[apply, j])
            if discrete:
                ok = (key < len(cuts)) & (
                    cuts[key.clip(max=len(cuts) - 1)] == v[apply, j]
                )
                key, apply = key[ok], apply[ok]
            h[apply, j, 1:] = evidence[key]
    return h


def encode(h, o, n, linear=False):
    x = h[:, :, 0].astype(float)
    basis = np.zeros((*x.shape, 5), dtype=np.float32)
    for j, v in enumerate(x.T):
        seen = o[:, j]
        train = v[:n][seen[:n]]
        knots = np.unique(train)
        if len(knots) < 2:
            continue
        if len(knots) > 5:
            knots = np.unique(np.quantile(train, np.linspace(0, 1, 5)))
        z = np.stack([np.interp(v, knots, t) for t in np.eye(len(knots))], axis=1)
        fit = z[:n][seen[:n]]
        z -= fit.mean(0)
        if linear:
            t = train - train.mean()
            z = np.outer(v - train.mean(), t @ z[:n][seen[:n]] / (t @ t))
        basis[seen, j, : len(knots)] = z[seen]
    assert np.isfinite(basis).all() and not basis[~o].any()
    return np.concatenate((h, basis), axis=-1)


def score(h, o, y, tr, te):
    prior = np.bincount(y[tr], minlength=3) / len(tr)
    best = -1.0
    col = -1
    strength = np.full(len(te), 1 - prior[0])
    for j in range(o.shape[1]):
        valid = tr[o[tr, j]]
        x = h[:, j, 0].astype(float)
        t = x[valid]
        knots = np.unique(t)
        if len(knots) < 2:
            continue
        if len(knots) > 5:
            knots = np.unique(np.quantile(t, np.linspace(0, 1, 5)))
        weights = np.stack([np.interp(x, knots, i) for i in np.eye(len(knots))], 1)
        counts = weights[valid].T @ np.eye(3)[y[valid]]
        freq = counts.sum(1, keepdims=True)
        prob = (counts + prior) / (freq + 1)
        gain = (freq * (prob - prior) ** 2).sum() / len(tr)
        if gain > best:
            best = gain
            col = j
            strength = np.where(o[te, j], weights[te] @ (1 - prob[:, 0]), 1 - prior[0])
    return strength, col


def cross(h, o, y, n):
    idx = np.arange(n)
    folds = np.array_split(np.random.default_rng(204).permutation(n), 5)
    z = np.empty(len(y), dtype=np.float32)
    cols = []
    for te in folds + [np.arange(n, len(y))]:
        tr = np.setdiff1d(idx, te)
        z[te], col = score(h, o, y, tr, te)
        cols.append(col)
    assert ((z >= 0) & (z <= 1)).all()
    return z, np.asarray(cols)
