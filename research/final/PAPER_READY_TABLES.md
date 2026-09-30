# Paper-Ready Tables

**Date:** 2026-09-30.

- **Sources:** all values are copied from verified outputs in `research/results/` and `research/reports/`. The source is noted under each table.
- **Formatting:** three decimals; 95% CIs in brackets.
- **Abbreviations:**
  - P = Pterygium; N = No Pterygium;
  - OOF = out-of-fold; CI = confidence interval;
  - LR = logistic regression; QWK = quadratic-weighted kappa;
  - PPV/NPV = positive/negative predictive value.

---

### Table 1. Dataset characteristics

| Characteristic | BR-Pterygium (images) | HVD hospital (clinical) |
|---|---|---|
| Source | Roboflow Universe, public (CC BY 4.0) | Single hospital, retrospective clinical sheet |
| Modality | External close-up periocular photographs (visual assessment) | Structured pre-operative clinical variables; **no images** |
| Unit | Image | Eye |
| Size | 338 unique images | 259 records with an MRD (255 unique); 295 graded eye rows (217 patients) |
| Analysed set | 338 images | Strict grade set: 277 eyes / 207 patients |
| Labels | Folder label: Pterygium 138 / No Pterygium 200 | Recorded grade `1` 62 / `2` 159 / `3` 56 (strict set); scale undocumented |
| Patient identifiers | None (suspected groups inferred: 283 groups) | MRD (used for grouping only; never stored in results) |
| Laterality | Not recorded | OD/OS per eye |
| Image resolution | 640 × 640 (stretch-resized by Roboflow) | – |
| Quality issues | 0 corrupted; 22 label-ambiguous; 4 blur flags | 63 rows without MRD excluded; cylinder 65% missing; CF/HM acuity uncoded |
| Task in this study | Binary detection | Exploratory recorded-grade classification |

*Sources: `MASTER_DATA_AUDIT_REPORT.md`, `TRAINING_DATA_READINESS_REPORT.md`, `TARGET_DEFINITION_REPORT.md`.*

### Table 2. Image dataset distribution (person-grouped split)

| Partition | Images | Pterygium | No Pterygium | Suspected-person groups |
|---|---:|---:|---:|---:|
| **Development (dev)** | 271 | 110 | 161 | 227 |
| – CV fold 0 | 51 | 22 | 29 | – |
| – CV fold 1 | 56 | 22 | 34 | – |
| – CV fold 2 | 57 | 23 | 34 | – |
| – CV fold 3 | 56 | 20 | 36 | – |
| – CV fold 4 | 51 | 23 | 28 | – |
| **Locked internal test** | 67 | 28 | 39 | 56 |
| **Total** | 338 | 138 | 200 | 283 |

- **Grouping:** connected components of high- and moderate-confidence suspected same-person pairs (not clinically confirmed).
- **Groups:** 53 multi-image groups, of which 5 contain both labels.
- **Split method:** `StratifiedGroupKFold` (test seed 20260929, CV seed 20260930). No group crosses dev/test or CV folds.

*Source: `research/modeling/splits/manifests/br_split_summary.json`.*

### Table 3. Image model comparison

Dev OOF values are from the primary seed; test values from the 5-fold ensemble at the frozen dev-derived threshold. CIs come from a suspected-person group bootstrap (2,000 resamples).

| Model | Dev ROC-AUC [95% CI] | Test ROC-AUC [95% CI] | Test sensitivity [95% CI] | Test specificity [95% CI] | Test F1 | Test Brier |
|---|---|---|---|---|---:|---:|
| Majority baseline | 0.463 * | 0.500 | 0.000 | 1.000 | 0.000 | 0.243 |
| Hand-crafted colour/texture + LR | 0.527 [0.455, 0.595] | 0.566 [0.420, 0.715] | 0.607 [0.429, 0.781] | 0.564 [0.400, 0.739] | 0.548 | 0.261 |
| Frozen ResNet18 features + LR | 0.757 [0.697, 0.815] | 0.762 [0.644, 0.865] | 0.643 [0.454, 0.815] | 0.667 [0.515, 0.811] | 0.610 | 0.265 |
| ResNet18 (fine-tuned) | 0.833 [0.782, 0.879] | 0.892 [0.798, 0.964] | 0.750 [0.571, 0.926] | 0.821 [0.682, 0.946] | 0.750 | 0.142 |
| ResNet50 | 0.884 [0.837, 0.924] | 0.922 [0.842, 0.980] | 0.679 [0.500, 0.849] | 0.923 [0.838, 1.000] | 0.760 | 0.116 |
| DenseNet121 | 0.892 [0.850, 0.929] | 0.967 [0.915, 0.999] | 0.964 [0.885, 1.000] | 0.795 [0.650, 0.929] | 0.857 | 0.079 |
| EfficientNet-B0 | 0.834 [0.782, 0.885] | 0.797 [0.670, 0.899] | 0.643 [0.448, 0.826] | 0.718 [0.564, 0.854] | 0.632 | 0.190 |
| MobileNetV3-Large | 0.852 [0.802, 0.896] | 0.936 [0.859, 0.989] | 0.821 [0.682, 0.958] | 0.872 [0.767, 0.970] | 0.821 | 0.119 |
| **ConvNeXt-Tiny** † | **0.957 [0.928, 0.981]** | **0.969 [0.924, 0.997]** | 0.857 [0.708, 0.967] | 0.923 [0.833, 1.000] | 0.873 | 0.066 |

