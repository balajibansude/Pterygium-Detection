# BR-Pterygium Source-Confounding Audit

**Date:** 2026-10-03

**Type:** read-only **dataset audit**. This is **not** a new model evaluation. No model was trained or run, and no label, split, image or prediction was changed.

**Approved by:** the project lead (Stage 1, Part B).

**Script:** `research/paper/working_notes/scripts/br_source_confounding_audit.py`. It uses PIL, numpy, scipy and matplotlib only, with seed 20261003 and 2,000 bootstrap resamples.

**Outputs** (all in `research/paper/working_notes/br_confounding/`):

| File | Contents |
|---|---|
| `per_image_low_level_features.csv` | One row per image, keyed by `image_id` (the SHA-256 prefix). No filenames. |
| `class_difference_full_338.csv` | Per-feature statistics, all 338 images |
| `class_difference_dev_271.csv` | Per-feature statistics, development split only |
| `audit_summary.json` | Categorical cross-tabs and provenance counts |
| `cliffs_delta_forest_full.png` | Forest plot of effect sizes. Aggregate statistics only, no eye images. |
| `top_feature_distributions.png` | Class histograms of the 8 largest effects. Aggregate statistics only, no eye images. |

---

## 1. Question

Do the *Pterygium* and *No Pterygium* images differ systematically in low-level **acquisition or processing** properties? If they do, a CNN could learn those properties instead of the lesion. The risk is real in this literature:
- The review in r7 (Abdani et al.) describes benchmarks in which the normal and pterygium images came from different sources.
- Some studies use a public Mendeley dataset whose pterygium images are a different modality from its other classes.

**What this audit can and cannot show:**
- It can detect **measurable** differences that would be *consistent with* source confounding.
- It cannot prove or disprove that the classes came from different devices, sites or sessions.
- A difference may also come from the pathology itself, or from the patient population (age, sun exposure, skin tone). The audit cannot separate these explanations.

## 2. Data and what pre-processing already erased

- **Images:** all 338 unique BR-Pterygium images (Roboflow v2 export; byte-identical to v1).
- **Groups:** 283 suspected-person groups, taken from the canonical split manifest `br_split_primary.csv`. Its SHA-256 was unchanged after the audit.
- **Locked test images** (67) are **included** because this measures a property of the dataset, not model performance. No model was applied to any image. Results are also reported for the development split alone (n = 271).

**Roboflow pre-processing** is documented in the local file `Datasets/BR-Pterygium Dataset.v2i.folder/README.roboflow.txt` *[VERIFIED, local file]*:
- "Auto-orientation of pixel data (**with EXIF-orientation stripping**)"
- "Resize to 640x640 (**Stretch**)"
- "No image augmentation"

**Consequence:** the export re-encoded every image through the same pipeline. Original dimensions, aspect ratio, EXIF metadata (camera model, capture date) and the original compression settings are therefore **no longer observable**. File-format checks can only confirm that the export was uniform; they say nothing about where the originals came from. This is the main limit on what the audit can detect (§6).

## 3. Method

### 3.1 Measured properties

There are 44 measurements in six families.

| Family | Properties |
|---|---|
| **File and encoding** | Width and height; JPEG quantisation-table hash; chroma subsampling; progressive flag; EXIF and ICC presence; file bytes and bits per pixel; 8×8 JPEG blockiness (horizontal and vertical) |
| **Geometry and resampling** | Radial high-frequency power fractions (above 0.25 and 0.40 cycles/px). Per-axis 99%-power spectral cut-offs and their log ratio, a **stretch signature**: stretching a non-square original to 640×640 resamples the two axes differently. Log ratio of horizontal to vertical high-frequency energy. |
| **Brightness and exposure** | CIE L\* mean, SD, 1st and 99th percentile; % dark-clipped pixels; % bright-clipped pixels |
| **Colour (global)** | R, G and B means; R/G and B/G ratios; HSV saturation; CIE a\* (red–green) and b\* (yellow–blue) |
| **Sharpness and noise** | Laplacian variance; Tenengrad; Immerkær noise-σ estimate |
| **Border and framing** (away from the lesion) | Outer 10% border band: L\*, saturation, a\*, b\* and SD. Corner-to-centre vignetting ratio. Uniform edge rows (letterbox or padding detection). Fraction and centroid of sclera-like pixels, as a proxy for eye position and framing. |

