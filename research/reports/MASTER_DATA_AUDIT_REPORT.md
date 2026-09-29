# Master Data Audit Report — Pterygium Detection Project

**Audit date:** 2026-09-28 · **Stage:** data audit only. No models were trained, no data was modified, and no splits were created.
**Supersedes:** `DATASET_AUDIT_REPORT.md` (2026-09-27). One correction: that report said the 4 repeated MRDs were identical duplicates. They are not (§5).

**Evidence tags** used throughout:
- **[VERIFIED]** — computed directly from the local files by the scripts below.
- **[INFERENCE]** — a reasoned interpretation, not proven.
- **[UNKNOWN]** — cannot be determined from the files.
- **[CLINICAL CONFIRMATION]** — needs a guide/ophthalmologist.

**Reproducible from** (read-only against `Datasets/`):
- `research/data_analysis/audit_hospital.py` → `outputs/hospital_audit.json`, `hospital_raw_vs_clean_columns.csv`
- `research/data_analysis/audit_images.py` → `outputs/br_images.csv`, `br_near_dup_pairs.csv`, `br_image_summary.json`
- `research/data_analysis/build_manifest.py` → `reports/DATASET_MANIFEST.json`

Outputs contain aggregate statistics only. The manifest and CSVs contain no MRD numbers.

---

## 1. Executive summary

1. **SLID is not in `Datasets/`.** Neither the images nor `Annotations.csv` exist anywhere on this machine. [VERIFIED] The only traces are `~/Downloads/download_slid.sh` and `SLID_DOWNLOAD_VERIFICATION.md`. That note itself reports *"Images downloaded: 0"*, and the annotation file it describes is also absent now. Every SLID figure quoted there is unverified and is excluded from this audit.
2. **BR-Pterygium is one dataset of 338 images, delivered twice.** The v1 and v2 exports are byte-identical (same SHA-256, same filenames) and differ only in the train/valid/test split. [VERIFIED] The class split is 138 Pterygium vs 200 No Pterygium.
   - The images are **external close-up eye photographs, not slit-lamp images**. [INFERENCE, visual]
   - They are Roboflow-resized to 640×640 (stretched).
   - Labels are **folder-level presence/absence only**: no boxes, masks or severity.
3. **BR-Pterygium has patient-level leakage.** Consecutively numbered images show the same person's two eyes, and several such pairs are split across train and valid. [INFERENCE, visual; e.g. No-Pterygium #3/#4, #7/#8, `patient_005_left/right`] There are no patient IDs, so grouping has to be rebuilt by manual review.
4. **The hospital dataset is a surgical pterygium cohort with no negatives.**
   - 250/259 records have a surgery date, 249 have a surgery type, and 0 records document "no surgery". [VERIFIED]
   - **This dataset cannot independently train a balanced surgery-decision classifier, nor a pterygium present/absent classifier.**
5. **Hospital severity grades (1–4) exist, but the grading scale is undocumented.** [CLINICAL CONFIRMATION]
   - Grade 4 has 2 eyes.
   - "1-2" / "2-3" grades were rounded **up** in `EYE_LEVEL_MODEL_DATA`, and a binary target {1,2} vs {3,4} was created without documentation.
6. **The raw hospital sheet has 63 rows without an MRD number.** The cleaned file silently dropped them. They include:
   - 55 continuation lines (second complaints, history entries, extra grades);
   - 8 substantial clinical records that may be separate patients.
7. **The `.xlsx` raw file is corrupted by Excel type conversion.** 2,126 cells became dates:
   - Snellen `6/12` → `2024-06-12`;
   - grades `2-3` → `2025-02-03`;
   - dd-mm-yyyy surgery dates read as mm-dd.

   The **CSV export preserves the original text** and is the correct raw source. [VERIFIED]
8. **The hospital images and clinical data cannot be linked.** The hospital data has no images, and neither public dataset has patient IDs. **Multimodal patient-level fusion is currently not supported by the available data.**

---

## 2. Dataset inventory

Full per-file list with SHA-256: `DATASET_MANIFEST.json`. The folder holds 686 files and 54 MB. No `.json`, `.yaml`, `.parquet`, `.zip`, `.webp`, `.png`, mask or annotation files are present. [VERIFIED]

