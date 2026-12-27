"""Compact implementation of the course multimodal architecture (128 dimensions)."""

import torch
from torch import nn

# EHR, BIO, modality-specific hidden layers, attention heads.
CONFIG = {
    "ADNI": (14, 39, ((16,), (32,), (32, 16)), 2),
    "AIBL": (2, 5, ((8,), (32,), (16,)), 2),
    "NACC": (53, 43, ((64,), (128,), (64,)), 4),
}


def encoder(width, hidden, rate):
    layers = []
    for size in hidden:
        layers.extend([nn.Linear(width, size), nn.BatchNorm1d(size), nn.ReLU()])
        if rate:
            layers.append(nn.Dropout(rate))
        width = size
    return nn.Sequential(*layers, nn.Linear(width, 128), nn.BatchNorm1d(128), nn.ReLU())


class Multimodal(nn.Module):
    """Order of module creation and dropout mirrors the cohort-specific experiment."""

    def __init__(self, cohort):
        super().__init__()
        ehr, bio, hidden, heads = CONFIG[cohort]
        self.widths = (ehr, 64, bio)
        separate = cohort == "NACC"
        self.bypass = cohort == "AIBL"
        rates = (0.2, 0.2, 0.2) if separate else (0.0 if self.bypass else 0.1, 0.1, 0.1)
        self.encoders = nn.ModuleList(
            encoder(d, h, p) for d, h, p in zip(self.widths, hidden, rates)
        )
        mid = 128 if separate else 64
        drop = 0.3 if separate else 0.2
        self.kg = nn.ModuleList(
            nn.Sequential(
                nn.Linear(128, mid), nn.ReLU(), nn.Dropout(drop), nn.Linear(mid, 128)
            )
            for _ in range(3 if separate else 1)
        )
        self.receivers = (2, 1) if self.bypass else (0, 2, 1)

        def attention():
            return nn.MultiheadAttention(128, heads, dropout=0.2, batch_first=True)

        self.inject = nn.ModuleList(attention() for _ in self.receivers)
        self.after_kg = nn.ModuleList(nn.LayerNorm(128) for _ in self.receivers)
        self.qkv = nn.ModuleList(nn.Linear(128, 128) for _ in range(7))
        self.cross = nn.ModuleList(attention() for _ in range(3 if separate else 1))
        self.norm = nn.ModuleList(nn.LayerNorm(128) for _ in range(3))
        self.combine = nn.Sequential(nn.Linear(256, 128), nn.ReLU(), nn.Dropout(drop))
        self.classify = nn.Sequential(
            nn.Linear(256, mid),
            nn.BatchNorm1d(mid),
            nn.ReLU(),
            nn.Dropout(drop),
            nn.Linear(mid, 3),
        )

    def forward(self, x, knowledge, padding):
        channels = [
            m(u).unsqueeze(1)
            for m, u in zip(self.encoders, x.split(self.widths, dim=1))
        ]
        keys = [m(knowledge) for m in self.kg]
        for i, j in enumerate(self.receivers):
            kv = keys[i % len(keys)]
            message, _ = self.inject[i](channels[j], kv, kv, key_padding_mask=padding)
            channels[j] = self.after_kg[i](channels[j] + message)
        ehr, mri, bio = channels
        bq, bk, bv, eq, ek, ev, iq = self.qkv
        a, b, c = (self.cross[j % len(self.cross)] for j in range(3))
        b_read = self.norm[0](bio + a(bq(bio), ek(ehr), ev(ehr))[0])
        e_read = self.norm[1](ehr + b(eq(ehr), bk(bio), bv(bio))[0])
        clinical = self.combine(torch.cat([b_read, e_read], dim=2))
        img = self.norm[2](mri + c(iq(mri), clinical, clinical)[0])
        return self.classify(torch.cat([clinical, img], dim=2).squeeze(1))
