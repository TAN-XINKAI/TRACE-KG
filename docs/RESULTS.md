# Results by cohort

[Study guide](README.md) · [Experiment names](METHODS.md) · [Ablations](ABLATIONS.md) · [Raw aggregate tables](../results)

Each method uses all five folds per seed (11, 23, 37). Pool the held-out predictions within each seed before calculating metrics. The mean and sample standard deviation below describe the three accuracy values. They do not estimate uncertainty across independent studies. All scores are percentages. Parameter counts exclude external banks and the separate MRI extractor. The TabICLv2 total includes pretrained parameters. [Main data](../results/main.csv) · [Seeds](../results/seeds.csv) · [Folds](../results/folds.csv)

## Class-level analysis

Compared with fixed PrimeKG triggers, NACC has 107 more correct MCI decisions across three seeds but 92 fewer correct normal and 11 fewer correct dementia decisions. The net gain is four decisions out of 11,103. A participant contributes once per seed.

MCI recall is conditional on true MCI. MCI precision is conditional on a predicted MCI label. F1 is calculated per seed before averaging. NC and third are class recalls. The third category is AD in ADNI and AIBL, dementia in NACC.

### Exploratory MCI recall tests

Paired tests use only true MCI records. Adjusted p-values use all nine tests together. These are post hoc comparisons. [MCI statistics](../results/mci_exploratory.csv)

| Cohort | Reference | MCI n | TRACE-KG | Reference recall | Δ pp | Holm p |
|---|---|---:|---:|---:|---:|---:|
| ADNI | hardprime | 359 | 82.82 | 81.15 | +1.67 | 0.9255 |
| ADNI | C5 | 359 | 82.82 | 83.01 | -0.19 | 1 |
| ADNI | Full | 359 | 82.82 | 83.75 | -0.93 | 0.9255 |
| AIBL | hardprime | 86 | 80.62 | 78.29 | +2.33 | 0.9255 |
| AIBL | C5 | 86 | 80.62 | 73.64 | +6.98 | 0.0009766 |
| AIBL | Full | 86 | 80.62 | 80.23 | +0.39 | 1 |
| NACC | hardprime | 879 | 57.22 | 53.17 | +4.06 | 6.835e-05 |
| NACC | C5 | 879 | 57.22 | 56.28 | +0.95 | 0.8334 |
| NACC | Full | 879 | 57.22 | 55.78 | +1.44 | 0.09207 |

## ADNI

| Method | Accuracy ± SD | Macro F1 | Macro AUROC | Parameters |
|---|---:|---:|---:|---:|
| Multimodal backbone | 75.26 ± 1.04 | 74.37 | 89.20 | 245,731 |
| PrimeKG · fixed triggers | 79.14 ± 1.07 | 77.70 | 90.85 | 461,219 |
| DemRKG · fixed triggers | 79.70 ± 0.69 | 78.17 | 90.74 | 461,219 |
| Static refined graph | 79.40 ± 0.94 | 77.97 | 90.83 | 461,219 |
| GraphCare-BAT adapter (2024) | 78.58 ± 1.23 | 77.36 | 90.40 | 595,853 |
| TabICLv2 pretrained (2026) | **83.13 ± 0.27** | 81.36 | 93.96 | 27,552,258 |
| Context-only projection | *81.75 ± 0.46* | 80.45 | 92.34 | 481,156 |
| Adaptive DemRKG | 81.60 ± 0.67 | 80.27 | 91.56 | 481,156 |
| Full task neighborhood | *81.75 ± 1.07* | 80.41 | 91.59 | 481,156 |
| **TRACE-KG** | 81.13 ± 0.85 | 79.87 | 91.17 | 481,156 |

