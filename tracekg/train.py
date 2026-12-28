"""Independent per-cohort, per-fold training. All predictions stay in the local output directory."""

import os

for key in ("OMP_NUM_THREADS", "OPENBLAS_NUM_THREADS", "MKL_NUM_THREADS"):
    os.environ[key] = "1"
import argparse
from pathlib import Path

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F

from .features import cross, encode
from .graph import transfer
from .models.ace import PatientReader, build
from .models.backbone import Multimodal
from .models.original import TriggerReader
from .models.refine import select
from .prepare import COHORTS

ARMS = (
    "T5",
    "Frozen",
    "StaticLocal",
    "ShuffleLocal",
    "Full",
    "C5",
    "A",
    "hardprime",
    "harddem",
    "static",
    "D",
    "X",
    "Random",
    "Swap",
    "L",
    "M1",
    "M2",
    "M3",
    "M4",
    "M5",
    "T1",
    "T10",
    "T25",
    "BAT",
    "TabICLv2",
)
torch.set_num_threads(1)


class Classifier(nn.Module):
    def __init__(self, backbone, reader):
        super().__init__()
        self.backbone = backbone
        self.reader = reader

    def forward(self, x, h, o, hard):
        if self.reader is None:
            return self.backbone(x, None, None)
        tokens, mask = self.reader(h, o, hard)
        return self.backbone(x, tokens, mask)


def graph_for(root, ds, arm):
    if arm in ("L", "M1", "M2", "M3", "M4", "M5"):
        with np.load(root / ds / f"{arm}.npz") as z:
            return dict(z)
    if arm == "X":
        return transfer(root, ds)
    if arm in ("A", "C5", "TabICLv2"):
        return {}
    with np.load(
        root / ds / ("dem.npz" if arm in ("D", "harddem") else "graph.npz")
    ) as z:
        g = dict(z)
    if arm == "Full":
        g["P5"] = np.arange(len(g["edges"]))
    if arm == "Swap":
        from .controls import permutation

        idx = g["P5"]
        g["sources"][idx] = g["sources"][idx[permutation(g, 42630)]]
    if arm == "Random":
        g["P5"] = g["R5_0"]
    if arm in ("T1", "T10", "T25"):
        g["P5"] = select(g["pool"], g["edges"], g["sources"], int(arm[1:]) / 100)
    if arm == "static":
        v = g["hardprime"]
        z = g["prime"]
        norm = np.linalg.norm(v, axis=1, keepdims=True)
        index = (v / norm @ z.T).argmax(1)
        ix = g["P5"]
        e = g["edges"][ix, 2]
        w = z[index] + 0.25 * np.stack(
            [g["sources"][ix[e == i]].mean(0) for i in g["pool"][index]]
        )
        g["hardprime"] = (w / np.linalg.norm(w, axis=1, keepdims=True) * norm).astype(
            "f4"
        )
    return g


def make(ds, k, g, width):
    bb = Multimodal(ds)
    if k == "A":
        bb.receivers = ()
        bb.kg = nn.ModuleList()
        bb.inject = nn.ModuleList()
        bb.after_kg = nn.ModuleList()
        return Classifier(bb, None)
    if k in ("hardprime", "harddem", "static"):
        rd = TriggerReader(
            g,
            "hardprime" if k == "static" else k,
            {"ADNI": 35, "AIBL": 16, "NACC": 45}[ds],
        )
    elif k == "BAT":
        from .baselines.bat import BAT

        rd = BAT(g, g["relation"], int(g["ad_id"]))
    else:
        if k == "C5":
            g = {"prime": np.zeros((1, 128), dtype="f4")}
        mode = "C5" if k == "C5" else "R5"
        rd = build(PatientReader(g, mode, width), mode)
    return Classifier(bb, rd)


