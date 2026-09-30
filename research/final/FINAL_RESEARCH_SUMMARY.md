# Final Research Summary — AI-Assisted Pterygium Detection

**Date:** 2026-09-30 · **Status:** research experimentation complete; **internal validation only**.

Every number in this document is taken from saved outputs in `research/results/` and the verified reports in `research/reports/`. Nothing was re-trained or re-evaluated to produce this package.

> **Scope statement.** This is an internal, retrospective research study on one small public image dataset (BR-Pterygium, 338 images) and one hospital clinical sheet (HVD). It is **not** a clinically validated diagnostic system. It makes no treatment or surgery recommendation, and it has no multimodal image + clinical model.

---

## 1. Research problem

Pterygium is a fibrovascular growth of the conjunctiva onto the cornea. The project asked three questions:

| # | Question | Data | Outcome |
|---|---|---|---|
| 1 | Can deep learning distinguish images labelled *Pterygium* from images labelled *No Pterygium*? | BR-Pterygium images | **Done:** internal validation, locked test |
| 2 | Do pre-operative clinical variables carry information about the hospital's **recorded** grade labels (1 / 2 / 3)? | HVD clinical sheet | **Done:** exploratory, associational |
| 3 | Can images and clinical data be combined (multimodal)? | Needs image ↔ patient ↔ eye linkage | **Not possible:** no linkage exists; not attempted |

## 2. Datasets

| Dataset | Local | Unit and count | Labels | Used for |
|---|---|---|---|---|
| **BR-Pterygium** (Roboflow Universe, CC BY 4.0) | Yes | 338 unique images (138 Pterygium / 200 No Pterygium), 640×640 RGB | Folder-level presence / absence only | Image detection (Q1) |
| **HVD hospital clinical sheet** (raw CSV) | Yes | 259 records with an MRD (255 unique); 295 graded eye rows (217 patients) | Recorded grade text: `1`, `1-2`, `2`, `2-3`, `3`, `4` (scale **undocumented**) | Recorded-grade modeling (Q2) |
| SLID (slit-lamp dataset) | **No** | – | – | – |
| Hospital images | **No** (none exist locally) | – | – | – |

The BR images are external close-up periocular photographs, not slit-lamp images; this is a visual assessment, not documentation. "No Pterygium" is **not** documented as "healthy".

## 3. Data audit (key findings)

Sources: `MASTER_DATA_AUDIT_REPORT.md`, `BR_PTERYGIUM_EXPERIMENT_PREPARATION.md`, `TRAINING_DATA_READINESS_REPORT.md`.

**BR-Pterygium:**
- **Integrity:** 0 corrupted images; 338 unique SHA-256; the v1 and v2 exports are byte-identical; 0 strict near-duplicates.
- **Filename leakage:** the prefix `Co-pia-de-` appears on 138/138 Pterygium files and 0 No-Pterygium files. Filenames are therefore never stored in manifests or used by any model.
- **No patient IDs.** Non-clinical visual screening found 61 **suspected** same-person pairs (41 high, 14 moderate, 6 low confidence). High + moderate pairs give 283 groups; 5 groups contain both labels. None of this is confirmed.
- **Label questions:** 35 images flagged for ophthalmologist review, of which 22 are label-ambiguous; 4 blur flags. No label was changed.
- **Roboflow splits are unusable:** v2 `valid` has 2 Pterygium images, and suspected pairs cross the splits. They were discarded.

**HVD hospital:**
- **Source file:** the raw `.xlsx` is type-corrupted (Snellen values and grades turned into dates), so the raw CSV is canonical.
- **Excluded or dropped rows:** 63 rows without an MRD are excluded; 4 MRDs repeat; 5 exact-duplicate eye rows are dropped.
- **Surgical cohort:** 250/259 records have a surgery date, and **0 records document no surgery**. There is no negative class for surgery.
- **No images** and no image references.

## 4. Target definition

Source: `TARGET_DEFINITION_REPORT.md`.

| Task | Target | Status |
|---|---|---|
| Image | BR folder label: Pterygium (1) vs No Pterygium (0); labels unchanged | Used |
| Tabular (primary) | Recorded grade `"1"` < `"2"` < `"3"`, used as **ordered names only**; 277 eyes / 207 patients | Used |
| Tabular (sensitivity) | `1-2` / `2-3` mapped down or up; neither mapping endorsed | Sensitivity only |
| Binary severity cut-off, surgery need, grade 4 (n = 2), image severity | – | **Not used:** not supported by the data |

