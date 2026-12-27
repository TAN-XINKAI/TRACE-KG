"""TRACE-KG's field query and five-position relation-group reader."""

import math

import torch
from torch import nn
from torch.nn import functional as F

from .refine import grouped


class PatientReader(nn.Module):
    """A single query for all observed fields, with an optional null read."""

    def __init__(self, g, arm, width):
        super().__init__()
        n = width
        self.arm = arm
        self.field = nn.Parameter(0.15 * torch.randn(n, 32))
        self.value = nn.Parameter(0.15 * torch.randn(n, 32))
        self.missing = nn.Parameter(0.1 * torch.randn(n, 32))
        self.norm = nn.LayerNorm(32)
        self.query = nn.Sequential(nn.Linear(32, 32), nn.GELU(), nn.Linear(32, 32))
        self.key = nn.Linear(128, 32, bias=False)
        self.null = nn.Linear(32, 1)
        self.direction = nn.Parameter(0.15 * torch.randn(2, 32))
        z = torch.as_tensor(g["prime"])
        self.register_buffer("z", F.normalize(z, dim=1) * math.sqrt(128))
        if arm != "C5":
            for name, arr in grouped(g, g["P5"]).items():
                self.register_buffer(name, torch.from_numpy(arr))


def build(r, arm):
    k = int(arm[1])
    typ = arm[0]

    class Slots(nn.Module):
        def __init__(self):
            super().__init__()
            self.r = r
            self.delta = nn.Parameter(0.15 * torch.randn(len(r.field), 5, 32))
            if typ == "C":
                self.register_buffer(
                    "partition", F.one_hot(torch.arange(32) % k, k).T.float()
                )

        def forward(self, h, o, hard):
            z = torch.einsum("bnk,nkd->bnd", h[:, :, 3:8], self.delta)
            shift = z + (z.sum(1, keepdim=True) - z) / math.sqrt(z.size(1) - 1)
            info = (
                h[:, :, :1] * r.value
                + (1 - 2 * o.float()).unsqueeze(-1) * r.missing
                + h[:, :, 1:3] @ r.direction
            )
            context = (info.sum(1, keepdim=True) - info) / math.sqrt(info.size(1) - 1)
            field = r.norm(r.field + info + context + shift)
            w = (o / o.sum(1, keepdim=True).clamp_min(1)).unsqueeze(-1)
            q = (r.query(field) * w).sum(1)
            null = (r.null(field) * w).sum(1)
            if typ == "C":
                base = 2 * torch.sigmoid(-null)
                units = (q[:, None, :] * self.partition) @ r.key.weight
                avg = q @ r.key.weight
                tokens = (
                    avg[:, None] + math.sqrt(k) * (units - avg[:, None] / k)
                ) * base[:, :, None]
                if not self.training:
                    torch.testing.assert_close(
                        tokens.mean(1), avg * base, atol=1e-5, rtol=1e-5
                    )
            else:
                score = q @ r.key(r.z).T / math.sqrt(32)
                alpha = torch.cat([score, null + math.log(len(r.z))], 1).softmax(1)[
                    :, :-1
                ]
                mass = alpha.sum(1, keepdim=True)
                sc = F.normalize(q, dim=-1) @ F.normalize(r.key(r.mu), dim=-1).T
                beta = torch.exp(math.sqrt(32) * sc) * r.prior
                joint = beta * (
                    (alpha / (beta @ r.member).clamp_min(1e-12)) @ r.member.T
                )
                vals, ix = joint.topk(k, 1)
                v = r.bank[ix]
                scale = k * mass * vals / vals.sum(1, keepdim=True).clamp_min(1e-12)
                tokens = F.normalize(v, dim=-1) * math.sqrt(128) * scale[:, :, None]
                if not self.training:
                    self.share = (
                        vals.sum(1) / mass.flatten().clamp_min(1e-12)
                    ).detach()
                    self.ix = ix.detach()
            return tokens * h[:, :, 8].amax(1)[:, None, None], o.new_zeros((len(h), k))

    return Slots()
