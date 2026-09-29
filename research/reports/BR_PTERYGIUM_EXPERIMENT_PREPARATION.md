# BR-Pterygium — Experiment Preparation Report

**Date:** 2026-09-28 · **Stage:** preparation only.
- No model was trained.
- No image was resized, augmented, deleted or relabelled.
- No split was created.
- `Datasets/` was not modified.

The hospital data and SLID are not used here.

**Evidence tags:**
- **[VERIFIED]** — computed from the files.
- **[VISUAL]** — AI visual screening by a *non-clinical* reviewer. It is an inference and must be confirmed by humans.
- **[UNKNOWN]** — cannot be determined from the data.

**Reproducibility:**
- `research/data_analysis/br_prep_analysis.py` is read-only and deterministic. It produces:
  - `br_image_index.csv` — per-image metrics and hashes;
  - `duplicate_candidate_pairs.csv`;
  - `related_candidate_pairs.csv` — automatic candidates;
  - `class_difference_stats.csv`;
  - `br_prep_summary.json`.
- The visual-review outputs are in `research/data_analysis/outputs/br/`:
  - `related_pairs_visual_review.csv`;
  - `related_groups_summary.json`;
  - `label_review_list.csv`;
  - `quality_flags.csv`.

---

## 1. Dataset size [VERIFIED]

| | Count |
|---|---:|
| Unique images | **338** |
| Source | Roboflow Universe `mauro-gobira/br-pterygium-dataset`, CC BY 4.0 |
| Authoritative copy | `Datasets/BR-Pterygium Dataset.v2i.folder/` (v1 is byte-identical, see §8) |
| Patient IDs / metadata | **None** (no EXIF, no CSV, no annotation file) |

## 2. Class distribution [VERIFIED]

| Class | Images | % |
|---|---:|---:|
| Pterygium | **138** | 40.8 |
| No Pterygium | **200** | 59.2 |

- Pterygium : No ratio is 1 : 1.45. The imbalance is moderate and manageable with class weighting later. No resampling has been done.

**Filename structure:**

| | Pterygium | No Pterygium |
|---|---|---|
| `Co-pia-de-` ("Cópia de" = "copy of") prefix | 138 / 138 | 0 / 200 |
| `image-Mauro-Gobira-N` | N = 1…132, plus 1 unnumbered | N = 1…193, plus 1 unnumbered |
| `patient_00x_{left,right}` | 5 | 6 |

The filename alone determines the label. Numbering is **per class**; `patient_005` in one class is a different person from `patient_005` in the other [VISUAL].

## 3. Image quality [VERIFIED]

