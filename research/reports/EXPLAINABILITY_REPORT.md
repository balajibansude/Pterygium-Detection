# Explainability Report (Grad-CAM Review)

**Date:** 2026-09-30.

**Sources:** the saved Grad-CAM heatmaps (`artifacts/image/gradcam/*_cams.npy`), reviewed with `research/modeling/post_training/gradcam_review.py`.
- Region statistics: `research/results/gradcam_region_summary.csv` and `gradcam_attention_summary.csv`.
- Review panels (git-ignored, patient images): `artifacts/image/gradcam/{convnext_tiny,densenet121}_review_panel.png`. They show every FP and FN, plus 6 random TP and 6 random TN.

**Method:** Grad-CAM of the *Pterygium* logit at the last feature stage, averaged over the 5 fold checkpoints, on the 67 locked-test images, at each model's frozen threshold.

> **Grad-CAM does not prove that a model uses the lesion.** It shows where the gradient-weighted activations of one layer are large, at low spatial resolution: a 7×7 grid upsampled to 224 px. It is one piece of evidence alongside the occlusion test (`OCCLUSION_SANITY_REPORT.md`).

The review is visual and **non-clinical**. At the review resolution, conjunctiva, limbus and cornea cannot be told apart reliably.

## 1. Region statistics (share of CAM mass; uniform attention in brackets)

| Model | Outcome | n | Eye-ellipse proxy [0.31] | Central 60% box [0.36] | Outer 10% border [0.36] | CAM peak inside ellipse |
|---|---|---:|---:|---:|---:|---:|
| ConvNeXt-Tiny | TP | 24 | **0.64** | 0.71 | 0.11 | 24/24 |
| | TN | 36 | 0.26 | 0.30 | 0.40 | 12/36 |
| | FP | 3 | 0.52 | 0.57 | 0.22 | 3/3 |
| | FN | 4 | 0.37 | 0.43 | 0.32 | 3/4 |
| DenseNet121 | TP | 27 | **0.65** | 0.70 | 0.11 | 26/27 |
| | TN | 31 | 0.13 | 0.19 | 0.49 | 1/31 |
| | FP | 8 | 0.43 | 0.49 | 0.24 | 5/8 |
| | FN | 1 | 0.45 | 0.49 | 0.23 | 1/1 |

## 2. Visual review by outcome

| Outcome | ConvNeXt-Tiny | DenseNet121 |
|---|---|---|
| **TP** | Focal hot spot over the **conjunctival/limbal wedge** on one side of the cornea (towards a canthus), where a lesion is visible. Occasionally it extends onto the adjacent cornea. Little on skin or borders. | Same pattern. Slightly broader blobs centred on the ocular surface. |
| **TN** | Weak, diffuse map over **periocular skin, brow, cheek and image corners**. There is no focal ocular hot spot, which is expected when the Pterygium logit has little support. | More strongly **border- and corner-weighted** (49% of mass in the border band). Same interpretation. |
| **FP** | 3 images. **N#56** (blur-flagged; young subject with cosmetic brows): hot spot on the conjunctiva at one side of the cornea. **N#17** (arcus / blur flag; **lid retracted by a thumb**): conjunctiva near a canthus. **An unflagged lid-retraction image**: hot spot on the canthal conjunctiva beside the retracting fingers. So 2 of 3 FPs are lid-retraction images. | 8 images. Most have hot spots on the canthal-side conjunctiva of older eyes. Two focus **below the eye** (lower lid/cheek), and one lid-retraction image focuses on the lid/finger-adjacent area. |
| **FN** | 4 images. Attention falls **off the lesion**: upper lid/brow (P#127), lower lid/cheek (diffuse), and the lateral canthus. One map is on the eye but weak (p = 0.30). | 1 image (p = 0.23), with a weak hot spot at the lateral canthus. |
| Image borders | Low for positives (11%). High only for TN, where the map is diffuse. | Same, more pronounced for TN. |
| Fingers | Present in several errors. Hot spots sit **next to** the fingers (on the exposed conjunctiva), not clearly *on* them. | One FP with finger-adjacent attention. |

## 3. Interpretation

**Consistent with lesion-region use:**
- For correct positives, both models concentrate attention on the ocular surface in the region where pterygium typically appears.
- The occlusion test agrees: hiding the centre drops AUC to chance.

**Not established:**
- The review can't say whether the focal region is the **fibrovascular lesion** itself, or co-located redness, pinguecula-like tissue, the caruncle or the lid margin.
- Nasal vs temporal side can't be stated: BR records no laterality, so an image side can't be mapped to an anatomical side.
- Several false positives attend to the canthal-side conjunctiva of eyes the audit already flagged (arcus, blur), or of older eyes. This is consistent with the models responding to **conjunctival appearance generally**, not only to pterygium.
- Errors involving off-eye attention (lids, brow, cheek) show that non-lesion regions sometimes drive the output.

**Needed for a stronger claim:**
- ophthalmologist-drawn lesion regions, to quantify overlap between CAM and lesion (for example, pointing-game or energy-in-mask metrics);
- the same review on a second, independent image source.
