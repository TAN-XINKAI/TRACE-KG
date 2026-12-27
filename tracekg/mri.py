"""Reconstruct the fixed random volume features for authorized NIfTI images."""

import argparse
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from torch import nn


def encoder():
    with torch.random.fork_rng(devices=[]):
        torch.manual_seed(2026)
        layers = []
        for src, dst in ((1, 16), (16, 32)):
            layers.extend(
                [nn.Conv3d(src, dst, 3, padding=1), nn.ReLU(), nn.MaxPool3d(2)]
            )
        return nn.Sequential(
            *layers,
            nn.Flatten(),
            nn.Linear(32 * 16**3, 64),
            nn.ReLU(),
            nn.Linear(64, 64),
        ).eval()


def crop(a):
    if a.ndim != 3 or min(a.shape) < 64 or not np.isfinite(a).all():
        raise ValueError(
            "Expected a finite 3D volume at least 64 voxels along each axis"
        )
    return a[tuple(slice(i // 2 - 32, i // 2 + 32) for i in a.shape)].astype(
        "f4", copy=True
    )


def extract(folder, device, batch):
    import nibabel as nib

    frame = pd.read_csv(folder / "clinical.csv", dtype=str, keep_default_na=False)
    model = encoder().to(device)
    chunks = []
    with torch.no_grad():
        for start in range(0, len(frame), batch):
            images = [
                crop(nib.load(folder / p).get_fdata())
                for p in frame.image.iloc[start : start + batch]
            ]
            x = torch.from_numpy(np.stack(images))[:, None].to(device)
            chunks.append(model(x).cpu().numpy())
    np.savez(
        folder / "mri.npz",
        record=frame.record.to_numpy(dtype=str),
        features=np.vstack(chunks),
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("folder", type=Path)
    p.add_argument("--device", default="cpu")
    p.add_argument("--batch", type=int, default=4)
    a = p.parse_args()
    extract(a.folder, a.device, a.batch)
