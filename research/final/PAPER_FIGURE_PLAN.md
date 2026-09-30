# Paper Figure Plan

**Date:** 2026-09-30.

**Status legend:**
- **EXISTS**: the file is present at the stated path and was produced by the pipeline.
- **EXISTS (restricted)**: the file exists but contains patient eye images. It is git-ignored and must not be published until licence, consent and attribution are confirmed (checklist B12). BR is CC BY 4.0, but the original collector's consent is undocumented.
- **PENDING**: not yet produced. It must be generated from the saved results listed; no new experiment is needed unless stated.

**No figure in this plan was fabricated.**

| # | Figure | Content | Status | Path / data source |
|---|---|---|---|---|
| 1 | **Overall research pipeline** | Data audit → person-grouped split → 6 CNNs + 3 baselines (5-fold CV) → frozen protocol → one-time locked test → seed stability, Grad-CAM, occlusion, error analysis. Parallel track: hospital tabular ML. The two tracks are shown **unlinked**, with "no multimodal link" marked. | **PENDING** (schematic diagram) | `RESEARCH_METHODOLOGY.md` §1–§13 |
| 2 | **Dataset workflow** | BR: 338 images → integrity and duplicate checks → filename leakage removed → 61 suspected pairs → 283 groups → dev 271 (5 folds) / test 67. HVD: 259 records → exclusions (63 no-MRD rows, 5 duplicate eye rows) → strict set of 277 eyes / 207 patients. | **PENDING** (flow diagram) | `br_split_summary.json`, `MASTER_DATA_AUDIT_REPORT.md`, `TARGET_DEFINITION_REPORT.md` |
| 3 | **Model architecture and training workflow** | Input → RGB → 256 → 224 → ImageNet normalisation → ImageNet-pretrained backbone → 2-class head. Training loop: augmentation, class-weighted CE, AdamW + cosine, early stopping. 5 fold checkpoints → mean probability → Youden threshold 0.373. | **PENDING** (schematic diagram) | `configs/image_train.yaml`, `image_pipeline/*.py` |
| 4a | **ROC and calibration curves, dev OOF** | All non-majority models, dev OOF (n = 271) | **EXISTS** | `research/results/figures/roc_calibration_dev_oof.svg` |
| 4b | **ROC and calibration curves, locked test** | All non-majority models, test (n = 67) | **EXISTS** | `research/results/figures/roc_calibration_locked_test.svg` |
| 5 | **Model comparison** | Forest plot of dev OOF AUC and test AUC with 95% CIs for the 9 models, with the selected model marked | **PENDING** (plot from existing CSV) | `research/results/image_final_comparison.csv` |
| 6 | **Seed stability** | Dot plot of per-seed dev AUC for the 4 models (3 dots each, mean ± SD bar), plus the paired ConvNeXt margin with CIs per seed | **PENDING** (plot from existing CSVs) | `image_seed_stability.csv`, `image_seed_paired_auc.csv` |
| 7a | **Grad-CAM examples** | Original + overlay for TP / TN / FP / FN (3 each, most confident), ConvNeXt-Tiny | **EXISTS (restricted)** | `artifacts/image/gradcam/convnext_tiny_examples.png` (DenseNet121: `densenet121_examples.png`) |
| 7b | **Grad-CAM review panel** | Every FP and FN, plus 6 random TP and 6 random TN | **EXISTS (restricted)** | `artifacts/image/gradcam/convnext_tiny_review_panel.png`, `densenet121_review_panel.png` |
| 7c | **Grad-CAM region statistics** | Bar chart of CAM mass in the ellipse / box / border by outcome, against the uniform reference | **PENDING** (plot from existing CSV) | `research/results/gradcam_region_summary.csv` |
| 8a | **Occlusion perturbation examples** | The six masks (A–F) applied to example images | **EXISTS (restricted)** | `artifacts/image/occlusion/perturbation_examples.png` |
| 8b | **Occlusion results** | ROC-AUC per perturbation for ConvNeXt-Tiny and DenseNet121, on dev and test, with chance marked | **PENDING** (plot from existing CSV) | `research/results/occlusion_sanity.csv` |
| 9 | **Error analysis** | Error rate by audit stratum (not flagged / label-ambiguous / blur / multi-image group) for both models, with counts | **PENDING** (plot from existing CSV) | `research/results/flagged_image_summary.csv` |
| 10 | **Proposed clinical workflow** | Photograph → quality check → AI screening result (probability + attention map) → **ophthalmologist review** → clinical examination → the clinician's treatment decision. The AI stops at "refer for clinical evaluation"; it makes no severity, surgery or treatment output. | **PENDING** (schematic diagram) | `CLINICAL_LIMITATIONS_AND_VALIDATION.md` §9; the demo app (`demo_app/`) implements the screening part |
| S1 | Supplementary: training curves | Per-epoch train / validation loss and AUC per fold | **PENDING** (plot from existing CSV) | `research/results/image_training_history.csv` |
| S2 | Supplementary: recorded-grade confusion matrices | Ordinal logistic regression and random forest, seed 11 | **PENDING** (plot from existing JSON) | `research/results/tabular_confusion_matrices.json` |
| S3 | Supplementary: permutation importance | Macro-F1 drop per feature, tabular models | **PENDING** (plot from existing CSV) | `research/results/tabular_permutation_importance.csv` |

## Rules for producing the pending figures

1. **Source data:** plot only from the listed saved files. Do not re-run models to make a figure.
2. **Labels:** label every figure "internal validation" and state n. For test figures, state "evaluated once".
3. **Grade labels:** use the recorded labels `1` / `2` / `3` in all hospital figures. Never use "mild / moderate / severe".
4. **Patient images:** before any figure containing BR eye images is published, confirm the licence, attribution and consent (B12). Cite the dataset.
5. **Grad-CAM captions** must say that the maps are a qualitative interpretability aid and do not prove that the lesion is used.
