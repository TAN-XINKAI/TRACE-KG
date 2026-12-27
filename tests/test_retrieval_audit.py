import unittest
import numpy as np
from scripts.retrieval_audit import pair_counts


class AuditTests(unittest.TestCase):
    def test_shared_owners_and_reordered_groups(self):
        hits = np.array([[1], [1], [1], [0], [0]])
        groups = np.array([[0, 2], [2, 0], [1, 2], [0, 1], [2, 1]])
        np.testing.assert_equal(pair_counts(hits, groups, np.array([0, 0, 1])), [3, 0, 2])
        np.testing.assert_equal(pair_counts(hits, groups, np.arange(3)), [3, 2, 2])