| Code | NC | MCI recall | MCI precision | MCI F1 | Third |
|---|---:|---:|---:|---:|---:|
| A | 86.63 | 71.77 | 81.37 | 76.26 | 70.74 |
| hardprime | 82.92 | 81.15 | 81.01 | 81.06 | 68.96 |
| harddem | 83.33 | 82.27 | 81.17 | 81.69 | 68.19 |
| static | 83.13 | 81.43 | 81.21 | 81.30 | 69.21 |
| BAT | 85.39 | 78.46 | 81.88 | 80.13 | 70.48 |
| TabICLv2 | 87.04 | 87.28 | 82.97 | 85.07 | 66.92 |
| C5 | 87.04 | 83.01 | 83.71 | 83.36 | 71.76 |
| D | 85.39 | 83.66 | 83.04 | 83.35 | 71.25 |
| Full | 85.80 | 83.75 | 83.21 | 83.48 | 71.25 |
| T5 | 85.19 | 82.82 | 82.90 | 82.86 | 71.50 |

## AIBL

| Method | Accuracy ± SD | Macro F1 | Macro AUROC | Parameters |
|---|---:|---:|---:|---:|
| Multimodal backbone | 87.73 ± 0.87 | 79.34 | 94.60 | 242,699 |
| PrimeKG · fixed triggers | 89.08 ± 0.40 | 81.96 | 94.78 | 391,883 |
| DemRKG · fixed triggers | 88.82 ± 1.07 | 81.70 | 94.69 | 391,883 |
| Static refined graph | 89.15 ± 0.39 | 82.09 | 94.81 | 391,883 |
| GraphCare-BAT adapter (2024) | 88.70 ± 0.98 | 81.75 | 94.81 | 436,531 |
| TabICLv2 pretrained (2026) | 89.60 ± 0.30 | 83.30 | 96.43 | 27,552,258 |
| Context-only projection | 89.60 ± 0.56 | 82.84 | 94.62 | 400,044 |
| Adaptive DemRKG | 89.73 ± 0.19 | 83.52 | 94.69 | 400,044 |
| Full task neighborhood | *90.18 ± 0.49* | 84.33 | 94.41 | 400,044 |
| **TRACE-KG** | **90.31 ± 0.34** | 84.62 | 94.36 | 400,044 |

| Code | NC | MCI recall | MCI precision | MCI F1 | Third |
|---|---:|---:|---:|---:|---:|
| A | 94.41 | 62.79 | 65.76 | 64.00 | 84.26 |
| hardprime | 94.04 | 78.29 | 64.33 | 70.61 | 77.31 |
| harddem | 93.67 | 73.26 | 66.06 | 69.39 | 83.33 |
| static | 94.04 | 78.29 | 64.54 | 70.74 | 77.78 |
| BAT | 93.48 | 74.03 | 65.34 | 69.26 | 82.41 |
| TabICLv2 | 94.13 | 79.84 | 65.40 | 71.90 | 78.70 |
| C5 | 94.60 | 73.64 | 67.97 | 70.48 | 83.80 |
| D | 93.85 | 78.29 | 67.12 | 72.21 | 82.87 |
| Full | 94.04 | 80.23 | 67.85 | 73.51 | 82.87 |
| T5 | 93.95 | 80.62 | 68.18 | 73.87 | 83.80 |

## NACC

| Method | Accuracy ± SD | Macro F1 | Macro AUROC | Parameters |
|---|---:|---:|---:|---:|
| Multimodal backbone | 80.52 ± 0.16 | 75.55 | 91.78 | 429,955 |
| PrimeKG · fixed triggers | 80.52 ± 0.20 | 75.91 | 92.05 | 727,939 |
| DemRKG · fixed triggers | 80.54 ± 0.16 | 75.83 | 92.03 | 727,939 |
| Static refined graph | 80.46 ± 0.26 | 75.91 | 92.05 | 727,939 |
| GraphCare-BAT adapter (2024) | 80.40 ± 0.25 | 75.41 | 91.97 | 1,052,666 |
| TabICLv2 pretrained (2026) | **82.81 ± 0.22** | 78.92 | 94.05 | 27,552,258 |
| Context-only projection | *80.66 ± 0.24* | 76.42 | 91.96 | 758,884 |
| Adaptive DemRKG | 80.55 ± 0.23 | 76.36 | 91.85 | 758,884 |
| Full task neighborhood | 80.55 ± 0.18 | 76.28 | 91.87 | 758,884 |
| **TRACE-KG** | 80.55 ± 0.36 | 76.40 | 91.88 | 758,884 |

