import unittest
import numpy as np
from tracekg.personal import compare
from tracekg.metrics import paired, holm
from tracekg.controls import draw, permutation


class Controls(unittest.TestCase):
    def test_ties_order_and_empty(self):
        self.assertEqual(
            compare(
                [[1], [1], [1], [0], [0]], [[1, 2], [2, 1], [3, 1], [1, 2], [2, 3]]
            ),
            (3, 2),
        )

    def test_single_class(self):
        result, _ = paired(
            np.array([1, 1, 1]), np.ones(3, int), np.random.default_rng(5)
        )
        self.assertAlmostEqual(result["p"], 0.25)
        self.assertEqual(result["wins"], 3)

    def test_holm(self):
        rows = [dict(p=x) for x in [0.04, 0.03, 0.001]]
        holm(rows)
        np.testing.assert_allclose([r["p_holm"] for r in rows], [0.06, 0.06, 0.003])

    def test_graph(self):
        pool = np.array([0, 1])
        e = np.array([[0, 8, 1], [1, 8, 0], [2, 8, 0], [3, 8, 1]])
        p = np.arange(4)
        np.testing.assert_array_equal(np.sort(draw(pool, e, p, 1)), p)
        order = permutation(dict(P5=p, edges=e, pool=pool), 42630)
        np.testing.assert_array_equal(np.sort(order), p)
        self.assertTrue(np.all(e[order, 2] != e[:, 2]))