def fit(ds, k, g, data, seed, epochs=24, collect=None):
    n = int(data["n"])
    h, o, y = data["h"], data["o"], data["y"][:n]
    if k not in ("hardprime", "harddem", "static", "BAT", "A"):
        strength, _ = cross(h, o, np.r_[y, np.full(len(o) - n, -1)], n)
        h = np.concatenate(
            [encode(h, o, n), (strength[:, None] * o)[:, :, None]], axis=-1
        )
    xs = [torch.as_tensor(x) for x in (data["x"], h, o, data["hard"])]
    label = torch.as_tensor(y)
    torch.manual_seed(seed)
    net = make(ds, k, g, o.shape[1])
    opt = torch.optim.Adam(net.parameters(), lr=0.0003)
    torch.manual_seed(seed + 1)
    gen = torch.Generator().manual_seed(seed)
    for _ in range(epochs):
        for i in torch.randperm(n, generator=gen).chunk((n + 255) // 256):
            opt.zero_grad(set_to_none=True)
            loss = F.cross_entropy(net(*(x[i] for x in xs)), label[i])
            loss.backward()
            opt.step()
    net.eval()
    with torch.no_grad():
        chunks = []
        for i in range(n, len(o), 256):
            chunks.append(net(*(x[i : i + 256] for x in xs)))
            if collect is not None:
                collect.append(net.reader.ix.cpu().numpy())
        z = torch.cat(chunks)
        p = z.softmax(-1).numpy()
    return p, sum(x.numel() for x in net.parameters())


def seed_graph(raw, arm, seed):
    """Fit once per graph and seed, outside patient CV. Other arms keep legacy behavior."""
    if arm not in {"T5", "T1", "T10", "T25", "Full", "D", "Random", "X",
                   "StaticLocal", "ShuffleLocal"}:
        return raw
    from .subgraph import fit_bank

    bank = fit_bank(raw, seed)
    if arm == "ShuffleLocal":
        from .controls import permutation

        bank["sources"] = bank["sources"][permutation(raw, 42630)]
    if arm == "StaticLocal":
        v = raw["hardprime"]
        norm = np.linalg.norm(v, axis=1, keepdims=True)
        index = (v / norm @ raw["prime"].T).argmax(1)
        e = bank["edges"][:, 2]
        u = bank["prime"][index] + 0.25 * np.stack(
            [bank["sources"][e == i].mean(0) for i in raw["pool"][index]]
        )
        bank["hardprime"] = (u / np.linalg.norm(u, axis=1, keepdims=True) * norm).astype("f4")
    return bank


def run(root, out, ds, k, seeds, folds, epochs):
    raw = graph_for(root, ds, k)
    out.mkdir(exist_ok=True, parents=True)
    for seed in seeds:
        g = seed_graph(raw, k, seed)
        if k == "BAT":
            g["relation"] = np.load(root / ds / f"relations_{seed}.npy")
        for f in folds:
            path = out / f"{ds}_{k}_{seed}_{f}.npz"
            if path.exists():
                raise FileExistsError(f"{path} exists. Choose a new --out.")
            with np.load(root / ds / f"fold{f}.npz") as z:
                data = dict(z)
            n = int(data["n"])
            if len(np.unique(data["ids"])) != len(data["ids"]):
                raise ValueError("Duplicate IDs")
            if k == "TabICLv2":
                from .baselines.tabicl_v2 import infer

                p, count = infer(
                    data, root, seed, 1 if (ds, seed, f) == ("NACC", 37, 5) else 2
                )
            else:
                p, count = fit(ds, "static" if k == "StaticLocal" else k, g, data, seed, epochs)
            np.testing.assert_allclose(p.sum(1), 1, atol=1e-5)
            np.savez_compressed(
                path,
                y=data["y"][n:],
                ids=data["ids"][n:],
                p=p,
                params=count,
                epochs=0 if k == "TabICLv2" else epochs,
                n=n,
            )
            print(ds, k, seed, f, "validation", len(p), "parameters", count, flush=True)


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cohort", choices=COHORTS)
    p.add_argument("--root", type=Path, default=Path("private"))
    p.add_argument("--out", type=Path, default=Path("runs/main"))
    p.add_argument("--arms", nargs="+", choices=ARMS, default=["T5"])
    p.add_argument("--seeds", nargs="+", type=int, default=[11, 23, 37])
    p.add_argument(
        "--folds", nargs="+", type=int, choices=range(1, 6), default=list(range(1, 6))
    )
    p.add_argument("--epochs", type=int, default=24)
    a = p.parse_args()
    if a.epochs <= 0:
        p.error("epochs must be positive")
    for arm in a.arms:
        run(a.root, a.out, a.cohort, arm, a.seeds, a.folds, a.epochs)
