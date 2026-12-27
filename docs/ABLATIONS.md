# What changes when the knowledge branch changes?

[Methods and codes](METHODS.md) · [Paired statistics](RESULTS.md#paired-accuracy-comparisons) · [Replay](REPLAY.md)

## Seven comparisons

Accuracy changes in percentage points use unrounded seed means. Positive values favor the first method in each contrast.

| Question | Contrast | ADNI | AIBL | NACC |
|---|---|---:|---:|---:|
| Does the adaptive system improve on fixed triggers? | T5 − hardprime | +1.99 | +1.23 | +0.04 |
| What changes after refinement? | T5 − Full | −0.61 | +0.13 | +0.01 |
| Does external knowledge add accuracy beyond the clinical query? | T5 − C5 | −0.61 | +0.71 | −0.11 |
| Does directed selection beat random selection? | T5 − Random | −0.31 | +0.39 | −0.17 |
| Do the original neighbor assignments help? | T5 − Swap | −0.72 | −0.06 | −0.10 |
| Can the bank be transferred? | X − T5 | +1.18 | −0.45 | −0.02 |
| How sensitive is the model to edge count? | 1% to 100% | [Curve](#edge-budget) | [Curve](#edge-budget) | [Curve](#edge-budget) |

[Paired source](../results/verified_contrasts.csv) · [Bank overlap](../results/study_overlap15.csv) · [Group storage](../results/cache.csv)

**Reading.** Fixed triggers restrict the entity list. The adaptive system also broadens the candidate pool and changes the representation. The first row measures that combined change. C5 projects the same query into five positions, retaining clinical context without reading a graph. Only AIBL shows a positive T5 − C5 difference.

**Selection.** Per-anchor direction cosine is higher and relation total variation lower for T5 than the matched random draw on every cohort. For example, on ADNI cosine rises from 0.768 to 0.873 and total variation falls from 0.157 to 0.113. The accuracy row uses one random draw. Swap permutes sources within relation and target-type strata. It preserves group counts and some semantics. Neither control establishes a consistent accuracy benefit for exact neighbor identity. [Structural measurements](../results/study_banks.csv)

**Transfer.** X rebuilds the bank from the other two cohorts' anchor lists in the common PrimeKG snapshot. The target keeps its own clinical input, MRI and supervised training. Source banks cover 30/30, 10/12 and 30/42 target anchors. The ADNI difference has Holm p = 0.0247. This assesses transfer of candidate knowledge under target training. It cannot demonstrate zero-shot classifier transfer.

## Edge budget

![Mean accuracy and macro F1 at five budgets for all cohorts](../assets/budget.svg)

*Budgets are categorical. Panels have different vertical ranges. Five groups are retrieved throughout. The shaded 5% operating point has the highest observed accuracy on AIBL, while 25% scores higher on ADNI and NACC.* [Numerical table](RESULTS.md#edge-budget)

## Retrieval audit

The [coverage table](../results/retrieval_summary.csv) distinguishes medical anchors addressed by fixed rules, the expanded candidate pool and anchors selected at least once across all folds and seeds.

| Cohort | Rule-mapped | Candidates | Ever selected | Empty trigger records |
|---|---:|---:|---:|---:|
| ADNI | 22 | 30 | 27 | 15 / 652 |
| AIBL | 4 | 12 | 12 | 281 / 516 |
| NACC | 33 | 42 | 42 | 342 / 3,701 |

Within the same held-out fold and seed, form unordered pairs with the same nonempty rule mask. Compare top-five group sets ignoring order, then compare their deduplicated entity sets. Counts are pair–seed observations. The same participant can appear in several pairs.

| Cohort | Pair comparisons | Different entity sets | Different group sets |
|---|---:|---:|---:|
| ADNI | 447 | 243 (54.36%) | 243 (54.36%) |
| AIBL | 3,204 | 2,445 (76.31%) | 2,559 (79.87%) |
| NACC | 7,530 | 5,740 (76.23%) | 5,780 (76.76%) |

Selection varies even when triggers coincide. These totals cannot determine whether the chosen groups are medically appropriate.

### How many entity sets share the same triggers?

In AIBL, the rules activated only *dementia* and *memory impairment* for 69 records across five folds. Each held-out fold contained 11–17 such records. Within each of the [15 fold and seed combinations](../results/aibl_entity_sets.csv), the model selected 3–8 distinct entity sets (median 5). Each seed uses the same records.

The last column counts distinct sets after intersecting each selected set with the four entities covered by AIBL rules. This post hoc filter yielded 2–5 sets per model, counting an empty intersection as one possible set. The model was not refitted with a smaller candidate pool.

### Where did the AIBL gain occur?

[Stratified accuracy](../results/trigger_summary.csv) uses the original trigger mask for all three models. Counts pool correct predictions across three seeds.

| Rule mask | Records | Fixed PrimeKG | C5 | TRACE-KG |
|---|---:|---:|---:|---:|
| Empty | 281 | 833/843 (98.81%) | 833/843 (98.81%) | 833/843 (98.81%) |
| Nonempty | 235 | 546/705 (77.45%) | 554/705 (78.58%) | 565/705 (80.14%) |

The 19 extra correct decisions relative to fixed PrimeKG occurred in aggregate in the nonempty stratum (+2.70 pp). Identical totals in the empty stratum need not mean identical predictions. The counts reflect repeated predictions on 516 records. This is a post hoc breakdown.
