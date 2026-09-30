# Model Results Tables — BR-Pterygium Binary Detection

**Date:** 2026-09-30.

**Sources (tracked, aggregate only):**
- `research/results/image_final_comparison.csv`: dev OOF and locked test, with CIs.
- `research/results/image_seed_stability.csv`: 3-seed stability.
- `research/results/image_paired_comparison.csv`, `image_seed_paired_auc.csv`: paired differences.
- `research/results/image_test_sensitivity.csv`: pre-specified test subsets.

The two main tables below were rendered directly from the CSVs. Seed-stability values are quoted from `IMAGE_SEED_STABILITY.md`, which was computed at full precision; recomputing from the 4-decimal CSV can move the third decimal by 0.001.

**Conventions:**
- **CIs:** 95% percentile intervals from 2,000 bootstrap resamples of **suspected-person groups**. A metric that is constant for a model, such as the majority baseline's sensitivity of 0, has no CI.
- **Thresholds:** each model uses its **frozen threshold**, Youden J on dev OOF, fixed before the test set was opened. Values are in `artifacts/image/PROTOCOL_FROZEN.json`.
- **Dev OOF:** each dev image is predicted by the fold model that did not train on it. This is the primary seed, 20261001.
- **Locked test:** the mean probability of the 5 fold checkpoints, evaluated **once**.

---

## Table 1. Development: dev out-of-fold (n = 271; 110 P / 161 N). Model-selection data.

| Model | Threshold | ROC-AUC [95% CI] | PR-AUC [CI] | Sensitivity [CI] | Specificity [CI] | PPV | NPV | F1 [CI] | Bal. acc. [CI] | Brier [CI] | ECE | TP / FN / TN / FP |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|---|
| Majority baseline | 0.500 | 0.463 † | 0.384 [0.317, 0.466] | 0.000 | 1.000 | – | 0.594 | 0.000 | 0.500 | 0.242 [0.230, 0.254] | 0.021 | 0 / 110 / 161 / 0 |
| Hand-crafted colour/texture + LR | 0.498 | 0.527 [0.455, 0.595] | 0.423 [0.349, 0.518] | 0.500 [0.402, 0.598] | 0.627 [0.546, 0.702] | 0.478 | 0.647 | 0.489 [0.402, 0.566] | 0.564 [0.502, 0.622] | 0.290 [0.263, 0.319] | 0.191 | 55 / 55 / 101 / 60 |
| Frozen ResNet18 + LR | 0.437 | 0.757 [0.697, 0.815] | 0.683 [0.594, 0.777] | 0.718 [0.633, 0.803] | 0.702 [0.628, 0.772] | 0.622 | 0.785 | 0.667 [0.597, 0.735] | 0.710 [0.653, 0.765] | 0.232 [0.192, 0.275] | 0.188 | 79 / 31 / 113 / 48 |
| ResNet18 | 0.566 | 0.833 [0.782, 0.879] | 0.796 [0.728, 0.860] | 0.764 [0.683, 0.844] | 0.783 [0.722, 0.844] | 0.706 | 0.829 | 0.734 [0.664, 0.796] | 0.773 [0.720, 0.823] | 0.172 [0.145, 0.201] | 0.099 | 84 / 26 / 126 / 35 |
| ResNet50 | 0.586 | 0.884 [0.837, 0.924] | 0.858 [0.794, 0.911] | 0.736 [0.653, 0.818] | 0.901 [0.846, 0.948] | 0.835 | 0.833 | 0.783 [0.714, 0.845] | 0.819 [0.769, 0.868] | 0.137 [0.109, 0.168] | 0.067 | 81 / 29 / 145 / 16 |
| DenseNet121 | 0.327 | 0.892 [0.850, 0.929] | 0.869 [0.812, 0.918] | 0.882 [0.821, 0.939] | 0.745 [0.679, 0.812] | 0.703 | 0.902 | 0.782 [0.722, 0.839] | 0.814 [0.767, 0.858] | 0.130 [0.104, 0.156] | 0.055 | 97 / 13 / 120 / 41 |
| EfficientNet-B0 | 0.535 | 0.834 [0.782, 0.885] | 0.814 [0.747, 0.874] | 0.673 [0.588, 0.762] | 0.851 [0.787, 0.908] | 0.755 | 0.792 | 0.712 [0.638, 0.783] | 0.762 [0.708, 0.817] | 0.160 [0.131, 0.188] | 0.079 | 74 / 36 / 137 / 24 |
| MobileNetV3-Large | 0.584 | 0.852 [0.802, 0.896] | 0.824 [0.757, 0.883] | 0.609 [0.515, 0.703] | 0.938 [0.900, 0.972] | 0.870 | 0.778 | 0.717 [0.638, 0.791] | 0.773 [0.723, 0.826] | 0.153 [0.128, 0.179] | 0.073 | 67 / 43 / 151 / 10 |
| **ConvNeXt-Tiny** (selected) | 0.373 | **0.957 [0.928, 0.981]** | **0.955 [0.926, 0.978]** | **0.909 [0.848, 0.959]** | 0.919 [0.875, 0.959] | 0.885 | 0.937 | **0.897 [0.851, 0.937]** | **0.914 [0.878, 0.948]** | **0.071 [0.048, 0.096]** | 0.037 | 100 / 10 / 148 / 13 |