**The recorded grades are never renamed "mild / moderate / severe".** No document defines the scale.

## 5. Experimental protocol (summary)

The full description is in `RESEARCH_METHODOLOGY.md`.

- **Split:** person-grouped (suspected groups). A locked test set of 67 images (28 P / 39 N; 56 groups) and a dev set of 271 images (110 P / 161 N) in 5 `StratifiedGroupKFold` folds.
- **Image models:** 6 ImageNet-pretrained CNNs fine-tuned with one identical recipe, plus 3 baselines.
- **Model selection and threshold:** selection is by highest **dev out-of-fold (OOF) ROC-AUC**; the operating threshold is Youden J on dev OOF. The protocol was frozen (config and manifest SHA-256 recorded) **before** the locked test set was opened.
- **Locked test:** evaluated **once** (2026-09-29 18:39:47 UTC). A script lock prevents re-runs.
- **Seed stability:** 4 leading CNNs × 3 seeds = 12 dev-CV runs; the test set was not used.
- **Post-hoc analyses** (read-only, on frozen models): Grad-CAM, occlusion sanity test, flagged-image error analysis.
- **Tabular:** 5-fold `StratifiedGroupKFold` grouped by MRD × 5 seeds; preprocessing inside the pipeline; hyperparameters fixed a priori.

## 6. Models evaluated

| Type | Models |
|---|---|
| Image baselines | Majority class; hand-crafted colour/texture + logistic regression; frozen ImageNet ResNet18 features + logistic regression |
| Fine-tuned CNNs (deep learning) | ResNet18, ResNet50, DenseNet121, EfficientNet-B0, MobileNetV3-Large, ConvNeXt-Tiny |
| Tabular baselines | Majority class, stratified random |
| Tabular ML | Multinomial logistic regression, proportional-odds ordinal logistic regression, random forest, LightGBM, RBF-SVM |

## 7. Image results

### 7.1 Development (dev OOF, n = 271; the model-selection data)

The headline values are primary-seed dev OOF AUCs [95% group-bootstrap CI]:

| Model | Dev OOF AUC |
|---|---|
| **ConvNeXt-Tiny** | **0.957 [0.928, 0.981]** |
| DenseNet121 | 0.892 [0.850, 0.929] |
| ResNet50 | 0.884 [0.837, 0.924] |
| MobileNetV3-Large | 0.852 [0.802, 0.896] |
| EfficientNet-B0 | 0.834 [0.782, 0.885] |
| ResNet18 | 0.833 [0.782, 0.879] |
| Frozen ResNet18 + LR | 0.757 [0.697, 0.815] |
| Hand-crafted + LR | 0.527 [0.455, 0.595] |

**Model selected** under the predefined rule: **ConvNeXt-Tiny** (`artifacts/image/PROTOCOL_FROZEN.json`).

### 7.2 Three-seed stability (dev CV only; 12/12 runs complete and independently re-verified)

| Model | AUC (seeds 20261001 / 02 / 03) | Mean ± SD | Min–max |
|---|---|---|---|
| **ConvNeXt-Tiny** | 0.957 / 0.937 / 0.949 | **0.948 ± 0.010** | 0.937–0.957 |
| DenseNet121 | 0.892 / 0.911 / 0.909 | 0.904 ± 0.010 | 0.892–0.911 |
| ResNet50 | 0.884 / 0.898 / 0.913 | 0.898 ± 0.014 | 0.884–0.913 |
| EfficientNet-B0 | 0.834 / 0.853 / 0.844 | 0.844 ± 0.009 | 0.834–0.853 |

**Findings:**
- ConvNeXt-Tiny is first at every seed, and its lowest AUC is above every other model's highest.
- EfficientNet-B0 is last at every seed.
- DenseNet121 and ResNet50 swap second and third place and can't be told apart.
- 8 of the 9 paired seed-level CIs for ConvNeXt's margin exclude 0. The exception is ConvNeXt − DenseNet121 at seed 20261002: +0.026 [−0.010, +0.059].
- Re-training at the primary seed reproduced the stored OOF probabilities exactly (maximum difference 0.0).

### 7.3 Locked internal test (n = 67; evaluated once)