| File | Type | Size | Rows | Cols | Images | Likely dataset | Status |
|---|---|---:|---:|---:|---:|---|---|
| `Data-HVD 12.09.2025 - Sheet1.csv` | CSV | 131 KB | 808 (5 header + 259 MRD + 63 no-MRD + 481 empty) | 95 | – | Hospital | **Raw — canonical source** (text preserved) |
| `Data-HVD 12.09.2025 .xlsx` | XLSX (Sheet1 + empty Sheet2) | 106 KB | 808 | 95 | – | Hospital | Raw — **type-corrupted** (§4.2) |
| `CLEANED_PATIENT_DATA.xlsx` | XLSX | 146 KB | 259 | 140 | – | Hospital | Cleaned (undocumented process) |
| `CLEANED_PATIENT_DATA(1).xlsx` | XLSX | 146 KB | 259 | 140 | – | Hospital | **Identical copy** |
| `EYE_LEVEL_MODEL_DATA.xlsx` | XLSX | 33 KB | 295 | 23 | – | Hospital | Derived eye-level table (label transformations) |
| `EYE_LEVEL_MODEL_DATA(1).xlsx` | XLSX | 33 KB | 295 | 23 | – | Hospital | **Identical copy** |
| `BR-Pterygium Dataset.v1i.folder/` | 338 JPG + 2 TXT | ~27 MB | – | – | 338 | BR-Pterygium | Raw export v1 (train/valid) |
| `BR-Pterygium Dataset.v2i.folder/` | 338 JPG + 2 TXT | ~27 MB | – | – | 338 | BR-Pterygium | Raw export v2 (train/valid/test). **Same images as v1** |
| SLID | – | – | – | – | **0** | SLID | **NOT PRESENT** |

Outside `Datasets/`, and not part of the data:
- `pterygium.jpg`: a single 800×572 image in the project root. Its closest BR match is pHash distance 18, so it is not in BR.
- `~/Downloads`: the original copies of all the hospital files, which are identical, plus the BR zips.

---

## 3. File duplication [VERIFIED]

| Group | Files | Evidence | Meaning |
|---|---|---|---|
| Cleaned table | `CLEANED_PATIENT_DATA.xlsx` = `(1)` | identical MD5/SHA-256 | Download duplicate. Keep one as reference. |
| Eye-level table | `EYE_LEVEL_MODEL_DATA.xlsx` = `(1)` | identical hash | Download duplicate |
| Raw hospital | `.csv` vs `.xlsx` | different bytes, same 808×95 grid | Two exports of the same sheet. They differ in cell types (§4.2). |
| BR images | all 338 v1 images = 338 v2 images | identical SHA-256 and filenames | **Same dataset, re-split.** Never treat v1 and v2 as two datasets. |
| BR READMEs | v1 vs v2 | differ only in version string and export date | Roboflow version metadata |

**Image duplicates inside BR** [VERIFIED + visual check]:
- There are 0 exact duplicates (MD5).
- A pHash search at Hamming distance ≤8 found 18 candidate pairs: 1 at distance 6 and 17 at distance 8. I inspected every pair visually, and all 18 are **different people**. They are false positives, caused by the uniform framing of eye close-ups.
- **Conclusion:** there are no duplicate images, but there *are* repeated **persons** (both eyes, adjacent numbers). pHash cannot detect that.

---

## 4. Hospital raw vs cleaned comparison

### 4.1 Summary table [VERIFIED]

| Step | Raw rows | Clean rows | Added cols | Removed cols | Changed values | Removed records |
|---|---:|---:|---:|---:|---:|---:|
| Raw CSV → `CLEANED_PATIENT_DATA` | 259 MRD rows (+63 no-MRD rows) | 259 | 45 (derived `_Clean`, `_Months`, `_logMAR`, `_Category`) | 0 (all 95 kept, renamed) | **10** of 9,797 compared non-null cells | **63 no-MRD rows dropped**. 0 MRD rows dropped. The 4 repeated MRDs were kept. |
| `CLEANED` → `EYE_LEVEL_MODEL_DATA` | 259 records | 295 eye rows | 3 targets + harmonised features | ~117 (follow-up, surgery, raw strings) | Grades transformed (§8) | 38 records with no grade in either eye. 9 eyes that have a Type but no Grade. |

