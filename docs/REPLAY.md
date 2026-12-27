# Study replay by table

[Overview](../README.md) · [Setup](METHODS.md) · [Approved data](DATA.md) · [中文数据指南](DATA.zh-CN.md)

The study uses three separately fitted cohorts, five folds and seeds 11, 23 and 37. It reuses historical holdout records in the rotations. All study predictions are private. Only aggregates and synthetic demonstrations are included.

## Graph and patient controls

Prepare the three graph and fold folders as in the setup guide. The released configurations list public medical concept names and cohort-level definitions derived from the course DemRKG project. The rule baseline has been retrained under the same protocol. Some NACC thresholds use the normal training subset stratified by age and education, with fallback below 30 observations. A fixed rule need not have a constant cutoff.

```powershell
python -m tracekg.controls --root private
foreach ($ds in 'ADNI','AIBL','NACC') {
    python -m tracekg.train $ds --arms T5 hardprime Full Random C5 X Swap --out runs/paper
    python -m tracekg.personal $ds
}
python -m tracekg.report internal --folder runs/paper
python -m tracekg.report mci --folder runs/paper
```

- **Structural comparison.** For each anchor, average the three random direction cosines. Protect the same internal edges. Only draw 0 is used for the Random classification arm. Swap (seed 42630) permutes source vectors within relation and target-type strata under the original indexed snapshot. Its target slots and counts remain fixed. X rebuilds the candidate bank from the other two cohorts without importing their patients.
- **Personalization.** The personal command refits 15 T5 models per cohort. It groups records by nonempty trigger mask inside each fold, counts unordered pairs whose top-five sets differ, then sums across seeds. Records may occur in multiple pairs. No example records are exported.
- **Statistics.** Compare the number of correct votes per person (0–3) via two-sided exact sign flips. Internal uses six separate families of three cohorts. The transfer comparison is X minus T5. Other rows are T5 minus reference. The exploratory MCI command restricts analysis to true MCI, correcting all nine tests jointly. Compare [accuracy](../results/verified_contrasts.csv) and [MCI](../results/mci_exploratory.csv), using holm_9 for MCI. Intervals use 5,000 class-stratified draws and can vary with the bootstrap stream. They are marginal, not simultaneous intervals.
- **Storage.** The theoretical group arrays use 4 × (257 + anchor count) bytes per group. Historical timing measurements included an unused square Gram buffer, removed from this release. The [audit](../results/cache.csv) excludes the external entity table from both totals.

## Additional retrieval summaries

These commands require authorized inputs. The first refits 15 T5 models per cohort to count group and entity selections. The second only reads AIBL predictions made by the internal runs above, checks fold alignment, and counts correct decisions by trigger status. Keep the inputs and any prediction files private.

```powershell
foreach ($ds in 'ADNI','AIBL','NACC') {
    python -m scripts.retrieval_audit --refit $ds
}
python -m scripts.retrieval_audit --strata runs/paper
```

Compare with [coverage](../results/retrieval_summary.csv) and [AIBL strata](../results/trigger_summary.csv). The public verification script checks their internal consistency without refitting.

## Horizontal comparison

Follow the [external setup](METHODS.md) for relation vectors and TabICL weights first. The methods are the single-visit BAT adaptation of [GraphCare, ICLR 2024](https://proceedings.iclr.cc/paper_files/paper/2024/hash/484d254ff80e99d543159440a06db0de-Abstract-Conference.html) and pretrained [TabICLv2, ICML 2026](https://proceedings.mlr.press/v306/qu26a.html). Years identify the original methods. The numbers are from the course cohorts.

```powershell
foreach ($ds in 'ADNI','AIBL','NACC') {
    python -m tracekg.train $ds --arms BAT TabICLv2 --out runs/paper
}
python -m tracekg.report external --folder runs/paper
```

All six external comparisons share one Holm family. This assumes the T5 predictions above are present. Use a fresh output folder for any repeat run.

## Matched prior controls

Requires the original indexed triples.npy, entities.json and embeddings.npy in private/prime, including the reference type relations 8, 27 and 29. Apply to fresh folders. A remapped graph needs its relation IDs checked before running this control.

```powershell
foreach ($ds in 'ADNI','AIBL','NACC') {
    python -m tracekg.prior $ds
    python -m tracekg.train $ds --arms L M1 M2 M3 M4 M5 --out runs/priors
}
python -m tracekg.evaluate --out runs/priors --arms L M1 M2 M3 M4 M5
```

L keeps field-mapped entities. The five M arms replace only the extra prior entities, matching type and incoming degree within 5%, total incoming count within 1% and refined count exactly. These commands reproduce the arm definitions. The original clinical export, patient-level interventions, post hoc subgroup permutations, machine-specific performance measurements and the full graph checkpoint are not distributed. The public tests cannot establish a byte-identical reconstruction of every supplementary run.
