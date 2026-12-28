# Changelog

## Locally trained task graphs

The main reader now uses a fresh DistMult fit per graph and seed. Updated the budget, transfer, retrieval and classification evidence. [Protocol](docs/REPLAY.md) · [Previous version](https://github.com/TAN-XINKAI/TRACE-KG/tree/01e913cbd2b10f7e895684cb058949b1c218cd94).


## Unreleased

- Added the [three-draw structural comparison](results/refinement_audit.csv) and [AIBL same-trigger analysis](results/legacy/aibl_entity_sets.csv) from the full five-fold study. These summaries use existing results. Model code, weights, splits and classification metrics are unchanged.

- Reorganized the English and Chinese overviews around graph size, patient-specific retrieval and downstream evaluation.
- Added plots for class counts, budget sensitivity and a synthetic forward pass, with [generation instructions](docs/GALLERY.md).
- Added the [architecture](docs/ARCHITECTURE.md), [aggregate tables](docs/RESULTS.md), [ablation guide](docs/ABLATIONS.md) and [limitations](docs/LIMITATIONS.md).
- Added cohort-level retrieval counts, AIBL trigger strata, arithmetic checks and a local replay helper. No changes to existing metrics, splits, trained models or core algorithms.
- Removed a course document number from the citation metadata. The legacy Python module version remains unchanged. Cite the commit for reproducibility.

[Draft release notes](docs/RELEASE_NOTES.md)
