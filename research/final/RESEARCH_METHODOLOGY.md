# Research Methodology (Reproducible)

**Date:** 2026-09-30.

This document describes the methodology as implemented in `research/modeling/`. Every parameter below is taken from the code or from `research/modeling/configs/image_train.yaml` (SHA-256 `d14713a5…`, recorded in `artifacts/image/PROTOCOL_FROZEN.json`).

**Environment:**
- Python 3.10 venv (`.venv`, reusing the pyenv PyTorch install).
- Pinned packages in `research/modeling/requirements.txt`: torch 2.5.1+cu124, torchvision 0.20.1, scikit-learn 1.6.0, lightgbm 4.7.0, pandas 2.0.0, numpy 1.25.2.
- GPU: NVIDIA RTX 2050 (4 GB).

**Run order:** see `research/modeling/README.md`.

---

## 1. Dataset preparation

### 1.1 BR-Pterygium (images)
- **Source copy:** `Datasets/BR-Pterygium Dataset.v2i.folder/`, which is authoritative (v1 is byte-identical). Raw files are **read only, never written**.
- **Index:** `research/modeling/data_audit/image_modeling_audit.py` builds `data/processed/br/image_index.parquet` (git-ignored).
  - `image_id` = the first 12 hex characters of the file's SHA-256.
  - Folder label: Pterygium = 1, No Pterygium = 0.
  - Decodability checks.
- **Filenames never reach a model or manifest.** They encode the label (`Co-pia-de-` prefix on every Pterygium file).
- **Checks:** duplicate and near-duplicate screening (pHash / dHash); the strict threshold is ≤ 4 on both. None were found.
- **No labels were changed.** The 35 audit-flagged images stay in the data with their original labels.

### 1.2 HVD hospital (clinical)
- **Canonical source:** the raw CSV `Data-HVD 12.09.2025 - Sheet1.csv`. The `.xlsx` export is type-corrupted.
- **Eye-level table:** `research/modeling/data_audit/hospital_modeling_audit.py` builds `data/processed/hospital/eyes_preop.parquet` (git-ignored; contains MRD).
  - Snellen is converted to logMAR. CF/HM values are flagged and **not** converted.
  - Placeholders are flagged, and 5 exact-duplicate eye rows are removed.
  - The 63 rows without an MRD are excluded.
- **Variable roles** (`research/results/hospital_variable_roles.csv`): only **pre-operative** variables are allowed as features. Surgery and all follow-up variables are excluded as leakage.

## 2. Patient/group-aware splitting (BR)

Script: `research/modeling/splits/make_br_splits.py`. Output: `research/modeling/splits/manifests/br_split_primary.csv` (SHA-256 `8159deb5…`).

**Grouping:**
- BR has no patient IDs, so **suspected same-person pairs** from the audit's visual review are used.
- High + moderate confidence pairs, plus any strict near-duplicates (none), form connected components. This gives **283 groups**; every other image is a singleton.

**Locked test set:**
- One fold of a 5-fold `StratifiedGroupKFold(shuffle=True, random_state=20260929)`.
- **67 images** (28 P / 39 N) in 56 groups.

**Dev set:**
- The remaining **271 images** (110 P / 161 N) in 227 groups.
- They are assigned to 5 `StratifiedGroupKFold(shuffle=True, random_state=20260930)` CV folds of 51–57 images each.

**Leakage assertions and sensitivity flag:**
- The script asserts that no group crosses dev/test and no group crosses CV folds.
- Low-confidence links from test to dev are flagged (`test_low_conf_link_to_dev`; 1 image) for a sensitivity analysis. The test set itself is not changed.

**Roboflow splits:** discarded (leaky and unbalanced).

## 3. Image preprocessing (identical for dev evaluation, test evaluation and the demo app)

Code: `research/modeling/image_pipeline/data.py` (`preload`, `eval_transform`).

1. **Decode and convert:** `PIL.Image.open(...).convert("RGB")`. There is no EXIF re-orientation; Roboflow had already auto-oriented the images.
2. **Preload resize:** `resize((256, 256), Image.BICUBIC)`, stored as a uint8 tensor (3 × 256 × 256). The aspect ratio is not preserved, which matches the stretch-resized training images.
3. **Evaluation transform:** `T.Resize((224, 224), antialias=True)` → `T.ToDtype(float32, scale=True)` → `T.Normalize(mean=(0.485, 0.456, 0.406), std=(0.229, 0.224, 0.225))` (ImageNet statistics).

## 4. Augmentation (training only)

From the config's `augmentation` block, as implemented in `train_transform`:

