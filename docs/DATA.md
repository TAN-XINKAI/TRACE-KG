# Data access and preparation

[Home](../README.md) · [中文](DATA.zh-CN.md) · [Columns](FIELDS.md) · [Training](METHODS.md)

**Choose your target.** A synthetic smoke test needs no data. Rerunning the study requires the approved, aligned course snapshot and its graph artifacts. A new extraction from official archives is a new cohort reconstruction. Even when dimensions match, revised diagnoses, missing visits or different scans can change the results. No automatic raw-to-study patient crosswalk is distributed.

## 1 · Obtain the source material

| Source | Where to start | What to request or retrieve |
|---|---|---|
| ADNI | [ADNI Data](https://adni.loni.usc.edu/data-samples/adni-data/) | Follow the IDA access process. Request visit diagnoses, demographics, history, cognitive and functional assessments, relevant biomarkers and structural MRI with linkage metadata. |
| AIBL | [AIBL Collaboration](https://aibl.org.au/collaboration/) | External researchers can submit an Expression of Interest. Check that the specific extract contains matched MRI, age, sex, APOE, MMSE, CDR and immediate and delayed recall. The subset shared via ADNI may differ. |
| NACC | [NACC Data Front Door](https://www.naccdata.org/data-front-door) | Request the Uniform Data Set and linked MRI plus visit, diagnosis and imaging linkage information. Check the form versions used by the extract. |
| PrimeKG | [Harvard Dataverse](https://doi.org/10.7910/DVN/IXA7BM) · [maintainers](https://github.com/mims-harvard/PrimeKG) | Retrieve the directed graph CSV with entity names and relation labels. Save the version and checksum. |
| DemRKG | Upstream project recorded by the course (`GoqiTea018/DemRKG-model`) | Obtain the matching clinicalKG export from its custodian. Repository access may be restricted. The course used cohort seed lists ending in `_Seed_DementiaHKG.csv` and cohort-specific graphs. The effective anchor lists and rule settings are in [configs](../configs). |

Follow each provider's data use, attribution, access and publication terms. A grant of access to one cohort does not grant access to another. The repository includes no participant files, subject crosswalk, institutional credentials, image features or pretrained weights.

## 2 · Define one visit per subject

**How the course snapshot was prepared**

| Cohort | Check | Records retained |
|---|---|---:|
| ADNI | Course assignment 4 matched 837 candidate records against 3,146 scans. It prioritized the same sequence, then the same subject and day, then the same subject within 365 days. The window excluded 141 records and another 44 lacked an available match. Imaging and diagnosis can be months apart. | 652 |
| AIBL | Four records had MRI feature vectors that also occurred in another record. Each group of equal vectors stays in one fold, with same-class swaps to preserve class counts. | 516 |
| NACC | A code of 9 means unknown for specific history fields such as hypertension and atrial fibrillation. The field dictionary marks these entries as missing, distinct from an explicit negative response. | 3,701 |

For AIBL and NACC the starting point is the aligned course snapshot. These counts cannot recover the original exclusion histories. The current experiment reuses the matched records and creates new five-fold splits.

Keep the release ID, original participant-to-visit-to-scan mapping, exclusions, class mapping, units, form versions and row order in the approved private environment. Choose the eligible index visit and linked structural MRI using the release metadata. Resolve multiple scans, uncertain labels and repeated subjects **before** exporting. Do not use future observations or diagnosis codes as input features.

The study starts from the cleaned Task 4 course export. The private upstream linkage decisions cannot all be reconstructed from public column names. For a fresh study, specify the scan window and tie-breaking rule before fitting, document deviations and report the resulting counts. Do not drop records just to match this table.

| Cohort | NC / MCI / third | Third class | History + other fields | MRI | Entity candidates | Validation rows per fold |
|---|---|---|---:|---:|---:|---:|
| ADNI | 162 / 359 / 131 | AD | 14 + 39 | 64 | 30 | 130–131 |
| AIBL | 358 / 86 / 72 | AD | 2 + 5 | 64 | 12 | 103–104 |
| NACC | 2,109 / 879 / 713 | Dementia | 53 + 43 | 64 | 42 | 740–741 |

NC = normal cognition, MCI = mild cognitive impairment, AD = Alzheimer's disease. The NACC third class is broader than AD. All 4,869 rows are rotated through validation. The old holdout belongs to this pool.

### Option A · Already aligned course class tables

Place the three cleaned CSVs and their scan directories under one private cohort directory. Retain the `filename` column. Add the authorized `subjects.csv` with exactly one `filename,subject` mapping per scan. Use a stable pseudonymous subject key. A filename alone cannot establish unique identity.

| Cohort | Label 2 | Label 1 | Label 0 |
|---|---|---|---|
| ADNI | `AD.csv → ad_nii_KG` | `mci.csv → NC_nii_KG` | `normal.csv → normal_nii_kg` |
| AIBL | `AD.csv → AD` | `MCI.csv → MCI` | `NC.csv → NC` |
| NACC | `NACC_ad.csv → NACC_nii_ad` | `NACC_mci.csv → NACC_mci` | `NACC_normal.csv → NACC_nii_no` |

The unusual ADNI MCI folder name is specific to this export. Verify the mapping before running. The converter reads classes in order 2, 1, 0 and preserves the original order inside each table.

```console
python -m tracekg.import_course ADNI private/course/ADNI
```

### Option B · New, authorized extraction

Run `python scripts/templates.py` once. Map the original dictionary to [the ordered fields](FIELDS.md) including units, score direction, categories and explicit missing codes. Save the completed file as `private/ADNI/clinical.csv`, replacing ADNI with the cohort name. Use UTF-8 and keep identifiers as strings. An AIBL header and an invented format example follow.

```csv
subject,record,label,image,age,gender,apoe,mmse,cdr,lm_imm,lm_del
example01,row01,1,scans/example.nii.gz,72,female,1,26,0.5,9,6
```

`subject` and `record` must each be unique and nonblank. `label` must be 0, 1 or 2. `image` is an absolute path or relative to the cohort folder. The loader uses only the listed clinical fields as predictors. See [ADNI](../configs/ADNI.json), [AIBL](../configs/AIBL.json) and [NACC](../configs/NACC.json). The labels in this example are illustrative.

## 3 · MRI and fold construction

If an authorized, matching cache already exists, use `private/ADNI/mri.npz` with `record` (Unicode vector) and `features` (finite N × 64 matrix). Keys must match the clinical file exactly. Otherwise use 3D NIfTI volumes oriented and preprocessed consistently with the source export.

```console
python -m pip install nibabel
python -m tracekg.mri private/ADNI --batch 16 --device cpu
python -m tracekg.prepare ADNI
```

Repeat for AIBL (batch 16) and NACC (batch 4). Extraction reads the NIfTI voxel array via `get_fdata()` and center-crops a 64 × 64 × 64 cube. It performs no further registration, reorientation, resampling or intensity normalization. The 64 features come from a **frozen, randomly initialized 3D CNN** (seed 2026, two convolution/pooling stages, two linear layers). It was never trained on diagnostic labels. Device and library versions can change numerical results. Reuse the exact cache for strict replay. Prepare and MRI commands replace generated artifacts, so work in a fresh directory or keep backups.

* The splitter uses five shuffled stratified folds, seed 2026. It groups identical MRI feature rows by swapping with same-class singleton rows. This check cannot replace an authorized identity audit.
* Blank, missing tokens, nonfinite values, −1, −4 and per-field codes are missing. The historical observation mask also excludes negative codes. Only training rows determine continuous medians, other field modes (smallest on ties), means and population standard deviations. Entirely unavailable training columns are zeroed.
* Final model input order is history, MRI, other structured fields. Clinical evidence for each training row is estimated out of its inner partition. Outer validation rows use outer training data only. Fixed triggers are stored for baseline comparisons. The adaptive reader does not use those masks.

## 4 · Build the graph

Use one of these routes. Keep names, embedding rows and relation IDs from the same snapshot. Do not silently merge graph versions or reverse edges.

The global snapshot guides edge selection. For T5 and Full the training command fits independent local embeddings once per seed. Supply the snapshot even when using these local fits.

**Replay.** Put `entities.json` (name → zero-based contiguous ID), `embeddings.npy` (N × 128), and either `triples.npy` (head ID, relation ID, tail ID) or `kg.csv` (`x_name,relation,y_name`) in `private/prime/`. Indexed triples take precedence. The recorded snapshot had 129,262 name IDs, 30 relation labels and 8,100,498 directed rows. Its graph SHA-256 was `0a5a010fcd88dcec572a573d98c26c1c244a11567092b6161d3ded611cfb5c69`.

**Rebuild.** Start with a fresh `private/prime/` containing only `kg.csv`. This command is an optional, expensive retraining route. It is not part of the demo.

```console
python -m tracekg.distmult --folder private/prime --steps 445356 --device cuda
```

Indexing uses sorted names and relations in the original edge row order. Omitting `--steps` only builds the index. DistMult uses 128 dimensions, Xavier initialization, seed 2026, Adam at 0.005, batch size 512 and a margin of 1 with corrupted tails. The archived run stopped after 445,356 updates. A separately trained embedding table can differ. A new graph release may require its own entity alignment. The BAT adaptation also needs the aligned type of every entity, see [methods](METHODS.md).

**Materialize each cohort bank.** After preparing the clinical rows, run the following for each cohort.

```console
python -m tracekg.graph ADNI
python -m tracekg.check ADNI
```

The reference check compares shapes, class counts, disjoint folds and graph sizes to [the archived splits](../results/study_splits.csv) and [bank totals](../results/study_banks.csv). Passing these checks cannot establish patient identity or numerical equivalence. New cohorts should report differences.

**Optional DemRKG comparison.** Copy the cohort's matching `*-Entity2ID.json`, `*-Embeddings.npy` and `*-G.csv` into `private/ADNI/dem/` as `entities.json`, `embeddings.npy` and `kg.csv`. The first three CSV columns must be head, relation, tail with a header. Run `python -m tracekg.graph ADNI --dem`. Keep the original files unchanged.

Continue with [training, controls and statistics](METHODS.md).
