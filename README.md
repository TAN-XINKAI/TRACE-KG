<p align="center"><img src="assets/trace-kg.png" alt="TRACE-KG. A compact graph for each task. A different reading for each patient." width="100%"></p>

<h2 align="center">Task-Oriented Refinement and Adaptive Contextual Encoding of Medical Knowledge Graphs for Multimodal Cognitive Impairment Classification</h2>

<p align="center"><strong>TAN XIN KAI</strong> · Knowledge Graphs and Cognitive Intelligence · V25</p>
<p align="center"><a href="README.zh-CN.md">中文</a> · <a href="#quick-start">Quick start</a> · <a href="docs/DATA.md">Data access</a> · <a href="docs/METHODS.md">Reproduction</a> · <a href="docs/GALLERY.md">Paper figures</a> · <a href="results/main.csv">Results</a></p>

How much of a medical graph does a classifier need to read? TRACE-KG selects a small, shared neighborhood for each cohort. A single query built from the patient's measurements then weights entities and relation groups. Two patients who satisfy identical threshold rules can retrieve different evidence.

![Offline graph refinement, patient-specific retrieval and multimodal fusion](assets/architecture.png)

**Offline.** Begin with the DemRKG project's medical entities. Select incoming PrimeKG edges to preserve the direction of the neighborhood mean and the distribution of relation types. Cache one vector per entity–relation group.

**Online.** Combine values, missingness and training-fold evidence into one query. Rank entities and then relation groups within each entity. Pass the five highest-weighted groups to a classifier that also reads medical history, structured assessments and MRI features. The diagram is schematic. Retrieval weights are internal model signals.

## What changes when the graph gets smaller?

![Task-neighborhood edge counts and accuracy with the reader held fixed](assets/compression.png)

The denominator is **all incoming edges to the cohort's candidate entities**. The 8,100,498 directed records in the source snapshot were used upstream for embedding training. About 95% fewer local edges does not imply a 95% reduction in pretraining time, memory or latency. With the same reader, the largest observed absolute accuracy difference was 0.61 percentage points. Formal equivalence was not tested.

## How does the classifier compare?

Five-fold out-of-fold accuracy (%), averaged over seeds 11, 23 and 37. Each cohort has a separate classifier. The third category is Alzheimer's disease in ADNI and AIBL and dementia in NACC.

| Method | Knowledge source | ADNI | AIBL | NACC |
|:--|:--|--:|--:|--:|
| Multimodal backbone | None | 75.26 | 87.73 | 80.52 |
| Fixed triggers | PrimeKG | 79.14 | 89.08 | 80.52 |
| Fixed triggers | DemRKG | 79.70 | 88.82 | 80.54 |
| Fixed triggers | Static refined graph | 79.40 | 89.15 | 80.46 |
| GraphCare-BAT adapter (2024) | Refined graph | 78.58 | 88.70 | 80.40 |
| TabICLv2 (2026) | Pretrained tabular model | **83.13** | 89.60 | **82.81** |
| Context-only projection | No external graph | 81.75 | 89.60 | 80.66 |
| Adaptive reader | DemRKG | 81.60 | 89.73 | 80.55 |
| Adaptive reader | Full task neighborhood | 81.75 | 90.18 | 80.55 |
| **TRACE-KG** | **Refined graph** | 81.13 | **90.31** | 80.55 |

**One useful distinction.** Relative to fixed triggers with PrimeKG, MCI recall increased by 1.67, 2.33 and 4.06 points. The NACC accuracy difference was only +0.04 points. The context-only projection remains competitive. These comparisons do not establish a consistent independent gain from medical edges.

![Accuracy, macro F1, three class recalls, macro AUROC and parameter counts](assets/comparison.png)

Radar axes run from 40 to 100%. Counts are model parameters in millions, in legend order. They exclude the external graph bank and the standalone MRI extractor. TabICLv2 uses pretrained parameters. GraphCare-BAT was adapted to a single visit. See [scores](results/main.csv), [paired comparisons](results/paired.csv) and [protocol](docs/METHODS.md).

## Quick start

**Check the reported aggregates.** Python alone is sufficient. Run all commands from the repository root.

```console
python scripts/verify_results.py
```

**Run a CPU example.** Use a fresh Python 3.13 environment. Install the CPU build of PyTorch first if desired. The synthetic demo generates 45 fictional records and an artificial graph, runs four methods across five folds for one epoch, checks the model size and removes temporary files. No credentials or clinical downloads are needed.

```console
python -m pip install -r requirements.txt
python -m unittest discover
python -m tracekg.demo
```

**Reproduce the study with approved data.** Start with [official access and preprocessing](docs/DATA.md), then follow [training and evaluation](docs/METHODS.md). Generate blank input headers with `python scripts/templates.py`. Raw cohort downloads require visit selection and mapping to the course definitions. They do not ship with the same aligned subjects, scans or graph checkpoint.

## Code map

| Component | Entry points |
|:--|:--|
| Data and input contracts | [Configuration](configs) · [Field dictionary](docs/FIELDS.md) · [Import](tracekg/import_course.py) · [MRI](tracekg/mri.py) · [Folds](tracekg/prepare.py) |
| Common classifier | [Multimodal backbone](tracekg/models/backbone.py) · [Training](tracekg/train.py) · [Evaluation](tracekg/evaluate.py) |
| Fixed-trigger baseline | [Clinical rules](tracekg/models/rules.py) · [Original reader](tracekg/models/original.py) |
| TRACE-KG | [DistMult](tracekg/distmult.py) · [Graph import](tracekg/graph.py) · [Refinement](tracekg/models/refine.py) · [Context](tracekg/features.py) · [Reader](tracekg/models/ace.py) |
| External comparisons | [GraphCare-BAT adapter](tracekg/baselines/bat.py) · [TabICLv2](tracekg/baselines/tabicl_v2.py) |
| Evidence | [Tables](results) · [Verification](scripts/verify_results.py) · [Tests](tests) · [Figure source](scripts/figures.py) |

## Evidence and scope

[Study protocol](docs/REPLAY.md) · [24 accuracy contrasts](results/verified_contrasts.csv) · [9 post hoc MCI contrasts](results/mci_exploratory.csv) · [Cache accounting](results/cache.csv)

The 95% reduction applies to **incoming edges at task anchors**. Forward group storage fell by 32.6–36.9%. The three accuracy comparisons against the PrimeKG trigger baseline did not reach 0.05 after Holm adjustment. The MCI analysis was chosen after inspecting results. These are within-cohort comparisons, not independent clinical validation.

## Provenance and use

Course research implementation. This repository contains aggregate study results, synthetic examples and code. No individual records, scan files, predictions, graph embeddings or external model weights are distributed. Keep `private/` and `runs/` local. This project has not been validated for clinical decisions.

See [data access and attribution](docs/DATA.md) and [sources and scope](docs/METHODS.md#sources-and-scope). Third-party data, models and code remain subject to their original terms. No blanket redistribution license is asserted here.