Cell-level comparison of cleaned vs raw CSV text, matched on the first 95 columns by position with row order verified identical by MRD:
- **9,787 cells equal.**
- **10 changed:**
  - Sex `Feamle`/`Femal` → `Female` (2);
  - Pterygium type `biheaded` → `Bi-headed` (8).
- **0 values deleted** and **0 missing values filled** in the original columns.
- Grades, dates, surgery type and complications in the original columns are **unchanged**. All transformation happens in the 45 added columns and in the eye-level table.

### 4.2 Reconstructed cleaning process (what appears to have happened)

| Issue | Raw evidence | Cleaned file | Assessment |
|---|---|---|---|
| Excel dates from Snellen VA | `.xlsx` holds 1,860 VA cells typed as dates (`6/12` → `2024-06-12`). The CSV has the text. | Cleaned has text (`6/12`). **Built from the CSV (or equivalent), not the xlsx.** [INFERENCE] | OK in cleaned. **Never use the raw .xlsx.** |
| Excel dates from grades | `.xlsx`: 12 grade cells became `2025-01-02` / `2025-02-03`. CSV: `1-2` / `2-3`. | Text `1-2`, `2-3` retained | OK. Ambiguity handled later (§8). |
| Mixed/ambiguous dates | CSV surgery dates are all text `dd-mm-yyyy`. 150 have a first field >12 and **none** has a second field >12, which **proves the format is dd-mm-yyyy**. The `.xlsx` mis-parsed 100 of them as mm-dd. | Kept as text `dd-mm-yyyy` | OK as text. Parse with `dayfirst=True`. |
| Duration units | `months`, `mnth`, `m`, `yrs`, `y`, `dys`, … | Added `_Unit_Clean_Std` and `_Months` | One value was flagged `ambiguous_range` (e.g. `8-10`). Needs review. |
| VA → logMAR | Snellen + `CF 3 m`, `CF at 50`, `HM+`, `CF CF` | Snellen converted. CF/HM left **NaN** (17 OD UCVA, 7 OD BCVA). | Silent missingness. CF/HM need an explicit convention. [CLINICAL CONFIRMATION] |
| Near VA | `N6`…`N36`, `less than N36` | `_Category` = `Other/Ambiguous` for **every** row | **Parser failure.** Near-VA category is unusable. |
| Refraction placeholders | `--`, `---`, `-` | `_Clean` = NaN | Reasonable, but "not measured" and "plano/none" can't be told apart. [UNKNOWN] |
| Keratometry | 86–88% missing. `NR` appears once. | Numeric `_Clean` | Too sparse for modeling |
| Repeated MRDs | 4 MRDs appear twice | **Kept both** | See §5. Not identical. |
| No-MRD rows | 63 rows | **Dropped** | Information loss (§5.2) |
| Free-text categories | lens status, complaints, complications and history are misspelled or have mixed case | **Not normalised** (except Sex, Type) | Coding required |
| Placeholder strings | `"n"` (57 in FU1), `"??"` (1 in FU1) | Kept | `n` might mean "normal" or "nil". [UNKNOWN] |

---

## 5. Hospital patient-level structure [VERIFIED]

| Quantity | Value |
|---|---:|
| Raw rows with an MRD (patient records) | 259 |
| Unique MRD numbers | 255 |
| MRDs appearing twice | 4 |
| Raw rows with data but no MRD | 63 (55 continuation, 8 substantial) |
| Records with an OD grade / OS grade / both / neither | 153 / 142 / 74 / 38 |
| Eye-level rows (`EYE_LEVEL_MODEL_DATA`) | 295 (OD 153, OS 142) |
| Unique `(MRD_No, Eye)` | **288** |
| Patients in eye-level table | 217 |
| Patients with both eyes (unique eyes) | 71 |
| Eyes per patient in the eye-level table | 1 → 145 · 2 → 69 · 4 → 3 |
| Sex (records) | F 176 · M 83 |
| Age (unique MRD) | 20–83, median 53 |

