"""Run five folds on fabricated observations, embeddings and triples. No downloads."""

import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

from .evaluate import evaluate
from .graph import save_graph
from .prepare import config, prepare
from .train import run


def fixture(folder, ds="AIBL"):
    rng = np.random.default_rng(902)
    spec = config(ds)
    folder.mkdir(parents=True, exist_ok=True)
    n = 45
    data = {
        "record": [f"row-{j}" for j in range(n)],
        "subject": [f"person-{j}" for j in range(n)],
        "label": np.arange(n) % 3,
    }
    for f in spec["fields"]:
        data[f["name"]] = rng.integers(
            0,
            2
            if f["type"] not in ["continuous", "ordered_score"]
            or f["name"].startswith("faq_")
            else 10,
            n,
        )
    frame = pd.DataFrame(data)
    frame.loc[0, "age"] = np.nan
    frame.to_csv(folder / "clinical.csv", index=False)
    img = rng.normal(size=(n, 64)).astype("f4")
    img[6] = img[0]
    np.savez(
        folder / "mri.npz", record=np.array(data["record"][::-1]), features=img[::-1]
    )
    m = len(spec["anchors"])
    ids = {
        v: i
        for i, v in enumerate(spec["anchors"] + [f"synthetic_{i}" for i in range(50)])
    }
    raw = rng.normal(size=(len(ids), 128)).astype("f4")
    edges = np.array(
        [(m + j, j % 3, i) for i in range(m) for j in range(45)], dtype="i4"
    )
    return save_graph(ds, folder, ids, raw, edges)


def main():
    with tempfile.TemporaryDirectory() as tmp:
        root = Path(tmp)
        ds = "AIBL"
        folder = root / ds
        fixture(folder, ds)
        prepare(ds, folder)
        arms = ["T5", "Full", "C5", "hardprime"]
        for arm in arms:
            run(root, root / "run", ds, arm, [11], range(1, 6), 1)
        table = evaluate(root / "run", [ds], arms, [11])
        assert table.loc[(ds, "T5"), "params"] == 400044
        print("PASS | Synthetic data only. These scores are not study results.")


if __name__ == "__main__":
    main()