\* Artefact of pooling constant, fold-specific prevalence predictions; the baseline has no discriminative ability.
† Selected before test evaluation by the predefined rule (highest dev OOF ROC-AUC).

*Source: `research/results/image_final_comparison.csv`.*

### Table 4. Seed stability of dev OOF performance (3 seeds × 4 models; locked test not used)

| Model | Seed 20261001 | Seed 20261002 | Seed 20261003 | Mean ± SD | Range | Rank at each seed |
|---|---:|---:|---:|---|---|---|
| **ConvNeXt-Tiny** | 0.957 | 0.937 | 0.949 | **0.948 ± 0.010** | 0.937–0.957 | 1 / 1 / 1 |
| DenseNet121 | 0.892 | 0.911 | 0.909 | 0.904 ± 0.010 | 0.892–0.911 | 2 / 2 / 3 |
| ResNet50 | 0.884 | 0.898 | 0.913 | 0.898 ± 0.014 | 0.884–0.913 | 3 / 3 / 2 |
| EfficientNet-B0 | 0.834 | 0.853 | 0.844 | 0.844 ± 0.009 | 0.834–0.853 | 4 / 4 / 4 |

- **Values:** dev OOF ROC-AUC (n = 271 per run).
- **Reproducibility:** re-training at seed 20261001 reproduced the stored OOF probabilities exactly (maximum |Δ| = 0.0).
- **Paired CIs:** 8 of 9 paired ConvNeXt-margin CIs exclude 0.

*Sources: `image_seed_stability.csv`, `image_seed_paired_auc.csv`, `image_seed_rerun_reproducibility.csv`.*

### Table 5. Locked-test performance of the selected model and its main comparator (n = 67: 28 P / 39 N)

| Metric | ConvNeXt-Tiny (selected) | DenseNet121 | Paired difference (ConvNeXt − DenseNet) [95% CI] |
|---|---|---|---|
| ROC-AUC | 0.969 [0.924, 0.997] | 0.967 [0.915, 0.999] | +0.002 [−0.035, +0.045] |
| PR-AUC | 0.965 [0.909, 0.996] | 0.962 [0.895, 0.999] | – |
| Sensitivity | 0.857 [0.708, 0.967] | 0.964 [0.885, 1.000] | −0.107 [−0.240, 0.000] |
| Specificity | 0.923 [0.833, 1.000] | 0.795 [0.650, 0.929] | +0.128 [0.000, +0.283] |
| PPV / NPV | 0.889 / 0.900 | 0.771 / 0.969 | – |
| F1 | 0.873 [0.760, 0.954] | 0.857 [0.741, 0.946] | +0.016 [−0.080, +0.120] |
| Balanced accuracy | 0.890 [0.804, 0.962] | 0.880 [0.798, 0.953] | +0.011 [−0.073, +0.095] |
| Brier score | 0.066 [0.028, 0.110] | 0.079 [0.046, 0.120] | −0.013 [−0.053, +0.024] |
| TP / FN / TN / FP | 24 / 4 / 36 / 3 | 27 / 1 / 31 / 8 | – |
| Frozen threshold (dev Youden J) | 0.373 | 0.327 | – |

The paired differences come from a group bootstrap (5,000 resamples). No difference is resolvable on the locked test set.

*Sources: `image_final_comparison.csv`, `image_paired_comparison.csv`.*

### Table 6. Exploratory recorded-grade experiment (hospital; strict set, 277 eyes / 207 patients)

