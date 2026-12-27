import importlib.util
import tempfile
import unittest
from pathlib import Path

import numpy as np
import pandas as pd

from tracekg.import_course import LAYOUT, convert
from tracekg.mri import extract
from tracekg.prepare import config, decode, standardized


class DataTests(unittest.TestCase):
    def test_class_import(self):
        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            names = ["sample1.nii", "sample2.nii", "sample3.nii"]
            pd.DataFrame(dict(filename=names, subject=["a", "b", "c"])).to_csv(
                root / "subjects.csv", index=False
            )
            for i, (table, _) in enumerate(LAYOUT["AIBL"]):
                row = {f["name"]: 1 for f in config("AIBL")["fields"]}
                pd.DataFrame(
                    [{**row, "filename": names[i], "diagnosis": "exclude"}]
                ).to_csv(root / table, index=False)
            convert("AIBL", root, root / "out")
            df = pd.read_csv(root / "out" / "clinical.csv")
            self.assertEqual(df.label.tolist(), [2, 1, 0])
            self.assertNotIn("diagnosis", df)
            self.assertEqual(df.record.tolist(), names)
            self.assertEqual(df.subject.tolist(), ["a", "b", "c"])

    def test_observation_mask_and_training_only_scaling(self):
        spec = config("AIBL")
        frame = pd.DataFrame({f["name"]: ["1", "2", "3", "4"] for f in spec["fields"]})
        frame["age"] = ["65", "75", "-1", "9999"]
        frame["gender"] = ["female", "male", "", "NA"]
        vals, o = decode(frame, spec)
        self.assertEqual(o[:, 1].tolist(), [True, True, False, False])
        self.assertEqual(vals.gender[:2].tolist(), [0.0, 1.0])
        z = standardized(vals.to_numpy(), [f["type"] for f in spec["fields"]], 3)
        self.assertAlmostEqual(float(z[2, 0]), 0)
        self.assertAlmostEqual(float(z[:3, 0].std()), 1, places=5)

    @unittest.skipUnless(
        importlib.util.find_spec("nibabel"), "optional NIfTI dependency"
    )
    def test_artificial_nifti(self):
        import nibabel as nib

        with tempfile.TemporaryDirectory() as folder:
            root = Path(folder)
            nib.save(
                nib.Nifti1Image(np.ones((65, 66, 67), dtype="f4"), np.eye(4)),
                root / "test.nii",
            )
            pd.DataFrame([{"record": "fake", "image": "test.nii"}]).to_csv(
                root / "clinical.csv", index=False
            )
            extract(root, "cpu", 1)
            with np.load(root / "mri.npz") as arr:
                self.assertEqual(arr["features"].shape, (1, 64))
                self.assertTrue(np.isfinite(arr["features"]).all())
                self.assertEqual(arr["record"].tolist(), ["fake"])
