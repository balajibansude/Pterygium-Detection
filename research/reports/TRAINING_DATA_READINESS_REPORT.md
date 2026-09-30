# Training Data Readiness Report

**Date:** 2026-09-29 · **Stage:** transition from dataset audit to model experimentation.

**Authoritative sources:**
- `MASTER_DATA_AUDIT_REPORT.md` (2026-09-28). It supersedes `DATASET_AUDIT_REPORT.md`; `DATA_AUDIT_REPORT.md` does not exist.
- `BR_PTERYGIUM_EXPERIMENT_PREPARATION.md`
- `CLINICAL_AND_LABEL_VALIDATION_CHECKLIST.md`

**Re-verified for modeling** by `research/modeling/data_audit/*.py`:
- `research/results/hospital_modeling_audit_summary.json`
- `research/results/br_modeling_audit_summary.json`

Every number below was reproduced from the raw files on 2026-09-29.

> **Open validation items.** The "must confirm before model training" items in `CLINICAL_AND_LABEL_VALIDATION_CHECKLIST.md` §4A are **still unanswered**:
> - ethics approval;
> - the BR task definition;
> - ophthalmologist label review;
> - two-person confirmation of BR person groups;
> - the hospital grading scale.
>
> The experiments that follow therefore proceed as **provisional, internal, exploratory** research. Every result must be read with these items open, and re-run once they are resolved. No result is a clinical claim.

## 1. Available datasets

| Dataset | Local | Unit | Count | Labels |
|---|---|---|---:|---|
| HVD hospital (raw CSV, canonical) | Yes | records with MRD | 259 (255 unique MRDs) | Per-eye grade text: 1, 1-2, 2, 2-3, 3, 4 (scale undocumented) |
| | | graded eye rows | 295 (288 unique `(MRD, eye)`; 217 patients) | |
| BR-Pterygium (v2 folder; v1 byte-identical) | Yes | images | **338** (138 Pterygium / 200 No Pterygium) | Folder-level presence/absence only |
| SLID | **No** | – | 0 | – |
| Hospital images | **No** | – | 0 | – |

## 2. Hospital data

**Patients and eyes:**
- 217 patients have at least one graded eye.
- Eyes per patient: 145 have 1, 69 have 2, and 3 have 4 (the 4-row cases are repeated MRDs).

**Duplicates:**
- 4 MRDs appear twice, and their records are not identical.
- 7 `(MRD, eye)` keys repeat, across 14 rows.
- 5 eye rows are exact duplicates on every modeling field. They are dropped in the modeling table (290 rows remain), and the repeated keys never carry conflicting grades.

**Rows without an MRD:** 63 rows have no MRD. They are excluded, because they can't be grouped or linked (DATA_CLEANING_PLAN H5).

**Available pre-operative variables:**
- age and sex;
- UCVA and BCVA distance (Snellen converted to logMAR; CF/HM flagged, not converted);
- near VA (N notation);
- sphere and cylinder;
- lens status;
- complaint duration.

**Missing values** (eye rows, strict target set):
- UCVA logMAR 8.7%, BCVA 6.5%, near 6.1%, sphere 5.8%;
- **cylinder 65%**;
- lens status 14%, complaint duration 17%;
- keratometry 83–98% (excluded).

**Post-operative and follow-up variables:**
- These are FU1/FU2 visual acuity, refraction and complications.
- **They are leakage for every pre-operative target and are excluded.**
- Surgery date and type are treatment received; they are excluded from pre-operative models.

**Value checks:**
- 0 impossible ages (range 20–83).
- 1 sphere above +8 D (+11 D, OD). It is kept and flagged; it is not "corrected".
- 4 positive cylinder values in a mostly negative-cylinder sheet (sign convention [CONFIRM]).
- 1 FU1 date earlier than the surgery date (a follow-up field, not used).
- 2 complaint cells contain a value that equals an `Area` entry, which suggests misaligned entry. Complaint text is not used.

**Surgery:**
- 250/259 records have a surgery date, and **0 records document no surgery**, so there is no negative class.
- The operated eye is stated in only 59 records.