† The majority baseline outputs each training fold's prevalence as a constant. Pooling these fold-specific constants gives an AUC slightly below 0.5; the baseline has no discriminative ability.

## Table 2. Three-seed stability: dev OOF (n = 271 per run; 12/12 runs completed)

Seeds 20261001, 20261002, 20261003. The protocol is identical except for the seed. The threshold is Youden J on each run's own dev OOF. **The locked test set was not used.**

| Model | AUC s1 / s2 / s3 | AUC mean ± SD | AUC min–max | PR-AUC mean ± SD | Sensitivity mean ± SD | Specificity mean ± SD | Macro-F1 mean ± SD | Bal. acc. mean ± SD | Brier mean ± SD |
|---|---|---|---|---|---|---|---|---|---|
| **ConvNeXt-Tiny** | 0.957 / 0.937 / 0.949 | **0.948 ± 0.010** | 0.937–0.957 | **0.942 ± 0.018** | **0.921 ± 0.014** | **0.890 ± 0.026** | **0.900 ± 0.010** | **0.906 ± 0.007** | **0.077 ± 0.005** |
| DenseNet121 | 0.892 / 0.911 / 0.909 | 0.904 ± 0.010 | 0.892–0.911 | 0.887 ± 0.016 | 0.876 ± 0.010 | 0.799 ± 0.047 | 0.828 ± 0.025 | 0.837 ± 0.021 | 0.122 ± 0.007 |
| ResNet50 | 0.884 / 0.898 / 0.913 | 0.898 ± 0.014 | 0.884–0.913 | 0.877 ± 0.020 | 0.791 ± 0.066 | 0.872 ± 0.061 | 0.832 ± 0.014 | 0.831 ± 0.012 | 0.127 ± 0.011 |
| EfficientNet-B0 | 0.834 / 0.853 / 0.844 | 0.844 ± 0.009 | 0.834–0.853 | 0.826 ± 0.013 | 0.730 ± 0.055 | 0.830 ± 0.026 | 0.781 ± 0.013 | 0.780 ± 0.016 | 0.153 ± 0.007 |
| ResNet18 | single seed only: 0.833 | – | – | – | – | – | – | – | – |
| MobileNetV3-Large | single seed only: 0.852 | – | – | – | – | – | – | – | – |

The SD is the sample SD (ddof = 1) over 3 seeds. ResNet18 and MobileNetV3-Large were not in the stability study, which was restricted to the 4 leading models.

**ConvNeXt-Tiny paired dev AUC margin per seed** [95% group-bootstrap CI]:

| Comparison | Seed 20261001 | Seed 20261002 | Seed 20261003 |
|---|---|---|---|
| − DenseNet121 | +0.065 [+0.035, +0.098] | +0.026 [−0.010, +0.059] | +0.040 [+0.011, +0.073] |
| − ResNet50 | +0.073 [+0.040, +0.110] | +0.039 [+0.001, +0.071] | +0.036 [+0.009, +0.067] |
| − EfficientNet-B0 | +0.123 [+0.081, +0.166] | +0.085 [+0.045, +0.128] | +0.105 [+0.062, +0.149] |

## Table 3. Locked internal test (n = 67; 28 P / 39 N; 56 groups). Evaluated once on 2026-09-29 18:39:47 UTC.

