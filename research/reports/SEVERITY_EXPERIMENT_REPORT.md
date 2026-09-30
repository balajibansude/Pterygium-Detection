# Severity (Recorded Grade) Experiment — Hospital Clinical Data

**Date:** 2026-09-29.

**Status: exploratory, internal, associational.** The grading scale is undocumented (checklist H1–H7), so the target is the **recorded grade label**, with values treated as ordered names `"1" < "2" < "3"`. No clinical meaning is attached to them, and nothing here is a validated severity classifier.

**Code and results:**
- Code: `research/modeling/tabular/run_tabular.py`, `ordinal.py`.
- Results:
  - `research/results/tabular_model_comparison.csv`
  - `tabular_per_class_metrics.csv`
  - `tabular_confusion_matrices.json`
  - `tabular_permutation_importance.csv`

## 1. Is a severity experiment possible?

**Image-based severity: no.** There are no graded images (BR has presence/absence only).

**Clinical-parameter-based grade classification: yes, in a restricted form:**
- Classes `1`, `2`, `3` (n = 62, 159, 56 eyes; 277 eyes from 207 patients).
- `4` (n = 2) is excluded; it is too small to learn or evaluate.
- `1-2` (5) and `2-3` (6) are excluded from the primary set and handled only in sensitivity analyses (TARGET_DEFINITION_REPORT §B).

## 2. Design

**Unit and target:**
- Unit: eye, with the 5 exact-duplicate eye rows removed.
- Target: recorded pre-operative grade.

**Features:** pre-operative only (MODELING_DATA_DICTIONARY §2):
- age and sex;
- UCVA/BCVA logMAR plus CF/HM flags;
- near N number;
- sphere and cylinder, plus a placeholder flag;
- lens status;
- complaint duration.

**Excluded:**
- MRD, laterality and `Area`;
- surgery date and type;
- all follow-up variables;
- pterygium type (a same-exam lesion descriptor).

**Validation and preprocessing:**
- Validation: 5-fold `StratifiedGroupKFold` **grouped by MRD**, repeated with 5 seeds. There is no separate test set: with 207 patients, grouped repeated CV is the more stable estimate (MASTER §18C).
- Preprocessing is fitted on the training folds only, inside the pipeline: median imputation with missing indicators, standardisation, one-hot encoding (rare categories pooled).
- Hyperparameters were **fixed before running**, with no tuning, so model comparison is not biased by selection on the CV folds.

**Models:**
- Baselines: majority and stratified random.
- Multiclass: multinomial logistic regression, random forest, LightGBM, RBF-SVM (all class-balanced).
- **Ordinal:** a class-weighted proportional-odds logistic regression. It assumes only the order of the labels, not equal spacing.

**Predefined primary metric:** macro-F1. Secondary metrics: quadratic-weighted kappa (QWK) and balanced accuracy. Uncertainty is reported two ways:
- mean ± SD across the 5 CV seeds (split variability);
- a 95% patient-bootstrap CI on one seed's pooled out-of-fold predictions.

## 3. Results — strict set (grades 1/2/3; 277 eyes, 207 patients)

| Model | Accuracy | Balanced acc. | Macro-F1 (mean ± SD) | Macro-F1 95% CI | Weighted F1 | QWK | QWK 95% CI | MAE (rank) | Macro OvR AUC |
|---|---:|---:|---:|---|---:|---:|---|---:|---:|
| Majority baseline | **0.574** | 0.333 | 0.243 ± 0.000 | [0.226, 0.259] | 0.419 | 0.000 | – | **0.426** | 0.500 |
| Stratified random | 0.414 | 0.327 | 0.326 ± 0.023 | [0.288, 0.401] | 0.415 | −0.028 | [−0.160, 0.087] | 0.685 | 0.496 |
| Logistic (multinomial) | 0.430 | 0.491 | 0.433 ± 0.019 | [0.370, 0.491] | 0.426 | 0.362 | [0.255, 0.453] | 0.614 | 0.657 |
| **Ordinal logistic (prop. odds)** | 0.462 | **0.517** | 0.463 ± 0.016 | [0.399, 0.524] | 0.461 | **0.396** | [0.256, 0.462] | 0.576 | 0.665 |
| **Random forest** | 0.506 | 0.482 | **0.474 ± 0.022** | [0.406, 0.538] | 0.510 | 0.365 | [0.247, 0.454] | 0.521 | 0.665 |
| LightGBM | 0.488 | 0.482 | 0.463 ± 0.015 | [0.409, 0.532] | 0.495 | 0.327 | [0.219, 0.439] | 0.557 | 0.650 |
| SVM (RBF) | 0.443 | 0.500 | 0.445 ± 0.015 | [0.394, 0.513] | 0.441 | 0.367 | [0.261, 0.469] | 0.602 | 0.620 |