| Metric | Value |
|---|---|
| Resolution | All 640×640 (Roboflow "resize, stretch"). The original resolution and aspect ratio are **lost/unknown**. |
| Aspect ratio | 1.0 for all. Irises look round in both classes, so there's no obvious class-specific distortion [VISUAL]. |
| Format / mode | JPEG, RGB. Estimated JPEG quality 75 for all (Roboflow re-encode). |
| Corrupted | 0 |
| Brightness (mean grey) | 119–165, median 146.5, SD 6.3. Very uniform. |
| RMS contrast | 34–52, median 42.8 |
| Blur (Laplacian variance) | 228–1852, median 841 |
| Clipping | No image has >1% clipped dark or bright pixels |
| Severe outliers | **None.** The 4 sharpest-blur outliers (bottom 1%: N#56, N#138, P#128, N#17) are soft but usable [VISUAL]. |

The images are **external close-up periocular photographs** (eye, lids, brow, cheek, often the nose), consistent with a phone camera. They are **not slit-lamp** images [VISUAL].

Other visual observations:
- Fingers retracting the lids appear in ≈27 images: ≈12 Pterygium and ≈15 No Pterygium, roughly 8.7% vs 7.5%.
- A surgical face mask appears in 2 Pterygium images and 0 No-Pterygium images. [VISUAL tally]

## 4. Duplicate analysis [VERIFIED + VISUAL]

Methods run across all 56,953 image pairs:
- MD5/SHA-256;
- pHash, dHash, aHash and wHash;
- pHash of the mirrored image;
- normalised cross-correlation (NCC) of 64×64 thumbnails.

ORB keypoint matching with RANSAC homography, which detects crops, resizes and re-shots of the same scene, ran on the 20,022 pairs closest by any of those signals.

| Category | Result |
|---|---|
| Identical files (hash) | **0** |
| Resized copies | **0.** All images are 640×640, and no pair is close on all hashes plus geometry. |
| Renamed copies | **0.** No two different filenames share a hash. |
| Visually near-identical (same photo or same scene) | **0.** Max ORB inliers = 28, which is far below a same-scene match, and the top pair is two different people. Max NCC = 0.88. |
| pHash ≤ 8 candidate pairs | 18. **All visually different people** (false positives from uniform framing). |
| Mirror-pHash ≤ 8 | 23. Some are **suspected bilateral pairs** (§5), not duplicates. |

**Conclusion:** there are no duplicate or near-duplicate images. The leakage risk comes from **related images** (same person), not copies.

## 5. Suspected related / bilateral images

- There are no IDs, so every relationship below is a **suspected related/bilateral image pair**. None is confirmed.
- Evidence sources:
  1. adjacent sequence numbers in the same class;
  2. the `patient_00x_left/right` naming;
  3. candidates ranked by an appearance descriptor (HSV colour and LBP texture; mutual top-3 neighbours, including cross-class);
  4. visual comparison of every candidate: 323 adjacent pairs and 199 appearance pairs.

Full list: `related_pairs_visual_review.csv`, with filenames, labels, v1/v2 splits, confidence and evidence.

| Confidence | Pairs | Images involved | Cross-label pairs | Pairs split across v1 train/valid | Pairs split across v2 splits |
|---|---:|---:|---:|---:|---:|
| High | 41 | 82 | 4 | 19 | 20 |
| High + moderate | **55** | **108** (87 N, 21 P) | **5** | **27** | 28 |
| All suspected (incl. low) | 61 | 113 | 5 | 29 | 30 |

**Key patterns:**
- **No-Pterygium sequence numbers come in consecutive same-person pairs.** Examples: N#3/4, 5/6, 7/8, 17/18, 23/24, 27/28, 29/30, 31/32, 33/34, 35/36, 62/63, 65/66, 101/102, 113/114, 128/129, 131/132, 135/136, 142/143, 158/159, 164/165, 187/188, and `patient_005_left/right`. [VISUAL, high]
  - [INFERENCE] The probable protocol is that both eyes were photographed for each control subject.
- **Pterygium images show no sequence structure.** Related P pairs were found only by appearance: P#29/30, P#38/53, P#50/61, P#123/130, P#44/73, P#27/78, P#121/108, P#34/114. [VISUAL]
- **Cross-class pairs** have one eye labelled Pterygium and the other eye of the same suspected person labelled No Pterygium:

  | Pterygium | No Pterygium | Confidence |
  |---|---|---|
  | P#37 | N#161 | high |
  | P#22 | N#37 | high |
  | P#127 | N#192 | high |
  | P#84 | N#83 | high |
  | P#83 | N#151 | moderate |

  This is clinically natural (unilateral disease). It means a person-level split must keep both eyes together even though their labels differ.
- Some suspected groups hold 3 images (e.g. `patient_001_right`, N#91 and N#137). That would imply more than one photograph per eye. [VISUAL, moderate]

**Recall is unknown:**
- Pairs outside adjacent numbers and outside the top-3 appearance neighbours were not systematically compared.
- Pterygium-class relationships are most likely under-detected.

## 6. Label quality [VISUAL — no label was changed]

- Every image was reviewed at 210 px thumbnails. Flagged images were re-reviewed as 640 px eye-region crops.
- The reviewer is non-clinical AI screening. The list is for an **ophthalmologist to review**: `label_review_list.csv`.

| Class | Category | Images | Priority |
|---|---|---:|---|
| Pterygium | Lesion **not apparent** (P#12, 19, 23, 52, 57, 83, 128) | 7 | high |
| Pterygium | Lesion **uncertain**, injection only or very small (P#49, 66, 131, pt003_left, pt006_right) | 5 | medium |
| Pterygium | Lesion plausible **plus co-pathology** (corneal/lens opacity: P#6, 22, 60) | 3 | low |
| No Pterygium | **Possible limbal lesion**: pterygium vs pinguecula vs injection (N#1, 25, 26, 57, 73, 92, 161, 179, 183, 185) | 10 | high |
| No Pterygium | **Other ocular finding** (marked haemorrhage/injection N#138; pinguecula-like N#69, 72; arcus N#17; lens opacity N#79, 162) | 6 | medium |
| No Pterygium | Mild localised redness (N#10, 126, 155, 174) | 4 | low |
| **Total** | | **35** (22 high/medium label-ambiguous + 13 co-finding/low) | |

Other findings:
- All 338 images are genuine eye/periocular photographs. There are no off-topic images.
- "No Pterygium" is **not equivalent to healthy**: at least 6 show other findings.
- Most Pterygium images show a visible nasal and/or temporal fibrovascular lesion. Severity varies widely, from early injection to large lesions invading the cornea.
- There are no severity labels.

## 7. Potential confounders

**Quantitative:** single-feature separability, measured as AUC of each raw statistic without any fitting (0.5 = none).

| Feature | Median No | Median Pt | AUC | p (Bonferroni, 19 tests) |
|---|---:|---:|---:|---:|
| RMS contrast | 43.2 | 41.8 | 0.40 | 0.05 |
| Redness (Lab a*) | 11.9 | 13.1 | 0.59 | 0.08 |
| R/B ratio | 1.36 | 1.38 | 0.58 | 0.16 |
| Saturation | 69.6 | 73.1 | 0.58 | 0.26 |
| Sharpness (Tenengrad) | 9.1k | 9.7k | 0.58 | 0.29 |
| Peripheral skin texture (wrinkle proxy) | 8.62 | 9.04 | 0.56 | 0.88 |
| Brightness, border, file size, JPEG quality, clipping | – | – | 0.47–0.55 | ≥0.7 |

What this shows:
- **No strong global photometric or acquisition shortcut.** Every |AUC − 0.5| is below 0.10. JPEG quality and resolution are identical because Roboflow re-encoded everything.
- Redness and saturation are slightly higher in Pterygium, which is expected from the lesion itself (injection), so it isn't necessarily a confound.
- The skin-texture proxy differs only weakly.

**Qualitative [VISUAL]:**
- **Apparent age:** the No-Pterygium class contains several visibly young adults with smooth skin, cosmetic brows/lashes and make-up (e.g. N#3–8, 53, 84, 87, 103, 108, 146–151). The Pterygium class is predominantly older with sun-damaged, wrinkled skin; P#128 is a young exception and also label-questionable.
  - This is consistent with pterygium epidemiology, but a CNN could learn "young, smooth periocular skin → No Pterygium".
  - **Age cannot be formally controlled because no age metadata exists.**
- **Framing/cropping:** similar in both classes (eye centred, brow to cheek). Some No-Pterygium images are wider (nose included).
- **Background:** negligible; the face fills the frame.
- **Lighting:** uniform in both classes (brightness SD 6.3 overall).
- **Camera/device:** [UNKNOWN]. EXIF was stripped and all images were re-encoded identically.
- **Acquisition sessions:** the separate numbering and `Cópia de` prefix suggest the classes were stored or exported as separate folders. Whether they were collected in different sessions is [UNKNOWN].

**Mitigations (proposed):**
- Grad-CAM on test images: does attention fall on the limbus/lesion or on periocular skin?
- A "lesion-occluded" sanity test: mask the conjunctiva/cornea region and check that performance drops toward chance.
- Report errors stratified by the visual review categories.

## 8. Version comparison (v1 vs v2) [VERIFIED]

| Aspect | v1 | v2 |
|---|---|---|
| Images | 338 | 338 (**same filenames, identical SHA-256 for all 338**) |
| Labels | same folder label for every file | same |
| Annotations | folder only | folder only (no annotation differences) |
| Roboflow preprocessing | auto-orient, 640×640 stretch, no augmentation | identical |
| Version string | "v1 2025-05-31 12:34am" | "v2 2025-05-31 12:38am" |
| Export date | 2026-07-20 | 2025-05-31 |
| Split | train 237 (131 N / 106 P) · valid 101 (69 N / 32 P) | train 237 (same files as v1 train) · valid 64 (62 N / **2 P**) · test 37 (7 N / 30 P). Valid and test were carved from v1 valid. |

- **Authoritative source: `BR-Pterygium Dataset.v2i.folder`.** It is used only as the byte source; its split is ignored.
- The v1 folder is redundant. Proposal (not executed): remove it from `Datasets/` after your approval. The original zips remain in `~/Downloads` as backup.
- The Roboflow split of each file is kept only as a metadata column (`split_v1`, `split_v2`).

## 9. Leakage risks

| Risk | Evidence | Mitigation |
|---|---|---|
| Same person in train and test | 27 high/moderate suspected pairs cross v1 splits, and 28 cross v2 splits | Split by suspected-person group |
| Cross-class same person | 5 pairs | Keep the whole group together. Stratify groups by "contains Pterygium". |
| Undetected related images (esp. Pterygium class) | Recall unknown | Human review (§12). Report it as a limitation. Run a sensitivity analysis with a conservative grouping. |
| Label in filename / ID | `Co-pia-de-` prefix, per-class numbering | Use `image_id = sha256[:12]`. Filenames never enter the pipeline as features. |
| Tiny v2 valid/test | 2 positives in v2 valid | Do not use the Roboflow splits |
| Test-set reuse in model selection | – | A locked test set, evaluated once |

## 10. Proposed split strategy (NOT implemented — awaiting approval)

**Step 0 — human confirmation (recommended before splitting):**
- Two people independently review `related_pairs_visual_review.csv` and add any pairs they notice.
- An ophthalmologist reviews `label_review_list.csv`.
- Label and group decisions are recorded in `data/processed/br/`. The raw files stay untouched.

**Grouping unit:**
- Suspected-person group = connected components of high + moderate pairs, with every other image as a singleton.
- This gives **≈283 groups** from 338 images.

**Split:**

| Set | Content | Purpose |
|---|---|---|
| **Internal test (locked)** | ~20% of groups, stratified by group label (≈57 groups, ≈68 images: ~28 P / ~40 N). Fixed seed; frozen before any model is built. | One final evaluation of the selected model |
| **Training + validation** | Remaining ~80% (≈270 images) → **5-fold stratified group k-fold**, repeated with 3 seeds. Each fold's held-out part is its validation set. | Model/hyperparameter selection, early stopping, threshold choice. Report mean ± SD across folds. |
| **Final fit** | Retrain the chosen config on all training + validation data | Evaluated once on the locked test |
| **External validation** | **None available.** SLID (if obtained) would be a *domain-shift* test (slit-lamp vs external photo), not like-for-like. Ideal: prospectively collected hospital photos with ophthalmologist labels, keyed to patients. | RQ4 generalisation |

- **Why not a single 70/15/15 split?** With ~280 independent units, a 15% validation set is ~40 images, which makes metrics too noisy. Grouped CV uses every image for validation once.
- **Test-set confidence intervals:** with ~68 images, a 95% CI on sensitivity is roughly ±12–15 percentage points. Report bootstrap CIs, resampling by group.

**Sensitivity analyses (planned):**
- (a) Grouping with "all suspected" pairs vs high only.
- (b) Primary metrics on the full test set, plus a secondary analysis excluding the high-priority label-review images. They are excluded from *analysis* only, never deleted.

## 11. Limitations

1. No patient IDs, so person grouping is **inferred**. Relationships detected by a non-clinical visual screen may be wrong or incomplete, especially within the Pterygium class.
2. 338 images from a single, undocumented source. Collection site, device, demographics, consent and diagnostic criteria are unknown.
3. Labels are folder-level, with no stated diagnostic standard. About 22 images are label-ambiguous on visual screening.
4. "No Pterygium" includes other pathology, so the task is *pterygium vs other*, not *pterygium vs healthy*.
5. Original resolution and aspect ratio were lost to the Roboflow stretch-resize.
6. The apparent age distribution may differ between classes, and age cannot be controlled.
7. External close-up photos, not slit-lamp images. Results do not transfer to slit-lamp images without validation.
8. There is no external validation set, so any result is **internal validation only** and does not reflect clinical performance.

## 12. Questions requiring manual review

1. **Related pairs:** confirm or reject the 61 suspected pairs, especially the 5 cross-class pairs and the 3-image groups, and add missed pairs. Ideally two reviewers.
2. **Labels (ophthalmologist):**
   - Are the 7 "lesion not apparent" Pterygium images truly pterygium?
   - Are the 10 "possible limbal lesion" No-Pterygium images pterygium, pinguecula or injection?
3. **Other findings:** should images with other pathology stay in "No Pterygium"? This affects how the task is defined.
4. **Original source:** can the uploader (Mauro Gobira) or an associated publication be contacted for patient IDs, laterality, device and diagnostic criteria? That would replace inferred grouping with real IDs.
5. **Version cleanup:** may the redundant v1 folder be removed from `Datasets/`? The zip backup remains in `~/Downloads`.
6. **Split approval:** is the strategy in §10 approved, including the ~20% locked test and 5-fold grouped CV?
