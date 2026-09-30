# Image Model Comparison — BR-Pterygium Binary Detection

**Date:** 2026-09-30. **Status: internal validation on a single, small, undocumented source. Not a clinical result.**

- **Task:** folder label *Pterygium* vs *No Pterygium* on external close-up eye photographs. "No Pterygium" is not "healthy" (checklist B3).
- **Split:** person-grouped (suspected groups, **not human-confirmed**). Dev is 271 images (110 Pterygium / 161 No Pterygium) in 5 CV folds. The locked test set is 67 images (28 Pterygium / 39 No Pterygium) in 56 groups.
- **Data files:** `research/results/image_model_comparison.csv`, `image_test_sensitivity.csv`, `image_training_history.csv`, `image_cv_summary.csv`, `image_error_analysis.csv`, `gradcam_attention_summary.csv`.
- **Figures:** `research/results/figures/roc_calibration_dev_oof.svg`, `roc_calibration_locked_test.svg`.

## 1. Protocol (predefined; frozen before the test set was opened)

- **Configuration:** `research/modeling/configs/image_train.yaml`. SHA-256 `d14713a5…` is recorded in `artifacts/image/PROTOCOL_FROZEN.json` (frozen 2026-09-29 18:37 UTC).
- **Models:** 6 ImageNet-pretrained CNNs, all fine-tuned end to end with the identical recipe:
  - input 224 px; AdamW, lr 1e-4, cosine schedule with 2 warm-up epochs;
  - class-weighted cross-entropy; at most 30 epochs;
  - early stopping on validation loss (patience 8); the best-validation-loss checkpoint is kept;
  - conservative augmentation: crop scale 0.85–1, flip, ±10° rotation, 5% translation, mild brightness/contrast/saturation. **Hue is never changed.**
- **Baselines:** majority class; hand-crafted colour/texture features with logistic regression; frozen ImageNet ResNet18 features with logistic regression.
- **Model selection:** highest **dev out-of-fold (OOF) ROC-AUC** among the fine-tuned CNNs. Sensitivity, specificity and Brier are secondary criteria. The test set was not consulted.
- **Operating threshold:** Youden's J on pooled dev OOF predictions, chosen per model **on dev only**, and then applied unchanged to the test set.
- **Final model per architecture:** the mean probability of its 5 fold checkpoints.
- **Locked test:** evaluated **once** for all 9 models (2026-09-29 18:39 UTC, `artifacts/image/TEST_EVALUATED.json`). The script refuses a second run.
- **Uncertainty:** 95% CIs from 2,000 bootstrap resamples of **suspected-person groups**.

## 2. Results

### 2.1 Dev out-of-fold (model-selection data; n = 271)