**Can `MRD_No + Eye` uniquely identify an eye-level record? No.** Fourteen rows share 7 `(MRD, Eye)` keys. Here's why:
- The 4 repeated MRDs each produce up to 2 rows per eye.
- The repeated records **are not identical.** They differ in 3, 9, 10 and 14 columns respectively: Area, surgery type, lens status, refraction, and follow-up dates/VA/complications.
- These could be (a) two surgeries (e.g. OD and OS operated on different dates), (b) a re-entered record with corrections, or (c) data-entry error. [UNKNOWN — requires hospital confirmation]
- Only 2 of the 295 eye rows are fully identical.

### 5.1 Operated eye is mostly unknown
- The surgery type names the eye (`(od)`/`(os)`) in only **59 of 259 records**. [VERIFIED]
- 74 records grade **both** eyes, yet the sheet has one surgery-date column.
- **For most eyes it is unknown whether that particular eye was operated.** [UNKNOWN]
- 1 record says `(os)` but grades only OD, and 3 name an eye but grade neither. These are inconsistencies.

### 5.2 Dropped no-MRD rows
- 55 short rows repeat complaint (4-6, 7-9, 10-12) or history (19-21) columns. Each sits directly below an MRD row.
- [INFERENCE] These are a second complaint or history entry for the patient above. The cleaned file lost them.
- 10 of the dropped rows carry grade values, and 7 carry a surgery date.
- 8 rows hold 11–47 values (VA, lens, type/grade, surgery) with no MRD, age or sex. [INFERENCE] They may be separate patients whose identifier was not entered.
- **Requires confirmation:** should they be recovered from the paper/EMR records?

---

## 6. Hospital label analysis

| Candidate target | What it is | Classes / values | Documented? | Clinically validated? | Usable as ML target? |
|---|---|---|---|---|---|
| Pterygium presence | – | All records are pterygium cases | – | – | **No.** No negative class. |
| `Preop_{OD,OS}_Pterygium_Grade` | Clinician grade per eye | 1, 1-2, 2, 2-3, 3, 4 (§8) | **No** scale definition in any file or the synopsis | [CLINICAL CONFIRMATION] | **Partial.** Only after the scale is defined. Grade 4 (n=2) cannot be learned. |
| `Pterygium_Grade_Target` | Derived 4-class grade | 1:63 · 2:167 · 3:63 · 4:2 | No (rounding undocumented) | No | Not until rounding is approved |
| `Pterygium_Severity_Binary_Target` | Derived {1,2}→0, {3,4}→1 | 230 / 65 | No | No | Not until the cut-off is clinically justified |
| `Preop_*_Pterygium_Type` | Morphology/location | Nasal 280 · Bi-headed 9 · Temporal 4 · Atrophic 3 · Pterygium mp 2 · Regressive 1 · Progressive 1 (eyes) | No ("mp" undefined) | No | No. >94% Nasal. It mixes location with activity terms. |
| `Surgery_Type` | Procedure received | ~20 spellings, mostly "graft sutureless" variants (≈230). Also `graft` (8), `+ MMC` (2), `pterygium with graft`/`CAG` (3), `small incision premium` (2, meaning unclear) | No | – | **No as "surgery needed".** At best a descriptive procedure label, with ~97% one class. |
| `Surgery_Date` | Date surgery performed | 250 present. Years 2021–2025 (2022: 100, 2023: 82, 2024: 66). | Format proven dd-mm-yyyy | – | Not a target. Anchor for follow-up timing. |
| `Preop_Pterygium_Recurrent` | Is this a recurrent pterygium? | Yes 2 · No 3 · missing 254 | No | – | **No.** 98% missing. |
| `FollowUp{1,2}_Complications` | Post-op findings, free text | FU1: normal 135, "n" 57, missing 26, graft edema ~11, haemorrhagic graft ~11, others. FU2: normal 150, missing 79, scar ~7, recurrence-like text ~5 | No | – | **Partial.** Would need coding. The event count is small (any complication ≈ 30–40 at FU1). |
| Post-op VA change | Pre-op vs FU1/FU2 UCVA/BCVA | continuous (logMAR) | Snellen is standard | Measurement is standard | **Partial.** FU BCVA is 70% missing at FU1 and 31% at FU2. UCVA is better (19–24% missing). |
| Follow-up timing | FU1/FU2 dates | – | – | – | Covariate |

**No new labels have been created.**

---

## 7. Surgery analysis (critical) [VERIFIED]

