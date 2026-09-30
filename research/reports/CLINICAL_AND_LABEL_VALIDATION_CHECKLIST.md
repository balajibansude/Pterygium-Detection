# Clinical and Label Validation Checklist — Pterygium Detection Project

**Prepared:** 2026-09-29 · **Stage:** dataset audit completed; model training not started.
- No dataset, label, split or script was changed to produce this document.
- It collects the unresolved items from the existing audit so they can be reviewed with the project guide and an ophthalmologist.

**Sources** (all numbers below come from these; nothing new was computed except grouping the existing pair list):
- `MASTER_DATA_AUDIT_REPORT.md` (cited as MASTER §n)
- `DATA_DICTIONARY.md`
- `DATA_CLEANING_PLAN.md` (steps H1–H19, B1–B5)
- `BR_PTERYGIUM_EXPERIMENT_PREPARATION.md` (cited as BR-PREP §n)
- `research/data_analysis/outputs/br/label_review_list.csv`, `related_pairs_visual_review.csv`, `related_groups_summary.json`, `quality_flags.csv`

**Evidence tags** (same as the audit):
- **[VERIFIED]** — computed from the files.
- **[INFERENCE]** / **[VISUAL]** — interpretation or non-clinical AI visual screening. Not proven.
- **[UNKNOWN]** — cannot be determined from the files.
- **[CLINICAL CONFIRMATION]** — needs the guide or an ophthalmologist.

**How to use this document:**
- The *Answer / decision* fields are intentionally blank.
- Record who answered and the date. Approved decisions later go into `research/preprocessing/config.yaml`, as the cleaning plan requires (DATA_CLEANING_PLAN, Principles).

---

## 1. Hospital Clinical Data — Questions Requiring Clinical Confirmation

Unit counts used below [VERIFIED]:
- 259 raw records with an MRD, covering 255 unique MRDs.
- 295 graded eye rows (153 OD, 142 OS), covering 288 unique `(MRD_No, Eye)` pairs and 217 patients (`EYE_LEVEL_MODEL_DATA`).

### 1.1 Pterygium grade

Grade distribution at eye level, raw values, n = 295 eye rows [VERIFIED, MASTER §8.1]:

| Raw grade | 1 | 1-2 | 2 | 2-3 | 3 | 4 |
|---|---:|---:|---:|---:|---:|---:|
| Eye rows | 63 | 5 | 162 | 6 | 57 | 2 |