## 3. BR-Pterygium image data

- **Images:** 338 decodable (0 corrupted), all 640×640 RGB, JPEG. They were stretch-resized by Roboflow, so the original aspect ratio is lost.
- **Duplicates:**
  - 338 unique SHA-256.
  - 0 near-duplicates at a strict threshold (pHash ≤ 4 **and** dHash ≤ 4).
  - 33 looser hash candidates (≤ 8 bits). The earlier visual review of candidates like these found different people, so they are not merged.
- **Filename leakage:** every Pterygium filename starts with `Co-pia-de-` [VERIFIED]. Filenames are therefore **never** written to split manifests or used by the model.
- **Suspected related images (no patient IDs):**
  - 61 suspected pairs: 41 high, 14 moderate, 6 low. Of the high + moderate pairs, 5 cross labels.
  - Grouping high + moderate pairs gives **283 groups**; 53 groups hold more than one image, and 5 contain both labels.
  - The groups are **not confirmed** by human reviewers.
- **Label questions:** 35 images are flagged for ophthalmologist review, 22 of them as label-ambiguous. No label is changed.
- **Roboflow splits:** these are unusable. v2 valid has only 2 Pterygium images, and suspected same-person pairs cross the splits.

## 4. Possible leakage and how it is controlled

| Risk | Control |
|---|---|
| Same person in train and test (BR) | Split by suspected-person group (high + moderate). Low-confidence links to the test set are flagged for a sensitivity analysis. |
| Label in filename (BR) | Manifests carry only `image_id = sha256[:12]`; filenames never reach the model |
| Roboflow splits (BR) | Ignored |
| Both eyes / repeated MRDs in train and validation (hospital) | Grouped CV by MRD |
| Post-operative information (hospital) | Role table excludes all follow-up and surgery variables |
| Imputation or scaling fitted on test data | All preprocessing sits inside the sklearn pipeline, fitted per training fold |
| Test-set reuse (BR) | One locked test fold; model selection uses dev CV only; the test set is evaluated once |

## 5. Experiments that are scientifically possible now

1. **Binary pterygium detection** (BR, Pterygium vs "No Pterygium"). The negative class may include other findings.
   - Protocol: person-grouped 5-fold CV on dev (271 images) plus a locked internal test set (67 images).
   - This is internal validation only.
2. **Hospital grade classification from pre-operative clinical variables.** The grade is used as an ordinal label with its **original names**, and no clinical meaning is assigned to it.
   - Strict set: grades 1, 2, 3; 277 eyes from 207 patients.
   - Intermediate grades appear only in sensitivity analyses. Grade 4 (n = 2) is excluded.
   - Protocol: MRD-grouped repeated CV.
   - This is an association study, not prognosis.
3. **Image explainability** (Grad-CAM) and error analysis against the audit's label-review and quality flags.

## 6. Experiments not currently possible

| Experiment | Reason |
|---|---|
| Surgery necessity / indication prediction | No non-surgical cases; surgery fields record treatment received |
| Pterygium detection from hospital data | All hospital cases have pterygium; no images |
| Image-based severity grading | No graded images |
| Localisation / segmentation | No boxes or masks |
| Multimodal image + clinical model | No image → patient → eye → record linkage (see `MULTIMODAL_FEASIBILITY_REPORT.md`) |
| External validation | SLID is absent; no independent image set exists |
| Multiclass ocular disease classification | Requires SLID |

## 7. Current limitations

- **Small data:** 338 images from one undocumented source, and 277 eyes.
- **Unconfirmed groupings:** BR person groups are inferred by non-clinical visual screening, and recall is unknown.
- **Unknown label standards:** the BR labelling standard and the hospital grading scale are both undocumented.
- **Possible confounders in BR:** apparent age and skin texture, visually assessed (BR-PREP §7).
- **Modality:** the images are external close-up photographs. Results must not be transferred to slit-lamp images.
- **Ethics and data use** for the hospital data are unconfirmed.
