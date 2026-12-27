"""Create header-only CSV templates for local use. Never touches existing files."""

import argparse
import csv
import json
from pathlib import Path

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, default=Path("private/templates"))
    root = parser.parse_args().out
    root.mkdir(parents=True, exist_ok=True)
    for cohort in ["ADNI", "AIBL", "NACC"]:
        cfg = json.loads(
            (
                Path(__file__).resolve().parents[1] / "configs" / f"{cohort}.json"
            ).read_text("utf-8")
        )
        path = root / f"{cohort}.csv"
        with path.open("x", newline="", encoding="utf-8") as f:
            csv.writer(f).writerow(
                ["subject", "record", "label", "image"]
                + [v["name"] for v in cfg["fields"]]
            )
        print(path, len(cfg["fields"]), "clinical fields")