| Transform | Setting | Rationale |
|---|---|---|
| `RandomResizedCrop(224)` | scale 0.85–1.0, ratio 0.95–1.05 | Moderate; keeps the lesion in view |
| `RandomHorizontalFlip` | p = 0.5 | Label-preserving for presence/absence |
| `RandomAffine` | ±10°, 5% translation | Mild pose variation |
| `ColorJitter` | brightness 0.15, contrast 0.15, saturation 0.10, **hue 0** | Hue is never changed, because redness/vascularity is part of the lesion appearance |
| Blur / noise | none | Fine fibrovascular detail is preserved |

Validation and test use the deterministic evaluation transform only. No resampling or synthetic data is used.

## 5. CNN architectures

Code: `research/modeling/image_pipeline/models.py`.

| Architecture | torchvision weights (ImageNet initialisation) | Head replaced |
|---|---|---|
| ResNet18 | `IMAGENET1K_V1` | `fc` → Linear(512, 2) |
| ResNet50 | `IMAGENET1K_V2` | `fc` → Linear(2048, 2) |
| DenseNet121 | `IMAGENET1K_V1` | `classifier` → Linear(1024, 2) |
| EfficientNet-B0 | `IMAGENET1K_V1` | `classifier[-1]` → Linear(1280, 2) |
| MobileNetV3-Large | `IMAGENET1K_V2` | `classifier[-1]` → Linear(1280, 2) |
| ConvNeXt-Tiny | `IMAGENET1K_V1` | `classifier[-1]` → Linear(768, 2) |

**Baselines** (`image_pipeline/baselines.py`), run on the same folds:
- **Majority:** predicts the training-fold prevalence.
- **Hand-crafted:** HSV histograms, Lab a* redness, brightness/contrast and sharpness features → standardise → class-balanced logistic regression.
- **Frozen ResNet18 + LR:** ImageNet ResNet18 penultimate features, not fine-tuned → logistic regression.

## 6. Training

Code: `research/modeling/image_pipeline/train_cv.py`. All 6 CNNs use one identical recipe:

- **Fine-tuning:** end to end, with every layer trainable.
- **Optimiser and schedule:** AdamW, lr 1e-4, weight decay 1e-4. Linear warm-up for 2 epochs, then cosine decay over at most 30 epochs.
- **Batch and precision:** batch size 16; mixed precision (AMP) on GPU.
- **Loss:** class-weighted cross-entropy. Weights are the inverse class frequency of each **training fold**.
- **Early stopping:** on validation loss, patience 8. The **best-validation-loss checkpoint** is kept (`fold<k>.pt`, git-ignored).
- **Determinism:** `seed_everything(seed + fold)`, cuDNN deterministic mode, and a seeded DataLoader generator.

## 7. Cross-validation

- **Folds:** 5 person-grouped folds on dev only. **The locked test images are never loaded during training.**
- **OOF prediction:** each dev image receives an out-of-fold probability from the model that did not see it (`oof.csv`).
- **Dev metrics** are computed on the pooled 271 OOF predictions.

## 8. Seed stability

Code: `train_cv.py --seed <s>` and `research/modeling/post_training/seed_stability.py`.

- **Scope:** the 4 leading architectures (ConvNeXt-Tiny, DenseNet121, ResNet50, EfficientNet-B0) × seeds 20261001, 20261002, 20261003, giving **12 runs**. 20261001 is the primary seed, re-run to check reproducibility.
- **Only the seed changes.** Splits, folds, preprocessing, augmentation, recipe and threshold rule are unchanged. Outputs go to a separate tree (`artifacts/image_seed_stability/`).
- **Reported per model:** mean, SD (ddof = 1), min and max of dev OOF AUC and the secondary metrics. Also paired AUC differences per seed, with 95% group-bootstrap CIs.
- **Integrity:** the SHA-256 of every primary artifact (OOF and test predictions, the comparison CSV, the protocol and test lock files) was checked as unchanged after the runs.

## 9. Model selection (predefined, development-only)

Code: `research/modeling/image_pipeline/evaluate.py --stage dev`.

- **Primary criterion:** the **highest dev OOF ROC-AUC** among the fine-tuned CNNs. Secondary criteria: dev sensitivity, specificity and Brier.
- **Operating threshold:** per model, **Youden's J** on pooled dev OOF predictions.
  - ConvNeXt-Tiny: **0.37327594**.
  - The threshold is never tuned on test data or on demo uploads.
- **Final model per architecture:** the **mean probability of its 5 fold checkpoints**.
- **Freeze:** the protocol record stores the thresholds, the selected model and the config and manifest SHA-256. It was written at 2026-09-29 18:37:24 UTC. The selected model is **ConvNeXt-Tiny**.

## 10. Locked test evaluation

Code: `evaluate.py --stage test`.

- **Pre-conditions:** asserts that the protocol exists, that the config hash is unchanged, and that the test set has **not** been evaluated before.
- **Scoring:** all 9 models are scored once with their frozen thresholds (fp32 inference, 5-fold ensemble).
- **Lock:** `TEST_EVALUATED.json` is written (2026-09-29 18:39:47 UTC), and further runs are refused.
- **Sensitivity subsets:** the pre-specified subsets (excluding label-ambiguous images, or the low-confidence-link image) are computed from the **stored** predictions, without re-running any model.

