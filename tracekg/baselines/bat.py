"""Single-visit adaptation of GraphCare BAT. Refer to docs/METHODS.md."""

import numpy as np
import torch
from torch import nn
from torch.nn import functional as F


class BAT(nn.Module):
    def __init__(self, g, rel, ad_id):
        super().__init__()
        idx = g["P5"]
        # Nodes ordered by anchors first. A visit contains all and only edges directed at an activated anchor.
        a = len(g["pool"])
        self.a = a
        edges = g["edges"][idx]
        z = g["prime"]
        items = dict(zip(g["pool"], z))
        for h, value in zip(edges[:, 0], g["sources"][idx]):
            if h in items:
                np.testing.assert_allclose(items[h], value, atol=1e-5)
            items[h] = value
        ix = {e: j for j, e in enumerate(items)}
        m = len(ix)
        keys = g["hardprime"]
        sim = (keys / np.linalg.norm(keys, axis=1, keepdims=True)) @ z.T / np.sqrt(128)
        assert sim.max(1).min() > 0.9999 and len(set(sim.argmax(1))) == len(keys)
        direct = np.eye(a, dtype="f4")[sim.argmax(1)]
        src = np.array([ix[h] for h in edges[:, 0]])
        dst = np.array([ix[t] for t in edges[:, 2]])
        adj = np.eye(a, m, dtype="f4")
        np.add.at(adj, (dst, src), 1)
        self.register_buffer("adj", torch.from_numpy(adj))
        self.register_buffer("direct", torch.from_numpy(direct))
        self.register_buffer(
            "nodes", torch.tensor(np.array(list(items.values())), dtype=torch.float32)
        )
        self.register_buffer("rels", torch.tensor(rel, dtype=torch.float32))
        self.register_buffer("types", torch.from_numpy(edges[:, 1].astype("int64")))
        self.register_buffer("dst", torch.from_numpy(dst))
        self.node = nn.Linear(128, 32)
        self.edge = nn.Linear(128, 32)
        self.alpha = nn.Linear(m, m)
        self.beta = nn.Linear(m, 1)
        # cosine similarity of local entities to AD entity, scaled to [0,1]
        prior = F.cosine_similarity(self.nodes, self.nodes[ix[ad_id]][None], dim=1)
        with torch.no_grad():
            self.alpha.weight.copy_(
                torch.diag((prior - prior.min()) / (prior.max() - prior.min()))
            )
            self.alpha.bias.zero_()
        self.rw = nn.Parameter(torch.full((len(edges),), 0.1))
        self.conv = nn.Linear(32, 32)
        self.head = nn.Sequential(nn.Linear(32, 128), nn.LayerNorm(128))

    def forward(self, h, o, hard):
        active = hard.float() @ self.direct
        present = (active @ self.adj > 0).float()
        alpha = self.alpha(present).softmax(-1)
        beta = torch.tanh(self.beta(present))
        weights = alpha * beta * present
        # One directed convolution with self term. No temporal decay at J=1.
        a = self.a
        src = self.node(self.nodes)
        rw = self.edge(self.rels)[self.types] * self.rw[:, None]
        by_target = src.new_zeros((a, src.size(1))).index_add(0, self.dst, rw)
        # All incident edges for activated anchors. Other present nodes have self only.
        delta = self.adj[:, :].clone()
        delta.diagonal().sub_(1)
        msg = (weights[:, None, :] * delta[None]) @ src
        agg = weights[:, :, None] * src[None]
        updated = agg[:, :a] + (msg + by_target[None]) * active[:, :, None]
        rep = F.relu(self.conv(torch.cat([updated, agg[:, a:]], dim=1)))
        graph = (rep * present[:, :, None]).sum(1) / present.sum(
            1, keepdim=True
        ).clamp_min(1)
        codes = (rep[:, :a] * active[:, :, None]).sum(1) / active.sum(
            1, keepdim=True
        ).clamp_min(1)
        z = self.head(torch.stack([graph, codes], dim=1)) * active.any(1)[:, None, None]
        mask = torch.zeros(z.shape[:2], dtype=torch.bool, device=z.device)
        mask[:, 1] = ~active.bool().any(1)
        return z, mask
