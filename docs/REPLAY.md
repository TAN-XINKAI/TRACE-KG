# Study replay by table

[Overview](../README.md) · [Setup](METHODS.md) · [Approved data](DATA.md) · [中文数据指南](DATA.zh-CN.md)

The study uses three separately fitted cohorts, five folds and seeds 11, 23 and 37. It reuses historical holdout records in the rotations. All study predictions are private. Only aggregates and synthetic demonstrations are included.

## Graph and patient controls

Prepare the three graph and fold folders as in the setup guide. The released configurations list public medical concept names and cohort-level definitions derived from the course DemRKG project. The rule baseline has been retrained under the same protocol. Some NACC thresholds use the normal training subset stratified by age and education, with fallback below 30 observations. A fixed rule need not have a constant cutoff.

```powershell
python -m tracekg.controls --root private
foreach ($ds in 'ADNI','AIBL','NACC') {
    python -m tracekg.train $ds --arms T5 hardprime Full Random C5 X ShuffleLocal Frozen StaticLocal D T1 T10 T25 A harddem --out runs/paper
    python -m tracekg.personal $ds
}
python -m tracekg.report internal --folder runs/paper
python -m tracekg.report mci --folder runs/paper
```

- **Structural comparison.** For each anchor, average the three random direction cosines. Protect the same internal edges. Only draw 0 is used for the Random classification arm. ShuffleLocal (seed 42630) permutes source vectors within relation and target-type strata under the original indexed snapshot. Its target slots and counts remain fixed. X rebuilds the candidate bank from the other two cohorts without importing their patients.
- **Personalization.** The personal command refits 15 T5 models per cohort. It groups records by nonempty trigger mask inside each fold, counts unordered pairs whose top-five sets differ, then sums across seeds. Records may occur in multiple pairs. No example records are exported.
- **Statistics.** Compare the number of correct votes per person (0–3) via two-sided exact sign flips. Within each endpoint, Full and the equal-budget diagnostic share a six-comparison Holm family. Other internal references are corrected over their three cohorts. External methods share six comparisons. X is transfer minus T5. All other rows are T5 minus reference. For MCI recall restrict to true MCI. [Accuracy and MCI contrasts](../results/paired.csv) use marginal intervals from 5,000 stratified resamples with seed 2026 per contrast.
- **Storage.** The theoretical group arrays use 4 × (257 + anchor count) bytes per group. Historical timing measurements included an unused square Gram buffer, removed from this release. The [audit](../results/cache.csv) excludes the external entity table from both totals.

The two internal report commands reproduce paired contrasts for accuracy and MCI recall. The backbone (A) and fixed DemRKG baseline (harddem) are descriptive. To pool folds and summarize internal scores, run the following command after training.

~~~powershell
python -m tracekg.evaluate --out runs/paper --arms T5 hardprime Full Random C5 X ShuffleLocal Frozen StaticLocal D T1 T10 T25 A harddem
~~~

Use the report commands above for the published correction families. The generic evaluator adjusts its own list of arms together.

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
python -m tracekg.report external-mci --folder runs/paper
```

The six external comparisons share one Holm family per metric. This assumes the T5 predictions above are present. Use a fresh output folder for any repeat run.

## Matched prior controls (historical global-vector protocol)

Requires the original indexed triples.npy, entities.json and embeddings.npy in private/prime, including the reference type relations 8, 27 and 29. Apply to fresh folders. A remapped graph needs its relation IDs checked before running this control.

```powershell
foreach ($ds in 'ADNI','AIBL','NACC') {
    python -m tracekg.prior $ds
    python -m tracekg.train $ds --arms L M1 M2 M3 M4 M5 --out runs/priors
}
python -m tracekg.evaluate --out runs/priors --arms L M1 M2 M3 M4 M5
```

L keeps field-mapped entities. The five M arms replace only the extra prior entities, matching type and incoming degree within 5%, total incoming count within 1% and refined count exactly. These commands reproduce the arm definitions. The original clinical export, patient-level interventions, post hoc subgroup permutations, machine-specific performance measurements and the full graph checkpoint are not distributed. The public tests cannot establish a byte-identical reconstruction of every supplementary run.
