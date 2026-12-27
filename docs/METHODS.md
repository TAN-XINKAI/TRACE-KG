# Reproducing the comparisons

[Project](../README.md) · [Data preparation](DATA.md) · [Clinical columns](FIELDS.md) · [Chinese figures](GALLERY.md)

## Environment and smoke test

Run from a clean checkout in a fresh virtual environment. The local replay used Python 3.13 and the versions in [requirements.txt](../requirements.txt). Classifier training runs on CPU, apart from the separately configured TabICLv2 inference path. The graph-only fit and MRI extractor accept an optional CUDA device.

```console
python -m pip install -r requirements.txt
python scripts/verify_results.py
python -m unittest discover
python -m tracekg.demo
```

The demo uses artificial AIBL-shaped records, fake embeddings and made-up edges. It checks shapes, training, fold aggregation and a 400,044-parameter T5 classifier. Scores from this demo have no clinical interpretation. To rebuild the four English graphics, install Matplotlib and run `python scripts/figures.py`. For cohort counts, synthetic retrieval and budget plots, see the [gallery](GALLERY.md).

## Which experiment answers which question?

| Argument | Meaning | What to compare |
|---|---|---|
| `A` | Multimodal backbone, no knowledge branch | What happens without an additional branch? |
| `hardprime` | Clinical triggers and PrimeKG embeddings | Original framework reference |
| `harddem` | Same triggers, DemRKG embeddings | Alternate graph under fixed triggers |
| `static` | Fixed triggers with the refined neighborhood folded into entity vectors | Can fixed triggers use the refined graph? |
| `C5` | Clinical query projected to five tokens without an external graph | Five-position control for external graph content |
| `D` | Adaptive reader over DemRKG | Alternate graph with the new reader |
| `Full` | Adaptive reader over all incoming task edges | Reference for the compression experiment |
| `T5` | TRACE-KG with a 5% per-entity edge budget | Main system |
| `T1 T10 T25` | Other per-entity budgets | Budget sensitivity |
| `Random` | One random draw matching the 5% budget and protected internal edges | Direction and relation fidelity control |
| `Swap` | Shuffled source control | Preserve relation and target-type strata |
| `L` | Field-mapped medical entities only | Remove additional core anchors |
| `M1`, `M2`, `M3`, `M4`, `M5` | Five matched replacement pools | Replace additional core anchors while matching graph properties |
| `X` | Union of the other cohorts' entity lists with neighborhoods rebuilt from the shared PrimeKG snapshot | Transfer the bank, train on the target cohort |
| `BAT` | Single-visit GraphCare-BAT adaptation (2024) | External graph-based comparison |
| `TabICLv2` | Pretrained tabular inference (2026) on the aligned feature and mask matrix | External graph-free comparison |

The nominal 5% **edge** budget and the **five** retrieved groups are separate parameters. Full refers to the complete one-hop task neighborhood, not online attention over all 129,262 graph entries. X retains the target cohort's full input and training labels. It is not a zero-shot transfer of a classifier.

### Historical codes in the extended study table

[Extended results](../results/study_results.csv) also include earlier diagnostics without a current training command. `E` reads pretrained entities in five positions. `L0` and `L05` use a uniform or square-root frequency prior, respectively. The single-vector variants `oneC`, `oneE`, `oneT5`, `oneFull` and `oneTriple` correspond to projection, entity, compact group, full group and individual triple representations. These codes are separate from the active `L` control.

## Main comparison

First [prepare all three cohort folders](DATA.md). Each folder must have `fold1.npz` through `fold5.npz` and `graph.npz`. To check one run, use a separate destination.

```console
python -m tracekg.train AIBL --arms T5 --seeds 11 --folds 1 --out runs/check
```

The following PowerShell commands reproduce the primary internal comparisons. Each training command accepts `--root private`, `--epochs 24`, `--seeds 11 23 37` and `--folds 1 2 3 4 5` as defaults. Generated per-participant files stay in the specified output directory. Existing prediction files are protected against overwrite.

```powershell
foreach ($cohort in 'ADNI','AIBL','NACC') {
    python -m tracekg.train $cohort --arms A hardprime static C5 Full T5 --out runs/internal
}
python -m tracekg.evaluate --out runs/internal --arms T5 A hardprime static C5 Full
```

Optional graph and budget comparisons use a different output directory. The DemRKG commands require the additional files described in the [graph instructions](DATA.md). Remove `D harddem` from both commands if those inputs are unavailable. Run `graph` for all three PrimeKG banks before requesting `X`.

```powershell
foreach ($cohort in 'ADNI','AIBL','NACC') {
    python -m tracekg.graph $cohort --dem
    python -m tracekg.train $cohort --out runs/graphs --arms T5 D harddem Full Random T1 T10 T25 X
}
python -m tracekg.evaluate --out runs/graphs --arms T5 D harddem Full Random T1 T10 T25 X
```

## External baselines

**GraphCare-BAT.** Single-visit adaptation with fixed-trigger anchors, the same selected edge budget and the common multimodal classifier. Graph and code vectors are pooled separately. No longitudinal visits are synthesized. This is a local adaptation and does not reproduce the original paper's task.

The adapter expects a 30 × 128 relation table per seed, `private/ADNI/relations_11.npy` and analogues. To generate it, use the study's directed `triples.npy`, name index, entity table and `types.npy` (one non-object type label per entity in ID order). The DistMult indexing step emits types when every name has one unambiguous type in the CSV. If names have conflicting types, supply the aligned original metadata. The graph-only fit combines uniform and nearest eligible same-type negative tails, filters known tails, and updates relation vectors with bounded local entity offsets. The BAT classifier uses the fitted relation table. No patient labels enter this fit.