| Model | ROC-AUC [95% CI] | Sensitivity [CI] | Specificity [CI] | TP / FN / TN / FP |
|---|---|---|---|---|
| **ConvNeXt-Tiny** (selected) | **0.969 [0.924, 0.997]** | 0.857 [0.708, 0.967] | 0.923 [0.833, 1.000] | 24 / 4 / 36 / 3 |
| DenseNet121 | 0.967 [0.915, 0.999] | 0.964 [0.885, 1.000] | 0.795 [0.650, 0.929] | 27 / 1 / 31 / 8 |
| MobileNetV3-Large | 0.936 [0.859, 0.989] | 0.821 [0.682, 0.958] | 0.872 [0.767, 0.970] | 23 / 5 / 34 / 5 |
| ResNet50 | 0.922 [0.842, 0.980] | 0.679 [0.500, 0.849] | 0.923 [0.838, 1.000] | 19 / 9 / 36 / 3 |
| ResNet18 | 0.892 [0.798, 0.964] | 0.750 [0.571, 0.926] | 0.821 [0.682, 0.946] | 21 / 7 / 32 / 7 |
| EfficientNet-B0 | 0.797 [0.670, 0.899] | 0.643 [0.448, 0.826] | 0.718 [0.564, 0.854] | 18 / 10 / 28 / 11 |
| Frozen ResNet18 + LR | 0.762 [0.644, 0.865] | 0.643 [0.454, 0.815] | 0.667 [0.515, 0.811] | 18 / 10 / 26 / 13 |
| Hand-crafted + LR | 0.566 [0.420, 0.715] | 0.607 [0.429, 0.781] | 0.564 [0.400, 0.739] | 17 / 11 / 22 / 17 |
| Majority | 0.500 | 0.000 | 1.000 | 0 / 28 / 39 / 0 |

- **ConvNeXt-Tiny vs DenseNet121 on test:** paired AUC difference +0.002 [−0.035, +0.045]. The test set **cannot separate them**.
- **Operating-point trade-off:** at their dev-derived thresholds, DenseNet121 is more sensitive (1 FN vs 4) and ConvNeXt-Tiny more specific (3 FP vs 8).
- **Pre-specified sensitivity subsets:**
  - excluding the 3 label-ambiguous test images, ConvNeXt sensitivity / specificity is 0.852 / 0.919;
  - excluding the 1 test image with a low-confidence link to dev, it is 0.857 / 0.921.

## 8. Hospital recorded-grade (severity) results — exploratory

Source: `SEVERITY_EXPERIMENT_REPORT.md`, `tabular_model_comparison.csv`. The strict set is 277 eyes / 207 patients. Values are 5-seed means; the macro-F1 CI is from a 2,000-resample patient bootstrap at seed 11.

| Model | Accuracy | Balanced acc. | Macro-F1 (mean ± SD) [CI] | QWK (mean ± SD) |
|---|---:|---:|---|---|
| Majority baseline | **0.574** | 0.333 | 0.243 ± 0.000 [0.226, 0.259] | 0.000 |
| Stratified random | 0.414 | 0.327 | 0.326 ± 0.023 [0.288, 0.401] | −0.028 ± 0.056 |
| Logistic (multinomial) | 0.430 | 0.491 | 0.433 ± 0.019 [0.370, 0.491] | 0.362 ± 0.035 |
| Ordinal logistic (prop. odds) | 0.462 | **0.517** | 0.463 ± 0.016 [0.399, 0.524] | **0.396 ± 0.021** |
| Random forest | 0.506 | 0.482 | **0.474 ± 0.022** [0.406, 0.538] | 0.365 ± 0.029 |
| LightGBM | 0.488 | 0.482 | 0.463 ± 0.015 [0.409, 0.532] | 0.327 ± 0.018 |
| SVM (RBF) | 0.443 | 0.500 | 0.445 ± 0.015 [0.394, 0.513] | 0.367 ± 0.013 |

**Findings:**
- The learned models beat both baselines on balanced accuracy, macro-F1 and QWK, so pre-operative variables carry **modest rank-order information** about the recorded grade.
- **No learned model beats majority-class accuracy (0.574).**
- The models are not distinguishable from one another; their CIs overlap.
- BCVA logMAR is the most informative feature by permutation importance. This is an association, not a mechanism.
- **This is not a validated severity classifier.**

## 9. Explainability (Grad-CAM)

Source: `EXPLAINABILITY_REPORT.md`, `gradcam_region_summary.csv`. Grad-CAM is averaged over the 5 fold models on the 67 test images.

- **ConvNeXt-Tiny true positives:** the CAM peak lies inside the eye-ellipse proxy in **24/24** images. 64% of CAM mass is in the ellipse (0.31 would be uniform), and 11% is on the border.
- **True negatives:** the map is diffuse over skin, brow and corners.
- **False positives:** 2 of ConvNeXt's 3 FPs are lid-retraction images, and 2 of 3 are blur-flagged.
- **False negatives:** attention falls off the lesion (lid, brow, lateral canthus).
- **Grad-CAM is a qualitative interpretability aid. It does not prove that the model uses the lesion.**