**Per-class recall** (mean over seeds), classes 1 / 2 / 3:

| Model | Recall 1 / 2 / 3 |
|---|---|
| Ordinal logistic | 0.60 / 0.37 / 0.58 |
| Random forest | 0.45 / 0.55 / 0.45 |
| LightGBM | 0.49 / 0.50 / 0.46 |
| SVM | 0.61 / 0.34 / 0.55 |
| Multinomial logistic | 0.60 / 0.32 / 0.55 |

Full per-class precision, recall and F1 are in `tabular_per_class_metrics.csv`.

**Confusion matrices** (seed 11; rows = recorded grade 1/2/3, columns = predicted):

| Model | Recorded 1 | Recorded 2 | Recorded 3 |
|---|---|---|---|
| Ordinal logistic | [37, 19, 6] | [50, 64, 45] | [7, 20, 29] |
| Random forest | [28, 30, 4] | [31, 93, 35] | [3, 31, 22] |

### Interpretation (what the numbers support)

1. **All learned models beat the random baselines on the balanced metrics.** Macro-F1 is ~0.43–0.47 against 0.33 for random, and QWK is ~0.33–0.40 against ~0. So the pre-operative clinical variables carry *some* rank-order information about the recorded grade.
2. **No model beats the majority baseline on raw accuracy (0.574) or rank-MAE (0.426).** Always predicting `2` wins on those metrics because of the class imbalance. Accuracy and MAE are therefore unsuitable for selecting a model here, and the predefined macro-F1 and QWK were used instead.
3. **The models are not distinguishable.** Their macro-F1 CIs overlap almost entirely: random forest has the highest macro-F1 (0.474), and ordinal logistic has the highest QWK and balanced accuracy (0.396, 0.517). Ordinal logistic is the more parsimonious choice for an ordered label, and it assumes nothing about grade spacing.
4. **Performance is modest.** Grade `2` is often confused with both neighbours, while extreme confusions (1↔3) are rare, especially for the ordinal model. This fits an ordered association, **not** an accurate grade prediction.
5. **Most informative features.** Pre-operative **BCVA logMAR** gives the largest permutation-importance drop in macro-F1 for every model (0.03–0.06), followed by UCVA and lens status. These are associations within operated pterygium eyes. They do not show that visual acuity *determines* grade, and the ranking is not stable enough for strong claims.

## 4. Sensitivity analysis — intermediate grades

| Label set | n eyes | Best macro-F1 (model) | Ordinal logistic macro-F1 / QWK | Random forest macro-F1 / QWK |
|---|---:|---|---|---|
| Strict | 277 | 0.474 (RF) | 0.463 / 0.396 | 0.474 / 0.365 |
| `1-2`→1, `2-3`→2 | 288 | 0.483 (ordinal) | 0.483 / 0.419 | 0.466 / 0.340 |
| `1-2`→2, `2-3`→3 | 288 | 0.485 (RF) | 0.446 / 0.354 | 0.485 / 0.348 |

- The conclusions do not change with how the 11 intermediate eyes are mapped, and the differences are within the CIs.
- **Neither mapping is endorsed**; the decision belongs to the clinical team (H3).

## 5. Metrics we deliberately do not interpret clinically

- **MAE between grades** assumes equal spacing between grades, which is undocumented. It is reported only as a rank-disagreement summary.
- **QWK** weights disagreements by squared rank distance. It is used as a measure of ordinal agreement, not as a clinical-agreement statistic.

## 6. Limitations

- **Undocumented labels:** the grading scale, the grader and the reliability are unknown, so the ceiling for label quality is unknown.
- **Surgical cohort only:** every eye was operated, so the grade distribution may not match an unselected clinic population.
- **Sparse and ambiguous features:** cylinder is 65% missing, keratometry is unusable, CF/HM acuity is uncoded (flagged), and the `--` placeholder is ambiguous.
- **Small classes:** grade `1` and `3` have ~60 eyes each, which gives wide CIs. There is no external validation.
- **Grouping:** CV is grouped by MRD. The 4 repeated MRDs are unresolved (H16), but they are grouped, so they can't leak.
- **Ethics** for this dataset is not yet confirmed (H25).