| Quantity | Value |
|---|---:|
| Records with surgery date | 250 / 259 |
| Records with surgery type | 249 / 259 |
| Records with **neither** (surgery status missing) | 9 |
| Records documenting **no surgery / conservative management** | **0** |
| Records stating which eye was operated | 59 |

What `Surgery_Type` represents: **treatment actually received** (a procedure name plus a date). It is **not** a clinical recommendation. There are no records of patients who were assessed and *not* operated on.

> **This dataset cannot independently train a balanced surgery-decision classifier.** Oversampling or synthetic negatives would not fix this; it would fabricate a class. The 9 records without surgery fields are *missing*, not "no surgery".

---

## 8. Severity analysis

### 8.1 Grade distribution (eye level, raw values, n = 295 eye rows / 288 unique eyes) [VERIFIED]

| Grade (raw) | Count | % | Mapped to (eye-level target) | Definition known? |
|---|---:|---:|---|---|
| 1 | 63 | 21.4 | 1 | **Clinical confirmation required** |
| 1-2 | 5 | 1.7 | **2 (rounded up)** | **Clinical confirmation required** |
| 2 | 162 | 54.9 | 2 | **Clinical confirmation required** |
| 2-3 | 6 | 2.0 | **3 (rounded up)** | **Clinical confirmation required** |
| 3 | 57 | 19.3 | 3 | **Clinical confirmation required** |
| 4 | 2 | 0.7 | 4 | **Clinical confirmation required** |

- The raw grade columns in `CLEANED` are unchanged from the source. `*_Grade_Clean` is identical to the raw column. [VERIFIED]
- **The rounding happened in `EYE_LEVEL_MODEL_DATA`.** [VERIFIED]

### 8.2 What grading system is this?
- **No local document defines it.** That includes the synopsis, the slides, the sheet headers and the eye-level file. [VERIFIED]
- The literature in `Research Papers/` describes several incompatible systems:
  - Tan's translucency grading (T1–T3, morphology/vascularity; r4, r8);
  - SLIT2 (r9);
  - redness/vascularity grading (r7);
  - extent-of-corneal-encroachment grading.
- **A 4-level scale with a grade 4 is not Tan's 3-level scale.** [VERIFIED by count]
- An extent-based scale (limbus → pupil margin → beyond) is a *plausible* reading. [INFERENCE — must not be assumed]
- Whether grades reflect corneal extension, morphology, vascularity or size: **[CLINICAL CONFIRMATION]**.
- Also unknown [UNKNOWN]:
  - who graded;
  - whether grading was done at the slit lamp;
  - inter-grader consistency;
  - whether "1-2" means "between grades" or "uncertain".

---

## 9. SLID audit

**Status: NOT PRESENT.** [VERIFIED]
- No image archive, no `Annotations.csv` and no `SOURCE.json` exist anywhere under `/home/balaji`.
- `~/Downloads/download_slid.sh` targets `https://github.com/xumingyu-hub/SLID` (a Git-LFS archive of ~720 MB).
- The accompanying `SLID_DOWNLOAD_VERIFICATION.md` records that the **LFS image download failed** ("Images downloaded: 0").
- The label counts in that note (e.g. "163 pterygium images", bounding boxes only, no severity or patient IDs) came from an annotation file that is **no longer on disk**. They cannot be re-verified and are not used here.
- Licence: none found in that repository, per the note. [UNKNOWN — confirm]

Nothing about SLID can be stated as fact until it is downloaded and audited. Its images, boxes, "no-lesion" meaning and patient structure all remain open.

---

## 10. BR-Pterygium audit [VERIFIED unless tagged]

| Property | Finding |
|---|---|
| Source | Roboflow Universe `mauro-gobira/br-pterygium-dataset`, "Provided by a Roboflow user" |
| Version | v1 and v2 (both generated 2025-05-31). v2 was exported 2025-05-31, v1 re-exported 2026-07-20. |
| Licence | CC BY 4.0 (README). Attribution is required. The original data owner/consent is **[UNKNOWN]**. |
| Unique images | **338** (v1 ≡ v2 byte-for-byte) |
| Classes | `Pterygium` 138 · `No Pterygium` 200 (folder labels) |
| Annotations | **Folder classification only.** No bounding boxes, masks, severity, laterality or patient IDs. |
| Format / size | JPEG, RGB, all 640×640, no EXIF. Roboflow applied "auto-orient + resize to 640×640 (**stretch**)", so aspect ratio is distorted. No augmentation. |
| Corrupted | 0 |
| Image type | **External close-up periocular photos** (eyelids, skin and brow visible), consistent with a phone/camera. **Not slit-lamp.** [INFERENCE, visual] |
| Other diseases | None labelled. Some "No Pterygium" eyes appear injected/red. **"No Pterygium" ≠ healthy.** [INFERENCE, visual] |
| Brightness/contrast | Similar across classes (mean 147 vs 146; std 43.5 vs 42.4), so there's no obvious global photometric shortcut. |

