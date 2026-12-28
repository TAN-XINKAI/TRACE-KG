# How far the results generalize

[Results](RESULTS.md) · [Ablations](ABLATIONS.md) · [Data](DATA.md)

**Study design.** The three cohorts use separate models, features and label definitions. Earlier holdout records participate in full five-fold cross-validation. Repeated exploration informed design choices. The three seeds reuse folds and participants. Accuracy SD measures seed variation only. A nonsignificant comparison does not demonstrate equivalence. The MCI and trigger-stratified analyses are post hoc.

**Clinical interpretation.** Single-visit classification can exploit measurements related to how diagnoses were assigned. It does not establish prospective prognosis. The NACC dementia label has a broader meaning than the other third labels. Variable retrieval weights do not demonstrate causal mechanisms, protein measurements, or clinical appropriateness. Independent review is needed before any clinical application.

**What is compressed.** The task starts from DemRKG-derived medical candidates and one-hop incoming PrimeKG edges. The headline reduction applies to these edges. The full graph guides edge selection. Retrieved vectors are fitted from scratch on the selected edges. The group cache estimate excludes the entity table, MRI encoder, training memory and preprocessing. It does not measure end-to-end speedup.

**Attribution.** A change from fixed triggers to TRACE-KG changes candidate scope and the reader together. The projection control preserves the clinical query and five positions. It is competitive on all three cohorts. The random control uses one draw for classification. Permuting sources under type constraints leaves some structure intact. The tests do not isolate every possible use of medical relationships.

**Transfer.** X changes the knowledge bank while fitting the classifier on the target cohort. Generalization to an unseen hospital with a frozen model remains untested.

**Reproduction and rights.** Public checks validate aggregate arithmetic and code paths. They cannot validate the underlying records, re-create private prediction archives, or grant access to clinical data. Follow provider agreements for cohorts, graph sources, external code and checkpoints. No repository-wide license is granted here.


**Seed sensitivity.** The graph fit and classifier use the same seed. In the NACC memory audit, 129/192 comparisons aligned with the expected direction on average, but only 25/192 did so under every seed. Candidate weights are model outputs.
