"""Rebuild the English repository graphics. Only aggregate CSV files are read."""

from pathlib import Path

import matplotlib as mpl
import numpy as np
import pandas as pd

mpl.use("Agg")
from matplotlib import pyplot as plt
from matplotlib.patches import Circle, FancyArrowPatch, FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]
ASSETS = ROOT / "assets"
ASSETS.mkdir(exist_ok=True)
DATA = ROOT / "results"
cohorts = ["ADNI", "AIBL", "NACC"]
bank = pd.read_csv(DATA / "study_banks.csv").set_index(["ds", "arm"])
scores = pd.read_csv(DATA / "main.csv").set_index(["ds", "arm"])
mpl.rcParams.update(
    {"font.family": "DejaVu Sans", "svg.fonttype": "none", "svg.hashsalt": "tracekg"}
)
ink = "#102843"
muted = "#47627d"
navy = "#0b2036"
teal = "#007c70"
mint = "#64e5cf"
gold = "#ffc66a"
blue = "#315fb1"
orange = "#bf5418"


def page(h, bg="white"):
    global ax, fig
    fig = plt.figure(figsize=(12, h / 100), facecolor=bg)
    ax = fig.add_axes([0, 0, 1, 1], xlim=(0, 1200), ylim=(h, 0))
    ax.axis("off")


def label(x, y, s, n=16, c=ink, b=False, a="left", **kw):
    return ax.text(
        x,
        y,
        s,
        fontsize=n * 0.72,
        color=c,
        ha=a,
        va="center",
        weight="bold" if b else "regular",
        **kw,
    )


def box(x, y, w, h, bg, edge="none", r=10):
    ax.add_patch(
        FancyBboxPatch(
            (x, y),
            w,
            h,
            boxstyle=f"round,pad=0,rounding_size={r}",
            linewidth=0.8,
            facecolor=bg,
            edgecolor=edge,
        )
    )


def line(x, y, u, v, c="#c8d7e6", lw=1):
    ax.plot([x, u], [y, v], c=c, lw=lw, solid_capstyle="round")


def arrow(x, y, u, v, c=muted, lw=1.5):
    ax.add_patch(
        FancyArrowPatch(
            (x, y), (u, v), arrowstyle="-|>", color=c, lw=lw, mutation_scale=14
        )
    )


def save(name):
    fig.savefig(ASSETS / (name + ".png"), dpi=180)
    svg = ASSETS / (name + ".svg")
    fig.savefig(svg, metadata={"Date": None})
    lines = svg.read_text(encoding="utf8").splitlines()
    svg.write_text("".join(line.rstrip() + "\n" for line in lines), encoding="utf8", newline="\n")
    plt.close(fig)


def cloud(x, y, w, h, n, dark=False, offset=1):
    rng = np.random.default_rng(12 + offset)
    a = np.arange(n) * 2.39996
    rad = np.sqrt((np.arange(n) + 0.2) / n)
    p = np.c_[rad * np.cos(a), rad * np.sin(a)] + rng.normal(0, 0.038, (n, 2))
    p = p * [w, h] + [x, y]
    dist = np.linalg.norm(p[:, None] - p[None], axis=2)
    links = set()
    for j, row in enumerate(dist):
        for i in row.argsort()[1 : rng.integers(3, 6)]:
            links.add(tuple(sorted((i, j))))
    for i, j in links:
        ax.plot(
            *p[[i, j]].T,
            color=("#48859a" if n > 22 else "#72c9cd") if dark else "#a7bfce",
            lw=0.75 if n > 22 else 1.15,
            zorder=1.1,
        )
    for i, (u, v) in enumerate(p):
        color = (
            [mint, "#77a6f2", gold, "#e6ffff"]
            if dark
            else [teal, blue, "#ef9641", "#88c8bc"]
        )[rng.choice(4, p=[0.41, 0.31, 0.15, 0.13])]
        ax.add_patch(
            Circle(
                (u, v),
                rng.uniform(2.8, 5.4) if n > 22 else rng.uniform(5.3, 8.6),
                fc=color,
                ec=navy if dark else "white",
                lw=0.75,
                zorder=2,
            )
        )


