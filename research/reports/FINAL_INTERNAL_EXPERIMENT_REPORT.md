# Final Internal Experiment Report — Pterygium Detection and Severity Assessment

**Date:** 2026-09-30.

**Status: INTERNAL VALIDATION ONLY.**
- The BR image dataset is small (338 images).
- The suspected patient/image groups are **not clinically confirmed**.
- BR label provenance remains a limitation.
- The hospital grading system is **undocumented**. The severity experiment therefore uses **recorded grade labels**, not clinically interpreted severity categories.
- **No multimodal model was trained. No external validation was performed. No clinical deployment claim is made.**
- Nothing here describes a clinically validated, diagnostic, surgery-decision or treatment-recommendation system.

All numbers are taken from saved outputs in `research/results/`, and each section cites its source file. Detailed reports:
- `TRAINING_DATA_READINESS_REPORT.md`, `MODELING_DATA_DICTIONARY.md`, `TARGET_DEFINITION_REPORT.md`
- `IMAGE_MODEL_COMPARISON.md`, `POST_TRAINING_VERIFICATION.md`, `IMAGE_SEED_STABILITY.md`
- `OCCLUSION_SANITY_REPORT.md`, `EXPLAINABILITY_REPORT.md`, `FLAGGED_IMAGE_ANALYSIS.md`
- `SEVERITY_EXPERIMENT_REPORT.md`, `MULTIMODAL_FEASIBILITY_REPORT.md`
- `CLINICAL_AND_LABEL_VALIDATION_CHECKLIST.md`: open items.

## 1. Research objective

To develop and internally evaluate AI methods for:
- (a) detecting pterygium in anterior-eye photographs;
- (b) classifying the recorded hospital pterygium grade from pre-operative clinical variables;
- (c) image + clinical fusion, only if a valid patient/eye linkage exists (it does not).

## 2. Dataset description

| Dataset | Locally available | Used for |
|---|---|---|
| BR-Pterygium (Roboflow, CC BY 4.0) | Yes, 338 images | Binary image detection |
| HVD hospital clinical sheet (raw CSV) | Yes, 259 records / 255 MRDs | Recorded-grade classification (tabular) |
| SLID | **No** | – |
| Hospital images | **No** (none exist locally) | – |

## 3. BR image dataset

- **Counts:** 338 unique images (SHA-256): **138 Pterygium / 200 No Pterygium**. 0 corrupted; all 640×640 RGB after the Roboflow stretch-resize. v1 and v2 exports are byte-identical.
- **Labels:** folder-level only. There are no boxes, masks, severity, laterality or patient IDs. "No Pterygium" is not documented as "healthy".
- **Image type:** external close-up periocular photographs, not slit-lamp images (visual assessment).
- **Duplicates:** 0 near-duplicates at a strict threshold (pHash ≤ 4 and dHash ≤ 4).
- **Suspected same-person pairs:** 61 (41 high, 14 moderate, 6 low confidence), from non-clinical visual screening.
- **Filename leakage:** the filename prefix `Co-pia-de-` encodes the label for 100% of images.
- **Label review:** 35 audit-flagged images, 22 of them label-ambiguous, plus 4 blur flags.

## 4. Hospital clinical dataset

- **Records:** 259 records with an MRD (255 unique; 4 MRDs repeated), plus 63 rows without an MRD, which are excluded.
- **Eyes:** 295 graded eye rows (288 unique `(MRD, eye)`; 217 patients). After removing 5 exact duplicates, 290 remain.
- **Recorded grades:** `1` 62, `1-2` 5, `2` 159, `2-3` 6, `3` 56, `4` 2.
- **Surgical cohort:** 250/259 records have a surgery date, and **0 records document no surgery**.
- **Pre-operative features used:** age, sex, UCVA/BCVA logMAR (CF/HM flagged, not converted), near N, sphere, cylinder (65% missing), lens status, complaint duration.

## 5. Target definitions

| Task | Target | Notes |
|---|---|---|
| Image | BR folder label, Pterygium (1) vs No Pterygium (0) | Labels unchanged |
| Tabular (primary) | Recorded grade `"1"` < `"2"` < `"3"` | **Order only; no clinical meaning, not renamed mild/moderate/severe.** 277 eyes / 207 patients. |
| Tabular (sensitivity) | `1-2`/`2-3` mapped down or up | Neither mapping endorsed |
| Not used | Binary severity cut-off, surgery necessity, grade 4 (n = 2), intermediate grades as own classes | Not supported by the data |

