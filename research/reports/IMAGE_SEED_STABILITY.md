# Image Seed Stability (Dev CV Only)

**Date:** 2026-09-30.

**Scope:** a development/CV stability analysis. **The locked test set was not used**, and no model, threshold or split was changed.

**What was held fixed:**
- The only protocol change is the random seed (`train_cv.py --seed`). The primary split, preprocessing, augmentation, recipe, metrics and threshold rule (Youden J on that run's own dev OOF) are unchanged.
- Outputs went to `artifacts/image_seed_stability/seed*/` (git-ignored). The primary run's files were not touched; SHA-256 checks are in §5.

**Source files:**
- `research/results/image_seed_stability.csv`
- `image_seed_paired_auc.csv`
- `image_seed_rerun_reproducibility.csv`
- Script: `research/modeling/post_training/seed_stability.py`

**Runs:** 4 models × 3 seeds (20261001, 20261002, 20261003) = **12 runs, all completed**. Each run is 5-fold CV on the same 271 dev images.

## 1. Per-seed dev OOF results

Macro-F1 is the mean of the two per-class F1 scores. Sensitivity and specificity are at the run's own dev Youden threshold.

| Model | Seed | AUC | PR-AUC | Macro-F1 | Sensitivity | Specificity | Bal. acc. | Brier |
|---|---|---:|---:|---:|---:|---:|---:|---:|
| ConvNeXt-Tiny | 20261001 | 0.957 | 0.955 | 0.912 | 0.909 | 0.919 | 0.914 | 0.071 |
| ConvNeXt-Tiny | 20261002 | 0.937 | 0.922 | 0.895 | 0.936 | 0.870 | 0.903 | 0.081 |
| ConvNeXt-Tiny | 20261003 | 0.949 | 0.948 | 0.894 | 0.918 | 0.882 | 0.900 | 0.080 |
| DenseNet121 | 20261001 | 0.892 | 0.869 | 0.799 | 0.882 | 0.745 | 0.814 | 0.130 |
| DenseNet121 | 20261002 | 0.911 | 0.897 | 0.838 | 0.864 | 0.826 | 0.845 | 0.121 |
| DenseNet121 | 20261003 | 0.909 | 0.896 | 0.846 | 0.882 | 0.826 | 0.854 | 0.116 |
| ResNet50 | 20261001 | 0.884 | 0.858 | 0.824 | 0.736 | 0.901 | 0.818 | 0.137 |
| ResNet50 | 20261002 | 0.898 | 0.874 | 0.824 | 0.864 | 0.801 | 0.832 | 0.131 |
| ResNet50 | 20261003 | 0.913 | 0.898 | 0.848 | 0.773 | 0.913 | 0.843 | 0.115 |
| EfficientNet-B0 | 20261001 | 0.834 | 0.814 | 0.766 | 0.673 | 0.851 | 0.762 | 0.160 |
| EfficientNet-B0 | 20261002 | 0.853 | 0.839 | 0.789 | 0.736 | 0.839 | 0.787 | 0.147 |
| EfficientNet-B0 | 20261003 | 0.844 | 0.824 | 0.788 | 0.782 | 0.801 | 0.792 | 0.152 |

## 2. Mean ± SD over the 3 seeds

| Model | AUC | Macro-F1 | Sensitivity | Specificity | Bal. acc. | Brier | AUC range |
|---|---|---|---|---|---|---|---|
| **ConvNeXt-Tiny** | **0.948 ± 0.010** | **0.900 ± 0.010** | **0.921 ± 0.014** | **0.890 ± 0.026** | **0.906 ± 0.007** | **0.077 ± 0.005** | 0.937–0.957 |
| DenseNet121 | 0.904 ± 0.010 | 0.828 ± 0.025 | 0.876 ± 0.010 | 0.799 ± 0.047 | 0.837 ± 0.021 | 0.122 ± 0.007 | 0.892–0.911 |
| ResNet50 | 0.898 ± 0.014 | 0.832 ± 0.014 | 0.791 ± 0.066 | 0.872 ± 0.061 | 0.831 ± 0.012 | 0.127 ± 0.011 | 0.884–0.913 |
| EfficientNet-B0 | 0.844 ± 0.009 | 0.781 ± 0.013 | 0.730 ± 0.055 | 0.830 ± 0.026 | 0.780 ± 0.016 | 0.153 ± 0.007 | 0.834–0.853 |

## 3. ConvNeXt-Tiny AUC margin per seed

Paired differences on the same 271 dev images, with 95% CIs from 2,000 suspected-person-group bootstrap resamples.

| Seed | − DenseNet121 | − ResNet50 | − EfficientNet-B0 |
|---|---|---|---|
| 20261001 | +0.065 [+0.035, +0.098] | +0.073 [+0.040, +0.110] | +0.123 [+0.081, +0.166] |
| 20261002 | +0.026 [**−0.010**, +0.059] | +0.039 [+0.001, +0.071] | +0.085 [+0.045, +0.128] |
| 20261003 | +0.040 [+0.011, +0.073] | +0.036 [+0.009, +0.067] | +0.105 [+0.062, +0.149] |

## 4. Reproducibility of the primary run

- Seed 20261001 is the primary configuration seed.
- Re-training all 4 models with it reproduced the original stored OOF probabilities **exactly**: maximum absolute difference 0.0 for every model, and identical AUCs.
- Training is therefore deterministic on this machine and software stack.

## 5. Integrity

After the stability runs, the SHA-256 of every protected file was unchanged:
- every primary `oof.csv` and `test_predictions.csv`;
- `image_model_comparison.csv`;
- `PROTOCOL_FROZEN.json` and `TEST_EVALUATED.json`.

The check was done by comparing against hashes recorded before the runs started.

## 6. Answers

**Is ConvNeXt-Tiny consistently strong across seeds?** Yes.
- It had the highest dev AUC, macro-F1, balanced accuracy and lowest Brier at **every** seed.
- Its AUC range (0.937–0.957) lies entirely above every other model's range (at most 0.913).

**Does another model consistently outperform it?** No.
- No model beat it on AUC, PR-AUC, macro-F1, balanced accuracy or Brier at any seed.
- ConvNeXt also had the highest sensitivity at every seed.
- One exception on a single operating-point metric: at seed 20261003, **ResNet50 had higher specificity** (0.913 vs 0.882), with much lower sensitivity (0.773 vs 0.918).

**How large is the seed-to-seed variation?**
- AUC SD is 0.009–0.014 for all four models, with ranges of 0.019–0.029.
- Sensitivity and specificity vary more at a fixed-rule threshold, especially for ResNet50 (SD 0.066 and 0.061), because the Youden operating point moves between seeds.
- ConvNeXt has the smallest balanced-accuracy variation (SD 0.007).

**Does the ordering change?**
- The **first place (ConvNeXt-Tiny) and last place (EfficientNet-B0) are stable.**
- **DenseNet121 and ResNet50 swap** second and third place: seeds 1 and 2 have DenseNet second, and seed 3 has ResNet50 second. Their means (0.904 vs 0.898) overlap within one SD, so **they are not distinguishable**.

**Is the margin statistically supported?**
- 8 of 9 paired seed-level CIs exclude 0.
- The exception is ConvNeXt − DenseNet121 at seed 20261002: +0.026 [−0.010, +0.059].
- So the dev advantage over DenseNet121 is **consistent in direction but not always resolvable**. The advantage over EfficientNet-B0 is large at every seed.
- Three seeds are too few for a formal test across seeds, so no statistical superiority is claimed beyond these per-seed paired CIs.

**Is the evidence strong enough to select ConvNeXt-Tiny as the primary image architecture?** Yes, **under the predefined development protocol**. It was the strongest and most stable architecture across all three seeds.

**What these runs cannot answer:**
1. **Split variability:** all seeds use the same 5 folds and the same inferred person groups.
2. **Optimism:** dev OOF estimates are mildly optimistic for all models alike, because the validation fold also drives early stopping and the threshold.
3. **Test resolution:** the locked test cannot separate ConvNeXt-Tiny from DenseNet121. Their AUCs are 0.969 vs 0.967, and the paired difference is +0.002 [−0.035, +0.045].
4. **Generalisation:** there are no external data.
