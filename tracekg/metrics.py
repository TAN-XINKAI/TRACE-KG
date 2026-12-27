"""Out-of-fold classification scores, expressed as percentages."""

import math

import numpy as np
from sklearn.metrics import f1_score, precision_score, recall_score, roc_auc_score


def score(y, p):
    pred = p.argmax(1)
    recall = recall_score(y, pred, average=None) * 100
    return dict(
        acc=np.mean(y == pred) * 100,
        mf=f1_score(y, pred, average="macro") * 100,
        mci=recall[1],
        auc=100 * roc_auc_score(np.eye(3)[y], p, average="macro"),
        mcif1=f1_score(y, pred, average=None)[1] * 100,
        mcip=precision_score(y, pred, average=None, zero_division=0)[1] * 100,
        nc=recall[0],
        third=recall[2],
    )


def paired(d, y, rng):
    # Under paired exchangeability swap a patient's three predictions jointly.
    weights = np.arange(-3, 4)
    hist = np.array([np.bincount(d[y == v] + 3, minlength=7) for v in range(3)])
    boot = sum(
        rng.multinomial(int(h.sum()), h / h.sum(), size=5000) @ weights
        for h in hist
        if h.sum()
    )
    lo, hi = np.percentile(boot * 100 / (3 * len(y)), [2.5, 97.5])
    law = np.ones(1)
    for k in range(1, 4):
        count = int(np.sum(abs(d) == k))
        pmf = np.zeros(2 * k * count + 1)
        pmf[:: 2 * k] = [math.comb(count, i) / (2**count) for i in range(count + 1)]
        law = np.convolve(law, pmf)
    p = law[np.abs(np.arange(len(law)) - len(law) // 2) >= abs(d.sum())].sum()
    return dict(
        low=lo,
        high=hi,
        p=min(1.0, p),
        wins=(d > 0).sum(),
        ties=(d == 0).sum(),
        losses=(d < 0).sum(),
    ), hist


def holm(rows):
    largest = 0
    for j, r in enumerate(sorted(rows, key=lambda item: item["p"])):
        largest = max(largest, (len(rows) - j) * r["p"])
        r["p_holm"] = min(largest, 1.0)