def hero():
    page(332, navy)
    for j in range(4):
        box(47 + j * 8, 36 - j * 2, 4, 12 + j * 2, mint if j != 3 else gold, r=1)
    label(
        90,
        41,
        "MULTIMODAL LEARNING    /    MEDICAL KNOWLEDGE GRAPHS",
        13,
        "#b8d3eb",
        True,
    )
    label(43, 108, "TRACE-KG", 68, "white", True)
    label(47, 170, "A compact graph for each task.", 26, mint, True)
    label(47, 206, "A different reading for each patient.", 26, "white", True)
    line(48, 248, 559, 248, "#305368")
    for x, value, tag in [
        (48, "4,869", "records"),
        (206, "3", "cohorts"),
        (329, "≈95%", "fewer local edges"),
    ]:
        label(x, 285, value, 22, "white", True)
        label(x + {"4,869": 82, "3": 24, "≈95%": 83}[value], 286, tag, 16, "#bbd6e9")
    cloud(767, 150, 145, 115, 95, True)
    arrow(923, 150, 981, 150, gold, 2)
    cloud(1071, 150, 74, 77, 13, True, 3)
    label(767, 283, "Task neighborhood", 16, "#c1d9f0", True, "center")
    label(1071, 283, "Refined graph", 16, mint, True, "center")
    save("trace-kg")


def method():
    page(438)
    for i, (x, c, bg, title) in enumerate(
        [
            (10, blue, "#eef5ff", "Refine the graph"),
            (408, teal, "#e9f7f4", "Personalize retrieval"),
            (806, orange, "#fff4e7", "Fuse modalities"),
        ]
    ):
        box(x, 8, 384, 416, "white", "#ccd9e4", 12)
        box(x + 1, 9, 382, 60, bg, r=11)
        label(x + 22, 39, f"0{i + 1}", 16, c, True)
        label(x + 65, 39, title, 22, ink, True)
    cloud(106, 158, 74, 65, 51)
    arrow(188, 157, 235, 157, blue)
    cloud(300, 158, 59, 51, 11, False, 2)
    label(107, 242, "PrimeKG", 16, blue, True, "center")
    label(298, 242, "Retained edges", 16, teal, True, "center")
    label(32, 285, "Preserve neighborhood direction", 17)
    label(32, 310, "and relation-type frequencies.", 17)
    box(32, 344, 340, 56, "#eef5ff")
    label(202, 372, "Fit local DistMult from scratch", 18, blue, True, "center")
    arrow(375, 372, 429, 372, blue)
    box(431, 92, 338, 52, "#ecf7f5")
    label(600, 118, "Measurements + missingness", 17, teal, True, "center")
    arrow(600, 146, 600, 173, teal)
    label(600, 191, "One context query", 19, ink, True, "center")
    arrow(600, 209, 600, 236, teal)
    label(600, 254, "Entity + within-entity attention", 17, teal, True, "center")
    for x, s, c, w in [
        (436, "A", blue, [0.83, 0.29, 0.57, 0.38, 0.61]),
        (611, "B", orange, [0.31, 0.92, 0.38, 0.71, 0.18]),
    ]:
        label(x, 302, s, 17, c, True)
        for j, p in enumerate(w):
            box(x + 25 + j * 24, 280, 18, 44, "#e8eff5", r=2)
            box(x + 25 + j * 24, 324 - 44 * p, 18, 44 * p, c, r=2)
    box(431, 344, 338, 56, "#e9f7f4")
    label(600, 372, "Top 5 groups   ×   128 features", 17, teal, True, "center")
    arrow(771, 372, 826, 372, teal)
    box(828, 344, 340, 56, "#fff4e7")
    label(998, 372, "Knowledge cross-attention", 18, orange, True, "center")
    arrow(998, 343, 998, 315, orange)
    for j, s in enumerate(["History", "Tests", "MRI"]):
        box(829 + 116 * j, 257, 106, 54, "#f2f6f9")
        label(882 + 116 * j, 284, s, 17, ink, True, "center")
    arrow(998, 254, 998, 225, orange)
    label(998, 205, "Multimodal classifier", 19, ink, True, "center")
    arrow(998, 187, 998, 158, orange)
    for j, (s, c) in enumerate([("NC", blue), ("MCI", teal), ("AD / Dem.", orange)]):
        label(876 + 117 * j, 120, s, 17, c, True, "center")
    save("architecture")