**Splits:**

| Export | train (N / P) | valid (N / P) | test (N / P) |
|---|---|---|---|
| v1 | 131 / 106 | 69 / 32 | – |
| v2 | 131 / 106 (identical to v1 train) | 62 / **2** | 7 / 30 |

- v2's test and valid sets were carved out of v1's valid set.
- v2 valid has only 2 positives, which makes it **unusable for validation**.
- v2 test has 37 images (7 negatives), which is **too small for stable metrics**.

**Filename structure and leakage risks:**
- **100% of Pterygium files** start with `Co-pia-de-` (Portuguese *"Cópia de"* = "Copy of"). **0%** of No-Pterygium files do. Numbering is separate per class (P: 1–132 + `patient_00x`; N: 1–193 + `patient_00x`).
  - The **filename encodes the label**, so never use filenames or IDs as features.
  - [INFERENCE] The two classes were collected or exported as separate folders/sessions, which is a possible acquisition confound.
- **Same person, both eyes, adjacent numbers:** N3/N4 (train/valid), N5/N6, N7/N8 (valid/train), and `patient_005_left` (valid) / `patient_005_right` (train). [INFERENCE, visual] Patient leakage exists in the Roboflow splits.
- The `patient_00x` numbers are **not** a shared ID across classes. `Co-pia-de-patient_005_left` (P) and `patient_005_left` (N) are visibly different people. [INFERENCE, visual]
- **Demographic confound:** the No-Pterygium class visibly includes younger subjects, while the Pterygium class is predominantly older with sun-damaged skin. [INFERENCE, visual] A model may learn age or skin texture instead of the lesion, so explainability checks (Grad-CAM) are essential.
- [INFERENCE] The "BR" name, the Portuguese filenames and the uploader suggest a Brazilian population. The acquisition protocol is **[UNKNOWN]**.

---

## 11. Cross-dataset overlap

| Check | Result |
|---|---|
| BR v1 ↔ BR v2 | **Identical** (338/338 SHA-256). Same dataset. |
| SLID ↔ BR | **Cannot be checked.** SLID is absent. When SLID is downloaded, run `audit_images.py`-style pHash matching. Note that the image types differ (slit-lamp vs external photo), so overlap is unlikely but must be verified. |
| Hospital images ↔ public data | The hospital dataset contains **no images**, so this is N/A. |
| `pterygium.jpg` ↔ BR | Not present (minimum pHash distance 18) |
| Hospital ↔ BR population | [INFERENCE] Independent. The hospital localities (Pune district, India) contrast with an apparently Brazilian source. |

---

## 12. Data leakage risks

| Risk | Where | Mitigation (future) |
|---|---|---|
| Both eyes of one person in different splits | BR (confirmed visually); hospital (71 patients with both eyes) | Group splits: hospital by `MRD_No`, BR by manually reconstructed person groups |
| Repeated MRD records | Hospital (4 MRDs) | Resolve with the hospital, then group by MRD |
| Label encoded in filename | BR (`Co-pia-de-`) | Hash-based IDs; never feed filenames |
| Using Roboflow's splits | BR | Discard them; re-split with grouping |
| Treating v1 and v2 as two datasets | BR | Use one copy only |
| Post-surgery info predicting pre-op labels | Hospital (FU data, surgery type) | Exclude post-op fields from any pre-op prediction task |
| Grade and predictors from the same exam | Hospital | State clearly. This is association, not prognosis. |
| Age/skin confound | BR | Report it, run Grad-CAM, and analyse error by apparent age if possible |

---

## 13. Missing data (hospital, cleaned table, % of 259 records) [VERIFIED]

