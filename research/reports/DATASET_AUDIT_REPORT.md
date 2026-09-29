# Dataset Audit Report — Pterygium Detection Project

> **SUPERSEDED** by `MASTER_DATA_AUDIT_REPORT.md` (2026-09-28). Kept for history. Correction: the 4 repeated MRDs are *not* identical records.

Audit date: 2026-09-27 · Status: **Stage 1 (data audit) — no models trained**

Aggregate statistics only. No patient identifiers are reproduced in this report.

---

## 1. Inventory

| Item | Location | Notes |
|---|---|---|
| Raw hospital sheet | `~/Downloads/Data-HVD 12.09.2025 .xlsx` (+ `- Sheet1.csv` export) | 807 × 95, two-row merged header, Sheet2 empty |
| Cleaned patient table | `~/Downloads/CLEANED_PATIENT_DATA.xlsx` | 259 × 140 (one row per patient visit record). `(1)` copy is byte-identical |
| Eye-level model table | `~/Downloads/EYE_LEVEL_MODEL_DATA.xlsx` | 295 × 23 (one row per eye). `(1)` copy is byte-identical |
| Exploration notebook | `~/Downloads/pterygium_detection_hospital_dataset.ipynb` | Colab EDA on the raw CSV only; no cleaning/modeling code |
| Single image | `Pterygium Detection/pterygium.jpg` | 800×572 RGB — one illustrative image, not a dataset |
| Synopsis / slides | `Pterygium_synopsis.docx`, `Pterygium Detection updated.pptx` | Synopsis does **not** define the grading scale |
| Literature | `Research Papers/r1–r10.pdf` | `r1.pdf` and `r5.pdf` are identical (same MD5) |
| App scaffold | `~/Desktop/Ophtal_AI.zip` | Next.js + `ml/` stubs; contains no data |
| **Kaggle image dataset** | **NOT FOUND** | No pterygium image folder anywhere under `/home/balaji`; no `~/.kaggle` |

Provenance of the cleaned/eye-level files is unknown: there's no script that turns the raw sheet into them. **Needs confirmation of who made them and how.**

---

## 2. Structured clinical data (Data Source A)

### 2.1 Structure
- The raw sheet has **259 real patient rows**. The other 548 rows are empty, which also explains the 483 "duplicate" rows. The first data row is a second header row (`OD/OS/Type/Grade/...`).
- The columns cover demographics, complaints per eye (OD/OS/OU) with duration, past ocular and medical history, pre-op VA/BCVA/refraction/lens status, **pterygium type and grade per eye**, keratometry, **surgery date and type**, and two follow-up visits (VA, refraction, complications).

### 2.2 Patient identity & leakage
- `MRD_No` is a direct patient identifier. `Area` (locality) is a quasi-identifier. Remove both before any data is shared.
- Cleaned table: 259 rows but only **255 unique MRDs**. 4 patients appear twice with identical values, so these are duplicate records.
- Eye-level table: 295 eyes from **217 patients**. Eyes per patient: 1 → 145, 2 → 69, 4 → 3. The 4-eye cases are the duplicate records above, so 7 (MRD, eye) pairs repeat.
- ⚠️ **Split by `MRD_No` (GroupKFold / group split).** A per-row split leaks both fellow eyes and the duplicate records across folds.

### 2.3 Label columns found
| Column | What it is | Values |
|---|---|---|
| `Preop_{OD,OS}_Pterygium_Grade` | Clinician grade per eye | 1, 2, 3, 4, and ranges "1-2", "2-3" |
| `Pterygium_Grade_Target` (eye-level) | Derived grade | 1: 63 · 2: 167 · 3: 63 · 4: **2** |
| `Pterygium_Severity_Binary_Target` | Derived binary | 0 (grades 1–2): 230 · 1 (grades 3–4): 65 |
| `Preop_{OD,OS}_Pterygium_Type` | Morphology | Nasal (dominant), Bi-headed, Temporal, Atrophic, Regressive, Progressive, "Pterygium mp" |
| `Preop_Pterygium_Recurrent` | Recurrence | only 5 of 259 filled |
| `Surgery_Type`, `Surgery_Date` | Procedure | present for ~250/259 (graft, sutureless variants) |
| `FollowUp{1,2}_Complications` | Post-op outcome | Normal, graft edema, hemorrhagic graft, dryness, scar, glaucoma review, … |