**TabICLv2.** Install `python -m pip install tabicl==2.2.1` and obtain `tabicl-classifier-v2-20260212.ckpt` according to the [TabICL project's instructions](https://github.com/soda-inria/tabicl). Put it directly under `private/`. The adapter disables automatic weight download, fits the context using only the training partition, and uses eight estimators. It uses inference batch size two, except NACC seed 37 fold five, which uses one. The tabular baseline sees the concatenated features and observation mask.

```powershell
foreach ($cohort in 'ADNI','AIBL','NACC') {
    python -m tracekg.bat_relations $cohort --device cuda
    python -m tracekg.train $cohort --arms T5 BAT TabICLv2 --out runs/external
}
python -m tracekg.evaluate --out runs/external --arms T5 BAT TabICLv2
```

The six comparisons above form the external Holm family. Changing the cohorts or adding methods changes the family. Keep each evaluation in its own experiment directory because the summary CSVs are regenerated.

## What the model computes

1. **Refinement.** For each anchor with d incoming edges, retain ceil(0.05 d). Greedily minimize half the cosine distance between selected and full neighbor means plus total variation between their relation histograms. Prioritize internal edges within the same quota. Normalize embedding lengths to √128. Group by target anchor and relation. Each cached value is the anchor vector plus 0.25 times its group neighbor mean.
2. **Clinical context.** Encode field identity, value, missingness, piecewise features and smoothed class evidence. Inner partitions supply evidence for training rows. A second training-only cross-fit estimates intensity from an informative measurement. The patient's observed fields produce a 32-dimensional query and a null score.
3. **Reading.** Compare the query with entity keys and a null option. Normalize group affinities within each entity, weighted by relation frequency. Rank by joint weight, keep five groups, rescale the selected vectors by reading mass and clinical intensity, and pass five 128-dimensional tokens to the backbone. Retrieval is restricted to project-defined candidates.
4. **Classification.** History and assessment representations interact bidirectionally. MRI reads the fused clinical representation. The AIBL history stream bypasses direct knowledge injection. Non-tabular classifiers use 24 fixed epochs, Adam at 0.0003, cross-entropy and shuffled chunks of at most 256 records. Validation labels are never used to train the classifier or choose a checkpoint.

## Scoring and evidence

For each seed, concatenate out-of-fold predictions across the five disjoint validation partitions. Compute accuracy, macro F1, class recalls, one-vs-rest macro AUROC, MCI precision and MCI F1. Average the three seed-level scores. Averages of the 15 individual fold scores need not match. The old holdout was included in the five-fold pool, so these are internal, exploratory comparisons.

The evaluator uses the difference in correct predictions per record over three seeds, stratifies 5,000 bootstrap resamples by true class and computes a two-sided paired sign-flip test by exact convolution. All seeds for one record move together. Holm adjustment covers all requested T5 contrasts in the evaluation. There is no independent external test of clinical deployment.

| Files in [results](../results) | Contents |
|---|---|
| `main.csv`, `seeds.csv`, `folds.csv` | Ten methods across three cohorts, 90 seed rows and 450 fold rows |
| `paired.csv`, `class_net.csv` | External paired comparisons and class-level changes |
| `study_splits.csv`, `study_cohorts.csv` | Archived cohort counts and validation assignments in aggregate |
| `study_banks.csv`, `study_overlap15.csv` | Retention, group statistics and transferred bank overlap |
| `study_results.csv`, `study_tests.csv` | Broader archived ablations, including historical variants beyond the public CLI |
| `bench_cpu.csv`, `bench_cuda.csv`, `times.csv` | Archived local measurements. Device, phase and batch size matter. Parameter counts exclude external graph arrays and the standalone MRI extractor. |

**Release checks.** The course-table importer matched the aligned clinical columns and labels for all 4,869 records. The local packaging audit compared 15 reconstructed fold arrays against the course archive using approved class tables and stored MRI features. CPU replays at seed 11, fold one matched archived probabilities for T5 on three cohorts and nine additional AIBL controls (Full, C5, hardprime, A, static, D, harddem, X and BAT). The indexed incoming edges matched for all three cohorts. The AIBL seed 11 BAT relation fit matched its stored CUDA table. A subsequent CPU replay on the prepared inputs reproduced all 45 T5 probability arrays exactly (three cohorts, five folds, three seeds). These checks do not certify a fresh raw imaging reconstruction, full DistMult retraining, TabICLv2 weight availability or all 450 training runs.

For paper-specific families and sensitivity controls, use [the table replay commands](REPLAY.md). The generic evaluator pools all requested tests, so its adjusted probabilities depend on the invocation.

## Sources and scope

- Clinical priors and baseline conventions follow the course copy of DemRKG clinicalKG (`GoqiTea018/DemRKG-model`). Check access and licensing with its maintainer.
- Source graph and indexing context come from [PrimeKG](https://github.com/mims-harvard/PrimeKG) and its [data record](https://doi.org/10.7910/DVN/IXA7BM).
- Related implementations include [GraphCare](https://github.com/pat-jj/GraphCare) and [TabICL](https://github.com/soda-inria/tabicl). The reader, preprocessing and study protocol here follow the local course experiments.
- This package is a research companion to the TRACE-KG course report by TAN XIN KAI. It does not confer access to clinical datasets or external models. See the [provider links](DATA.md) for their respective terms.
