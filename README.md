# Follow-up Desk

A four-cohort survival-evaluation study and interactive review desk related to Dening, Kavak, Wachinger and George H. Chen's *What Survival Benchmarks Don't Tell You* (arXiv:2611.24837v1).

[Open the desk](https://harsh23kashyap.github.io/follow-up-desk/)

The same fitted model gets a different integrated Brier score when the evaluated population changes. Across four datasets the registered equal-cohort mean shift was −0.0211342. Breast dominates that aggregate; three other cohorts shift in the opposite direction. This is not improved prediction, a clinical application or a new estimator. See FINDINGS.md and PROTOCOL.md.

20folds, full48-way RSF grid per fold,960fits, two validation objectives. Direct scikit-survival implementation with modern metric libraries, not native execution of the benchmark wrapper or the full10-method/49-dataset/three-criterion study. Source-shaped cohort-wide preprocessing remains explicit.

## Saved evidence

site/study.json contains only aggregate counts, score contributions averaged over populations, mean curves and validation scores. No participant-level rows or raw acquisitions are published. CI reconstructs group recombination, shared-horizon integration and cohort summary from that saved projection; it does not retrain models. An independent scalar checker and full local repeat passed all20original fold bodies; see REPRODUCTION.json. That file records the private execution evidence, not a claim that private raw outputs are bundled here.

## Run locally

`python3 -m http.server 8000 --directory site`

## Reproduce the study

Use Python3.11 in a separate environment. Install requirements.txt; run `python scripts/acquire_data.py`, then `python collect.py --out first-results`, then `python check_results.py first-results`. Acquisition and collector refuse existing destination data/results. Dataset versions and original references are in DATA_SOURCES.json. Raw data remains local. Review source-specific terms before redistributing it.

Full reproduction uses CPU only, one worker. No model fitting occurs in the browser. Pinning Python and versions is required; cross-platform bit equality is not promised. The frozen original acquisition hashes are recorded so changed upstream datasets can be detected.

## Sources

Paper: https://arxiv.org/abs/2611.24837v1

Inspected benchmark: https://github.com/sdening/surv-bench-study/tree/8752c316a3f5b3c9a2e7ba9ff21a6a0f7c60ff1a . No upstream code or PDF is redistributed; repository metadata did not declare a license. Independently authored implementation by Harsh Kashyap. No author or institutional endorsement.
