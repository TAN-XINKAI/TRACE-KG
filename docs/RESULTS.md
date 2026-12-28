# Results with locally fitted embeddings

[Overview](../README.md) · [Controls](ABLATIONS.md) · [Protocol](REPLAY.md) · [Limitations](LIMITATIONS.md)

Each cohort uses five disjoint validation folds and seeds 11, 23 and 37. Pool the out-of-fold predictions per seed before scoring. Accuracy shows mean ± sample SD. Other scores show mean percentages. External methods keep their own representation protocols.

| Cohort | Condition | Accuracy | Macro F1 | MCI recall | MCI F1 | Macro AUROC |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ADNI | hardprime | 79.14 ± 1.07 | 77.70 | 81.15 | 81.06 | 90.85 |
| ADNI | Full | 81.34 ± 0.09 | 80.13 | 82.54 | 82.97 | 91.44 |
| ADNI | T5 | 80.93 ± 0.84 | 79.66 | 82.45 | 82.64 | 91.44 |
| ADNI | C5 | 81.75 ± 0.46 | 80.45 | 83.01 | 83.36 | 92.34 |
| ADNI | BAT | 78.58 ± 1.23 | 77.36 | 78.46 | 80.13 | 90.40 |
| ADNI | TabICLv2 | 83.13 ± 0.27 | 81.36 | 87.28 | 85.07 | 93.96 |
| AIBL | hardprime | 89.08 ± 0.40 | 81.96 | 78.29 | 70.61 | 94.78 |
| AIBL | Full | 90.05 ± 0.78 | 84.19 | 79.46 | 72.90 | 94.31 |
| AIBL | T5 | 89.60 ± 0.11 | 83.03 | 75.97 | 71.39 | 94.78 |
| AIBL | C5 | 89.60 ± 0.56 | 82.84 | 73.64 | 70.48 | 94.62 |
| AIBL | BAT | 88.70 ± 0.98 | 81.75 | 74.03 | 69.26 | 94.81 |
| AIBL | TabICLv2 | 89.60 ± 0.30 | 83.30 | 79.84 | 71.90 | 96.43 |
| NACC | hardprime | 80.52 ± 0.20 | 75.91 | 53.17 | 57.28 | 92.05 |
| NACC | Full | 80.45 ± 0.37 | 76.25 | 56.88 | 58.77 | 91.83 |
| NACC | T5 | 80.64 ± 0.25 | 76.51 | 57.38 | 59.26 | 91.84 |
| NACC | C5 | 80.66 ± 0.24 | 76.42 | 56.28 | 58.79 | 91.96 |
| NACC | BAT | 80.40 ± 0.25 | 75.41 | 49.64 | 55.50 | 91.97 |
| NACC | TabICLv2 | 82.81 ± 0.22 | 78.92 | 60.71 | 63.38 | 94.05 |

The T5 gains over hardprime were +1.79, +0.52 and +0.13 percentage points. Holm-adjusted p values were 0.1722, 0.6532 and 0.7062. Of six external comparisons, only NACC favored TabICLv2 significantly after correction. The two methods tied on AIBL accuracy.

## Class-level analysis

Changes in correct predictions relative to PrimeKG triggers across three seeds:

| Cohort | Normal | MCI | AD or dementia | Net |
| --- | ---: | ---: | ---: | ---: |
| ADNI | +12 | +14 | +9 | +35 |
| AIBL | +2 | −6 | +12 | +8 |
| NACC | −94 | +111 | −3 | +14 |

MCI F1 rose in all three cohorts. AIBL MCI recall fell from 78.29% to 75.97%. The 14 net additional correct decisions in NACC are over 11,103 predictions of 3,701 records.

### NACC recall under different controls

Among 879 MCI records, TRACE-KG reached **57.38% recall**. We compared the same participants across methods and kept each participant’s three predictions together. This class-level analysis was post hoc.

| Comparator | MCI recall | TRACE-KG minus comparator (pp) | 95% interval (pp) | Holm-adjusted *p* |
| --- | ---: | ---: | ---: | ---: |
| Fixed triggers on PrimeKG | 53.17% | +4.21 | [+2.58, +5.95] | < 0.001 |
| Fixed triggers on the same refined graph | 52.10% | +5.27 | [+3.64, +6.94] | < 0.001 |
| ACE on the complete task neighborhood | 56.88% | +0.49 | [-0.61, +1.59] | 1.000 |
| Clinical query projected without a graph | 56.28% | +1.10 | [+0.00, +2.20] | 0.178 |

The same-graph comparison changes the clinical encoder, candidate scope and reader together. With the clinical query held constant, evidence for an independent graph benefit remains inconclusive. Against the PrimeKG trigger baseline, normal-class recall fell from 91.61% to 90.12% and MCI precision fell from 62.12% to 61.35%.

Intervals are marginal bootstrap intervals. Each trigger control and the projection control used a separate three-cohort correction. The complete-neighborhood test shares six comparisons with the random control. See the [protocol](REPLAY.md) and [paired results](../results/paired.csv).

## Evidence

[All scores](../results/main.csv) · [Seeds](../results/seeds.csv) · [Folds](../results/folds.csv) · [Paired tests and interval estimates](../results/paired.csv) · [Class counts](../results/class_net.csv)

Unchanged predictors reuse aligned out-of-fold predictions. The [legacy tables](../results/legacy) cover earlier frozen-vector diagnostics. Their T5 corresponds to the current Frozen arm.
