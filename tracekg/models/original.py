"""Original hard-trigger slots. The classifier is shared with the adaptive reader."""

import torch
from torch import nn
from torch.nn import functional as F


class TriggerReader(nn.Module):
    def __init__(self, g, arm, length):
        super().__init__()
        self.length = length
        self.register_buffer("table", torch.as_tensor(g[arm]))

    def forward(self, h, o, hard):
        z = F.pad(
            hard.unsqueeze(-1) * self.table, (0, 0, 0, self.length - hard.shape[1])
        )
        mask = ~z.any(2)
        mask[mask.all(1), 0] = False
        return z, mask