| Code | NC | MCI recall | MCI precision | MCI F1 | Third |
|---|---:|---:|---:|---:|---:|
| A | 92.08 | 50.59 | 63.11 | 56.13 | 83.22 |
| hardprime | 91.61 | 53.17 | 62.12 | 57.28 | 81.44 |
| harddem | 91.73 | 51.84 | 62.68 | 56.73 | 82.80 |
| static | 91.45 | 53.24 | 61.92 | 57.23 | 81.53 |
| BAT | 92.18 | 49.64 | 62.94 | 55.50 | 83.50 |
| TabICLv2 | 91.96 | 60.71 | 66.30 | 63.38 | 82.98 |
| C5 | 90.31 | 56.28 | 61.69 | 58.79 | 82.19 |
| D | 90.50 | 57.15 | 61.23 | 59.07 | 79.99 |
| Full | 90.36 | 55.78 | 61.62 | 58.49 | 82.05 |
| T5 | 90.15 | 57.22 | 61.14 | 59.08 | 80.93 |

## Paired accuracy comparisons

Each cell gives the difference in percentage points followed by the Holm-adjusted p-value in parentheses. A positive value favors the first method. The transfer row starts with X. Each internal comparison is corrected over three cohorts. BAT and TabICLv2 share a six-test family. The paired sign-flip test compares each participant's count of correct decisions across seeds. [Test details](REPLAY.md) · [Counts and raw p-values](../results/verified_contrasts.csv)

| Contrast | ADNI | AIBL | NACC |
|---|---:|---:|---:|
| T5 − hardprime | +1.99 (0.06813) | +1.23 (0.05439) | +0.04 (0.9317) |
| T5 − Full | -0.61 (0.6922) | +0.13 (1) | +0.01 (1) |
| T5 − Random | -0.31 (0.7495) | +0.39 (0.6504) | -0.17 (0.7495) |
| T5 − C5 | -0.61 (0.5552) | +0.71 (0.5113) | -0.11 (0.6343) |
| X − T5 | +1.18 (0.02467) | -0.45 (0.6279) | -0.02 (0.96) |
| T5 − Swap | -0.72 (0.3601) | -0.06 (1) | -0.10 (1) |
| T5 − BAT | +2.56 (0.03163) | +1.61 (0.006884) | +0.15 (0.6397) |
| T5 − TabICLv2 | -1.99 (0.07136) | +0.71 (0.4674) | -2.25 (4.238e-08) |

## Neighborhood fidelity

At the 5% budget, refinement preserved the mean neighbor direction better than the average of three random draws at 82 of 84 cohort-specific anchors. Two tied. Each draw kept the same anchor quotas and protected edges. The target for cosine similarity is 1 and for total variation (TV) it is 0.

| Cohort | Refined cosine | Mean random cosine | Refined TV | Mean random TV |
|---|---:|---:|---:|---:|
| ADNI | 0.873 | 0.765 | 0.113 | 0.170 |
| AIBL | 0.866 | 0.724 | 0.150 | 0.209 |
| NACC | 0.876 | 0.762 | 0.128 | 0.193 |

The [structural summary](../results/refinement_audit.csv) also compares groups shared by all four banks, with each group measured against its full neighborhood counterpart. The [classification control](../results/study_banks.csv) used one fixed random bank per cohort across all three training seeds. Higher fidelity did not consistently improve accuracy.

## Edge budget

Each cell gives accuracy / macro F1 (%). The five read positions are held fixed. [Study aggregates](../results/study_results.csv)

| Nominal budget | ADNI | AIBL | NACC |
|---|---:|---:|---:|
| 1% | 81.80 / 80.50 | 89.66 / 83.31 | 80.62 / 76.58 |
| 5% | 81.13 / 79.87 | 90.31 / 84.62 | 80.55 / 76.40 |
| 10% | 81.65 / 80.34 | 89.92 / 83.79 | 80.83 / 76.64 |
| 25% | 82.00 / 80.57 | 90.12 / 84.01 | 80.95 / 76.87 |
| 100% | 81.75 / 80.41 | 90.18 / 84.33 | 80.55 / 76.28 |