## 10. Robustness (occlusion sanity test)

Source: `OCCLUSION_SANITY_REPORT.md`, `occlusion_sanity.csv`.

| ConvNeXt-Tiny (test) | ROC-AUC |
|---|---:|
| Original | 0.969 |
| Keep central 60% box | 0.960 |
| Keep eye-ellipse proxy | 0.961 |
| Mask 10% border | 0.976 |
| **Hide central box (periphery only)** | **0.535** |
| **Hide eye ellipse** | **0.471** |

- **Hiding the central ocular region drops discrimination to chance** for both models on both sets. Keeping only the centre preserves it within about ±0.02.
- DenseNet121 is sensitive to scale: under a central crop its test specificity drops from 0.795 to 0.513.
- **Limits of this evidence:** the test is geometric and non-causal, and it cannot show that the *lesion specifically* is used.

## 11. Error analysis

Source: `FLAGGED_IMAGE_ANALYSIS.md`.

- **Dev errors concentrate on label-ambiguous images.** ConvNeXt's dev error rate is **32% (6/19)** on those images against **7% (17/244)** on unflagged images. For "Pterygium, lesion not apparent" images it errs on 3/6, and DenseNet on 5/6.
- **Test:** both models got all 3 label-ambiguous test images right. ConvNeXt made 2 errors (both FPs) among the 3 blur-flagged test images.
- **Mixed-label suspected same-person pair (P#127 / N#192):** ConvNeXt gives both eyes a similar probability (0.17 / 0.18) and misses P#127. This is consistent with person-level appearance influencing the output. One pair proves nothing.

## 12. Multimodal feasibility

**Not performed.** No image → patient → eye → clinical-record linkage exists. No synthetic pairs were created, and no BR image was assigned to a hospital patient (`MULTIMODAL_FEASIBILITY_REPORT.md`).

## 13. Limitations

The full treatment is in `CLINICAL_LIMITATIONS_AND_VALIDATION.md`.

- **Data:** one small, undocumented image source, and a 67-image test set with wide CIs.
- **Grouping:** person groups are inferred and not confirmed.
- **Labels:** BR labels have unknown provenance and include 22 ambiguous images. The hospital grades are undocumented, and the hospital data is a surgical cohort only.
- **No external validation**, and no slit-lamp images.
- **Possible confounders:** lid retraction, blur, apparent age, and scale sensitivity.
- **Ethics** for the hospital data is not yet confirmed.

## 14. Clinical validation requirements

1. An ophthalmologist reviews the 22 label-ambiguous BR images and defines what "No Pterygium" means.
2. Two independent reviewers confirm or reject the 61 suspected same-person pairs.
3. The hospital grading scale, the grader and the protocol are documented, and ethics approval is confirmed.
4. Independent evaluation data is obtained: hospital anterior-segment photographs keyed by MRD + eye, or SLID with a confirmed licence. The **frozen** ConvNeXt-Tiny (with DenseNet121 as the pre-declared comparator) is evaluated once on it, without re-tuning.

## 15. Final conclusions

1. On BR-Pterygium, under a person-grouped, locked-test protocol, fine-tuned CNNs discriminate the folder labels far above the baselines.
2. **ConvNeXt-Tiny** was selected under the predefined development-only model-selection protocol, because it achieved the highest development OOF ROC-AUC. The three-seed stability analysis confirmed that it had the highest and most consistent development OOF AUC across all three seeds: **0.948 ± 0.010**. Its locked-test ROC-AUC was **0.969 [0.924, 0.997]**, with sensitivity 0.857 and specificity 0.923.
3. On the locked test set, ConvNeXt-Tiny's ROC-AUC was **not statistically distinguishable** from DenseNet121's: paired difference +0.002 [−0.035, +0.045]. This is not evidence of clinical superiority.
4. Occlusion and Grad-CAM are **consistent with** reliance on the central ocular region. They do not prove that the lesion is used.
5. Pre-operative clinical variables carry modest rank-order information about the **recorded** hospital grade. No clinical severity meaning is established.
6. **No additional architecture or hyperparameter training is justified.** The limiting factors are labels, grouping and independent data.
7. The next phase is a **minimal research-demonstration frontend** that runs the frozen ConvNeXt-Tiny with the exact evaluation preprocessing (see `README.md`).
