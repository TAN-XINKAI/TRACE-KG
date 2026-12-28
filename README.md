![TRACE-KG](assets/trace-kg.png)

**Task-Oriented Refinement and Adaptive Contextual Encoding of Medical Knowledge Graphs for Multimodal Cognitive Impairment Classification**

TAN XIN KAI · [English](README.md) · [简体中文](README.zh-CN.md) · [Documentation](docs/README.md) · [Quick start](#quick-start) · [Results](#main-results) · [Figure gallery](docs/GALLERY.md)

[![Reproducibility workflow](https://github.com/TAN-XINKAI/TRACE-KG/actions/workflows/smoke.yml/badge.svg?branch=main)](https://github.com/TAN-XINKAI/TRACE-KG/actions/workflows/smoke.yml)
![Python 3.12 and 3.13](https://img.shields.io/badge/Python-3.12%20%7C%203.13-315985)
![PyTorch 2.11](https://img.shields.io/badge/PyTorch-2.11-007669)

## Overview

**How much of a medical knowledge graph does one classification task need? Can two patients who trigger the same rules still retrieve different knowledge?**

TRACE-KG studies both questions in three cohorts. It combines clinical history, cognitive and functional measurements, and MRI features to classify a single visit.

1. **Task-oriented refinement (TOR)** builds a shared bank for each cohort. Full-graph vectors guide edge selection. A fresh DistMult fit on the retained edges supplies the frozen entity table for retrieval.
2. **Adaptive contextual encoding (ACE)** uses clinical statistics estimated within each training fold, patient measurements and missingness to query the external graph. The model scores entities and their relation groups, then passes five weighted vectors to the multimodal classifier.

![Offline selection, online retrieval and multimodal prediction](assets/architecture.png)

*The bank stays fixed within a cohort. Each patient's measurements determine which five groups enter the classifier.* [Equations and source code](docs/ARCHITECTURE.md)

## Key findings

| Across 4,869 records | What the comparison shows |
|---|---|
| **5.12–5.17%** of local incoming edges retained | The forward cache for relation groups shrank **32.6–36.9%**. The local entity table is counted separately. |
| **−0.45 to +0.20 pp** accuracy change | Same reader, independent DistMult fits on compact and complete task neighborhoods. |
| **59.51% / 66.23% / 76.64%** of pairs differed | For pairs with identical nonempty trigger sets, [at least one of five groups](docs/ABLATIONS.md#retrieval-audit) differed (ADNI / AIBL / NACC). |
| **+1.79 / +0.52 / +0.13 pp** accuracy change | Compared with fixed PrimeKG triggers on ADNI / AIBL / NACC. None passed the three-cohort Holm correction. |
| **+4.21 pp** MCI recall on NACC | Post hoc, vs. fixed PrimeKG triggers (Holm-adjusted *p* < 0.001). The gain was +1.10 pp vs. projection alone (*p* = 0.178, adjusted). [Class analysis](docs/RESULTS.md#class-level-analysis) |

Differences use unrounded means. One pp is one percentage point. [Storage](results/cache.csv) · [Paired tests](results/paired.csv)

## Datasets

![Class counts for ADNI, AIBL and NACC](assets/cohorts.svg)

*Each cohort has its own five-fold split and classifier. The third label is Alzheimer's disease in ADNI and AIBL, and dementia in NACC.* [Counts](results/study_cohorts.csv) · [Data access and preprocessing](docs/DATA.md)

## Knowledge refinement

The PrimeKG snapshot contains 8,100,498 directed records. The budget applies only to edges entering the cohort's candidate anchors. The candidates combine rule-mapped entities and core concepts from the DemRKG project.

![Local edge reduction and accuracy with the same reader](assets/compression.png)

*ADNI retains 433 of 8,373 incoming edges, AIBL 231 of 4,516 and NACC 686 of 13,324. Each group stores a summary of its neighbors, so storage falls more slowly than edge count.* [Budget curves](docs/ABLATIONS.md#edge-budget)

## Patient-adaptive retrieval

![Two synthetic inputs select three shared groups and two distinct groups each](assets/retrieval.svg)

*An untrained reader processes two synthetic inputs. Both select A2, B2 and D1. Their other two choices differ. Percentages are weights within the selected five.* [Generate the example](scripts/study_figures.py)

The study compares unordered pairs within each held-out fold and seed, ignoring group rank. Pairs may share records and recur across seeds. Clinical relevance requires separate evidence. [AIBL breakdown](docs/ABLATIONS.md#retrieval-audit)

## Main results

Three-class accuracy (%) shown as mean ± sample SD over three seeds. Each seed pools predictions across the five held-out folds. **Bold** marks the best mean and *italics* the next distinct mean, including ties.

| Method | ADNI | AIBL | NACC |
|---|---:|---:|---:|
| Multimodal backbone | 75.26 ± 1.04 | 87.73 ± 0.87 | 80.52 ± 0.16 |
| PrimeKG · fixed triggers | 79.14 ± 1.07 | 89.08 ± 0.40 | 80.52 ± 0.20 |
| DemRKG · fixed triggers | 79.70 ± 0.69 | 88.82 ± 1.07 | 80.54 ± 0.16 |
| Static refined graph | 79.19 ± 0.72 | 89.08 ± 0.40 | 80.41 ± 0.09 |
| GraphCare-BAT adapter (2024) | 78.58 ± 1.23 | 88.70 ± 0.98 | 80.40 ± 0.25 |
| TabICLv2 pretrained (2026) | **83.13 ± 0.27** | 89.60 ± 0.30 | **82.81 ± 0.22** |
| Context-only projection | *81.75 ± 0.46* | 89.60 ± 0.56 | *80.66 ± 0.24* |
| Adaptive DemRKG | 81.19 ± 1.47 | *89.86 ± 0.30* | 80.59 ± 0.14 |
| Full task neighborhood | 81.34 ± 0.09 | **90.05 ± 0.78** | 80.45 ± 0.37 |
| **TRACE-KG** | 80.93 ± 0.84 | 89.60 ± 0.11 | 80.64 ± 0.25 |

![Three cohort radar plots comparing six metrics and classifier parameter counts](assets/comparison.png)

*Radial axes span 40–100%. Parameter counts in millions exclude fixed graph banks and the MRI extractor. GraphCare-BAT adapts GraphCare (2024) to one visit. TabICLv2 (2026) uses pretrained weights.* [All metrics](docs/RESULTS.md)

## Ablations

Against a five-position projection of the same clinical query, the graph changed accuracy by **−0.82 / 0.00 / −0.02 pp**. The strongest evidence for refinement is better preservation of the neighborhood than equal-budget random selection. That advantage did not consistently translate to better classification.

[Controlled comparisons](docs/ABLATIONS.md) cover fixed triggers, full neighborhoods, projection without a graph, random selection, shuffled sources, cross-cohort banks and the edge budget.

## Quick start

Run from the repository root in a fresh Python environment.

**1 · Check the published totals.** Python standard library only. No GPU, downloads or patient data required.

```console
python scripts/verify_results.py
```

The last line reads `PASS | Local fits, paired contrasts, cohort totals and retrieval counts.`

**2 · Run a synthetic experiment.** Install dependencies once, then run the tests and four small CPU models on fabricated records.

```console
python -m pip install -r requirements.txt
python -m unittest discover
python -m tracekg.demo
```

Expected last line: `PASS | Synthetic data only. These scores are not study results.`

**3 · Reproduce the study with authorized inputs.** Follow [data preparation](docs/DATA.md) and [study replay](docs/REPLAY.md). Once the AIBL folds and bank exist, this CPU check trains one fold and writes private predictions to `runs/check`.

```console
python -m tracekg.train AIBL --arms T5 --seeds 11 --folds 1 --out runs/check
```

<details>
<summary>Repository map</summary>

| Path | Contents |
|---|---|
| [tracekg/](tracekg) | Data pipeline, training and evaluation |
| [tracekg/models/](tracekg/models) | [Refinement](tracekg/models/refine.py), [retrieval](tracekg/models/ace.py), [fusion](tracekg/models/backbone.py) |
| [tracekg/baselines/](tracekg/baselines) | External methods |
| [configs/](configs) | Cohort definitions |
| [results/](results) | Aggregate tables |
| [docs/](docs/README.md) · [assets/](assets) | Guides and figures |
| [scripts/](scripts) · [tests/](tests) · [CI](.github/workflows/smoke.yml) | Audits, plots and checks |

</details>

## Reproducibility and limitations

The public checks cover [aggregate results](docs/RESULTS.md) and synthetic runs. Full replay depends on controlled cohort data, aligned MRI features and the matching graph snapshot. Earlier holdouts were included in the five-fold rotations. This is an exploratory course project with no independent clinical validation. [Limitations](docs/LIMITATIONS.md) · [Change history](CHANGELOG.md)

## Future work

The context-only projection achieved accuracy close to that of the full model. For which patients does external knowledge add information beyond the clinical measurements?

We plan to build a graph of statistical associations using only training records. For example, we could estimate the association between immediate and delayed recall and link both measures to the external memory impairment entity. Such associations do not establish causality. Keeping the clinical representation intact, we would compare aligned links with shuffled links and a context-only projection to identify complementary, redundant or conflicting evidence. We would test generalization to an unseen cohort before studying incremental graph updates.

## Citation

Cite the software and record the commit used. [CITATION.cff](CITATION.cff)

```bibtex
@misc{tan_tracekg,
  author = {Tan, Xin Kai},
  title = {{TRACE-KG}: Task-Oriented Refinement and Adaptive Contextual Encoding of Medical Knowledge Graphs for Multimodal Cognitive Impairment Classification},
  howpublished = {Research software},
  url = {https://github.com/TAN-XINKAI/TRACE-KG}
}
```

## Acknowledgements

We thank the ADNI, AIBL and NACC participants and teams, and the developers of PrimeKG, DemRKG, GraphCare and TabICL. See [data providers](docs/DATA.md) and [method sources](docs/METHODS.md#sources-and-scope) for attribution and access. No blanket reuse license is asserted. Research use only.