| # | Question | Audit evidence | Answer / decision |
|---|---|---|---|
| H1 | What does each grade (**1, 1-2, 2, 2-3, 3, 4**) mean clinically? | No local document defines the scale. That includes the synopsis, slides, sheet headers and eye-level file [VERIFIED, MASTER §8.2]. Whether grades reflect corneal extension, morphology, vascularity or size is [CLINICAL CONFIRMATION]. | |
| H2 | Which **official grading/classification system** was used? | The papers in `Research Papers/` describe several incompatible systems (Tan's T1–T3, SLIT2, redness/vascularity, extent of corneal encroachment). A 4-level scale with a grade 4 is not Tan's 3-level scale [VERIFIED by count]. An extent-based reading is only *plausible* and **must not be assumed** [INFERENCE, MASTER §8.2]. | |
| H3 | Do **"1-2"** and **"2-3"** represent intermediate grades ("between grades"), or grader uncertainty? Should they be kept, excluded, re-graded or mapped? | 11 eye rows have them (5 + 6). In `EYE_LEVEL_MODEL_DATA` they were **rounded up** (1-2 → 2, 2-3 → 3) without documentation [VERIFIED, MASTER §8.1]. The cleaning plan does no rounding unless `intermediate_grade_rule` is approved (H13). | |
| H4 | Can the grades legitimately be converted into a **binary label**? If so, what cut-off is clinically accepted, and who approved it? | `Pterygium_Severity_Binary_Target` = {1,2} → 0, {3,4} → 1 (230 / 65) was created without documentation [VERIFIED, MASTER §6]. | |
| H5 | How should **grade 4** (n = 2 eyes) be handled? | It cannot be learned as a separate class [VERIFIED count, MASTER §6]. | |
| H6 | **Who performed the grading**, and when? At the slit lamp? One grader or several? | [UNKNOWN, MASTER §8.2] | |
| H7 | Does a **grading/reference protocol** exist (written criteria, reference images, inter-grader agreement)? | None found locally [VERIFIED, MASTER §8.2] | |
| H8 | Does a **missing grade** for an eye mean the eye was unaffected, not examined, or not recorded? Was the ungraded fellow eye examined and found normal? | 38 records have no grade in either eye. 9 eyes have a Type but no Grade [VERIFIED, MASTER §4.1]. "Missing may mean an unaffected eye" is marked [CONFIRM] (DATA_DICTIONARY §4). A normal fellow eye is recorded nowhere (MASTER §19 Q10). | |

### 1.2 Surgery

| # | Question | Audit evidence | Answer / decision |
|---|---|---|---|
| H9 | Please confirm that `Surgery_Type` / `Surgery_Date` record **treatment received**, not treatment indication or recommendation. | 250/259 records have a surgery date and 249 a surgery type. 9 have neither (**missing, not "no surgery"**). **0 records document "no surgery" / conservative management** [VERIFIED, MASTER §7]. | |
| H10 | Were patients who were assessed but **not** operated on ever recorded anywhere? | Without them, a surgery-decision classifier cannot be trained [VERIFIED, MASTER §7] | |
| H11 | **Which eye was operated** for records that don't state it? | Only 59/259 records name the eye (`(od)`/`(os)`) in `Surgery_Type`. 74 records grade both eyes but have one surgery-date column. 1 record says `(os)` but grades only OD, and 3 name an eye but grade neither [VERIFIED, MASTER §5.1]. | |
| H12 | How should the surgery-type spellings be interpreted? | ~20 spellings, mostly "graft sutureless" variants (≈230). Also `graft` (8), `+ MMC` (2), `pterygium with graft`/`CAG` (3), and **"small incision premium"** (2, meaning unclear) [VERIFIED, MASTER §6] | |
| H13 | What is `Surgery_Empty_Col_54` (single value `92`)? | [CONFIRM] (DATA_DICTIONARY §5) | |
| H14 | How should `FollowUp1_Complications` values **"n"** (57) and **"??"** (1) be read? | "n" may mean "normal" or "nil" [UNKNOWN, MASTER §4.2] | |

### 1.3 Record identity and completeness

| # | Question | Audit evidence | Answer / decision |
|---|---|---|---|
| H15 | **Rows with no MRD (63):** can the 8 substantial records be matched to patients? Should the 55 continuation lines be merged into the record above? | 63 raw rows carry data but no MRD: 55 continuation lines and 8 substantial records with 11–47 values each. 10 of the dropped rows carry grade values and 7 carry a surgery date. `CLEANED_PATIENT_DATA` silently dropped all 63 [VERIFIED, MASTER §5.2]. | |
| H16 | **Repeated MRDs (4):** are these two surgeries (e.g. one per eye), a re-entered record with corrections, or a data-entry error? | Each of the 4 MRDs appears twice. The repeated records are **not identical**: they differ in 3, 9, 10 and 14 columns (Area, surgery type, lens status, refraction, follow-up). As a result, 14 eye rows share 7 `(MRD_No, Eye)` keys [VERIFIED, MASTER §5]. | |
| H17 | Who produced `CLEANED_PATIENT_DATA.xlsx` and `EYE_LEVEL_MODEL_DATA.xlsx`, and how? Is there a script? | No script found. The process was reconstructed in MASTER §4 [UNKNOWN]. | |

### 1.4 Clinical measurements

| # | Question | Audit evidence | Answer / decision |
|---|---|---|---|
| H18 | Which logMAR convention should be used for **CF / HM** visual acuity, or should these values be excluded? | CF/HM values (e.g. `CF 3 m`, `CF at 50`, `HM+`) are left NaN in the derived logMAR: 17 OD UCVA and 7 OD BCVA [VERIFIED, MASTER §4.2] | |
| H19 | Refraction placeholders `--`, `-`, `---`: "not measured", or "plano/no cylinder"? | These can't be told apart [UNKNOWN, MASTER §4.2] | |
| H20 | Lens status: are "Clear" and "Normal" synonyms? | [CONFIRM] (DATA_DICTIONARY §4) | |
| H21 | Pterygium type: what is **"Pterygium mp"**? Should location terms (Nasal/Temporal/Bi-headed) be kept apart from activity terms (Regressive/Progressive/Atrophic)? | "mp" is undefined. >94% of eyes are Nasal [VERIFIED, MASTER §6] | |
| H22 | `Age`: age at which visit? | [CONFIRM] (DATA_DICTIONARY §1) | |

### 1.5 Images and linkage

| # | Question | Audit evidence | Answer / decision |
|---|---|---|---|
| H23 | Do **anterior-segment photographs** exist for these patients (slit-lamp or camera)? | The hospital dataset contains **no images** [VERIFIED, MASTER §1 item 8]. MASTER §19 Q11 calls this the single most important question for multimodal work. | |
| H24 | If images exist, can they be linked to records by **MRD + eye**, from the same visit as the grade? | No linkage exists in the current data. Multimodal patient-level fusion is **not currently supported** [VERIFIED, MASTER §16]. | |

### 1.6 Ethics and data use

| # | Question | Audit evidence | Answer / decision |
|---|---|---|---|
| H25 | **Ethics/IRB approval** number for research use of this dataset? | Not found locally (MASTER §15) | |
| H26 | **Patient consent:** was it obtained, or waived for retrospective use? | [UNKNOWN] | |
| H27 | **Data-use agreement / sharing restrictions:** may results be published? May de-identified data be shared? | [UNKNOWN] | |
| H28 | **De-identification rules:** what must be removed or transformed before sharing or publication? | The audit marks `MRD_No` as an identifier and `Area` as a quasi-identifier (DATA_DICTIONARY §1). The plan's H17 proposes a salted MRD hash, dropping `Area`, and shifting dates only if ethics requires it. | |

---

## 2. BR-Pterygium Dataset — Human Review Items

**Important:**
- Every flag below comes from **non-clinical AI visual screening** [VISUAL]. None is a diagnosis.
- **No dataset label has been changed.**
- Reviewer decisions go into this document (or a copy in `data/processed/br/`). They never go into `Datasets/`.

**Locating images:**
- Short IDs follow the audit convention:
  - `P#n` = Pterygium folder, `Co-pia-de-image-Mauro-Gobira-n-_jpg…`;
  - `N#n` = No Pterygium folder, `image-Mauro-Gobira-n-_jpg…`;
  - `Ppt00x_side` / `Npt00x_side` = the `patient_00x_{left,right}` files in that class.
- `image_id` = first 12 hex characters of the file's SHA-256.
- Full filenames are in `label_review_list.csv`.
- The authoritative copy is `Datasets/BR-Pterygium Dataset.v2i.folder/` (v1 is byte-identical).

### 2.1 Label review (35 images, from `label_review_list.csv`)

Suggested reviewer decision codes:
- `CONFIRM` — keep the current label;
- `DISAGREE→Pterygium` / `DISAGREE→No Pterygium`;
- `UNGRADABLE`;
- `OTHER FINDING: …`.

| # | Image | image_id | Current label | Reason flagged (audit) | Priority | Reviewer decision | Reviewer notes |
|---|---|---|---|---|---|---|---|
| 1 | P#12 | 2eb0329b5351 | Pterygium | Lesion not apparent to a non-clinical reviewer at 640 px | high | | |
| 2 | P#19 | 382c568c8705 | Pterygium | Lesion not apparent to a non-clinical reviewer at 640 px | high | | |
| 3 | P#23 | 35bb0106fc54 | Pterygium | Lesion not apparent to a non-clinical reviewer at 640 px | high | | |
| 4 | P#52 | 2a7beae74ea1 | Pterygium | Lesion not apparent to a non-clinical reviewer at 640 px | high | | |
| 5 | P#57 | 361ca53efa79 | Pterygium | Lesion not apparent to a non-clinical reviewer at 640 px | high | | |
| 6 | P#83 | 99ceb00a012c | Pterygium | Lesion not apparent to a non-clinical reviewer at 640 px (also in a suspected cross-label pair, §2.3) | high | | |
| 7 | P#128 | 8a0f4dbe426f | Pterygium | Lesion not apparent to a non-clinical reviewer at 640 px (also a blur flag, §2.2) | high | | |
| 8 | N#1 | 293272deac32 | No Pterygium | Possible limbal lesion: pterygium vs pinguecula vs injection? | high | | |
| 9 | N#25 | 259d2ec45560 | No Pterygium | Possible limbal lesion: pterygium vs pinguecula vs injection? | high | | |
| 10 | N#26 | 1d292e463bef | No Pterygium | Possible limbal lesion: pterygium vs pinguecula vs injection? | high | | |
| 11 | N#57 | 158114e9d425 | No Pterygium | Possible limbal lesion: pterygium vs pinguecula vs injection? | high | | |
| 12 | N#73 | 93c254de2f9b | No Pterygium | Possible limbal lesion: pterygium vs pinguecula vs injection? | high | | |
| 13 | N#92 | b54b07f9a29c | No Pterygium | Possible limbal lesion: pterygium vs pinguecula vs injection? | high | | |
| 14 | N#161 | c762c0afe886 | No Pterygium | Possible limbal lesion: pterygium vs pinguecula vs injection? (also in a suspected cross-label pair, §2.3) | high | | |
| 15 | N#179 | 051b72ceb5d1 | No Pterygium | Possible limbal lesion: pterygium vs pinguecula vs injection? | high | | |
| 16 | N#183 | 3ca79811a587 | No Pterygium | Possible limbal lesion: pterygium vs pinguecula vs injection? | high | | |
| 17 | N#185 | 647714ea765d | No Pterygium | Possible limbal lesion: pterygium vs pinguecula vs injection? | high | | |
| 18 | P#49 | a54fecbcc8db | Pterygium | Lesion uncertain: only nasal/temporal injection or a very small lesion visible | medium | | |
| 19 | P#66 | 68c39a52d259 | Pterygium | Lesion uncertain: only nasal/temporal injection or a very small lesion visible | medium | | |
| 20 | P#131 | 0b125055f28a | Pterygium | Lesion uncertain: only nasal/temporal injection or a very small lesion visible | medium | | |
| 21 | Ppt003_left | aac5333775a2 | Pterygium | Lesion uncertain: only nasal/temporal injection or a very small lesion visible | medium | | |
| 22 | Ppt006_right | 94f1f4fe5938 | Pterygium | Lesion uncertain: only nasal/temporal injection or a very small lesion visible | medium | | |
| 23 | N#138 | 95231438a1e6 | No Pterygium | Other ocular finding: marked haemorrhage/injection (also a blur flag) | medium | | |
| 24 | N#69 | 3934d2f1fcf4 | No Pterygium | Other ocular finding: pinguecula-like lesion | medium | | |
| 25 | N#72 | 956d6175fa4f | No Pterygium | Other ocular finding: pinguecula-like lesion | medium | | |
| 26 | N#17 | 7bdd602d2f25 | No Pterygium | Other ocular finding: arcus (also a blur flag) | medium | | |
| 27 | N#79 | 5ee310b47a6a | No Pterygium | Other ocular finding: lens opacity | medium | | |
| 28 | N#162 | fcc6a6243e7a | No Pterygium | Other ocular finding: lens opacity | medium | | |
| 29 | P#6 | aef6a3b36133 | Pterygium | Lesion plausible, plus visible corneal/lens opacity (co-pathology) | low | | |
| 30 | P#22 | f8c077c96edc | Pterygium | Lesion plausible, plus visible corneal/lens opacity (also in a suspected cross-label pair) | low | | |
| 31 | P#60 | a1e57dcf5ce9 | Pterygium | Lesion plausible, plus visible corneal/lens opacity (co-pathology) | low | | |
| 32 | N#10 | 17a7d957c535 | No Pterygium | Mild localised redness only | low | | |
| 33 | N#126 | 2f7c423e1905 | No Pterygium | Mild localised redness only | low | | |
| 34 | N#155 | 0d59b2f94ff1 | No Pterygium | Mild localised redness only | low | | |
| 35 | N#174 | c6fa430c3d0f | No Pterygium | Mild localised redness only | low | | |

Totals: 17 high, 11 medium, 7 low. That is 22 label-ambiguous items at high/medium, plus 13 co-finding or low items (BR-PREP §6). In `label_review_list.csv`, N#138, N#69, N#72, N#17, N#79 and N#162 share one combined observation text. The per-image finding shown above is taken from BR-PREP §6.

### 2.2 Image-quality flags (4 images, from `quality_flags.csv`)

These are the bottom 1% on blur. The audit judged them "soft but usable" [VISUAL, BR-PREP §3]. No image is proposed for removal.

| Image | Current label | Flag | Reviewer decision (usable / not usable) | Notes |
|---|---|---|---|---|
| N#56 | No Pterygium | blur | | |
| N#138 | No Pterygium | blur | | |
| P#128 | Pterygium | blur | | |
| N#17 | No Pterygium | blur | | |

### 2.3 Suspected related / bilateral image pairs (leakage prevention)

**Why this matters:**
- BR has **no patient IDs**. If two images of the same person land in different splits, test results are inflated (BR-PREP §9).
- Every pair below is a **suspected related/bilateral image pair — NOT confirmed** [VISUAL]. Pairs were proposed from:
  - adjacent sequence numbers within a class;
  - `patient_00x_left/right` naming;
  - appearance-similarity candidates.
- **Two independent human reviewers** should mark each pair (DATA_CLEANING_PLAN B3):
  - `SAME` = same person;
  - `DIFFERENT`;
  - `UNSURE`.
- Reviewers should also **add any missed pairs**. Recall is unknown, and relationships inside the Pterygium class are most likely under-detected (BR-PREP §5).

Split columns show the original Roboflow split (`train` / `valid` / `test`). The audit recommends discarding those splits; they are shown only to illustrate the leakage.

Summary [from `related_groups_summary.json`]:

| Confidence | Pairs | Images involved | Cross-label pairs | Pairs split across v1 train/valid | Pairs split across v2 splits | Groups after grouping |
|---|---:|---:|---:|---:|---:|---:|
| High | 41 | 82 | 4 | 19 | 20 | 297 |
| High + moderate | 55 | 108 | 5 | 27 | 28 | 283 |
| All suspected (incl. low) | 61 | 113 | 5 | 29 | 30 | 277 |

#### 2.3.1 Pair review table (61 suspected pairs)

Evidence codes:
- **ADJ** = adjacent sequence number + visual similarity;
- **ADJ-weak** = adjacent sequence number, weak visual similarity;
- **LR** = filename `patient_005` left/right + visual similarity;
- **APP** = appearance-similarity candidate + visual review.

| # | Image A | Image B | Labels (A / B) | Confidence | Evidence | Cross-label | Split v1 (A / B) | Split v2 (A / B) | Reviewer 1 | Reviewer 2 | Notes |
|---|---|---|---|---|---|---|---|---|---|---|---|
| 1 | N#3 | N#4 | N / N | high | ADJ | – | train / valid | train / valid | | | |
| 2 | N#5 | N#6 | N / N | high | ADJ | – | train / train | train / train | | | |
| 3 | N#7 | N#8 | N / N | high | ADJ | – | valid / train | valid / train | | | |
| 4 | N#17 | N#18 | N / N | high | ADJ | – | valid / train | valid / train | | | |
| 5 | N#23 | N#24 | N / N | high | ADJ | – | valid / valid | valid / valid | | | |
| 6 | N#27 | N#28 | N / N | high | ADJ | – | train / train | train / train | | | |
| 7 | N#29 | N#30 | N / N | high | ADJ | – | valid / train | valid / train | | | |
| 8 | N#31 | N#32 | N / N | high | ADJ | – | train / train | train / train | | | |
| 9 | N#33 | N#34 | N / N | high | ADJ | – | train / valid | train / valid | | | |
| 10 | N#35 | N#36 | N / N | high | ADJ | – | valid / valid | valid / valid | | | |
| 11 | N#62 | N#63 | N / N | high | ADJ | – | train / train | train / train | | | |
| 12 | N#65 | N#66 | N / N | high | ADJ | – | valid / train | test / train | | | |
| 13 | N#101 | N#102 | N / N | high | ADJ | – | train / train | train / train | | | |
| 14 | N#113 | N#114 | N / N | high | ADJ | – | train / valid | train / valid | | | |
| 15 | N#128 | N#129 | N / N | high | ADJ | – | train / train | train / train | | | |
| 16 | N#131 | N#132 | N / N | high | ADJ | – | train / train | train / train | | | |
| 17 | N#135 | N#136 | N / N | high | ADJ | – | train / train | train / train | | | |
| 18 | N#142 | N#143 | N / N | high | ADJ | – | train / valid | train / valid | | | |
| 19 | N#158 | N#159 | N / N | high | ADJ | – | train / valid | train / valid | | | |
| 20 | N#164 | N#165 | N / N | high | ADJ | – | train / train | train / train | | | |
| 21 | N#187 | N#188 | N / N | high | ADJ | – | train / train | train / train | | | |
| 22 | P#29 | P#30 | P / P | high | ADJ | – | train / train | train / train | | | |
| 23 | Npt005_left | Npt005_right | N / N | high | LR | – | valid / train | valid / train | | | |
| 24 | P#37 | N#161 | P / N | high | APP | **yes** | train / valid | train / valid | | | |
| 25 | N#37 | P#22 | N / P | high | APP | **yes** | train / train | train / train | | | |
| 26 | N#103 | N#53 | N / N | high | APP | – | train / train | train / train | | | |
| 27 | P#38 | P#53 | P / P | high | APP | – | train / train | train / train | | | |
| 28 | P#50 | P#61 | P / P | high | APP | – | train / train | train / train | | | |
| 29 | P#123 | P#130 | P / P | high | APP | – | valid / train | test / train | | | |
| 30 | N#72 | N#60 | N / N | high | APP | – | train / valid | train / valid | | | |
| 31 | N#85 | N#93 | N / N | high | APP | – | train / train | train / train | | | |
| 32 | P#127 | N#192 | P / N | high | APP | **yes** | train / valid | train / valid | | | |
| 33 | P#84 | N#83 | P / N | high | APP | **yes** | valid / valid | test / valid | | | |
| 34 | P#44 | P#73 | P / P | high | APP | – | valid / train | test / train | | | |
| 35 | P#27 | P#78 | P / P | high | APP | – | train / train | train / train | | | |
| 36 | N#110 | N#52 | N / N | high | APP | – | train / valid | train / valid | | | |
| 37 | N#137 | N#91 | N / N | high | APP | – | train / train | train / train | | | |
| 38 | P#121 | P#108 | P / P | high | APP | – | valid / train | test / train | | | |
| 39 | N#42 | N#152 | N / N | high | APP | – | train / valid | train / valid | | | |
| 40 | N#184 | N#88 | N / N | high | APP | – | valid / valid | valid / valid | | | |
| 41 | P#34 | P#114 | P / P | high | APP | – | valid / train | test / train | | | |
| 42 | N#19 | N#20 | N / N | moderate | ADJ | – | train / train | train / train | | | |
| 43 | N#21 | N#22 | N / N | moderate | ADJ | – | train / valid | train / valid | | | |
| 44 | N#40 | N#41 | N / N | moderate | ADJ | – | train / train | train / train | | | |
| 45 | N#104 | N#105 | N / N | moderate | ADJ | – | valid / valid | valid / valid | | | |
| 46 | N#121 | N#122 | N / N | moderate | ADJ | – | valid / train | valid / train | | | |
| 47 | N#146 | N#147 | N / N | moderate | ADJ | – | train / valid | train / valid | | | |
| 48 | N#149 | N#150 | N / N | moderate | ADJ | – | train / valid | train / valid | | | |
| 49 | N#190 | N#191 | N / N | moderate | ADJ | – | valid / valid | valid / valid | | | |
| 50 | N#12 | N#13 | N / N | moderate | ADJ | – | valid / train | valid / train | | | |
| 51 | N#25 | N#26 | N / N | moderate | ADJ | – | valid / valid | valid / valid | | | |
| 52 | N#70 | N#147 | N / N | moderate | APP | – | train / valid | train / valid | | | |
| 53 | P#83 | N#151 | P / N | moderate | APP | **yes** | valid / train | test / train | | | |
| 54 | N#108 | N#87 | N / N | moderate | APP | – | train / train | train / train | | | |
| 55 | Npt001_right | N#137 | N / N | moderate | APP | – | valid / train | test / train | | | |
| 56 | N#160 | N#161 | N / N | low | ADJ-weak | – | valid / valid | valid / valid | | | |
| 57 | N#110 | N#111 | N / N | low | ADJ-weak | – | train / valid | train / valid | | | |
| 58 | N#53 | N#66 | N / N | low | APP | – | train / train | train / train | | | |
| 59 | N#153 | N#70 | N / N | low | APP | – | train / train | train / train | | | |
| 60 | N#151 | N#70 | N / N | low | APP | – | train / train | train / train | | | |
| 61 | Npt003_right | Npt004_left | N / N | low | APP | – | train / valid | train / valid | | | |

#### 2.3.2 Multi-image suspected groups

These are connected components of the pairs above, for reviewer attention. They are not confirmed persons. A group of 3 or more would imply more than one photograph per eye, or a chain of uncertain links (BR-PREP §5).

| Grouping level | Group | Contains both labels? |
|---|---|---|
| High + moderate | N#146, N#147, N#70 | no |
| High + moderate | N#137, N#91, Npt001_right | no |
| All suspected (incl. low) | N#103, N#53, N#65, N#66 | no |
| All suspected (incl. low) | N#146, N#147, N#151, N#153, N#70, **P#83** | **yes** |
| All suspected (incl. low) | N#160, N#161, **P#37** | **yes** |
| All suspected (incl. low) | N#110, N#111, N#52 | no |
| All suspected (incl. low) | N#137, N#91, Npt001_right | no |

#### 2.3.3 Pairs already assessed as NOT related (for the record)

The same `patient_00x` number appears in both classes, but the images show visibly different people. The numbering is per class, not a shared ID [VISUAL, BR-PREP §2].

| Image A | Image B | Assessment | Reviewer confirmation |
|---|---|---|---|
| Ppt005_left | Npt005_left | not related | |
| Ppt003_left | Npt003_right | not related | |
| Ppt002_right | Npt002_left | not related | |
| Ppt004_right | Npt004_left | not related | |

#### 2.3.4 Leakage-relevant facts already established [VERIFIED]

- **Every Pterygium filename** starts with `Co-pia-de-`, and no No-Pterygium filename does. The filename encodes the label, so filenames and IDs must never be used as model features (BR-PREP §2, §9).
- v1 and v2 hold the same 338 images (identical SHA-256). They must not be treated as two datasets (MASTER §3).
- v2 `valid` holds only 2 Pterygium images. The Roboflow splits are not to be used (MASTER §10).
- No exact duplicates, resized or renamed copies, or near-identical images were found (BR-PREP §4).

---

## 3. Questions About BR-Pterygium Labels

These must be answered from **dataset provenance or documentation** (the Roboflow page, the uploader, or an associated publication). They are **not** to be inferred from filenames or image appearance.

What the local documentation states [VERIFIED, `README.roboflow.txt` / `README.dataset.txt`]:
- Source: Roboflow Universe `mauro-gobira/br-pterygium-dataset`, "Provided by a Roboflow user".
- Licence: CC BY 4.0.
- 338 images, "annotated in folder format".
- Preprocessing: auto-orient and resize to 640×640 (stretch); no augmentation.

Nothing else about labelling is documented locally.

| # | Question | Why it matters (audit reference) | Source to consult | Answer |
|---|---|---|---|---|
| B1 | What is the exact definition of **"Pterygium"** used for labelling? | Defines the positive class. There is no documented diagnostic criterion (MASTER §14). | Uploader / publication | |
| B2 | What is the exact definition of **"No Pterygium"**? | Defines the negative class (MASTER §14) | Uploader / publication | |
| B3 | Does "No Pterygium" mean a **normal/healthy eye**, or only **no visible pterygium** (other conditions allowed)? | Decides whether the task is "pterygium vs healthy" or "pterygium vs other". BR-PREP §11 item 4 currently treats it as *pterygium vs other*. | Uploader / publication | |
| B4 | What was the **diagnostic/reference standard** (clinical slit-lamp exam, photo review, …)? | Label validity (MASTER §14) | Uploader / publication | |
| B5 | **Who labelled** the images (ophthalmologist, optometrist, other)? | [UNKNOWN] (MASTER §14) | Uploader / publication | |
| B6 | Were **multiple graders** involved? | Label reliability | Uploader / publication | |
| B7 | If so, how were **disagreements resolved**? | Label reliability | Uploader / publication | |
| B8 | Are the images from **unique patients**? How many patients are there in total? | Needed for leakage-safe splitting. The dataset has no patient IDs (BR-PREP §1). | Uploader | |
| B9 | Are **both eyes of the same patient** present? If so, can laterality and patient IDs be provided? | Would replace the inferred grouping in §2.3 with real IDs (BR-PREP §12 Q4) | Uploader | |
| B10 | Were the classes collected under **different acquisition conditions** (device, session, site, lighting, population)? | Possible acquisition confound. Camera/device and sessions are [UNKNOWN] (BR-PREP §7). | Uploader / publication | |
| B11 | What were the **original resolution and aspect ratio** before the Roboflow stretch-resize? | These are lost (BR-PREP §3) | Uploader | |
| B12 | Does the **licence and provenance** permit research use and publication? Was patient **consent** obtained by the original collector? What **attribution** is required? | CC BY 4.0 per the README, which requires attribution. The original data owner and consent are [UNKNOWN] (MASTER §15). | Roboflow page / uploader | |
| B13 | Is there an **associated publication** to cite? | Citation and methods (MASTER §19 Q14) | Uploader / literature search | |

---

## 4. Guide/Ophthalmologist Meeting Checklist

Item IDs refer back to §1 (H), §2 and §3 (B).

### A. MUST CONFIRM BEFORE MODEL TRAINING

- [ ] **Ethics / data use:** is there approval (IRB number, consent or waiver) to use the HVD hospital data for this research at all? (H25–H27)
- [ ] **BR task definition:** is "No Pterygium" to be treated as "no visible pterygium" rather than "healthy"? Do images with other findings (§2.1 rows 23–28) stay in "No Pterygium"? (B3; BR-PREP §12 Q3)
- [ ] **BR label review:** ophthalmologist review of the 22 label-ambiguous images (§2.1 rows 1–22: 7 "lesion not apparent", 10 "possible limbal lesion", 5 "lesion uncertain")
- [ ] **BR person groups:** two independent reviewers confirm or reject the 61 suspected pairs, add missed pairs, and pay particular attention to the 5 cross-label pairs and the multi-image groups (§2.3)
- [ ] **BR split strategy approval:** locked ~20% person-grouped test set plus 5-fold stratified group k-fold on the rest, with Roboflow splits discarded (BR-PREP §10)
- [ ] **Before any hospital grade model:**
  - grading scale definition (H1, H2);
  - handling of 1-2 / 2-3 (H3);
  - whether a binary cut-off is valid (H4);
  - grade 4 handling (H5).
- [ ] **Before any hospital grade model:** resolve the 4 repeated MRDs, so `MRD_No` can serve as the grouping key (H16)
- [ ] **Scope decision:** confirm that surgery-necessity prediction is out of scope with the current data (H9, H10)

### B. IMPORTANT FOR PAPER/PUBLICATION

- [ ] Who graded the hospital cases, the grading protocol, and inter-grader agreement (H6, H7)
- [ ] Operated eye for the ~200 records that don't state it (H11)
- [ ] Wording: surgery fields describe *treatment received* (H9)
- [ ] CF/HM logMAR convention (H18)
- [ ] Meaning of missing grades / ungraded fellow eyes (H8)
- [ ] Whether hospital anterior-segment images exist and can be linked by MRD + eye. This decides whether any multimodal research question can be pursued (H23, H24).
- [ ] De-identification and publication/data-sharing rules (H27, H28)
- [ ] BR provenance: labeller, reference standard, graders, acquisition conditions, licence and attribution, associated publication (B4–B7, B10, B12, B13). Contact the uploader for patient IDs and laterality (B8, B9).
- [ ] External validation source: SLID is **not available locally**, and its licence is unclear (MASTER §9, §15). Can it be obtained from the authors, or can the hospital collect an independent image set (MASTER §18 D)?
- [ ] Provenance of `CLEANED_PATIENT_DATA` / `EYE_LEVEL_MODEL_DATA` (H17)

### C. CAN BE RESOLVED LATER

- [ ] The 63 rows without an MRD: recovery of the 8 substantial records, and the merge rule for the 55 continuation lines (H15)
- [ ] Surgery-type vocabulary, "small incision premium", `Surgery_Empty_Col_54 = 92` (H12, H13)
- [ ] Complication codes "n" and "??" (H14)
- [ ] Refraction placeholders `--` (H19), "Clear" vs "Normal" lens status (H20), "Pterygium mp" and type vocabulary (H21), and age at which visit (H22)
- [ ] BR low-priority label-review items (§2.1 rows 29–35) and the 4 blur flags (§2.2)
- [ ] BR original resolution and aspect ratio (B11)

---

## Current Research Claims We Can Safely Make

Each claim is directly supported by the existing audit. The audit reference is given.

**Project status**
1. The dataset audit has been completed. No model has been trained, and no train/validation/test split has been created. (MASTER header; BR-PREP header)

**Hospital (HVD) dataset**

2. The hospital dataset contains 259 records with an MRD (255 unique MRDs) and 295 graded eye rows (288 unique eyes, 217 patients). (MASTER §5)
3. All hospital records are pterygium cases, and 0 records document "no surgery". The dataset therefore has **no negative class**, either for pterygium presence or for surgery. (MASTER §6, §7)
4. The dataset records clinician-assigned pre-operative grades with values 1, 1-2, 2, 2-3, 3 and 4. The **grading scale is undocumented**. (MASTER §8)
5. The hospital dataset contains **no images**, and no linkage to images exists. (MASTER §1 item 8, §16)
6. The raw `.xlsx` export is type-corrupted, and the CSV export preserves the original text. (MASTER §1 item 7, §4.2)
7. The cleaned file dropped 63 raw rows that have no MRD. (MASTER §5.2)

**BR-Pterygium dataset**

8. BR-Pterygium consists of **338 unique images** (138 Pterygium, 200 No Pterygium) with **folder-level presence/absence labels only**. The v1 and v2 exports are byte-identical. (MASTER §3, §10)
9. BR images were resized by Roboflow to 640×640 (stretch). No duplicate or near-duplicate images were found. (BR-PREP §3, §4)
10. BR has **no patient identifiers**. Suspected same-person image pairs exist, and some cross the Roboflow splits, so the Roboflow splits carry a leakage risk. These pairs are **not confirmed**. (BR-PREP §5, §9)
11. BR filenames encode the class label. (BR-PREP §2)

**SLID**

12. SLID is **not currently available locally**. (MASTER §9)

**What the data can support**

13. The current data can support a *proposed* study of binary pterygium detection on BR-Pterygium, as internal validation only, with the stated limitations. It can also support a descriptive/associational analysis of the hospital clinical data. (MASTER §17, "Defensible now")

## Claims We MUST NOT Make Yet

1. **Any model performance, accuracy, sensitivity or specificity.** No model has been trained.
2. **Any clinical meaning of the hospital grades**: e.g. that a grade corresponds to corneal extension, or that grades 3–4 are "severe". The scale is undocumented. (H1, H2)
3. **That the binary severity target {1,2} vs {3,4} is clinically valid**, or that "1-2"/"2-3" should be rounded. (H3, H4)
4. **That any model predicts surgery necessity or indication.** The surgery fields record treatment received, and there are no non-surgical cases. (H9, H10; MASTER §7)
5. **That "No Pterygium" images are healthy or normal controls.** This is undocumented, and the audit flagged other findings in some of them. (B3; BR-PREP §6)
6. **That BR labels are ophthalmologist-verified**, or have a known diagnostic reference standard. (B4, B5)
7. **That BR images come from unique patients**, or that the suspected person groups are confirmed. (B8; §2.3)
8. **Multimodal image + clinical prediction.** No image–record linkage exists. (H23, H24; MASTER §16)
9. **External validation.** SLID is not available, and there is no independent image set. Any BR result is internal validation only. (MASTER §9; BR-PREP §11)
10. **Clinical deployment readiness, clinical-grade performance or generalisability** to slit-lamp images or other populations. (BR-PREP §11)
11. **Pterygium detection, localisation, segmentation or image-based severity grading from the hospital data**, and **localisation or segmentation from BR**. There are no boxes, masks or graded images. (MASTER §16, §17)
12. **Any statistic about SLID** (e.g. image or lesion counts, annotation type). The earlier figures could not be re-verified. (MASTER §9)
13. **The population, country or acquisition device of BR**, the image modality as fact, or an age difference between the classes as fact. These are inferences from visual appearance or filenames, not documentation. (MASTER §10; BR-PREP §7)
14. **That ethics approval or consent is in place** for the hospital data, until it is confirmed. (H25, H26)