**Filenames** were used only to locate files, plus one descriptive provenance cross-tab (§4.1). They were never used as features.

### 3.2 Statistics

All statistics were fixed in the script before the first run.

- **Effect size:** AUC of the raw feature (Pterygium vs No Pterygium, with no model fitted), reported as **Cliff's δ = 2·AUC − 1**. The standardised mean difference (SMD) is also given.
- **Uncertainty:** 95% percentile CIs from 2,000 bootstrap resamples of **suspected-person groups**, so that same-person images don't shrink the CIs.
- **Testing:** Mann–Whitney U, with **Benjamini–Hochberg FDR** correction across the 36 non-constant numeric features.
- **Magnitude bands** for |δ| (Romano et al. 2006, a common convention): below 0.147 negligible, below 0.33 small, below 0.474 medium, otherwise large.
- **Decision rule:** a feature is treated as a material confounding signal only if its effect is at least **medium** *and* it survives FDR correction. Significance alone is not enough, because n = 338 can detect trivially small differences.

## 4. Results

### 4.1 File, encoding and provenance: identical by construction

| Property | No Pterygium (n = 200) | Pterygium (n = 138) |
|---|---|---|
| Dimensions | 640×640: 200 | 640×640: 138 |
| JPEG quantisation table | one table (`d4ba5ebc`): 200 | the same table: 138 |
| Chroma subsampling | 4:2:0 (code 2): 200 | 4:2:0: 138 |
| Progressive / EXIF / ICC | none / none / none | none / none / none |
| Letterbox or uniform padding rows | 0 images | 0 images |
| Filename series `image-Mauro-Gobira-…` | 194 | 133 |
| Filename series `patient_N_left/right` | 6 | 5 |
| `Cópia de` (copy) prefix | 0 | 138 |

**Interpretation:**
- **Encoding.** Encoding uniformity reflects Roboflow's re-encoding, not the original sources.
- **Naming series.** *[our interpretation]* Both naming series occur in **both** classes. That weakly suggests a shared curation workflow. Against this, three things point to the classes being assembled **separately**, which is consistent with, but does not prove, separate collection batches:
  - The `Cópia de` prefix is exclusive to Pterygium.
  - Sequence numbers restart at 1 within each class (BR-PREP summary: No Pterygium 1–193, Pterygium 1–132).
  - The `Cópia de` prefix means a file-copy step (probably Google Drive). Copying does not change pixels.

### 4.2 Pixel-level properties: small effects, no medium or large effects

**Full dataset** (n = 338; 283 groups), every feature with |δ| ≥ 0.147 and FDR q < 0.10:

| Feature | Family | Median No / Pterygium | Cliff's δ [95% group-bootstrap CI] | SMD | BH q | Magnitude |
|---|---|---|---|---:|---:|---|
| R/G ratio | colour | 1.258 / 1.278 | **+0.207** [+0.069, +0.336] | 0.30 | 0.029 | small |
| Border band a\* (redness) | border, away from lesion | 11.38 / 12.54 | +0.190 [+0.053, +0.324] | 0.27 | 0.029 | small |
| L\* SD (global contrast) | exposure | 16.77 / 16.23 | −0.188 [−0.319, −0.063] | −0.32 | 0.029 | small |
| L\* 1st percentile (shadows) | exposure | 13.58 / 15.56 | +0.187 [+0.056, +0.315] | 0.30 | 0.029 | small |
| a\* mean (redness) | colour | 11.91 / 13.07 | +0.184 [+0.043, +0.320] | 0.29 | 0.029 | small |
| G mean | colour | 137.7 / 135.3 | −0.177 [−0.299, −0.036] | −0.26 | 0.034 | small |
| Log spectral cut-off ratio x/y (stretch signature) | resampling | −0.357 / −0.337 | +0.174 [+0.035, +0.297] | 0.27 | 0.034 | small |
| HSV saturation | colour | 0.273 / 0.286 | +0.157 [+0.010, +0.286] | 0.21 | 0.060 | small |
| Tenengrad (sharpness) | sharpness | 9,086 / 9,743 | +0.155 [+0.025, +0.283] | 0.21 | 0.060 | small |
| Horizontal spectral cut-off | resampling | 0.234 / 0.244 | +0.153 [+0.020, +0.285] | 0.28 | 0.060 | small |

