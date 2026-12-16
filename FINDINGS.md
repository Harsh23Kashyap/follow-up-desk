# Follow-up Support — first findings

The score changes when the evaluated population changes, even though model predictions are held fixed. This study does not improve the fitted model.

The registered primary complete-minus-contained IBS difference is **−0.0211342**, equal-weighted across four datasets after averaging folds and the two selection criteria. The direction is not consistent across cohorts: veteran +0.001536, burn +0.000607, Unemployment +0.001723, breast −0.088403. The aggregate is dominated by breast, where the source-shaped containment rule excludes51 of100 held-out observations across the five disjoint outer folds. Other cohorts exclude1/137,1/154 and2/450 respectively. These are evaluation exclusions, not incorrect predictions or clinical outcomes.

All960 configuration fits produced finite validation metrics; all20 folds completed. Two validation criteria select the same configuration in5/20 folds. Selecting by IBS lowers complete-population shared-horizon IBS for veteran and breast on average, but increases it for burn and Unemployment. Do not claim universal improvement from selection alignment on this four-cohort diagnostic.

Independent scalar checking passed masks, all48 candidate selection decisions per fold, reverse-KM weights, every saved contribution and integrated scores for both selected RSFs and ordinary KM/.5 controls. The checker uses no collector import. First outputs were committed before analysis at4b5797d; protocol1a78345 and implementationb456c04 preceded fitting. A separate full reproduction and independent check passed; all20 scientific fold-result bodies are byte-identical. Timing metadata is not compared.

This is an independently written reconstruction using current scikit-survival0.28.0, SurvivalEVAL0.9.0 and pycox0.3.0, not native execution of the unlicensed benchmark wrapper or the original paper environment. It covers two criteria, one model family and four selected datasets, not the paper's entire10-method/49-dataset/three-criterion benchmark. Source-shaped cohort-wide preprocessing is intentionally retained and disclosed, not corrected in this experiment. Four datasets are too few for strong population inference; no statistical significance claim.

The practical application will expose who is scored, training support and fixed-horizon error contributions alongside model-selection decisions. Its purpose is an auditable evaluation memo, not patient-level advice.