## 11. Explainability (Grad-CAM)

Code: `image_pipeline/gradcam.py` and `post_training/gradcam_review.py`.

- **Method:** Grad-CAM of the *Pterygium* logit at the last spatial feature block (`features[-1]` for ConvNeXt-Tiny, `features` for DenseNet121). Gradients are captured with tensor hooks.
- **Map:** channel weights are the spatially averaged gradients; the map is ReLU(weighted sum), upsampled bilinearly to 224 px, scaled to a maximum of 1, and **averaged over the 5 fold models**.
- **Region statistics:** the share of CAM mass in an eye-ellipse proxy (semi-axes 40% W × 25% H), in the central 60% box and in the 10% border, plus whether the CAM peak is inside the ellipse.
- **Visual review:** the review panels (git-ignored, because they contain patient images) show every FP and FN, plus 6 random TP and 6 random TN.

**Documented preprocessing note:**
- The research Grad-CAM script loaded test images **directly at 224 px** (`preload(..., input_size)`).
- The predictions used 256 px → `Resize(224)`.
- The two inputs differ only in resampling path. The demo app computes Grad-CAM on **the same 256 → 224 tensor that produces its prediction**. The size of the difference is recorded in `research/final/README.md` §11.

## 12. Occlusion analysis

Code: `post_training/occlusion_sanity.py`.

- **Models:** frozen fold checkpoints, read-only. Perturbed images exist only in memory.
- **Fill:** masked pixels are filled with the image's own mean colour.
- **Perturbations:** (A) central 60% crop, resized back; (B) keep the central 60% box; (C) keep the eye-ellipse proxy; (D) mask a 10% border; (E) hide the central box; (F) hide the eye ellipse.
- **Parity check:** before perturbing, the unperturbed condition must reproduce the stored predictions: within 1e-4 on test; on dev at most 0.0017 (ConvNeXt) and 0.0029 (DenseNet) because of fp16 autocast, with 100% agreement on the side of the threshold.
- **Metrics:** ROC-AUC, sensitivity and specificity at the frozen thresholds; mean |Δp|; flip rate.

## 13. Statistical analysis

**Binary image metrics** (`research/modeling/metrics.py`):
- **Threshold metrics:** accuracy, balanced accuracy, sensitivity, specificity, PPV, NPV and F1 at the frozen threshold.
- **Threshold-free metrics:** ROC-AUC and PR-AUC (average precision).
- **Calibration:** Brier score and ECE (10 bins).

**Uncertainty:**
- **Image:** 95% percentile CIs from 2,000 **group bootstrap** resamples. Whole suspected-person groups are resampled, and resamples with a single class are skipped.
- **Paired comparisons:** the same resampled groups are used for both models (5,000 resamples for the primary ConvNeXt − DenseNet121 comparison).
- **Tabular:** mean ± SD over 5 CV seeds, plus a 95% **patient (MRD) bootstrap** CI on the pooled OOF predictions of seed 11.

**Tabular (recorded-grade) models** (`research/modeling/tabular/run_tabular.py`):
- **Target:** the strict set, recorded grades `"1"` < `"2"` < `"3"` (277 eyes / 207 patients). Sensitivity sets map `1-2` and `2-3` down or up.
- **Features:**
  - numeric: age, UCVA/BCVA logMAR, near N, sphere, cylinder, complaint months;
  - flags: CF/HM for UCVA and BCVA, near below N36, refraction placeholder;
  - categorical: sex, lens status.
- **Preprocessing inside the pipeline**, fitted per training fold: median imputation with missing indicators and standardisation (numeric); constant imputation and one-hot encoding with rare categories pooled at `min_frequency = 5` (categorical).
- **CV:** 5-fold `StratifiedGroupKFold` **grouped by MRD** × seeds 11, 22, 33, 44, 55. Each fold asserts that no MRD crosses the split.
- **Models (hyperparameters fixed a priori):**
  - Majority and stratified-random baselines.
  - Multinomial logistic regression (C = 1, balanced).
  - Proportional-odds ordinal logistic regression (L2 α = 1, class-weighted; custom, `ordinal.py`).
  - Random forest (500 trees, min leaf 3, balanced subsample).
  - LightGBM (200 trees, lr 0.03, 7 leaves).
  - RBF-SVM (C = 1, balanced).
- **Metrics:** macro-F1 (primary, predefined), quadratic-weighted kappa, balanced accuracy, accuracy, rank-MAE, and macro one-vs-rest AUC.
- **Permutation importance:** measured as the macro-F1 drop, on the validation folds of seed 11.
