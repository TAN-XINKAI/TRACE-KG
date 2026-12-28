# TRACE-KG documentation

[English overview](../README.md) · [中文首页](../README.zh-CN.md) · [图集 / Figures](GALLERY.md)

| Goal | Start here | Follow up |
|---|---|---|
| Check the claims without clinical data | [Results and class metrics](RESULTS.md) | [Verification script](../scripts/verify_results.py) |
| Understand how the graph is used | [Architecture and equations](ARCHITECTURE.md) | [Controlled comparisons](ABLATIONS.md) |
| Obtain and align authorized data | [Provider guide](DATA.md) · [中文数据指南](DATA.zh-CN.md) | [Feature order and modalities](FIELDS.md) |
| Reproduce an experiment | [Setup and arm names](METHODS.md) | [Commands by analysis](REPLAY.md) |
| Interpret the evidence | [Limitations](LIMITATIONS.md) | [Changes](../CHANGELOG.md) · [Citation](../CITATION.cff) |

## Reading the aggregate tables

- [Cohorts](../results/study_cohorts.csv) and [splits](../results/study_splits.csv) count records. Earlier test records now participate in the full five-fold rotation.
- [Main](../results/main.csv), [seeds](../results/seeds.csv) and [folds](../results/folds.csv) describe the same 17 conditions including auxiliary controls at different aggregation levels.
- [Paired contrasts](../results/paired.csv) and [MCI tests](../results/paired.csv) use different sets of records and different families of tests.
- [Bank size and fidelity](../results/study_banks.csv), [forward storage](../results/cache.csv) and [bank transfer](../results/study_overlap15.csv) concern graph structure. Historical timing files include setup choices described in [Replay](REPLAY.md).
- [Retrieval comparisons](../results/retrieval_summary.csv) count pairs per seed. [AIBL strata](../results/trigger_summary.csv) count correct decisions by seed. Neither table contains patient identifiers or individual predictions.

For public verification run `python scripts/verify_results.py` from the repository root. Controlled data and model weights are obtained separately.
