"""Local inference only. Install the optional TabICL dependency first."""

import os

import numpy as np
import torch


def infer(data, root, seed, batch):
    os.environ["HF_HUB_OFFLINE"] = "1"
    os.environ["HF_HUB_DISABLE_TELEMETRY"] = "1"
    from tabicl import TabICLClassifier

    n = int(data["n"])
    x = np.concatenate([data["x"], data["o"].astype("f4")], 1).astype("f4")
    torch.manual_seed(seed)
    model = TabICLClassifier(
        n_estimators=8,
        batch_size=batch,
        random_state=seed,
        n_jobs=2,
        model_path=root / "tabicl-classifier-v2-20260212.ckpt",
        allow_auto_download=False,
        device="cuda" if torch.cuda.is_available() else "cpu",
        use_fa3=False,
    )
    model.fit(x[:n], data["y"][:n])
    np.testing.assert_array_equal(model.classes_, np.arange(3))
    return model.predict_proba(x[n:]), sum(t.numel() for t in model.model_.parameters())