| Field group | Missing % |
|---|---|
| Age, Sex, MRD | 0 |
| Pre-op UCVA / BCVA distance (text) | 2–4 (logMAR 7–8 once CF/HM are unconverted) |
| Pre-op DSph | 7–8 |
| Lens status | 19–20 |
| Pterygium type / grade | 41–45 (per eye; includes the unaffected eye) |
| Pre-op DCyl / Axis | 54–68 (the dash placeholder is ambiguous) |
| Complaints (OD / OS / OU) | 59–75 (complaints are split across three eye columns) |
| Past medical history | 77–82 |
| Past ocular history | 82–89 |
| Keratometry K1/K2 | 86–88; K-axis 98 |
| Recurrent | 98 |
| Surgery date / type | 3–4 |
| FU1 UCVA / BCVA / refraction | 19–21 / 70 / 74–87 |
| FU2 UCVA / BCVA / refraction | 24 / 31 / 35–67 |
| Completely empty columns | 20 (past-surgery fields, spacer columns) |

Per-column values: `research/data_analysis/outputs/hospital_clean_missing_pct.csv` and `DATA_DICTIONARY.md`.

---

## 14. Label quality

- **Hospital grade:**
  - clinician-assigned, but the scale is undefined;
  - 11 intermediate grades exist;
  - grade 4 n=2;
  - the grader and reliability are unknown;
  - some grades exist only in the dropped continuation rows.
- **Hospital type:** vocabulary is inconsistent ("Pterygium mp", Regressive/Progressive mixed with Nasal/Temporal).
- **Hospital complications:** free text; `n` and `??` values; spelling variants.
- **BR labels:**
  - who labelled them is unknown;
  - there's no documented diagnostic criterion;
  - "No Pterygium" has no stated definition of healthy vs other disease;
  - labels are folder-level, and folder origin correlates with filename.
- **SLID:** not assessable.

---

## 15. Licensing / provenance

| Dataset | Licence | Provenance gaps |
|---|---|---|
| Hospital (HVD) | Private patient data | **Ethics/IRB approval, data-use agreement and de-identification rules must be confirmed.** Who made `CLEANED` / `EYE_LEVEL`, and how? MRD and Area must be removed before any sharing. |
| BR-Pterygium | CC BY 4.0 (Roboflow page) | Original collector, consent, device and diagnostic standard are unknown. Cite the Roboflow page and uploader. |
| SLID | None found (per earlier notes) | Not downloaded. Confirm licence and publication with the authors before use. |

---

## 16. What each dataset can support

| Dataset | Detection | Localization | Segmentation | Severity | Clinical params | Surgery outcome | Multimodal |
|---|---|---|---|---|---|---|---|
| Hospital | **NO** (all positive) | **NO** (no images) | **NO** | **PARTIAL** (grades exist, scale undefined, grade 4 n=2) | **YES** (VA, refraction, lens, demographics; K too sparse) | **PARTIAL** (FU VA + free-text complications; no decision label) | **NO** |
| BR-Pterygium | **YES**, binary (small, leakage/confound caveats) | **NO** (no boxes) | **NO** | **NO** | **NO** | **NO** | **NO** |
| SLID | UNKNOWN (not present) | UNKNOWN | UNKNOWN | UNKNOWN | NO (per notes, unverified) | NO | NO |

> **Multimodal patient-level fusion is currently not supported by the available data.** It requires `Patient/Eye ID → image + clinical parameters + label`, and no such linkage exists.

---

## 17. Tasks — supported vs not supported

**Defensible now**
1. **Task 1 — Binary pterygium detection from external eye photos (BR-Pterygium).**
   - Setup: 338 images with person-grouped cross-validation. Report CIs and sensitivity/specificity.
   - Caveats: small dataset, age confound, single source.
2. **Task 6 — Hospital clinical analysis (tabular).**
   - Descriptive/associational study of grade vs pre-op VA, refraction/astigmatism, lens status, age, symptom duration.
   - Post-op VA change and complication rates as descriptive outcomes.
3. **Task 5 (tabular variant, conditional) — grade prediction from clinical parameters.**
   - Only after the grading scale and the handling of "1-2"/"2-3" are clinically confirmed.
   - Likely 3 classes (grade 4 cannot stand alone) or a clinically justified binary. Group by MRD.

