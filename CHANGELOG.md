# Change history

## Unreleased

- Added the [three-draw structural comparison](docs/RESULTS.md#neighborhood-fidelity) and [AIBL same-trigger analysis](docs/ABLATIONS.md#how-many-entity-sets-share-the-same-triggers) from the full five-fold study. These summaries use existing results. Model code, weights, splits and classification metrics are unchanged.

- Reorganized the English and Chinese overviews around graph size, patient-specific retrieval and downstream evaluation.
- Added plots for class counts, budget sensitivity and a synthetic forward pass, with [generation instructions](docs/GALLERY.md).
- Added the [architecture](docs/ARCHITECTURE.md), [aggregate tables](docs/RESULTS.md), [ablation guide](docs/ABLATIONS.md) and [limitations](docs/LIMITATIONS.md).
- Added cohort-level retrieval counts, AIBL trigger strata, arithmetic checks and a local replay helper. No changes to existing metrics, splits, trained models or core algorithms.
- Removed a course document number from the citation metadata. The legacy Python module version remains unchanged. Cite the commit for reproducibility.

[Draft release notes](docs/RELEASE_NOTES.md)