| Model | Accuracy | Balanced accuracy | Macro-F1, mean ± SD [95% CI] | QWK, mean ± SD | Macro OvR AUC |
|---|---:|---:|---|---|---:|
| Majority baseline | 0.574 | 0.333 | 0.243 ± 0.000 [0.226, 0.259] | 0.000 | 0.500 |
| Stratified random baseline | 0.414 | 0.327 | 0.326 ± 0.023 [0.288, 0.401] | −0.028 ± 0.056 | 0.496 |
| Multinomial logistic regression | 0.430 | 0.491 | 0.433 ± 0.019 [0.370, 0.491] | 0.362 ± 0.035 | 0.657 |
| Ordinal logistic regression (proportional odds) | 0.462 | 0.517 | 0.463 ± 0.016 [0.399, 0.524] | 0.396 ± 0.021 | 0.665 |
| Random forest | 0.506 | 0.482 | 0.474 ± 0.022 [0.406, 0.538] | 0.365 ± 0.029 | 0.665 |
| LightGBM | 0.488 | 0.482 | 0.463 ± 0.015 [0.409, 0.532] | 0.327 ± 0.018 | 0.650 |
| RBF-SVM | 0.443 | 0.500 | 0.445 ± 0.015 [0.394, 0.513] | 0.367 ± 0.013 | 0.620 |

- **Protocol:** 5-fold StratifiedGroupKFold grouped by MRD × 5 seeds.
- **Values:** means over the seeds; the CI is a patient bootstrap at seed 11.
- **Target:** recorded grade labels `"1"` < `"2"` < `"3"` on an **undocumented scale**. They are not clinically interpreted and not renamed mild / moderate / severe.

*Source: `research/results/tabular_model_comparison.csv`.*

### Table 7. Explainability and robustness findings (ConvNeXt-Tiny; DenseNet121 for comparison)

| Analysis | Condition | ConvNeXt-Tiny | DenseNet121 |
|---|---|---|---|
| Occlusion, test ROC-AUC | Original | 0.969 | 0.967 |
| | Keep central 60% box | 0.960 | 0.976 |
| | Keep eye-ellipse proxy | 0.961 | 0.968 |
| | Mask 10% border | 0.976 | 0.981 |
| | Central 60% crop (zoom) | 0.972 | 0.900 |
| | **Hide central box** | **0.535** | **0.535** |
| | **Hide eye ellipse** | **0.471** | **0.490** |
| Occlusion, dev OOF ROC-AUC | Hide central box / hide ellipse | 0.511 / 0.520 | 0.492 / 0.491 |
| Occlusion, test specificity | Central crop | 0.923 → 0.872 | 0.795 → 0.513 |
| Grad-CAM, true positives (test) | CAM peak inside eye-ellipse proxy | 24/24 | 26/27 |
| | CAM mass in ellipse (uniform = 0.31) | 0.64 | 0.65 |
| | CAM mass in 10% border (uniform = 0.36) | 0.11 | 0.11 |
| Grad-CAM, true negatives (test) | CAM mass in ellipse | 0.26 | 0.13 |
| Error analysis (dev) | Error rate, label-ambiguous vs unflagged | 32% (6/19) vs 7% (17/244) | 47% (9/19) vs 18% (43/244) |

- Occlusion is a geometric, non-causal sanity test.
- Grad-CAM is qualitative: it does not demonstrate that the lesion is used.

*Sources: `occlusion_sanity.csv`, `gradcam_region_summary.csv`, `flagged_image_summary.csv`.*

### Table 8. Principal limitations

| Domain | Limitation | Effect on interpretation |
|---|---|---|
| Labels (BR) | Unknown labeller and reference standard; 22 label-ambiguous images; "No Pterygium" not documented as healthy | Models learn folder labels, not a verified diagnosis |
| Patient grouping (BR) | No patient IDs; 61 suspected same-person pairs, not confirmed | Undetected cross-split pairs could inflate test results |
| Sample size | 338 images; 67-image test set | Wide CIs; ConvNeXt vs DenseNet not separable on test |
| External validity | Single undocumented source; no external set; external photographs, not slit-lamp | No generalisation claim |
| Hospital grades | Undocumented scale; surgical cohort only; no non-surgical controls | Grades used as ordered labels only; no severity or surgery claims |
| Linkage | No image ↔ patient ↔ eye ↔ clinical-record link | No multimodal model possible |
| Confounders | Lid retraction, blur, scale sensitivity, apparent age | Some errors driven by non-lesion factors |
| Explainability | Grad-CAM at 7×7 resolution; no lesion masks | Qualitative only |
| Ethics | Hospital ethics approval not yet confirmed | Publication of hospital results depends on confirmation |