| Model | ROC-AUC [95% CI] | PR-AUC | Sensitivity [CI] | Specificity [CI] | PPV | NPV | F1 | Accuracy | Brier | ECE | Threshold |
|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|---:|
| Majority baseline | 0.463 † | 0.384 | 0.000 | 1.000 | – | 0.594 | 0.000 | 0.594 | 0.242 | 0.021 | 0.50 |
| Hand-crafted colour/texture + LR | 0.527 [0.455, 0.595] | 0.423 | 0.500 [0.402, 0.598] | 0.627 [0.546, 0.702] | 0.478 | 0.647 | 0.489 | 0.576 | 0.290 | 0.191 | 0.50 |
| Frozen ResNet18 + LR | 0.757 [0.697, 0.815] | 0.683 | 0.718 [0.633, 0.803] | 0.702 [0.628, 0.772] | 0.622 | 0.785 | 0.667 | 0.708 | 0.232 | 0.188 | 0.44 |
| ResNet18 | 0.833 [0.782, 0.879] | 0.796 | 0.764 [0.683, 0.844] | 0.783 [0.722, 0.844] | 0.706 | 0.829 | 0.734 | 0.775 | 0.172 | 0.099 | 0.57 |
| ResNet50 | 0.884 [0.837, 0.924] | 0.858 | 0.736 [0.653, 0.818] | 0.901 [0.846, 0.948] | 0.835 | 0.833 | 0.783 | 0.834 | 0.137 | 0.067 | 0.59 |
| DenseNet121 | 0.892 [0.850, 0.929] | 0.869 | 0.882 [0.821, 0.939] | 0.745 [0.679, 0.812] | 0.703 | 0.902 | 0.782 | 0.801 | 0.130 | 0.055 | 0.33 |
| EfficientNet-B0 | 0.834 [0.782, 0.885] | 0.814 | 0.673 [0.588, 0.762] | 0.851 [0.787, 0.908] | 0.755 | 0.792 | 0.712 | 0.779 | 0.160 | 0.079 | 0.53 |
| MobileNetV3-Large | 0.852 [0.802, 0.896] | 0.824 | 0.609 [0.515, 0.703] | 0.938 [0.900, 0.972] | 0.870 | 0.778 | 0.717 | 0.804 | 0.153 | 0.073 | 0.58 |
| **ConvNeXt-Tiny** | **0.957 [0.928, 0.981]** | **0.955** | **0.909 [0.848, 0.959]** | **0.919 [0.875, 0.959]** | 0.885 | 0.937 | **0.897** | 0.915 | **0.071** | 0.037 | 0.37 |

† The majority baseline outputs each training fold's prevalence as a constant probability. Pooling these fold-specific constants gives an AUC slightly below 0.5; it has no discriminative ability.

### 2.2 Locked internal test (n = 67; evaluated once)

| Model | ROC-AUC [95% CI] | PR-AUC | Sensitivity [CI] | Specificity [CI] | PPV | NPV | F1 | Accuracy | Brier | ECE | TP / FN / TN / FP |
|---|---|---:|---|---|---:|---:|---:|---:|---:|---:|---|
| Majority baseline | 0.500 | 0.418 | 0.000 | 1.000 | – | 0.582 | 0.000 | 0.582 | 0.243 | 0.012 | 0 / 28 / 39 / 0 |
| Hand-crafted + LR | 0.566 [0.420, 0.715] | 0.477 | 0.607 [0.429, 0.781] | 0.564 [0.400, 0.739] | 0.500 | 0.667 | 0.548 | 0.582 | 0.260 | 0.189 | 17 / 11 / 22 / 17 |
| Frozen ResNet18 + LR | 0.762 [0.644, 0.865] | 0.737 | 0.643 [0.454, 0.815] | 0.667 [0.515, 0.811] | 0.581 | 0.722 | 0.610 | 0.657 | 0.265 | 0.267 | 18 / 10 / 26 / 13 |
| ResNet18 | 0.892 [0.798, 0.964] | 0.880 | 0.750 [0.571, 0.926] | 0.821 [0.682, 0.946] | 0.750 | 0.821 | 0.750 | 0.791 | 0.142 | 0.115 | 21 / 7 / 32 / 7 |
| ResNet50 | 0.922 [0.842, 0.980] | 0.920 | 0.679 [0.500, 0.849] | 0.923 [0.838, 1.000] | 0.864 | 0.800 | 0.760 | 0.821 | 0.116 | 0.129 | 19 / 9 / 36 / 3 |
| DenseNet121 | 0.967 [0.915, 0.999] | 0.962 | **0.964 [0.885, 1.000]** | 0.795 [0.650, 0.929] | 0.771 | 0.969 | 0.857 | 0.866 | 0.079 | 0.118 | 27 / **1** / 31 / 8 |
| EfficientNet-B0 | 0.797 [0.670, 0.899] | 0.767 | 0.643 [0.448, 0.826] | 0.718 [0.564, 0.854] | 0.621 | 0.737 | 0.632 | 0.687 | 0.190 | 0.162 | 18 / 10 / 28 / 11 |
| MobileNetV3-Large | 0.936 [0.859, 0.989] | 0.936 | 0.821 [0.682, 0.958] | 0.872 [0.767, 0.970] | 0.821 | 0.872 | 0.821 | 0.851 | 0.119 | 0.159 | 23 / 5 / 34 / 5 |
| **ConvNeXt-Tiny** (selected on dev) | **0.969 [0.924, 0.997]** | **0.965** | 0.857 [0.708, 0.967] | **0.923 [0.833, 1.000]** | 0.889 | 0.900 | **0.873** | **0.896** | **0.066** | 0.066 | 24 / 4 / 36 / **3** |