## 6. Data quality

| Issue | Finding (verified) | Handling |
|---|---|---|
| BR corrupted images | 0 / 338 | – |
| BR exact / strict near-duplicates | 0 / 0 | Would have been merged into groups |
| BR v1 vs v2 exports | Byte-identical (338/338 SHA-256) | v2 used once; Roboflow splits discarded |
| BR stretch-resize | All 640×640; original aspect ratio lost | Documented limitation |
| BR label questions | 35 audit-flagged images (22 label-ambiguous); 4 blur flags | Labels unchanged; sensitivity analyses reported separately |
| BR filename encodes label | `Co-pia-de-` prefix on 138/138 Pterygium files | Filenames never used or stored in manifests |
| Hospital raw `.xlsx` | Type-corrupted (Snellen/grades turned into dates) | Raw CSV used as the canonical source |
| Hospital records without MRD | 63 rows | Excluded (can't be grouped or linked) |
| Hospital repeated MRDs | 4 (records not identical); 5 exact-duplicate eye rows | Duplicates dropped; CV grouped by MRD |
| Hospital VA values CF/HM | Not converted (convention unconfirmed) | Flag feature, logMAR missing |
| Hospital cylinder / keratometry | 65% / 83–98% missing | Cylinder imputed inside folds; keratometry excluded |
| Hospital value checks | 0 impossible ages; 1 sphere > +8 D; 4 positive cylinders; 1 FU1 date before surgery | Flagged, not "corrected" |

## 7. Leakage controls

| Control | How it is applied |
|---|---|
| Person-grouped splits (BR) | Suspected-person groups; high + moderate pairs give 283 groups |
| MRD-grouped CV (hospital) | Grouping by MRD in every fold |
| Filenames never reach the model | Manifests carry only `sha256[:12]` |
| Roboflow splits discarded | – |
| Post-operative and surgery variables excluded | From every pre-operative model |
| Preprocessing fitted per training fold | All imputation, scaling and encoding sit inside the pipeline |
| Locked test (BR) | Frozen protocol, a single evaluation, and a script lock against re-runs |

## 8. Split methodology

- **Grouping:** `StratifiedGroupKFold` on suspected-person groups.
- **Locked test:** 67 images (28 P / 39 N; 56 groups).
- **Dev:** 271 images (110 P / 161 N) in 5 CV folds.
- **Leakage flag:** 1 test image has a low-confidence link to a dev image (sensitivity analysis).
- **Isolation:** the test set was not loaded during training or model selection. The protocol was frozen at 18:37:24 UTC; the test set was evaluated at 18:39:47 UTC (2026-09-29).

## 9. Image models

- **Baselines:** majority class; hand-crafted colour/texture features + logistic regression; frozen ImageNet ResNet18 + logistic regression.
- **Fine-tuned ImageNet CNNs:** ResNet18, ResNet50, DenseNet121, EfficientNet-B0, MobileNetV3-Large, ConvNeXt-Tiny.

## 10. Clinical/tabular models

Majority and stratified-random baselines; multinomial logistic regression; class-weighted proportional-odds ordinal logistic regression; random forest; LightGBM; RBF-SVM. Hyperparameters were fixed a priori, with no tuning.

## 11. Training procedure

**Image models:**
- Input and optimiser: 224 px; AdamW, lr 1e-4; cosine schedule with 2 warm-up epochs.
- Loss: class-weighted cross-entropy.
- Stopping: at most 30 epochs; early stopping on validation loss (patience 8); the best-validation-loss checkpoint is kept.
- Augmentation: crop scale 0.85–1, horizontal flip, ±10° rotation, 5% translation, brightness/contrast 0.15, saturation 0.10, **no hue change**, no blur or noise.
- Final model per architecture: mean of the 5 fold checkpoints.
- Threshold: Youden J on dev OOF.

**Tabular models:** 5-fold `StratifiedGroupKFold` by MRD, repeated with 5 seeds.

**Environment:** RTX 2050 (4 GB); packages are pinned in `research/modeling/requirements.txt`.

## 12. Image development results (dev OOF, n = 271): model selection, threshold choice, cross-validation

Source: `image_final_comparison.csv`. 95% CIs come from group bootstrap; each model is at its frozen dev threshold.

| Model | Eval set | Acc | Bal. acc [CI] | Sens [CI] | Spec [CI] | PPV | F1 [CI] | ROC-AUC [CI] | PR-AUC [CI] | Brier [CI] |
|---|---|---:|---|---|---|---:|---|---|---|---|
| Majority | dev OOF | 0.594 | 0.500 | 0.000 | 1.000 | – | 0.000 | 0.463† | 0.384 | 0.242 |
| Hand-crafted + LR | dev OOF | 0.576 | 0.564 [0.502, 0.622] | 0.500 [0.402, 0.598] | 0.627 [0.546, 0.702] | 0.478 | 0.489 [0.402, 0.566] | 0.527 [0.455, 0.595] | 0.423 [0.349, 0.518] | 0.290 [0.263, 0.319] |
| Frozen ResNet18 + LR | dev OOF | 0.708 | 0.710 [0.653, 0.765] | 0.718 [0.633, 0.803] | 0.702 [0.628, 0.772] | 0.622 | 0.667 [0.597, 0.735] | 0.757 [0.697, 0.815] | 0.683 [0.594, 0.777] | 0.232 [0.192, 0.275] |
| ResNet18 | dev OOF | 0.775 | 0.773 [0.720, 0.823] | 0.764 [0.683, 0.844] | 0.783 [0.722, 0.844] | 0.706 | 0.734 [0.664, 0.796] | 0.833 [0.782, 0.879] | 0.796 [0.728, 0.860] | 0.172 [0.145, 0.201] |
| ResNet50 | dev OOF | 0.834 | 0.818 [0.769, 0.868] | 0.736 [0.653, 0.818] | 0.901 [0.846, 0.948] | 0.835 | 0.783 [0.714, 0.845] | 0.884 [0.837, 0.924] | 0.858 [0.794, 0.911] | 0.137 [0.109, 0.168] |
| DenseNet121 | dev OOF | 0.801 | 0.814 [0.767, 0.858] | 0.882 [0.821, 0.939] | 0.745 [0.679, 0.812] | 0.703 | 0.782 [0.722, 0.839] | 0.892 [0.850, 0.929] | 0.869 [0.812, 0.918] | 0.130 [0.104, 0.156] |
| EfficientNet-B0 | dev OOF | 0.779 | 0.762 [0.708, 0.817] | 0.673 [0.588, 0.762] | 0.851 [0.787, 0.908] | 0.755 | 0.712 [0.638, 0.783] | 0.834 [0.782, 0.885] | 0.814 [0.747, 0.874] | 0.160 [0.131, 0.188] |
| MobileNetV3-L | dev OOF | 0.804 | 0.773 [0.723, 0.826] | 0.609 [0.515, 0.703] | 0.938 [0.900, 0.972] | 0.870 | 0.717 [0.638, 0.791] | 0.852 [0.802, 0.896] | 0.824 [0.757, 0.883] | 0.153 [0.128, 0.179] |
| **ConvNeXt-Tiny** | dev OOF | 0.915 | **0.914 [0.878, 0.948]** | 0.909 [0.848, 0.959] | 0.919 [0.875, 0.959] | 0.885 | 0.897 [0.851, 0.937] | **0.957 [0.928, 0.981]** | 0.955 [0.926, 0.978] | 0.071 [0.048, 0.096] |

† This is an artefact of pooling constant, fold-specific prevalence predictions; the baseline has no discrimination.

**Model selection** (predefined: highest dev OOF AUC; test not consulted): **ConvNeXt-Tiny**.

## 13. Locked-test results (n = 67: 28 P / 39 N; one-time evaluation)

| Model | Eval set | Acc | Bal. acc [CI] | Sens [CI] | Spec [CI] | PPV | F1 [CI] | ROC-AUC [CI] | PR-AUC [CI] | Brier [CI] |
|---|---|---:|---|---|---|---:|---|---|---|---|
| Majority | test | 0.582 | 0.500 | 0.000 | 1.000 | – | 0.000 | 0.500 | 0.418 | 0.243 |
| Hand-crafted + LR | test | 0.582 | 0.586 [0.464, 0.706] | 0.607 [0.429, 0.781] | 0.564 [0.400, 0.739] | 0.500 | 0.548 [0.385, 0.688] | 0.566 [0.420, 0.715] | 0.477 [0.330, 0.691] | 0.260 [0.214, 0.306] |
| Frozen ResNet18 + LR | test | 0.657 | 0.655 [0.534, 0.767] | 0.643 [0.454, 0.815] | 0.667 [0.515, 0.811] | 0.581 | 0.610 [0.435, 0.754] | 0.762 [0.644, 0.865] | 0.737 [0.577, 0.867] | 0.265 [0.187, 0.345] |
| ResNet18 | test | 0.791 | 0.785 [0.676, 0.887] | 0.750 [0.571, 0.926] | 0.821 [0.682, 0.946] | 0.750 | 0.750 [0.596, 0.875] | 0.892 [0.798, 0.964] | 0.880 [0.761, 0.964] | 0.142 [0.101, 0.186] |
| ResNet50 | test | 0.821 | 0.801 [0.703, 0.893] | 0.679 [0.500, 0.849] | 0.923 [0.838, 1.000] | 0.864 | 0.760 [0.609, 0.877] | 0.922 [0.842, 0.980] | 0.920 [0.829, 0.978] | 0.116 [0.080, 0.154] |
| DenseNet121 | test | 0.866 | 0.880 [0.798, 0.953] | 0.964 [0.885, 1.000] | 0.795 [0.650, 0.929] | 0.771 | 0.857 [0.741, 0.946] | 0.967 [0.915, 0.999] | 0.962 [0.895, 0.999] | 0.079 [0.046, 0.120] |
| EfficientNet-B0 | test | 0.687 | 0.680 [0.556, 0.796] | 0.643 [0.448, 0.826] | 0.718 [0.564, 0.854] | 0.621 | 0.632 [0.467, 0.773] | 0.797 [0.670, 0.899] | 0.767 [0.611, 0.897] | 0.190 [0.135, 0.252] |
| MobileNetV3-L | test | 0.851 | 0.847 [0.760, 0.925] | 0.821 [0.682, 0.958] | 0.872 [0.767, 0.970] | 0.821 | 0.821 [0.706, 0.915] | 0.936 [0.859, 0.989] | 0.936 [0.860, 0.987] | 0.119 [0.082, 0.164] |
| **ConvNeXt-Tiny** | test | 0.896 | 0.890 [0.804, 0.962] | 0.857 [0.708, 0.967] | 0.923 [0.833, 1.000] | 0.889 | 0.873 [0.760, 0.954] | **0.969 [0.924, 0.997]** | 0.965 [0.909, 0.996] | 0.066 [0.028, 0.110] |

**ConvNeXt-Tiny vs DenseNet121** (paired group bootstrap, `image_paired_comparison.csv`):

| Set | ROC-AUC diff [CI] | Specificity diff [CI] | Sensitivity diff [CI] |
|---|---|---|---|
| Dev OOF, seed 20261001 | **+0.065 [+0.035, +0.097]** | **+0.174 [+0.109, +0.241]** | +0.027 [−0.025, +0.082] |
| Locked test | +0.002 [−0.035, +0.045] | +0.128 [0.000, +0.283] | −0.107 [−0.240, 0.000] |

- **Trade-off:** at the dev-derived thresholds, DenseNet121 is more sensitive on test (1 FN vs 4), and ConvNeXt-Tiny is more specific (3 FP vs 8).
- **Test resolution:** the test set cannot resolve which model is better; every CI includes 0.
- **Sensitivity subsets** (from stored predictions): excluding the 3 label-ambiguous test images, ConvNeXt sensitivity/specificity is 0.852 / 0.919. Excluding the 1 test image with a low-confidence link to dev, it is 0.857 / 0.921.

## 14. Seed stability (dev CV only)

Source: `IMAGE_SEED_STABILITY.md`, `image_seed_stability.csv`, `image_seed_paired_auc.csv`, `image_seed_rerun_reproducibility.csv`.

- **Scope:** dev CV only. The locked test set was not used.
- **Runs:** 12 of 12 completed (4 models × seeds 20261001 / 20261002 / 20261003).
- **Protocol:** identical except for the seed. The threshold is Youden J on each run's own dev OOF.

| Model | AUC s1 / s2 / s3 | AUC mean ± SD | Macro-F1 mean ± SD | Sensitivity mean ± SD | Specificity mean ± SD |
|---|---|---|---|---|---|
| **ConvNeXt-Tiny** | 0.957 / 0.937 / 0.949 | **0.948 ± 0.010** | **0.900 ± 0.010** | **0.921 ± 0.014** | **0.890 ± 0.026** |
| DenseNet121 | 0.892 / 0.911 / 0.909 | 0.904 ± 0.010 | 0.828 ± 0.025 | 0.876 ± 0.010 | 0.799 ± 0.047 |
| ResNet50 | 0.884 / 0.898 / 0.913 | 0.898 ± 0.014 | 0.832 ± 0.014 | 0.791 ± 0.066 | 0.872 ± 0.061 |
| EfficientNet-B0 | 0.834 / 0.853 / 0.844 | 0.844 ± 0.009 | 0.781 ± 0.013 | 0.730 ± 0.055 | 0.830 ± 0.026 |

**ConvNeXt-Tiny paired AUC margin per seed** (95% group-bootstrap CI):

| Comparison | Seed 20261001 | Seed 20261002 | Seed 20261003 |
|---|---|---|---|
| vs DenseNet121 | +0.065 [+0.035, +0.098] | +0.026 [−0.010, +0.059] | +0.040 [+0.011, +0.073] |
| vs ResNet50 | +0.073 [+0.040, +0.110] | +0.039 [+0.001, +0.071] | +0.036 [+0.009, +0.067] |
| vs EfficientNet-B0 | +0.123 [+0.081, +0.166] | +0.085 [+0.045, +0.128] | +0.105 [+0.062, +0.149] |

**Findings:**
- **Reproducibility:** re-training at the primary seed reproduced the original OOF probabilities exactly (maximum difference 0.0).
- **ConvNeXt-Tiny is best at every seed** on AUC, PR-AUC, macro-F1, balanced accuracy, sensitivity and Brier. Its AUC range (0.937–0.957) lies entirely above every other model's range (at most 0.913).
- **One operating-point exception:** at seed 20261003, ResNet50 had higher specificity (0.913 vs 0.882).
- **Seed-to-seed variation:** AUC SD is 0.009–0.014 for all models. Sensitivity and specificity vary more (up to SD 0.066, ResNet50) because the operating point moves between seeds.
- **Ordering:** first (ConvNeXt) and last (EfficientNet-B0) are stable. **DenseNet121 and ResNet50 swap** second and third place and are not distinguishable.
- **Paired CIs:** 8 of 9 exclude 0. The exception is ConvNeXt − DenseNet121 at seed 20261002.
- **Not measured:** split-to-split variability, since all seeds share the same folds and inferred groups.

**Final primary-model decision:**

ConvNeXt-Tiny is selected as the primary image architecture **under the predefined development protocol**. It showed the strongest and most consistent development performance across the evaluated architectures and all three seeds.

This comes with explicit uncertainty:
- On the small locked test set its performance **overlaps** with DenseNet121: AUC 0.969 vs 0.967, paired difference +0.002 [−0.035, +0.045].
- DenseNet121 had the higher test sensitivity at its dev-derived threshold (0.964 vs 0.857).
- The selection is a development-protocol decision, not a demonstration of superiority on independent data.

## 15. Severity results (recorded grades "1" < "2" < "3"; secondary analysis)

Sources: `tabular_model_comparison.csv` (5-seed mean ± SD) and `tabular_recheck_ci.csv` (seed 11, 2,000 patient-bootstrap resamples). Strict set: 277 eyes / 207 patients.

| Model | Accuracy [CI] | Bal. acc. [CI] | Macro-F1 [CI] | QWK [CI] | Rank-MAE [CI] | Recall 1 / 2 / 3 | Macro-F1, 5-seed mean ± SD |
|---|---|---|---|---|---|---|---|
| **Majority baseline** | **0.574 [0.513, 0.634]** | 0.333 | 0.243 [0.226, 0.259] | 0.000 | **0.426 [0.366, 0.487]** | 0.00 / 1.00 / 0.00 | 0.243 ± 0.000 |
| Stratified random | 0.444 [0.382, 0.505] | 0.343 [0.290, 0.402] | 0.344 [0.288, 0.401] | −0.039 [−0.160, 0.087] | 0.657 | 0.21 / 0.62 / 0.20 | 0.326 ± 0.023 |
| Logistic (multinomial) | 0.433 [0.374, 0.493] | 0.485 [0.418, 0.554] | 0.434 [0.370, 0.491] | 0.357 [0.255, 0.453] | 0.610 | 0.60 / 0.34 / 0.52 | 0.433 ± 0.019 |
| Ordinal logistic | 0.469 [0.411, 0.528] | 0.506 [0.438, 0.573] | 0.463 [0.399, 0.524] | 0.362 [0.256, 0.462] | 0.578 | 0.60 / 0.40 / 0.52 | 0.463 ± 0.016 |
| Random forest | 0.516 [0.454, 0.577] | 0.477 [0.412, 0.544] | 0.474 [0.406, 0.538] | 0.357 [0.247, 0.454] | 0.509 | 0.45 / 0.58 / 0.39 | 0.474 ± 0.022 |
| LightGBM | 0.502 [0.442, 0.559] | 0.490 [0.423, 0.553] | 0.474 [0.409, 0.532] | 0.336 [0.219, 0.439] | 0.542 | 0.48 / 0.52 / 0.46 | 0.463 ± 0.015 |
| SVM (RBF) | 0.455 [0.396, 0.512] | 0.508 [0.443, 0.572] | 0.454 [0.394, 0.513] | 0.369 [0.261, 0.469] | 0.592 | 0.63 / 0.36 / 0.54 | 0.445 ± 0.015 |

**Findings:**
- **The majority-class accuracy of 0.574 is confirmed** (159/277). No learned model beats it on raw accuracy or rank-MAE.
- The learned models beat both baselines on balanced accuracy, macro-F1 and QWK.
- The models are not distinguishable from one another, because their CIs overlap.
- BCVA logMAR is the most informative feature (permutation importance), as an association.
- **These results do not show clinical usefulness.** The labels are recorded grades on an undocumented scale.

Confusion matrix, ordinal logistic, seed 11 (rows = recorded 1/2/3): `[[37, 19, 6], [50, 64, 45], [7, 20, 29]]`.

## 16. Occlusion robustness

Source: `occlusion_sanity.csv`. This is a sanity test, not causal proof.

- **Periphery masked, centre kept:** with the central 60% box, the eye-ellipse proxy or the central 80% kept, test AUC stays within about ±0.02 of the original. ConvNeXt stays at 0.960–0.976 against 0.969 originally, with ≤ 4.5% flips.
- **Centre hidden, periphery only:** AUC falls to **chance** on both sets.
  - ConvNeXt: test 0.535 / 0.471, dev 0.511 / 0.520.
  - DenseNet: test 0.535 / 0.490, dev 0.492 / 0.491.
  - The outputs become uncalibrated and out of distribution; for example, ConvNeXt specificity drops to 0.08–0.28.
- **DenseNet121 is sensitive to scale:** under a central crop (zoom), test specificity falls from 0.795 to 0.513. ConvNeXt's falls from 0.923 to 0.872.
- **Interpretation:** discrimination depends on the central eye region, and periphery, skin and background alone carry no ranking signal. The test cannot show that the *lesion* specifically is used; retraction fingers also overlap the central region.

## 17. Grad-CAM explainability

Sources: `EXPLAINABILITY_REPORT.md`, `gradcam_region_summary.csv`.

- **True positives:** the CAM peak lies inside the eye-ellipse proxy in 24/24 (ConvNeXt) and 26/27 (DenseNet) images. About 64% of the CAM mass is in the ellipse (uniform attention: 0.31), and 11% is on the border. Visually, the hot spots sit on the conjunctival/limbal wedge where a lesion is visible.
- **True negatives:** the map is diffuse over skin, brow and corners.
- **Errors:**
  - Two of ConvNeXt's 3 FPs are lid-retraction images, and 2 of 3 are blur-flagged.
  - FNs show off-lesion attention (lid, brow, lateral canthus).
- **Limits:** Grad-CAM does not prove lesion use. Conjunctiva and cornea can't be separated at this resolution, and nasal/temporal side is unknowable without laterality.

## 18. Flagged-image / error analysis

Sources: `FLAGGED_IMAGE_ANALYSIS.md`, `flagged_image_*.csv`. Labels are unchanged.

- **Dev:** ConvNeXt's error rate is **32% (6/19) on label-ambiguous images** against **7% (17/244) on unflagged images**. On the "Pterygium, lesion not apparent" images it errs on 3/6, and DenseNet on 5/6.
- **Test:**
  - The test set holds 8 of the 35 label-review images; 3 of them are label-ambiguous, and both models got all 3 right.
  - Blur-flagged test images: ConvNeXt made 2 errors among 3 (both FPs).
  - Mixed-label pair P#127 / N#192: ConvNeXt gives both eyes a similar probability (0.17 / 0.18) and misses P#127.

## 19. Multimodal feasibility

**NOT PERFORMED.** No image → patient → eye → clinical-record linkage exists. No synthetic pairs were created, no BR image was assigned to a hospital patient, and no MRD/image relationship was fabricated (`MULTIMODAL_FEASIBILITY_REPORT.md`).

## 20. Limitations

- **This is internal validation:** a single, small, undocumented image source, and a 67-image test set with wide CIs.
- **Unconfirmed person groups:** they come from non-clinical AI visual screening, recall is unknown, and undetected cross-split pairs would inflate test results.
- **BR label provenance:** the labeller, reference standard and diagnostic criteria are unknown, and 22 labels are ambiguous.
- **Undocumented hospital grading:** grades are used as ordered recorded labels only, from a surgical cohort, with no image linkage.
- **Possible confounders:** apparent age and skin, lid-retraction fingers, blur, and scale sensitivity (DenseNet).
- **No external validation:** SLID is absent. Results do not transfer to slit-lamp images, other cameras or other populations.
- **Ethics** for the hospital data is not yet confirmed.

## 21. What the experiments demonstrate

**Supported by the current experiments** (all internal validation on local data):

1. **Internal image classification on BR-Pterygium.**
   - Fine-tuned CNNs discriminate the BR folder labels far above baselines (hand-crafted colour/texture features are near chance).
   - ConvNeXt-Tiny's locked-test ROC-AUC is 0.969 [0.924, 0.997], with sensitivity 0.857 [0.708, 0.967] and specificity 0.923 [0.833, 1.000].
2. **Comparison of six CNN architectures** under one protocol, with a stable development ranking at the top (ConvNeXt-Tiny) and bottom (EfficientNet-B0) across three seeds.
3. **Reproducibility and stability:** deterministic re-training, and a seed SD of about 0.01 in dev AUC.
4. **Internal hospital recorded-grade modeling.** Pre-operative variables carry modest rank-order information about the recorded grade: macro-F1 ≈ 0.43–0.47 and QWK ≈ 0.34–0.40, against 0.24–0.34 and ≈ 0 for the baselines. No learned model beats majority-class accuracy (0.574).
5. **Model error patterns:** errors concentrate in audit-flagged and label-ambiguous images, and in blur or lid-retraction images.
6. **Grad-CAM and occlusion observations:** discrimination depends on the central eye region. Periphery-only inputs give chance-level ranking, and correct-positive attention lies in the eye region.

## 22. What the experiments do NOT demonstrate

**Not yet supported:**

- Clinical validation, or diagnosis in clinical practice.
- External validation or generalisation (to other cameras, slit-lamp images or populations).
- Surgery recommendation or treatment recommendation.
- A universally valid severity classification. The grades are recorded labels on an undocumented scale, not "mild/moderate/severe".
- Image + clinical multimodal performance (no model was trained).
- Deployment readiness.
- That "No Pterygium" images are healthy controls.
- That the models use the lesion itself; Grad-CAM and occlusion are only consistent with that.
- Superiority of ConvNeXt-Tiny over DenseNet121 on independent data.

## 23. Recommended next research step

**No additional architecture or hyperparameter training is scientifically justified at this point.**

- Development results are stable across seeds, and the top-ranked model is consistent.
- The locked test set cannot resolve the remaining differences.
- Further tuning on 271 dev images would mostly fit noise in the same inferred groups and labels.

The limiting factors are **labels, grouping and independent data**, not model capacity. Next steps, in order:

1. **Human validation** (checklist §4A):
   - two reviewers confirm or reject the 61 suspected same-person pairs;
   - an ophthalmologist reviews the 22 label-ambiguous BR images and defines the "No Pterygium" task;
   - hospital: confirm ethics approval and the grading scale.
2. **Independent evaluation data:** obtain hospital anterior-segment photographs keyed by MRD + eye (which also enables multimodal work), or SLID with a confirmed licence.
   - Evaluate the **frozen** ConvNeXt-Tiny (and DenseNet121 as the pre-declared comparator) on that data **once**, without re-tuning.
3. Only if step 1 changes labels or groups materially:
   - re-run the pipeline end to end;
   - record the change as a new, versioned experiment;
   - do not overwrite this one.
   The current locked test set has been used once and should not be re-used for selection.
