"""Local embedding tests use synthetic triples only."""
import unittest
import numpy as np
from tracekg.train import seed_graph


class TestLocalBank(unittest.TestCase):
    def test_full_vectors_do_not_initialize_local_training(self):
        raw = dict(
            pool=np.array([0, 1]),
            edges=np.array([[2, 1, 0], [3, 2, 0], [4, 3, 1], [4, 2, 0], [1, 5, 9]]),
            P5=np.arange(4),
            prime=np.ones((2, 128)),
            sources=np.ones((5, 128)),
        )
        a = seed_graph(raw, "T5", 11)
        b = seed_graph(dict(raw, prime=-raw["prime"], sources=-raw["sources"]), "T5", 11)
        c = seed_graph(raw, "T5", 23)
        for name, x in a.items():
            np.testing.assert_array_equal(x, b[name])
        np.testing.assert_array_equal(a["edges"], raw["edges"][:4])
        np.testing.assert_allclose(np.linalg.norm(a["prime"], axis=1), np.sqrt(128), rtol=1e-6)
        self.assertFalse(np.allclose(a["prime"], c["prime"]))
        self.assertIs(seed_graph(raw, "Frozen", 11), raw)
        self.assertIs(seed_graph(raw, "hardprime", 11), raw)
