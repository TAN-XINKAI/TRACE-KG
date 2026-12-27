"""Generate the bilingual study graphics from public tables and a toy forward pass."""
import argparse
import csv
from pathlib import Path

import matplotlib as mpl
mpl.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Patch
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
NAVY, BLUE, TEAL, GOLD = "#142F48", "#416BA3", "#007669", "#BC5823"
PALE, MUTED = "#E4F4F0", "#496279"
DS = ("ADNI", "AIBL", "NACC")
mpl.rcParams.update({"svg.fonttype": "path", "svg.hashsalt": "TRACEKG", "font.size": 12,
                     "axes.spines.top": False, "axes.spines.right": False,
                     "axes.spines.left": False, "axes.edgecolor": "#ACC0D0",
                     "axes.labelcolor": NAVY, "xtick.color": MUTED,
                     "ytick.color": MUTED, "text.color": NAVY})


def rows(name):
    with (ROOT / "results" / (name + ".csv")).open(encoding="utf-8-sig") as fp:
        return list(csv.DictReader(fp))


def example():
    """Two fabricated inputs, four synthetic anchors, two groups per anchor."""
    import torch
    from tracekg.models.ace import PatientReader, build

    rng = np.random.default_rng(11)
    g = dict(pool=np.arange(4), prime=rng.normal(size=(4, 128)).astype("f4"),
             sources=rng.normal(size=(8, 128)).astype("f4"), P5=np.arange(8),
             edges=np.array([[100 + j, j % 2, j // 2] for j in range(8)]))
    torch.manual_seed(11)
    net = build(PatientReader(g, "R5", 2), "R5").eval()
    h = torch.zeros(2, 2, 9)
    h[:, :, 0] = torch.tensor([[0.3, -1.3], [1.6, 1.0]])
    h[:, :, 8] = 1
    with torch.no_grad():
        tokens, _ = net(h, torch.ones(2, 2, dtype=torch.bool), h[:, :1, 0] > 0)
    norms = tokens.norm(dim=-1)
    shares = norms / norms.sum(1, keepdim=True)
    ix = net.ix.numpy()
    assert set(ix[0]) != set(ix[1])
    return h[:, :, 0].numpy(), ix, shares.numpy()


def plot(lang, out, preview, toy):
    zh = lang == "zh"
    def t(en, cn):
        return cn if zh else en

    def new(w, h, title, note):
        fig = plt.figure(figsize=(w, h), facecolor="white")
        fig.text(.023, 1 - .35/h, title, fontsize=18, weight="bold")
        fig.text(.023, 1 - .67/h, note, fontsize=12, color=MUTED)
        return fig

    def save(name):
        stem = name + ("-zh" if zh else "")
        fig.savefig(out / (stem + ".svg"), metadata={"Date": None})
        svg = out / (stem + ".svg")
        clean = "\n".join(line.rstrip() for line in svg.read_text("utf-8").splitlines())
        svg.write_text(clean + "\n", encoding="utf-8", newline="\n")
        if preview:
            fig.savefig(preview / (stem + ".png"), dpi=110)
        plt.close(fig)

    c = rows("study_cohorts")
    fig = new(12, 3.25, t("Cohort composition", "三个队列的类别构成"),
              t("Each bar represents one cohort. Labels show record counts.",
                "每行按队列总数归一化，色块内为实际记录数。"))
    ax = fig.add_axes([.145, .18, .82, .55])
    for i, row in enumerate(c):
        ax.text(-.145, i-.025, row["ds"], weight="bold", fontsize=14)
        ax.text(-.145, i+.29, f'n = {int(row["total"]):,}', color=MUTED, fontsize=11)
        left = 0
        for k, col in zip(("nc", "mci", "third"), (BLUE, TEAL, GOLD)):
            n = int(row[k])
            frac = n/int(row["total"])
            ax.barh(i, frac, .72, left=left, color=col, edgecolor="white")
            ax.text(left+frac/2, i, f"{n:,}", ha="center", va="center",
                    color="white", weight="bold", fontsize=14)
            left += frac
    ax.set(xlim=(0, 1), ylim=(2.5, -.5))
    ax.axis("off")
    fig.legend([Patch(color=x) for x in (BLUE, TEAL, GOLD)],
               [t("Normal cognition", "认知正常"), t("Mild cognitive impairment", "轻度认知障碍"),
                t("AD (ADNI, AIBL) / dementia (NACC)", "阿尔茨海默病（ADNI、AIBL）或痴呆（NACC）")],
               ncol=3, loc="lower center", frameon=False, handlelength=1)
    save("cohorts")

    data = {(r["ds"], r["arm"]): r for r in rows("study_results") if r["split"] == "cv"}
    fig = new(12, 4.2, t("How much of each neighborhood is retained?", "局部入边预算与分类表现"),
              t("Nominal edge budget per anchor  •  Five retrieved groups at every budget  •  Mean score (%)",
                "横轴为每个实体的入边预算，各预算均读取五组知识。纵轴为三个种子的平均得分（%）。"))
    for j, ds in enumerate(DS):
        ax = fig.add_axes([.055+.327*j, .13, .255, .57])
        ax.axvspan(.73, 1.27, color=PALE)
        for k, label, color, marker in (("acc", t("Accuracy", "准确率"), TEAL, "o"),
                                        ("mf", t("Macro F1", "宏平均 F1"), BLUE, "s")):
            y = [float(data[ds, a][k]) for a in ("T1", "T5", "T10", "T25", "Full")]
            ax.plot(y, marker=marker, color=color, lw=2.2, label=label)
            ax.annotate(f"{y[1]:.2f}", (1, y[1]), xytext=(0, 10 if k=="acc" else -18),
                        textcoords="offset points", color=color, ha="center", weight="bold")
        ax.margins(y=.25, x=.08)
        ax.set_title(ds, weight="bold", fontsize=14)
        ax.set_xticks(range(5), ["1%", "5%", "10%", "25%", "100%"])
        ax.yaxis.set_major_locator(mpl.ticker.MaxNLocator(5))
        ax.grid(axis="y", color="#DBE5ED")
        ax.set_axisbelow(True)
        ax.tick_params(length=0, pad=6)
    fig.legend(*ax.get_legend_handles_labels(), loc="upper right", ncol=2, frameon=False)
    save("budget")

    vals, idx, frac = toy
    fig = new(12, 4.45, t("One shared bank, two different selections", "共享知识库可以产生不同的五组选择"),
              t("Illustrative example  •  Synthetic fields and embeddings  •  Untrained reader  •  Color marks selected groups",
                "示意实验使用合成字段、虚构实体和未训练的读取器。着色小圆点表示入选的关系组。"))
    ax = fig.add_axes([.02, .01, .96, .78], xlim=(0, 115), ylim=(0, 34))
    ax.axis("off")
    for x, label in [(0,t("Synthetic inputs", "合成输入")), (26,t("Same eight groups", "相同的八个候选组")),
                     (65,t("Top five · share within selection", "前五组及其归一化权重"))]:
        ax.text(x, 31, label, color=MUTED, weight="bold")
    ax.axhline(15.5, color="#DFE7EC", lw=1)
    for i, col in enumerate([TEAL, BLUE]):
        y = 23 if i==0 else 8
        ax.text(0, y+1, t("Input ", "输入 ") + str(i+1), color=col, fontsize=15, weight="bold")
        ax.text(0, y-2.5, f"x = ({vals[i,0]:.1f}, {vals[i,1]:.1f})")
        for a, letter in enumerate("ABCD"):
            x = 27+8*a
            for r in range(2):
                z = x+(-2 if r==0 else 2)
                clr = col if (2*a+r) in idx[i] else "#CBD7E1"
                ax.plot([x,z],[y+2,y-2.3], color=clr, lw=1.6)
                ax.scatter(z, y-2.3, s=165, color=clr, zorder=3)
                ax.text(z, y-5.35, letter+str(r+1), ha="center", fontsize=10)
            ax.scatter(x, y+2, s=460, color="white", edgecolor=NAVY, lw=1.5,zorder=3)
            ax.text(x,y+2,letter,ha="center",va="center",weight="bold",zorder=4)
        ax.annotate("", (61,y), (56,y), arrowprops={"arrowstyle":"->","color":MUTED,"lw":2})
        for j, (ix, weight) in enumerate(zip(idx[i], frac[i])):
            x = 69+9.85*j
            ax.text(x, y+1.8, "ABCD"[ix//2]+str(1+ix%2), ha="center", weight="bold", color=col, fontsize=15)
            ax.barh(y,8,height=1,left=x-4,color="#E6EDF2")
            ax.barh(y,8*weight,height=1,left=x-4,color=col)
            ax.text(x, y-3.4, f"{weight:.1%}", ha="center")
    save("retrieval")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--zh-font", help="Also render Chinese labels with this installed font")
    parser.add_argument("--preview", type=Path)
    args = parser.parse_args()
    toy = example()
    plot("en", ROOT/"assets", args.preview, toy)
    if args.zh_font:
        mpl.font_manager.findfont(args.zh_font, fallback_to_default=False)
        mpl.rcParams["font.family"] = args.zh_font
        plot("zh", ROOT/"assets", args.preview, toy)
