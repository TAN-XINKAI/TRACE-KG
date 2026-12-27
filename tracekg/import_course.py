"""Bridge from authorized, harmonized class tables. Requires a separate subject crosswalk."""

import argparse
from pathlib import Path

import pandas as pd

from .prepare import COHORTS, config

LAYOUT = {
    "ADNI": [
        ("AD.csv", "ad_nii_KG"),
        ("mci.csv", "NC_nii_KG"),
        ("normal.csv", "normal_nii_kg"),
    ],
    "AIBL": [("AD.csv", "AD"), ("MCI.csv", "MCI"), ("NC.csv", "NC")],
    "NACC": [
        ("NACC_ad.csv", "NACC_nii_ad"),
        ("NACC_mci.csv", "NACC_mci"),
        ("NACC_normal.csv", "NACC_nii_no"),
    ],
}


def convert(ds, source, out):
    fields = [f["name"] for f in config(ds)["fields"]]

    def read(file):
        return pd.read_csv(source / file, dtype=str, keep_default_na=False)

    people = read("subjects.csv").set_index("filename", verify_integrity=True)
    frames = []
    for label, (table, folder) in zip([2, 1, 0], LAYOUT[ds]):
        raw = read(table)
        rows = raw[fields].copy()
        rows["label"] = label
        rows["record"] = raw.filename
        rows["image"] = [
            str((source / folder / name).resolve()) for name in raw.filename
        ]
        rows["subject"] = people.loc[raw.filename, "subject"].to_numpy()
        frames.append(rows)
    data = pd.concat(frames, ignore_index=True)
    for key in ["subject", "record"]:
        if not data[key].is_unique or data[key].str.strip().eq("").any():
            raise ValueError(
                "Resolve repeated or ambiguous subjects and record keys before import"
            )
    out.mkdir(parents=True, exist_ok=True)
    data[["subject", "record", "label", "image", *fields]].to_csv(
        out / "clinical.csv", mode="x", index=False
    )
    print(ds, len(data), "aligned visits")


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("cohort", choices=COHORTS)
    p.add_argument("source", type=Path)
    p.add_argument("--root", type=Path, default=Path("private"))
    a = p.parse_args()
    convert(a.cohort, a.source, a.root / a.cohort)