### 2.3 Test sensitivity analyses (pre-specified; computed from the stored test predictions)

| Model | Full test (n = 67) sens / spec | Excluding 3 label-ambiguous test images (n = 64) | Excluding 1 test image with a low-confidence link to dev (n = 66) |
|---|---|---|---|
| ConvNeXt-Tiny | 0.857 / 0.923 | 0.852 / 0.919 | 0.857 / 0.921 |
| DenseNet121 | 0.964 / 0.795 | 0.963 / 0.784 | 0.964 / 0.789 |
| ResNet50 | 0.679 / 0.923 | 0.704 / 0.919 | 0.679 / 0.921 |

Conclusions are unchanged. (Correction note: the first run of this analysis joined the audit list on a mismatched ID column and excluded nothing. It was fixed and recomputed from the stored predictions; no model was re-run.)

## 3. Interpretation under the predefined criteria

1. **ConvNeXt-Tiny performed strongest under the predefined criterion:**
   - It had the highest dev OOF ROC-AUC, 0.957 [0.928, 0.981], and its CI does not overlap DenseNet121's (0.892 [0.850, 0.929]) or ResNet50's.
   - It was also best on dev sensitivity, specificity, F1 and Brier together.
   - On the locked test set it had the highest ROC-AUC, specificity, F1, accuracy and Brier.
2. **The trade-off against DenseNet121:**

   | Model | Test sensitivity | Test specificity | False negatives | False positives |
   |---|---:|---:|---:|---:|
   | DenseNet121 | 0.964 | 0.795 | 1 | 8 |
   | ConvNeXt-Tiny | 0.857 | 0.923 | 4 | 3 |

   - For a screening use where missed cases matter most, DenseNet121's dev-derived operating point is more sensitive, at the cost of specificity.
   - With 28 positive test images, the sensitivity CIs overlap ([0.885, 1.000] vs [0.708, 0.967]). The test set **cannot** establish that either model is more sensitive.
   - The operating point is a threshold choice. ConvNeXt's dev ROC curve would also allow a higher-sensitivity threshold, but that choice must be made on dev data, not test data.
3. **Test results are noisy.** Several CNNs score higher on test than on dev (e.g. ResNet18 0.892 vs 0.833, MobileNetV3 0.936 vs 0.852). Test CIs span 0.1–0.2 AUC.
   - Dev and test also measure slightly different things: each dev prediction comes from a single fold model, while test predictions come from the 5-model ensemble.
   - Dev OOF estimates are mildly **optimistic**, because the validation fold also drove early stopping.
4. **The baselines behave as the audit expected:**
   - Global colour/texture features are near chance (dev 0.527, test 0.566), so there is no simple photometric shortcut.
   - Frozen generic features reach only ~0.76. Fine-tuning is responsible for most of the performance.
5. **Calibration:**
   - ConvNeXt-Tiny has the lowest Brier score (dev 0.071, test 0.066) and ECE (0.037 / 0.066).
   - Other CNNs have ECE of 0.12–0.16 on test.
   - With n = 67 the calibration curves are coarse. Probabilities should not be read as clinical risk.

## 4. Explainability (Grad-CAM) and error analysis

