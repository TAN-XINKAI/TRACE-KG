# Which change explains the result?

[Methods](METHODS.md) · [Paired estimates](../results/paired.csv) · [Graph sizes](../results/local_scope.csv) · [Replay](REPLAY.md)

Accuracy (%), three seeds after pooling five folds. Bold claims about equivalence would require a prespecified margin. T5 uses a fresh local DistMult fit. Frozen uses the same edges but keeps the old global vectors.

| Control | ADNI | AIBL | NACC |
| --- | ---: | ---: | ---: |
| hardprime | 79.14 ± 1.07 | 89.08 ± 0.40 | 80.52 ± 0.20 |
| StaticLocal | 79.19 ± 0.72 | 89.08 ± 0.40 | 80.41 ± 0.09 |
| C5 | 81.75 ± 0.46 | 89.60 ± 0.56 | 80.66 ± 0.24 |
| Frozen | 81.13 ± 0.85 | 90.31 ± 0.34 | 80.55 ± 0.36 |
| Full | 81.34 ± 0.09 | 90.05 ± 0.78 | 80.45 ± 0.37 |
| T5 | 80.93 ± 0.84 | 89.60 ± 0.11 | 80.64 ± 0.25 |
| ShuffleLocal | 81.13 ± 0.96 | 89.60 ± 0.11 | 80.71 ± 0.23 |
| X | 81.95 ± 0.90 | 89.53 ± 0.00 | 80.46 ± 0.24 |

- Relative to Full, the T5 differences are −0.41, −0.45 and +0.20 percentage points. Relative to C5 they are −0.82, 0.00 and −0.02.
- Direct global vectors preserve more MCI recall in AIBL than a local refit (+4.65 points, adjusted p = 0.0161).
- ShuffleLocal permutes source vectors after training, within relation and target type. The entity table still carries graph structure.
- X rebuilds the graph with the other two lists of task anchors. Keep all target features and fit the target classifier locally. Accuracy changes by +1.02, −0.06 and −0.19 points. Both size and membership vary.

## Edge budget

![Accuracy and macro F1 by incoming-edge budget](../assets/budget.svg)

Keep the five retrieval slots constant. At 5%, 82 of 84 cohort-specific anchors have higher direction fidelity than the mean of three matched draws, with two ties. This uses global selection coordinates. The [structural comparison](../results/refinement_audit.csv) does not imply a predictive advantage. In the equal-budget diagnostic, ADNI MCI recall favored the random draw by 1.76 points (adjusted p = 0.0438). That diagnostic remains in the original testing family.

## Retrieval audit

Within each held-out fold, compare unordered pairs with identical nonempty original triggers. Ignore rank. Count each seed separately. The five-group sets differ in 266/447 ADNI, 2,122/3,204 AIBL and 5,771/7,530 NACC comparisons. These are repeated pair comparisons, not independent patients.

AIBL has 281 empty-trigger and 235 nonempty-trigger records. Among nonempty records T5 and C5 both give 554 correct predictions across three seeds, compared with 546 for fixed triggers. All three give 833 correct predictions among empty triggers.

[Group counts](../results/retrieval_summary.csv) · [AIBL strata](../results/trigger_summary.csv) · [Clinical similarity](../results/personal_comparison.csv) · [Entity masking](../results/impact_comparison.csv) · [Clinical correlations](../results/medical_comparison.csv) · [Memory audit](../results/memory_pairs.csv)

The memory and masking analyses are exploratory aggregate audits. Individual-level files and intervention exports are private. Replaying the group counts requires authorized folds.