| Model | Threshold | ROC-AUC [95% CI] | PR-AUC [CI] | Sensitivity [CI] | Specificity [CI] | PPV | NPV | F1 [CI] | Bal. acc. [CI] | Brier [CI] | ECE | TP / FN / TN / FP |
|---|---:|---|---|---|---|---:|---:|---|---|---|---:|---|
| Majority baseline | 0.500 | 0.500 | 0.418 [0.292, 0.557] | 0.000 | 1.000 | – | 0.582 | 0.000 | 0.500 | 0.243 [0.220, 0.270] | 0.012 | 0 / 28 / 39 / 0 |
| Hand-crafted colour/texture + LR | 0.498 | 0.566 [0.420, 0.715] | 0.477 [0.330, 0.691] | 0.607 [0.429, 0.781] | 0.564 [0.400, 0.739] | 0.500 | 0.667 | 0.548 [0.385, 0.688] | 0.586 [0.464, 0.706] | 0.261 [0.214, 0.306] | 0.189 | 17 / 11 / 22 / 17 |
| Frozen ResNet18 + LR | 0.437 | 0.762 [0.644, 0.865] | 0.737 [0.577, 0.867] | 0.643 [0.454, 0.815] | 0.667 [0.515, 0.811] | 0.581 | 0.722 | 0.610 [0.435, 0.754] | 0.655 [0.534, 0.767] | 0.265 [0.187, 0.345] | 0.267 | 18 / 10 / 26 / 13 |
| ResNet18 | 0.566 | 0.892 [0.798, 0.964] | 0.880 [0.761, 0.964] | 0.750 [0.571, 0.926] | 0.821 [0.682, 0.946] | 0.750 | 0.821 | 0.750 [0.596, 0.875] | 0.785 [0.676, 0.887] | 0.142 [0.101, 0.186] | 0.115 | 21 / 7 / 32 / 7 |
| ResNet50 | 0.586 | 0.922 [0.842, 0.980] | 0.920 [0.829, 0.978] | 0.679 [0.500, 0.849] | 0.923 [0.838, 1.000] | 0.864 | 0.800 | 0.760 [0.609, 0.877] | 0.801 [0.703, 0.893] | 0.116 [0.080, 0.154] | 0.129 | 19 / 9 / 36 / 3 |
| DenseNet121 | 0.327 | 0.967 [0.915, 0.999] | 0.962 [0.895, 0.999] | **0.964 [0.885, 1.000]** | 0.795 [0.650, 0.929] | 0.771 | **0.969** | 0.857 [0.741, 0.946] | 0.880 [0.798, 0.953] | 0.079 [0.046, 0.120] | 0.118 | 27 / 1 / 31 / 8 |
| EfficientNet-B0 | 0.535 | 0.797 [0.670, 0.899] | 0.767 [0.611, 0.897] | 0.643 [0.448, 0.826] | 0.718 [0.564, 0.854] | 0.621 | 0.737 | 0.632 [0.467, 0.773] | 0.680 [0.556, 0.796] | 0.190 [0.135, 0.252] | 0.162 | 18 / 10 / 28 / 11 |
| MobileNetV3-Large | 0.584 | 0.936 [0.859, 0.989] | 0.936 [0.860, 0.987] | 0.821 [0.682, 0.958] | 0.872 [0.767, 0.970] | 0.821 | 0.872 | 0.821 [0.706, 0.915] | 0.847 [0.760, 0.925] | 0.119 [0.082, 0.164] | 0.159 | 23 / 5 / 34 / 5 |
| **ConvNeXt-Tiny** (selected on dev) | 0.373 | **0.969 [0.924, 0.997]** | **0.965 [0.909, 0.996]** | 0.857 [0.708, 0.967] | **0.923 [0.833, 1.000]** | **0.889** | 0.900 | **0.873 [0.760, 0.954]** | **0.890 [0.804, 0.962]** | **0.066 [0.028, 0.110]** | 0.066 | 24 / 4 / 36 / 3 |

Several CNNs score higher on test than on dev (e.g. ResNet18 0.892 vs 0.833). The test set is small, its CIs span 0.1–0.2 AUC, and the test predictions come from a 5-model ensemble, whereas each dev prediction comes from a single fold model.

## Table 4. ConvNeXt-Tiny − DenseNet121, paired (5,000 group-bootstrap resamples; frozen thresholds)

| Metric | Dev OOF (seed 20261001) diff [95% CI] | Locked test diff [95% CI] |
|---|---|---|
| ROC-AUC | **+0.065 [+0.035, +0.097]** | +0.002 [−0.035, +0.045] |
| Sensitivity | +0.027 [−0.025, +0.082] | −0.107 [−0.240, 0.000] |
| Specificity | **+0.174 [+0.109, +0.241]** | +0.128 [0.000, +0.283] |
| F1 | **+0.115 [+0.067, +0.167]** | +0.016 [−0.080, +0.120] |
| Balanced accuracy | **+0.101 [+0.060, +0.143]** | +0.011 [−0.073, +0.095] |
| Brier | **−0.058 [−0.080, −0.038]** | −0.013 [−0.053, +0.024] |

**On the locked test set no difference is resolvable; every CI includes 0.**

## Table 5. Pre-specified test sensitivity subsets (computed from the stored predictions; no model re-run)

| Model | Full test (n = 67) sens / spec | Excluding 3 label-ambiguous images (n = 64) | Excluding 1 image with a low-confidence link to dev (n = 66) |
|---|---|---|---|
| ConvNeXt-Tiny | 0.857 / 0.923 | 0.852 / 0.919 | 0.857 / 0.921 |
| DenseNet121 | 0.964 / 0.795 | 0.963 / 0.784 | 0.964 / 0.789 |
| ResNet50 | 0.679 / 0.923 | 0.704 / 0.919 | 0.679 / 0.921 |