**Possible after acquiring data**
- **Task 7 — External validation / domain shift:** detection model trained on BR, evaluated on SLID pterygium vs non-pterygium. This needs SLID downloaded, audited and overlap-checked. It is a *cross-modality* test (external photo → slit-lamp), which is a legitimate RQ4 experiment but not a like-for-like validation.
- **Task 2 — Multi-class anterior-segment disease (SLID only):** only if the SLID labels are verified.
- **Task 3 — Localization (SLID only):** only if the SLID boxes are verified.
- **Multimodal (RQ3):** only if the hospital supplies anterior-segment photos keyed by MRD + eye.

**Not supported**
- Surgery required vs not required (no negatives; the label is treatment received).
- Pterygium present vs absent from hospital data.
- Segmentation (no masks anywhere).
- Image-based severity grading (no graded images).
- Any claim of clinical performance from BR results.

---

## 18. Recommended experimental design (proposal — not executed)

**A. Image detection (BR-Pterygium, one copy only)**
1. Reconstruct person groups:
   - a manual review sheet listing adjacent-number pairs and `patient_00x` left/right;
   - a second reviewer's check;
   - record the result as `groups.csv` in `data/splits/`.
2. Split:
   - lock a **person-grouped, stratified test fold (~20%, ≈ 68 images)**;
   - on the remainder, use repeated stratified group k-fold (k=5) for model selection;
   - do **not** use Roboflow splits.
3. Report sensitivity, specificity, PPV, NPV, F1, ROC-AUC and PR-AUC with bootstrap CIs, plus calibration.
4. Grad-CAM to check that attention falls on the nasal/temporal limbus rather than periocular skin.

**B. External / shift evaluation (after SLID is obtained)**
- Evaluate the frozen BR model on SLID pterygium vs non-pterygium.
- Report it as domain shift (camera → slit lamp). Never tune on SLID.

**C. Hospital tabular study (separate pipeline)**
1. Build the canonical tables from the **CSV** by script (`DATA_CLEANING_PLAN.md`).
2. Unit of analysis = eye. Group by MRD.
3. With n≈288 eyes / ~217 patients, use grouped CV rather than a single split; report per-class metrics and CIs.
4. Use only pre-op predictors for grade.

**D. Real-world / multimodal (prospective)**
- The hospital collects slit-lamp or camera photos for new or returning patients, keyed by MRD + eye, with a documented grade.
- Keep this set as an independent validation set. Never train on it.

---

## 19. Open questions for guide / ophthalmologist / hospital

1. **Grading scale:**
   - Which system do grades 1–4 follow? What does each grade mean (extent, morphology, vascularity)?
   - Who graded, and when? At the slit lamp?
2. **Intermediate grades:** does "1-2" / "2-3" mean between grades, or uncertain? Should they be kept, excluded or re-graded?
3. **Binary severity:** is there a clinically accepted cut-off (e.g. encroachment toward the visual axis)? Who decided {1,2} vs {3,4}?
4. **Repeated MRDs (4):** are they two surgeries (one per eye), re-entries, or errors?
5. **63 no-MRD rows:** can the 8 substantial records be matched to patients? Should the continuation lines be merged into the patient above?
6. **Operated eye:** which eye was operated on for the 200 records without `(od)`/`(os)`?
7. **"Small incision premium"** (2 records): is this a pterygium procedure?
8. **"Pterygium mp"**, **"n"**, **"??"**, and `Surgery_Empty_Col_54 = 92`: what do they mean?
9. **CF / HM visual acuity:** which logMAR convention should be used, or should they be excluded?
10. **Unaffected eyes:** was the non-graded fellow eye examined and found normal? If so, it is recorded nowhere.
11. **Hospital photos:** do anterior-segment photographs exist for these patients? This is the single most important question for multimodal work.
12. **Ethics:** IRB/ethics approval number, consent, and data-sharing restrictions.
13. **Provenance:** who produced `CLEANED_PATIENT_DATA` / `EYE_LEVEL_MODEL_DATA`, and is there a script?
14. **BR-Pterygium:** is an associated publication or data owner known (Mauro Gobira)? What were the diagnostic criteria for "No Pterygium"?
15. **SLID:** re-attempt the download (Git-LFS quota issue) or obtain it from the authors. Confirm the licence.
