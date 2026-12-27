import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd
import torch

from tracekg.demo import fixture
from tracekg.distmult import fit as fit_graph
from tracekg.distmult import index
from tracekg.graph import from_files
from tracekg.metrics import paired
from tracekg.models.refine import grouped
from tracekg.mri import crop, encoder
from tracekg.prepare import prepare, split
from tracekg.train import fit


class Protocol(unittest.TestCase):
    def test_held_out_labels_never_change_predictions(self):
        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            g = fixture(root)
            prepare("AIBL", root)
            with np.load(root / "fold1.npz") as z:
                a = dict(z)
            p, _ = fit("AIBL", "T5", g, a, 11, 1)
            a["y"][int(a["n"]) :] = -1
            a["hard"][:] = ~a["hard"]
            p2, _ = fit("AIBL", "T5", g, a, 11, 1)
            np.testing.assert_array_equal(p, p2)
            bank = grouped(g, g["P5"])
            np.testing.assert_allclose(bank["prior"] @ bank["member"], 1, atol=1e-6)
            np.testing.assert_array_equal(
                np.sort(g["edges"][g["P5"], 2]), np.sort(g["edges"][g["R5_0"], 2])
            )
            self.assertEqual(len(g["P5"]), 36)

    def test_repeated_scans(self):
        y = np.arange(30) % 3
        im = np.arange(30)[:, None]
        im[0] = im[3]
        val = []
        for _, o, n in split(y, im):
            self.assertFalse(np.intersect1d(im[o[:n]], im[o[n:]]).size)
            val.extend(o[n:])
        np.testing.assert_array_equal(sorted(val), np.arange(30))

    def test_mri(self):
        x = crop(np.ones((64, 70, 66)))
        with torch.no_grad():
            self.assertEqual(
                tuple(encoder()(torch.tensor(x)[None, None]).shape), (1, 64)
            )

    def test_graph_files(self):
        from tracekg.prepare import config

        with tempfile.TemporaryDirectory() as t:
            root = Path(t)
            rows = [("z", "r", n) for n in config("AIBL")["anchors"]]
            pd.DataFrame(rows, columns=["x_name", "relation", "y_name"]).to_csv(
                root / "kg.csv", index=False
            )
            index(root)
            fit_graph(root, 2, "cpu")
            g = from_files("AIBL", root, root)
            self.assertEqual(len(g["P5"]), 12)

    def test_pairing(self):
        z, _ = paired(np.zeros(30, int), np.arange(30) % 3, np.random.default_rng(42))
        self.assertEqual(z["p"], 1)
        self.assertEqual(z["ties"], 30)


if __name__ == "__main__":
    unittest.main()
