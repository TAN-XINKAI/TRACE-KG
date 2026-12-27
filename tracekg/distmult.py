"""Optional re-training route. Process the full PrimeKG CSV in original row order."""

import argparse
import json
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn


def index(folder):
    path = folder / "kg.csv"
    columns = ["x_name", "relation", "y_name"]

    typed = {"x_type", "y_type"}.issubset(pd.read_csv(path, nrows=0).columns)
    if typed:
        columns += ["x_type", "y_type"]
    types = {}

    def chunks():
        for frame in pd.read_csv(
            path, dtype=str, usecols=columns, keep_default_na=False, chunksize=150000
        ):
            yield frame[columns]

    entities = set()
    relations = set()

    rows = 0
    for df in chunks():
        entities.update(df.x_name)
        entities.update(df.y_name)
        relations.update(df.relation)
        if typed:
            for side in ["x", "y"]:
                for name, kind in (
                    df[[side + "_name", side + "_type"]]
                    .drop_duplicates()
                    .itertuples(index=False, name=None)
                ):
                    types.setdefault(name, set()).add(kind)
        rows += len(df)
    if "" in entities or "" in relations or not rows:
        raise ValueError("Empty graph name or label")
    ids = {v: i for i, v in enumerate(sorted(entities))}
    rel = {v: i for i, v in enumerate(sorted(relations))}
    for name, d in [("entities", ids), ("relations", rel)]:
        (folder / (name + ".json")).write_text(
            json.dumps(d, ensure_ascii=False), encoding="utf8"
        )
    if typed and all(len(t) == 1 and "" not in t for t in types.values()):
        np.save(folder / "types.npy", np.array([next(iter(types[n])) for n in ids]))
    elif typed:
        print(
            "Ambiguous name-to-type mapping. Provide the original aligned types.npy for BAT."
        )
    arr = np.lib.format.open_memmap(
        folder / "triples.npy", "w+", dtype="i4", shape=(rows, 3)
    )
    offset = 0
    for df in chunks():
        arr[offset : offset + len(df)] = np.column_stack(
            [df.x_name.map(ids), df.relation.map(rel), df.y_name.map(ids)]
        )
        offset += len(df)
    arr.flush()
    print("entities", len(ids), "relations", len(rel), "triples", rows)


def fit(folder, steps, device):
    a = np.load(folder / "triples.npy", mmap_mode="r")
    triples = torch.from_numpy(a.astype("i8"))
    torch.manual_seed(2026)
    entity = nn.Embedding(int(max(a[:, 0].max(), a[:, 2].max())) + 1, 128)
    relation = nn.Embedding(int(a[:, 1].max()) + 1, 128)
    for layer in (entity, relation):
        nn.init.xavier_uniform_(layer.weight)
        layer.to(device)
    opt = torch.optim.Adam([entity.weight, relation.weight], lr=0.005)
    step = 0
    while step < steps:
        for ix in torch.randperm(len(triples)).split(512):
            h, r, t = triples[ix].to(device).T
            neg = torch.randint(0, len(entity.weight), t.shape, device=device)
            opt.zero_grad()
            q = entity(h) * relation(r)
            pos_score = (q * entity(t)).sum(1)
            neg_score = (q * entity(neg)).sum(1)
            loss = nn.functional.margin_ranking_loss(
                pos_score, neg_score, torch.ones_like(pos_score), margin=1.0
            )
            loss.backward()
            opt.step()
            step += 1
            if step % 1000 == 0:
                print(step, float(loss.detach()), flush=True)
            if step >= steps:
                break
    np.save(folder / "embeddings.npy", entity.weight.detach().cpu().numpy())


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--folder", type=Path, default=Path("private/prime"))
    p.add_argument(
        "--steps",
        type=int,
        default=0,
        help="Default only indexes. Large runs require substantial compute.",
    )
    p.add_argument("--device", default="cpu")
    a = p.parse_args()
    if any(
        (a.folder / f).exists()
        for f in [
            "entities.json",
            "relations.json",
            "triples.npy",
            "embeddings.npy",
            "types.npy",
        ]
    ):
        p.error("Use a fresh folder containing only kg.csv")
    index(a.folder)
    if a.steps > 0:
        fit(a.folder, a.steps, a.device)