def radar():
    page(438)
    models = [
        ("BAT", "GraphCare-BAT adapter", blue, "--", "s"),
        ("TabICLv2", "TabICLv2", orange, ":", "^"),
        ("T5", "TRACE-KG", teal, "-", "o"),
    ]
    for x, (_, title, c, ls, m) in zip([222, 556, 787], models):
        ax.plot([x, x + 40], [26, 26], color=c, lw=2, ls=ls)
        ax.plot(x + 20, 26, m, color=c, ms=5)
        label(x + 51, 26, title, 17, c, True)
    for j, ds in enumerate(cohorts):
        x = 200 + 400 * j
        y = 214
        if j:
            line(x - 200, 60, x - 200, 418, "#dce6ec")
        label(x, 68, ds, 21, ink, True, "center")
        angles = np.arange(6) * np.pi / 3
        pos = np.c_[np.sin(angles), -np.cos(angles)]
        names = [
            "Accuracy",
            "Macro F1",
            "NC recall",
            "MCI recall",
            "AD recall" if j != 2 else "Dem. recall",
            "AUROC",
        ]
        for r in [100, 80, 60, 40]:
            q = pos * ((r - 40) * 1.58) + [x, y]
            ax.fill(
                *q.T, fc="#f4f8fb" if r in [100, 60] else "white", ec="#cad9e6", lw=0.85
            )
            label(x + 5, y - (r - 40) * 1.58 + 6, str(r), 11, muted)
        for i, v in enumerate(pos):
            u, w = v * 95 + [x, y]
            line(x, y, u, w, "#d3e0eb", 0.8)
            label(
                *(v * 116 + [x, y]),
                names[i],
                15,
                ink,
                False,
                "center" if i % 3 == 0 else ("left" if i < 3 else "right"),
            )
        for key, _, c, ls, m in models:
            a = scores.loc[ds, key]
            values = a[["acc", "mf", "nc", "mci", "third", "auc"]].values.astype(float)
            q = pos * ((values - 40) * 1.58)[:, None] + [x, y]
            ax.fill(*q.T, color=c, alpha=0.055)
            ax.plot(
                *q[[0, 1, 2, 3, 4, 5, 0]].T,
                color=c,
                ls=ls,
                marker=m,
                lw=1.65,
                ms=4,
                mfc="white" if key != "T5" else c,
                mew=1.1,
            )
        box(x - 180, 357, 360, 61, "#f2f6f9")
        label(x, 372, "Model parameters (millions)", 13, muted, False, "center")
        for k, (key, _, c, ls, m) in enumerate(models):
            label(
                x - 111 + k * 111,
                398,
                f"{scores.loc[ds, key].params / 1e6:.3f}",
                18,
                c,
                True,
                "center",
            )
    save("comparison")


def compression():
    page(290)
    label(23, 34, "Task graph size", 20, ink, True)
    label(627, 34, "Accuracy with the same reader (%)", 20, ink, True)
    for x, title in [
        (24, "Cohort"),
        (150, "Incoming edges"),
        (365, "Kept"),
        (465, "Removed"),
        (628, "Full"),
        (741, "Refined"),
        (883, "Change (percentage points)"),
    ]:
        label(x, 76, title, 15, muted, True)
    line(23, 95, 1178, 95)
    line(598, 58, 598, 264)
    for i, ds in enumerate(cohorts):
        row = bank.loc[ds, "T5"]
        old = scores.loc[ds, "Full"].acc
        new = scores.loc[ds, "T5"].acc
        diff = new - old
        y = 126 + 55 * i
        label(24, y, ds, 18, ink, True)
        w = 190 * row.total / bank.xs("T5", level="arm").total.max()
        box(150, y - 9, w, 18, "#d5e4f5", r=2)
        box(150, y - 9, w * row.pct / 100, 18, teal, r=1)
        label(171, y, f"{row.total:,.0f}", 14, ink, True)
        label(365, y, f"{row.retained:,.0f}", 17, teal, True)
        label(466, y, f"{100 - row.pct:.2f}%", 17, ink)
        label(628, y, f"{old:.2f}", 17, muted)
        label(741, y, f"{new:.2f}", 17, teal, True)
        color = teal if diff > 0 else orange
        line(1025, y - 18, 1025, y + 18, muted, 0.75)
        end = 1025 + diff * 155
        line(1025, y, end, y, color, 2.5)
        ax.plot(end, y, "o", color=color, ms=6)
        label(
            end + (12 if diff > 0 else -12),
            y,
            f"{diff:+.2f}",
            16,
            color,
            True,
            "left" if diff > 0 else "right",
        )
    line(23, 269, 1178, 269)
    save("compression")


if __name__ == "__main__":
    hero()
    method()
    radar()
    compression()
