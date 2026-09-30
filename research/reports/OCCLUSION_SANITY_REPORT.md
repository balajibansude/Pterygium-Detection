# Occlusion / Background Sanity Report

**Date:** 2026-09-30.

**What this is:** a robustness and sanity test of the already-trained models. It is **not** proof of causal attention, and it is not an attempt to improve performance.

**Setup:**
- Script: `research/modeling/post_training/occlusion_sanity.py`.
- Results: `research/results/occlusion_sanity.csv`. Per-image probabilities are in `artifacts/image/occlusion/` (git-ignored).

**Controls:**
- The **original** fold checkpoints are used read-only.
- Perturbed images exist only in memory. Raw images, stored predictions, thresholds, splits and the test lock are unchanged.
- Parity check: before any perturbation, the script asserts that the unperturbed condition reproduces the stored predictions.
  - Test: 5-fold-ensemble probabilities, identical to within 1e-4.
  - Dev OOF: at most 0.0017 (ConvNeXt) and 0.0029 (DenseNet) difference, because the stored OOF values came from fp16 autocast. The side of the frozen threshold agreed for 100% of images.
- Evaluation sets:
  - **locked test**, n = 67, 5-fold ensemble. This is a derived analysis, not a re-evaluation; nothing is selected from it.
  - **dev OOF**, n = 271, each image scored by its held-out fold model.
- Every prediction uses each model's **frozen dev-derived threshold**.

## Perturbations

Masked pixels are filled with the image's own mean colour, which avoids black-edge artefacts.

| Code | Perturbation | Keeps |
|---|---|---|
| A | `central_crop_60`: central 60% × 60% box, resized back to 224 | central region, zoomed |
| B | `keep_central_box_60`: mask outside the central 60% box | central box |
| C | `keep_eye_ellipse`: mask outside the central ellipse (semi-axes 40% W × 25% H) | crude eye-region proxy |
| D | `mask_border_10`: mask a 10% border band | central 80% |
| E | `mask_central_box_60`: **complement**, hide the central box | periphery only (skin, lids, brow, background) |
| F | `mask_eye_ellipse`: **complement**, hide the central ellipse | everything except the eye proxy |

- There is no eye segmentation, so the "eye region" is a geometric proxy based on the centred framing (BR-PREP §7).
- A visual check of the masks is saved at `artifacts/image/occlusion/perturbation_examples.png`.
- In lid-retraction images, **fingers partly fall inside the central region**, so B–D do not remove all fingers.

## Results

`Δp` is the mean absolute change in P(Pterygium). "Flip" means the predicted class changes at the frozen threshold.

| Model | Set | Perturbation | ROC-AUC | Sensitivity | Specificity | mean \|Δp\| | Flip rate |
|---|---|---|---:|---:|---:|---:|---:|
| ConvNeXt-Tiny | test | original | 0.969 | 0.857 | 0.923 | 0 | 0 |
| | | A central crop | 0.972 | 0.893 | 0.872 | 0.072 | 0.045 |
| | | B keep central box | 0.960 | 0.893 | 0.872 | 0.095 | 0.045 |
| | | C keep eye ellipse | 0.961 | 0.857 | 0.897 | 0.048 | 0.015 |
| | | D mask border | 0.976 | 0.893 | 0.923 | 0.033 | 0.015 |
| | | **E hide central box** | **0.535** | 0.964 | 0.077 | 0.410 | 0.567 |
| | | **F hide eye ellipse** | **0.471** | 0.893 | 0.154 | 0.403 | 0.522 |
| ConvNeXt-Tiny | dev OOF | original | 0.957 | 0.909 | 0.919 | 0 | 0 |
| | | A / B / C / D | 0.953 / 0.954 / 0.956 / 0.960 | 0.927–0.936 | 0.857–0.907 | 0.039–0.113 | 0.033–0.078 |
| | | **E / F (centre hidden)** | **0.511 / 0.520** | 0.855 / 0.764 | 0.137 / 0.280 | 0.433 / 0.421 | 0.546 / 0.513 |
| DenseNet121 | test | original | 0.967 | 0.964 | 0.795 | 0 | 0 |
| | | A central crop | 0.900 | 1.000 | 0.513 | 0.146 | 0.179 |
| | | B keep central box | 0.976 | 1.000 | 0.795 | 0.074 | 0.015 |
| | | C keep eye ellipse | 0.968 | 1.000 | 0.692 | 0.081 | 0.075 |
| | | D mask border | 0.981 | 0.964 | 0.769 | 0.038 | 0.015 |
| | | **E hide central box** | **0.535** | 0.536 | 0.487 | 0.287 | 0.418 |
| | | **F hide eye ellipse** | **0.490** | 0.107 | 0.872 | 0.311 | 0.522 |
| DenseNet121 | dev OOF | original | 0.893 | 0.882 | 0.745 | 0 | 0 |
| | | A / B / C / D | 0.861 / 0.895 / 0.892 / 0.897 | 0.900–0.946 | 0.416–0.714 | 0.068–0.210 | 0.078–0.273 |
| | | **E / F (centre hidden)** | **0.492 / 0.491** | 0.545 / 0.273 | 0.416 / 0.758 | 0.321 / 0.328 | 0.502 / 0.483 |

## Interpretation (sanity level only)

1. **The periphery alone does not discriminate.** When the central eye region is hidden (E, F), ROC-AUC falls to **chance (0.47–0.54)** for both models on both sets. Periocular skin, brows and background, in the form available to these models, carry no usable ranking signal on their own.
2. **Removing the periphery barely changes discrimination.** Keeping only the centre (B, C, D) leaves AUC within about ±0.02 of the original for both models.
   - ConvNeXt-Tiny flips ≤ 7.8% of dev and ≤ 4.5% of test predictions.
   - **DenseNet121's operating point is less stable.** Its dev flip rate is 16.6% (B) and 15.9% (C), and its dev specificity falls from 0.745 to 0.658 / 0.627. Ranking is preserved, but the thresholded predictions shift.
3. **Some predictions do depend on the context:**
   - **DenseNet121's central crop (A)** increases false positives: test specificity drops from 0.795 to 0.513, and dev specificity from 0.745 to 0.416. The zoomed scale pushes DenseNet toward "Pterygium", which suggests sensitivity to scale and framing.
   - ConvNeXt is more stable under A: test specificity 0.923 → 0.872.
4. **Hidden-centre images get uncalibrated, out-of-distribution outputs.** ConvNeXt labels most of them positive (specificity 0.08–0.28), while DenseNet splits them unpredictably. This is expected, because a flat patch over the eye is never seen in training. It shows the probabilities are meaningless under such perturbations; it is not a lesion signal.

## What this does and does not show

**Supports:**
- Both models' discrimination depends on the central region, where the eye is framed.
- Neither model can rank cases from the periphery alone.
- This argues **against** a pure skin, age or background shortcut, as far as a geometric proxy can test it.

**Does not show:**
- that the models use the **lesion itself** rather than other ocular features in the centre: conjunctival redness, lids, lashes, iris, reflections, or the fingers that overlap the centre in retraction images;
- anything about causal mechanisms. The masks are coarse, and the perturbed images are out of distribution.

A proper test would need lesion masks or ophthalmologist-drawn regions, which don't exist yet.