**All other features** were negligible (|δ| < 0.147). These include file size, JPEG blockiness, noise σ, Laplacian blur, clipping, vignetting, border brightness and SD, the vertical cut-off and the sclera-position centroids.

**Largest effect:** |δ| = 0.207, which corresponds to a single-feature AUC of 0.604. **No feature reached the medium band.**

**Development split only** (n = 271): the same features lead, with similar sizes (largest R/G δ = +0.251 [+0.103, +0.398]). The overlap in the CIs means no feature differs between the two analyses. Border saturation (+0.199) and sclera fraction (−0.169) cross into "small" in the development split. **Again no medium or large effect.**

**Distributions** (`top_feature_distributions.png`):
- Every leading feature is **unimodal in both classes** and overlaps heavily.
- In particular, the stretch signature (log cut-off ratio) shows **no separate cluster** in either class. A class-specific cluster is what we would expect if one class came from a device with a different native aspect ratio.
- Both classes have the same sign of cut-off asymmetry (median about −0.35). *[our interpretation]* This is consistent with the originals having broadly similar native geometry. It is not proof of the same device.

### 4.3 Multivariate context, from existing results with no new fitting

The project's existing **hand-crafted colour/texture + logistic-regression baseline** already tests a multivariate combination of this kind:
- **Features:** HSV colour histograms, Lab redness, brightness/contrast and sharpness.
- **Protocol:** trained under the frozen, person-grouped protocol.
- **Result:** development OOF ROC-AUC **0.527 [0.455, 0.595]**; the single locked-test evaluation gave 0.566 [0.420, 0.715] (`research/final/MODEL_RESULTS_TABLE.md`, Tables 1 and 3).

Within the features that baseline used, combined global colour, exposure and sharpness statistics separate the classes **barely better than chance**. That baseline did **not** include the resampling and spectral features introduced here.

## 5. Interpretation

1. **No strong source signature was found.**
   - **Encoding and file metadata:** identical across classes, though this is uninformative because Roboflow re-encoded everything.
   - **Spectral, sharpness, noise and framing measures:** differ by at most a small amount.
   - **Multivariate check:** the existing colour/texture baseline was near chance.
   - **Conclusion:** a simple acquisition shortcut of the kind documented in some public pterygium benchmarks is **not supported** by these measurements.
2. **The small differences have competing explanations that this audit cannot separate:**
   - **Redness and saturation** (R/G, a\*, saturation). Pterygium is a fibrovascular, often injected lesion, so higher redness in the Pterygium class is **expected from the pathology**. Global colour statistics include the lesion area.
   - **Redness in the border band** (+0.19). This band is mostly lid and periocular skin, so lesion redness explains it less directly. Possible explanations: periocular inflammation, **patient-population differences** (pterygium is associated with age and UV exposure, so skin tone, sun damage or age may differ between classes), or lighting or white balance. *[hypotheses; not tested]*
   - **Stretch signature and horizontal cut-off** (δ ≈ +0.15 to +0.17). These would be consistent with modest differences in original resolution, framing or zoom between classes. They would also be consistent with differences in image *content* (lid aperture, lesion texture), because spectral cut-offs depend on content as well as resampling.
   - **Shadow level, contrast and sharpness.** These are consistent with differences in lighting or framing. Lesion texture would also raise Tenengrad.
