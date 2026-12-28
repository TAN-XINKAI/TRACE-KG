"""Opt-in, aggregate-only audit on authorized local folds. Never export individual rows."""
import argparse
from pathlib import Path
import numpy as np
from tracekg.models.refine import grouped
from tracekg.personal import compare
from tracekg.train import fit, graph_for, seed_graph, COHORTS

SEEDS = (11, 23, 37)


def pair_counts(hits, picks, owners):
    """Compare sets of groups and deduplicated owners within nonempty trigger masks."""
    total, group_diff = compare(hits, picks)
    _, entity_diff = compare(hits, [set(row) for row in owners[picks]])
    return np.array([total, entity_diff, group_diff])


def coverage(root, ds):
    raw = graph_for(root, ds, "T5")
    banks = {s: seed_graph(raw, "T5", s) for s in (11, 23, 37)}
    g = banks[11]
    owner = grouped(g, g["P5"])["member"].argmax(1)
    counts = np.zeros(3, dtype=int)
    all_hits, selected = [], set()
    for fold in range(1, 6):
        with np.load(root / ds / f"fold{fold}.npz") as z:
            data = dict(z)
        hits = data["hard"][int(data["n"]):]
        all_hits.append(hits)
        for seed in SEEDS:
            batches = []
            fit(ds, "T5", banks[seed], data, seed, collect=batches)
            picks = np.vstack(batches)
            counts += pair_counts(hits, picks, owner)
            selected.update(owner[picks].ravel())
    h = np.vstack(all_hits)
    print("cohort,n,empty,mapped,triggered,candidate,selected,pairs,entity_diffs,group_diffs")
    print(ds, len(h), (~h.any(1)).sum(), h.shape[1], h.any(0).sum(),
          len(g["pool"]), len(selected), *counts, sep=",")


def strata(root, folder):
    print("cohort,model,trigger,n,correct11,correct23,correct37,total,mean,sd")
    for arm in ("hardprime", "T5", "C5"):
        counts = np.zeros((2, 3), dtype=int)
        sizes = np.zeros(2, dtype=int)
        for fold in range(1, 6):
            with np.load(root / "AIBL" / f"fold{fold}.npz") as z:
                n = int(z["n"])
                labels, ids = z["y"][n:], z["ids"][n:]
                active = z["hard"][n:].any(1).astype(int)
            sizes += np.bincount(active, minlength=2)
            for j, seed in enumerate(SEEDS):
                with np.load(folder / f"AIBL_{arm}_{seed}_{fold}.npz") as p:
                    if not np.array_equal(p["ids"], ids) or not np.array_equal(p["y"], labels):
                        raise ValueError("Fold alignment mismatch")
                    ok = p["p"].argmax(1) == labels
                    counts[:, j] += np.bincount(active[ok], minlength=2)
        for name, size, correct in zip(("empty", "nonempty"), sizes, counts):
            acc = 100 * correct / size
            print("AIBL", arm, name, size, *correct, correct.sum(), acc.mean(),
                  acc.std(ddof=1), sep=",")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--root", type=Path, default=Path("private"))
    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--refit", choices=COHORTS, help="Fit 15 T5 models for one cohort")
    mode.add_argument("--strata", type=Path, help="Read existing AIBL prediction folder")
    args = parser.parse_args()
    if args.refit:
        coverage(args.root, args.refit)
    else:
        strata(args.root, args.strata)
