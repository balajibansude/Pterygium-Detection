# Data Cleaning Plan (proposal — not yet executed)

**Principles:**
- Raw files are never edited.
- Every transformation is a script step with a logged count.
- Every judgment call is a named config value that the guide/ophthalmologist signs off.
- No manual Excel editing.
- Nothing in this plan runs until the MASTER audit is reviewed and the open questions (MASTER §19) are answered.

## 0. Layout

```
Datasets/                      # read-only raw (never modified)
research/data_analysis/        # audit scripts (done)
research/preprocessing/
  config.yaml                  # every decision below, with who approved it and when
  hospital_build.py            # raw CSV -> canonical tables
  br_build.py                  # BR image index + person groups
  validate.py                  # assertions/tests on outputs
data/                          # git-ignored
  processed/hospital/  records.parquet, eyes.parquet, build_log.json
  processed/br/        images.csv (sha256, label, person_group)
  splits/              groups + fold assignments (created only at the modeling stage)
```

Each output records: input SHA-256 (from `DATASET_MANIFEST.json`), script git commit, config hash, row counts per step.

## 1. Hospital pipeline (`hospital_build.py`)

| Step | Action | Decision needed? |
|---|---|---|
| H1 | Verify the input SHA-256 matches the manifest. **Input = the CSV**, never the `.xlsx` (date corruption). | – |
| H2 | Read with `dtype=str`, keeping `"NA"`-like strings literal. Build column names from the 5 header rows. Map each raw column index to a canonical name, using the same names as `CLEANED` for traceability. | – |
| H3 | Classify body rows: `record` (has MRD), `continuation` (no MRD, ≤6 values, directly below a record), `orphan_record` (no MRD, ≥8 values), `empty`. Log counts (expect 259 / 55 / 8 / 481). | – |
| H4 | Attach continuation rows to the record above as *additional* complaints/history (long table `complaints.parquet`). Never overwrite primary fields. Rows carrying grade or surgery values go to a **conflict report** instead of being merged. | **Yes:** approve merge rule; grade-bearing rows |
| H5 | Orphan records: exclude by default and list in `build_log.json`, unless the hospital supplies MRDs. | **Yes** |
| H6 | Repeated MRDs (4): keep both, tag `record_seq`, and emit a diff report. Resolution rule (e.g. separate surgeries → split by operated eye) comes from hospital confirmation. | **Yes** |
| H7 | Drop 100%-empty spacer columns (list them explicitly in config; don't infer them). | – |
| H8 | Text normalisation into new columns only (`*_norm`): strip, collapse whitespace, lower-case. Map categories through **explicit dictionaries in config** (Sex, lens status, pterygium type, surgery type, complaint, complication). Unmapped values → `UNMAPPED:<text>` and a report. No fuzzy auto-matching. | **Yes:** approve dictionaries (esp. Clear vs Normal, "mp", "n", "??", "small incision premium") |
| H9 | Dates: parse `Surgery_Date`, `FollowUp*_Date` with `format="%d-%m-%Y"` (strict). Failures → NaT plus a report. Assert FU1 ≥ surgery and FU2 ≥ FU1. Log violations; never fix them. | – |
| H10 | Durations: value + unit → months with an explicit unit map. Ranges like `8-10` → NaN and `duration_range_flag`. | **Yes:** range handling |
| H11 | VA: Snellen `6/x` → logMAR = log10(x/6). `CF`, `HM`, `PL` → separate `va_category` + NaN logMAR, unless a convention is approved. Near `Nx` → ordinal + a correct `near_category` (fixing the broken derived column). | **Yes:** CF/HM convention |
| H12 | Refraction/K: numeric parse. `--`/`-`/`---` → NaN with `*_placeholder_flag`. `NR` → NaN + flag. Range checks (e.g. axis 0–180, K 35–55) → flag only. | **Yes:** meaning of `--` |
| H13 | Grades: keep the raw text. Add `grade_ordinal` for 1–4 and `grade_intermediate_flag` for `1-2`/`2-3`. **No rounding** unless config sets `intermediate_grade_rule ∈ {exclude, round_up, round_down, separate}` with approval. **No binary target** unless config sets a clinically approved cut-off. | **Yes:** scale definition, intermediate rule, binary cut-off |
| H14 | Operated eye: parse `(od)`/`(os)` from surgery type into `operated_eye ∈ {OD, OS, unstated}`. Never impute. | **Yes:** hospital to supply the missing ones |
| H15 | Eye-level table: one row per (record, eye) where the eye has a grade **or** a type. Keep `has_grade`, `has_type`. Carry `MRD_No` as the group key. OU complaints are copied to both eyes with `complaint_source = OU`. | – |
| H16 | Mark every post-operative column `phase = postop` in the schema, so modeling code can refuse it for pre-op targets. | – |
| H17 | De-identification for any shared output: replace `MRD_No` with a salted hash (salt stored outside the repo), drop `Area`, shift dates only if ethics requires it. | **Yes:** ethics requirements |
| H18 | `validate.py`: assert row counts per step, key uniqueness (after H6 resolution), no xlsx-style date strings in VA columns, grade values ⊂ allowed set, and reproducible output hashes on re-run. | – |
| H19 | Cross-check against `CLEANED_PATIENT_DATA.xlsx` and `EYE_LEVEL_MODEL_DATA.xlsx` as **reference only**. Report every difference (expected: continuation rows, rounding, normalisation). Never copy values from them. | – |

## 2. BR-Pterygium pipeline (`br_build.py`)

| Step | Action | Decision needed? |
|---|---|---|
| B1 | Use **v2 folder only as the byte source** (v1 is identical). Ignore Roboflow's split folders except as a recorded attribute. | – |
| B2 | Index: sha256, label (folder), original Roboflow split, `image_id = sha256[:12]`. Filenames are never used as features. | – |
| B3 | Person grouping: generate a review sheet of candidate same-person clusters (adjacent source numbers within a class, `patient_00x_left/right`, and embedding similarity as a suggestion). **Two reviewers** confirm groups manually. Store the result in `data/processed/br/person_groups.csv` with reviewer initials. | **Yes:** manual review |
| B4 | Quality flags only (no removal): blur (variance of Laplacian), over/under-exposure, eye-not-centred. Visual review of flagged images. | – |
| B5 | Record known preprocessing: Roboflow resize 640×640 stretch. Any model-time resize/augmentation is defined later in the training config, not here. | – |

## 3. SLID (when obtained)

1. Download to `Datasets/SLID/raw/`. Verify the LFS archive SHA-256 and make it read-only.
2. Run the same image audit plus annotation audit (boxes in bounds, labels per image, co-occurring lesions).
3. Run the pHash cross-check against BR.
4. Add it to the manifest.

## 4. What is explicitly *not* done

- No oversampling, no synthetic data, no merging of datasets.
- No train/test split until the modeling stage. Splits will then be person-/MRD-grouped and seeded, and stored in `data/splits/`.
- No imputation in the canonical tables. Imputation belongs inside the model pipeline, fitted on training folds only.

## 5. Proposed `Datasets/` reorganisation (optional, needs your approval — moves files only, no content change)

```
Datasets/
├── hospital/
│   ├── raw/                 Data-HVD 12.09.2025 - Sheet1.csv, Data-HVD 12.09.2025 .xlsx
│   ├── cleaned_reference/   CLEANED_PATIENT_DATA.xlsx, EYE_LEVEL_MODEL_DATA.xlsx   (the "(1)" copies → not needed)
│   └── metadata/            README.md (provenance, ethics ref)
├── BR-Pterygium/
│   ├── raw/v2/              (v1 is byte-identical; keep the zip in Downloads as backup)
│   └── metadata/            README.roboflow.txt, README.dataset.txt (both versions)
├── SLID/                    (empty until downloaded)
└── README.md
```

If files are moved, `build_manifest.py` will be re-run and the SHA-256 values must be unchanged.