3. **The audit lowers but does not remove the confounding concern:**
   - Because Roboflow stripped EXIF and stretched every image, the most diagnostic evidence (device model, native resolution and aspect ratio, original JPEG tables) **is gone**.
   - A device difference with similar colour and sharpness statistics would not be detected here.
   - **Absence of evidence is not evidence of absence.**
4. **Consistency with the existing model analyses.** The occlusion test showed that hiding the central ocular region drops ConvNeXt-Tiny test AUC to 0.47–0.54, while hiding a 10% border slightly *raises* it (0.976). *[our interpretation]* This is consistent with the model relying on the central ocular region rather than border or global acquisition cues. It still does not show that the lesion itself is used (`OCCLUSION_SANITY_REPORT.md`).

**Suggested wording for the manuscript** *(draft; requires guide review)*:

> "A read-only audit of 44 low-level image properties found no medium or large class differences (maximum |Cliff's δ| = 0.21). Small differences in redness, contrast and a spectral resampling index were observed. They may reflect the lesion, the population or acquisition, and cannot be attributed. Because the public export re-encoded and stretched all images and stripped EXIF metadata, acquisition-source confounding cannot be excluded."

## 6. Limitations

- **Pre-processing erased the key evidence:** original dimensions, EXIF metadata and compression history (§2).
- **Global and border features mix sources of variation.** Lesion, patient and acquisition all contribute. There are no lesion masks, so lesion pixels cannot be excluded rigorously; the border band is only an approximation of "away from the lesion".
- **Suspected person groups are unconfirmed.** The group bootstrap handles them, but if the grouping is wrong the CIs may be too narrow or too wide.
- **Univariate screening.** Each feature was tested separately. A combination of small effects could still be exploitable. The existing hand-crafted baseline covers colour, texture and sharpness combined, but not the new spectral features (see follow-up F3).
- **Power.** With 138 vs 200 images, CI half-widths are about ±0.13 in δ. A true small-to-medium effect could be under- or over-estimated.
- **Multiple comparisons** are controlled by FDR across 36 features. The families are correlated (for example R/G, a\* and G), so these are **not 36 independent findings**.
- **Locked test images were measured** as part of the dataset, as approved for a dataset audit. No model predictions were computed or read, so model selection and test integrity are unaffected.

## 7. Recommended follow-up

| # | Action | Value | Cost | Needs |
|---|---|---|---|---|
| F1 | **Ask the curator (Roboflow user `mauro-gobira`) for the originals or acquisition details:** device(s), whether both classes came from the same clinic and session, who labelled the images, consent. The originals would restore the EXIF and resolution evidence. | **High:** the only way to resolve source confounding directly | Email | Guide approval to contact |
| F2 | **Ophthalmologist review of the 22 label-ambiguous images**, as already planned. A sensitivity analysis on stored predictions only. | High | About 1–2 h of clinician time | Clinician |
| F3 | **Multivariate shortcut probe:** a logistic regression on these 44 audit features, using the **development split only** under the existing grouped folds; the locked test set is not used. Tests whether the small effects **combine** into an exploitable signal. It is a new (small) model fit, so it **needs your approval**. | Moderate | Seconds on CPU | **Approval** |
| F4 | **Lesion-masked colour statistics:** repeat §4.2 excluding lesion pixels, using clinician-drawn lesion outlines (also useful for quantifying Grad-CAM overlap) | Moderate | Clinician annotation | Clinician |
| F5 | **Manuscript:** report this audit in the Methods/Supplement as a dataset-quality check, and state source confounding as a limitation | Essential | — | — |

## 8. Integrity confirmation

- **Files read:** BR image files; `br_image_index.csv` (filename-to-hash lookup); `br_split_primary.csv` (group IDs only).
- **Files written:** only in `research/paper/working_notes/`.
- **No model was loaded or run.** No prediction file, label, split or canonical report was opened for writing.
- **Hashes:** every file under `artifacts/`, `research/{modeling,results,reports,final,data_analysis}/`, `demo_app/`, `Datasets/` and `data/` was hashed (SHA-256) before and after the audit; see the Stage 1 report.
