# TRACE-KG v1.0.0

The course release includes the [NACC recall contrasts](RESULTS.md#class-level-analysis) and [class-level figure](GALLERY.md). It preserves the published training code and aggregate predictions.

## Local embeddings

The current default T5 learns new embeddings on the retained edges. Use Frozen to recover the previous direct-vector path. Start from an empty predictions folder. An old file named T5 cannot be combined with a current local fit.

- Three cohorts, five folds, three seeds. See [results](RESULTS.md) for paired results and [methods](METHODS.md) for controls.
- Released materials include source code, public concept names, aggregate summaries and illustrations. No patient rows, MRI files, graph snapshots, model weights, report or presentation are distributed.
- [Historical tables](../results/legacy) preserve the previous diagnostics separately. Data-provider terms and the upstream code restrictions still apply.