**Unconfirmed label decisions:**
1. **Which grading system is used?** The 1–4 scale could be extent-based (e.g. limbus → pupil margin), Tan morphology, or another scale. This needs clinical confirmation.
2. The eye-level table maps "1-2" → 2 and "2-3" → 3, which rounds up. This isn't documented anywhere and needs confirmation. The alternatives are to exclude these 11 eyes or to rescore them.
3. The binary cut-off {1,2} vs {3,4} is not clinically justified in any document.
4. **38 patients have no grade in either eye.** A missing grade doesn't mean pterygium is absent. These eyes are already excluded from the eye-level table.
5. Meanings that need confirmation: "Pterygium mp", `Surgery_Empty_Col_54` (single value 92), and the `Complication_Ref` column.

### 2.4 Data-quality issues
- **Excel auto-conversion corruption in the raw sheet:** Snellen "6/6" became dates (`2024-06-06`), and grades "1-2" / "2-3" became `2025-01-02` / `2025-02-03`. The cleaned file appears to recover these, but this must be verified against the paper records.
- Surgery dates mix `dd-mm-yyyy` text with Excel-parsed dates, so day and month may be swapped for dates up to the 12th.
- Free text is inconsistent: Sex had typos ("Feamle", "Femal"; fixed in the cleaned file), diagnoses are misspelled ("Ctaracat Senile Unspecified"), and case and trailing spaces vary.
- Placeholder dashes (`--`, `---`) stand for missing refraction values.
- Missingness at eye level: K-axis 98%, K1/K2 83%, ocular-history 83–92%, medical-history 76–82%, DCyl/Axis 66%, lens status 15%, symptom 15–19%. VA and DSph are mostly complete.
- Near-VA category parsed as "Other/Ambiguous" for every row, so that parser is broken.
- Population: age 22–83 (median 53); 176 F / 83 M; single hospital.

### 2.5 What this dataset can and cannot support
| Task | Supported? | Reason |
|---|---|---|
| Pterygium present vs absent | ❌ **No** | Every patient is a surgical pterygium case. There are no healthy controls. |
| "Needs surgery" prediction | ❌ **No** | Every patient had surgery, so the outcome never varies. |
| Severity grade from clinical parameters | ⚠️ Limited | 288 unique eyes / 217 patients. Grade 4 has n=2. The scale is undefined. Grade is recorded at the same exam as the predictors, so the task mainly tests whether VA/refraction track grade. |
| Binary severity (1–2 vs 3–4) | ⚠️ Possible | 230 vs 65, imbalanced. The cut-off needs clinical sign-off. |
| Post-op complication / VA-change prediction | ⚠️ Possible alternative RQ | Follow-up data exists, but complication text must be coded. |
| Multimodal (image + clinical) | ❌ Not currently | The sheet has no image files and no image IDs. |

---

## 3. Kaggle image dataset (Data Source B)

**Not present on this machine**, so none of the image audit (counts, classes, duplicates, patient overlap, quality) could be done. Needed:
- dataset name/URL (or the downloaded folder),
- its license, and how the images were acquired (slit-lamp vs phone/external photo).

---

## 4. Can the two sources be linked?

**No, based on current evidence.** The hospital data has no image references, and a public Kaggle dataset won't share MRD numbers. So:
- RQ1 (detection) and image-based RQ2 must come from the image dataset alone.
- Tabular modeling of the hospital data is a separate pipeline.
- RQ3 (multimodal) is feasible **only if** the hospital has anterior-segment photos that can be keyed to MRD and eye (OD/OS).

---

## 5. Open questions (need confirmation)

1. Kaggle dataset: name/link or location on disk.
2. Does the hospital (HVD) have slit-lamp/anterior-segment photos for these patients, keyed by MRD + eye? This decides whether RQ3 is possible.
3. Grading scale definition for grades 1–4, and who assigned the grades.
4. How should "1-2" / "2-3" grades be handled?
5. Clinical basis for any binary severity cut-off.
6. Who produced the CLEANED / EYE_LEVEL files, and with what steps? The script is needed for reproducibility.
7. Are the 4 duplicated patients data-entry duplicates, or separate visits/surgeries?
8. Ethics/IRB approval and de-identification requirements for the hospital data.
9. Should real-world validation images come from HVD, and would they have ophthalmologist labels?

---

## 6. Recommended next steps (after review)
1. Get the Kaggle dataset → run the image audit (structure, duplicates/pHash near-duplicates, class balance, quality, leakage).
2. Write a reproducible `raw → cleaned → eye-level` script in `research/preprocessing/` that replaces the undocumented files, drops identifiers, and dedups by MRD.
3. Decide the severity label definition with the clinical supervisor.
4. Only then: tabular baselines (LogReg / RF / gradient boosting) with patient-grouped CV, and image baselines.
