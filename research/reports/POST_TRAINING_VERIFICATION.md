# Post-Training Verification

**Date:** 2026-09-30.

**Method:** read-only re-derivation from saved outputs. No model was re-trained or re-run for this report, the locked test set was not re-evaluated, and the test lock (`artifacts/image/TEST_EVALUATED.json`) is unchanged.

**Tools:**
- Inline checks against `br_split_primary.csv`, `image_index.parquet`, `PROTOCOL_FROZEN.json`, `TEST_EVALUATED.json`, and each model's `oof.csv` / `test_predictions.csv`.
- `research/modeling/post_training/paired_comparison.py`: paired bootstrap on stored predictions.

## 1. Dataset and split counts

| Item | Expected | Verified | Source |
|---|---:|---:|---|
| BR images | 338 | **338** | manifest and raw-folder index |
| Pterygium | 138 | **138** | both |
| No Pterygium | 200 | **200** | both |
| Dev | 271 | **271** (110 P / 161 N) | manifest |
| Locked test | 67 | **67** | manifest |
| Test positives | 28 | **28** | manifest |
| Test negatives | 39 | **39** | manifest |

Two further checks:
- The test predictions of all 9 models contain exactly the 67 manifest test image IDs.
- **No test image ID appears in any dev OOF file.**

## 2. Test isolation and model selection

| Check | Result |
|---|---|
| Protocol frozen (thresholds, selected model, config hash, manifest hash) | 2026-09-29 18:37:24 UTC |
| Locked test evaluated | 2026-09-29 18:39:47 UTC, **after** the freeze |
| Selection rule | Highest dev OOF ROC-AUC among fine-tuned CNNs |
| Selected model | **ConvNeXt-Tiny** (dev OOF AUC 0.957). It is also the argmax of dev AUC recomputed now. |
| Thresholds | Youden J on dev OOF, recorded in the protocol before the test run. The test metrics were recomputed with these thresholds and match the CSV exactly. |
| Test re-runs | 0. The single later step, `--stage test-sensitivity`, only re-sliced the **stored** test predictions after the label-review ID bug fix. |

**Conclusion:** the test set was not used for model selection or threshold choice.

## 3. Headline results (recomputed from stored predictions and identical to `image_model_comparison.csv`)

| Model | Set | ROC-AUC [95% CI] | Sensitivity [CI] | Specificity [CI] | F1 | Brier |
|---|---|---|---|---|---:|---:|
| ConvNeXt-Tiny | dev OOF | 0.957 [0.928, 0.981] | 0.909 [0.848, 0.959] | 0.919 [0.875, 0.959] | 0.897 | 0.071 |
| ConvNeXt-Tiny | test | **0.969 [0.924, 0.997]** | **0.857 [0.708, 0.967]** | **0.923 [0.833, 1.000]** | 0.873 | 0.066 |
| DenseNet121 | dev OOF | 0.892 [0.850, 0.929] | 0.882 [0.821, 0.939] | 0.745 [0.679, 0.812] | 0.782 | 0.130 |
| DenseNet121 | test | 0.967 [0.915, 0.999] | 0.964 [0.885, 1.000] | 0.795 [0.650, 0.929] | 0.857 | 0.079 |

**Baselines** (test ROC-AUC):

| Baseline | Test ROC-AUC |
|---|---:|
| Majority | 0.500 |
| Hand-crafted colour/texture + logistic regression | 0.566 [0.420, 0.715] |
| Frozen ResNet18 + logistic regression | 0.762 [0.644, 0.865] |

The dev values are 0.463†, 0.527 and 0.757. († is an artefact of pooling constant, fold-specific predictions.)

## 4. Paired ConvNeXt-Tiny − DenseNet121 differences

These use 5,000 group-bootstrap resamples on the stored predictions, with each model at its frozen threshold (`research/results/image_paired_comparison.csv`).

| Metric | Dev OOF diff [95% CI] | Test diff [95% CI] |
|---|---|---|
| ROC-AUC | **+0.065 [+0.035, +0.097]** | +0.002 [−0.035, +0.045] |
| Sensitivity | +0.027 [−0.025, +0.082] | −0.107 [−0.240, 0.000] |
| Specificity | **+0.174 [+0.109, +0.241]** | +0.128 [0.000, +0.283] |
| F1 | **+0.115 [+0.067, +0.167]** | +0.016 [−0.080, +0.120] |
| Brier | **−0.058 [−0.080, −0.038]** | −0.013 [−0.053, +0.024] |

- On dev, at a single seed, ConvNeXt-Tiny's advantage in AUC, specificity, F1 and calibration is outside sampling noise.
- On the 67-image test set **no difference is resolvable**: every CI includes 0.
- The dev advantage is re-checked across seeds in `IMAGE_SEED_STABILITY.md`.

## 5. Issues found during verification

- None in the primary results.
- The previously fixed label-review ID bug is described in `IMAGE_MODEL_COMPARISON.md` §2.3. Its corrected output was re-verified: 22 ambiguous images in total, of which **3 are in the test set**.