**Method:**
- Grad-CAM of the Pterygium logit at the last feature stage, averaged over the 5 fold models, computed on the locked test set.
- Example panels (TP, TN, FP, FN) are in `artifacts/image/gradcam/*_examples.png`. They are git-ignored because they contain patient eye images.

**Attention proxy:** the share of Grad-CAM mass inside the central 50% × 50% box, where the eye is usually framed. Uniform attention gives 0.25.

| Model | TP | TN | FP | FN |
|---|---:|---:|---:|---:|
| ConvNeXt-Tiny | **0.60** (n = 24) | 0.19 (36) | 0.46 (3) | 0.33 (4) |
| DenseNet121 | **0.57** (27) | 0.10 (31) | 0.36 (8) | 0.34 (1) |

**Visual inspection** (non-clinical, ConvNeXt, 3 examples per outcome):
- True positives: attention is concentrated over the visible conjunctival/limbal lesion area.
- True negatives: the Pterygium-class map is weak and diffuse over periocular skin, which is expected when there is no Pterygium evidence.
- False positives: two of the three are images with **fingers retracting the lids**, with attention on the nasal conjunctiva.
- False negatives: attention falls on the lateral canthus or brow skin rather than the eye.

This is **partial, not conclusive**, evidence that correct positive predictions rely on the eye region rather than on periocular skin or apparent age. The central-box statistic is a crude proxy, not lesion localisation; no lesion masks exist. The occlusion test proposed in BR-PREP §7 has not been run yet.

**Error analysis** (`image_error_analysis.csv`, ConvNeXt-Tiny):
- On dev OOF, the error rate is **3/6 (50%)** for Pterygium-labelled images where the audit saw no apparent lesion, and 1/5 for "lesion uncertain".
- It is 2/8 for "possible limbal lesion" in the No Pterygium class, against 17/244 (7%) for unflagged images.
- So the model disagrees mostly on the images whose labels are already questioned. This is consistent with, but does not prove, label noise in those images; it is not evidence that the model is right.
- On the test set, the counts per stratum are too small (1–3 images) to interpret.

## 5. Limitations

- **Single seed and small data:** one training seed per architecture, 338 images, a 67-image test set and wide CIs. Seed-to-seed variability of the ranking is not yet measured.
- **Unconfirmed grouping:** person groups come from non-clinical visual screening. Undetected same-person pairs across dev and test would inflate test results.
- **Unverified labels:** labels are folder-level and not ophthalmologist-verified. 35 are flagged, and the reference standard is unknown.
- **Single source:** one undocumented source (Roboflow upload), stretch-resized to 640 px.
- **Possible confounders remain:** apparent age, skin texture, and finger retraction. Grad-CAM mitigates this only partly.
- **No external validation:** SLID is unavailable, and results do not transfer to slit-lamp images or other populations.

## 6. What may be claimed

On this dataset, with inferred person grouping and internal validation only:
- fine-tuned CNNs discriminate the BR "Pterygium" and "No Pterygium" folder labels well above the baselines;
- ConvNeXt-Tiny was strongest under the predefined dev criterion and on the locked internal test set (AUC 0.969 [0.924, 0.997]).

**Not** claimable:
- clinical diagnostic accuracy;
- screening readiness;
- generalisation to other cameras, slit-lamp images or populations;
- superiority of one CNN over another in sensitivity (the CIs overlap).

## Correction note (2026-09-30)

§4 describes false-positive attention as "on the nasal conjunctiva". BR records no eye laterality, so an image side can't be mapped to nasal or temporal. It should read "on the conjunctiva beside a canthus".

The post-training robustness phase has been added:
- `POST_TRAINING_VERIFICATION.md`
- `IMAGE_SEED_STABILITY.md`
- `OCCLUSION_SANITY_REPORT.md`
- `EXPLAINABILITY_REPORT.md`
- `FINAL_INTERNAL_EXPERIMENT_REPORT.md`

The numbers in this report were re-verified and are unchanged.
