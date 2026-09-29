# Data Dictionary — HVD Hospital Pterygium Dataset

**Source of truth:** `Datasets/Data-HVD 12.09.2025 - Sheet1.csv` (raw text). Variable names follow `CLEANED_PATIENT_DATA.xlsx`.
- **Missing %** is over the 259 MRD records (cleaned table), or over the 295 eye rows where marked *(eye)*.
- **Meaning** is written only as far as the header itself states it. Anything beyond that is marked **[CONFIRM]**.
- OD = right eye, OS = left eye, OU = both eyes (standard ophthalmic notation).

Tags:
- **Target?**: `candidate` = possible label (see MASTER report §6); `no` = feature/metadata; `leak` = post-operative, so it must not predict pre-op labels.
- **ID**: identifier or quasi-identifier. Remove before sharing.

## 1. Identity & demographics

| Variable | Meaning | Type | Missing % | Example | Target? | Notes |
|---|---|---|---:|---|---|---|
| `MRD_No` | Medical record number | integer ID | 0 | (redacted) | no · **ID** | 255 unique in 259 records. Use as the grouping key for splits. |
| `Age` | Age in years (at which visit: **[CONFIRM]**) | integer | 0 | 53 | no | Range 20–83 |
| `Sex` | Sex | categorical | 0 | Female / Male | no | 2 typos fixed in the cleaned file |
| `Area` | Place of residence | free text | 10 | "Rural", localities | no · **ID** | Quasi-identifier. ~100 distinct values, not normalised. |

## 2. Presenting complaints (per eye)

| Variable | Meaning | Type | Missing % | Example | Target? | Notes |
|---|---|---|---:|---|---|---|
| `{OD,OS,OU}_Complaint_Symptom` | Main complaint for that eye / both eyes | free text | 67 / 75 / 59 | "Growth of mass", "Diminision of vision", "Cosmetic indication" | no | Spelling variants. Additional complaints sit in the dropped no-MRD rows. |
| `{OD,OS,OU}_Complaint_Duration` / `_Unit` | Duration of complaint | number + unit text | 61–75 | 6 / "months" | no | Units: months, mnth, m, yrs, y, dys, … |
| `*_Complaint_Duration_Months` | Derived duration in months | float | 61–75 | 24.0 | no | Derived by an unknown script. Re-derive. |

## 3. History

| Variable | Meaning | Type | Missing % | Example | Target? | Notes |
|---|---|---|---:|---|---|---|
| `Past_Ocular_History_Eye` | Eye affected by past ocular condition | OD/OS/OU | 87 | OU | no | Trailing-space variants |
| `Past_Ocular_History_Disease` | Past ocular diagnosis | free text | 82 | "Cataract Senile Unspecified", "Pterygium central - 372.43" | no | Includes ICD-9-like codes. "Nil" and missing are distinct. |
| `Past_Ocular_History_Duration(_Unit/_Months)` | Duration | number/unit | 89 | 6 months | no | |
| `Past_Ocular_History_Past_Surgery`, `_Surgery_Date` | Past ocular surgery | – | 100 | – | no | Empty |
| `Past_Medical_History_Description` | Systemic history | free text | 77 | "Hypertension systemic", "Diabetes mellitus", "thyroid" | no | Case variants |
| `Past_Medical_History_Duration(_Unit/_Months)` | Duration | number/unit | 82 | 3 years | no | One value flagged `ambiguous_range` |
| `Past_Medical_History_Past_Surgery`, `_Surgery_Date` | – | – | 100 | – | no | Empty |
| `Preop_Pterygium_Recurrent` | Is the presenting pterygium recurrent? **[CONFIRM]** | Yes/No | 98 | No | candidate (unusable) | Only 5 values |

## 4. Pre-operative examination (per eye; OD shown, OS analogous)

| Variable | Meaning | Type | Missing % (OD/OS) | Example | Target? | Notes |
|---|---|---|---:|---|---|---|
| `Preop_OD_UCVA_Distance` | Uncorrected distance VA ("Without Glass") | Snellen text | 2 / 2 | 6/12, CF 3 m, HM+ | no | **The xlsx corrupts it to dates.** Use the CSV. |
| `Preop_OD_BCVA_Distance` | Best-corrected distance VA | Snellen text | 4 / 4 | 6/7.5 | no | |
| `Preop_OD_BCVA_Near` | Near VA | N-notation | 4 / 4 | N6, "less than N36" | no | The derived `_Category` is broken (all "Other/Ambiguous") |
| `*_logMAR` (derived) | logMAR of Snellen | float | 7–8 | 0.30 | no | CF/HM left NaN. Convention **[CONFIRM]**. |
| `Preop_OD_Refraction_DSph` | Sphere (dioptres) | numeric text | 8 / 7 | -1, 2.5 | no | |
| `Preop_OD_Refraction_DCyl` | Cylinder (dioptres) | numeric text | 54 / 63 | -1.5 | no | `--` placeholders: "not measured" or "no cylinder"? **[CONFIRM]** |
| `Preop_OD_Refraction_Axis` | Cylinder axis (°) | numeric text | 54 / 63 | 180 | no | |
| `Preop_OD_Lens_Status` | Crystalline lens status | free text | 20 / 19 | Clear, Normal, Immature Cataract, Early Cataract Changes | no | "Clear" vs "Normal" synonyms? **[CONFIRM]** Spelling variants. |
| `Preop_OD_Pterygium_Type` | Pterygium type | categorical | 41 / 44 | Nasal, Bi-headed, Temporal, Atrophic, Regressive, Progressive, "Pterygium mp" | candidate (weak) | "mp" undefined. Mixes location and activity. |
| `Preop_OD_Pterygium_Grade` | **Pterygium grade** | ordinal text | 41 / 45 | 1, 2, 3, 4, "1-2", "2-3" | **candidate** | **Scale undocumented [CONFIRM].** Missing may mean an unaffected eye **[CONFIRM]**. |
| `OD_Pterygium_Grade_Clean` | Copy of the grade | text | 41 / 45 | – | – | Identical to the raw column |
| `Preop_OD_Keratometry_K1` / `K2` | Corneal curvature, flat/steep meridian (D) | numeric | 86 / 88 | 44.25 | no | One `NR` value. Too sparse. |
| `Preop_OD_Keratometry_Axis` | K axis (°) | numeric | 98 | 170 | no | |
| `Preop_Empty_Col_34/38/41` | Spacer columns | – | 100 | – | – | Drop |

## 5. Surgery

| Variable | Meaning | Type | Missing % | Example | Target? | Notes |
|---|---|---|---:|---|---|---|
| `Surgery_Date` | Date of pterygium surgery | text `dd-mm-yyyy` | 3 | 16-01-2023 | no | Format proven day-first. The xlsx mis-parses it. Years 2021–2025. |
| `Surgery_Type` | Procedure performed | free text | 4 | "Graft Suturless", "Graft suturless(os)", "Pterygium excision + MMC", "small incision premium" | candidate (descriptive only) | ~20 spellings. The operated eye is stated in only 59 records. **Treatment received, not a recommendation.** |
| `Surgery_Empty_Col_54` | Unlabelled | numeric | >99 | 92 | – | One value. Meaning **[CONFIRM]**. |

## 6. Follow-up 1 and 2 (post-operative, all `leak` for pre-op tasks)

| Variable | Meaning | Type | Missing % (FU1 / FU2) | Example | Target? | Notes |
|---|---|---|---:|---|---|---|
| `FollowUp{1,2}_Date` | Follow-up visit date | text dd-mm-yyyy | 6 / 23 | 24-01-2023 | no | The interval since surgery is derivable |
| `FollowUp*_OD/OS_UCVA_Distance` | Post-op uncorrected VA | Snellen | 19–21 / 24 | 6/9 | candidate (outcome) · leak | The xlsx corrupts it to dates |
| `FollowUp*_OD/OS_BCVA_Distance/Near` | Post-op BCVA | Snellen/N | 70 / 31 | 6/6 | candidate (outcome) · leak | Dash placeholders |
| `FollowUp*_OD/OS_Refraction_*` | Post-op refraction | numeric | 74–87 / 35–67 | -0.5 | leak | |
| `FollowUp{1,2}_Complications` | Post-op findings | free text | 10 / 31 | Normal, graft edema, haemorrhagic graft, scar, "recurrent ptery", glaucoma review | **candidate (outcome)** · leak | `n` (57 in FU1) and `??` are undefined **[CONFIRM]**. Mixes complications with incidental findings (cataract, fundus). |
| `FollowUp*_Empty_Col_*`, `FollowUp2_Unnamed_94_Complication_Ref` | Spacer / unlabelled | – | 100 | "Normal" (1) | – | Drop |

## 7. Eye-level derived table (`EYE_LEVEL_MODEL_DATA.xlsx`, 295 rows)

| Variable | Meaning | Type | Missing % *(eye)* | Target? | Notes |
|---|---|---|---:|---|---|
| `MRD_No`, `Eye` | Patient + laterality | ID + OD/OS | 0 | no · **ID** | **Not unique** (7 repeated keys) |
| `Age`, `Sex`, `Area` | Copied from the record | – | 0 / 0 / 8 | no | |
| `Pterygium_Grade_Raw` | Grade for that eye | text | 0 | – | Only graded eyes are included |
| `Pterygium_Grade_Target` | 4-class grade | int 1–4 | 0 | candidate | **"1-2"→2, "2-3"→3 (undocumented rounding up)** |
| `Pterygium_Severity_Binary_Target` | {1,2}→0, {3,4}→1 | int | 0 | candidate | **Undocumented cut-off** |
| `Symptom_Description`, `Symptom_Duration_Months` | Complaint for this eye | text / float | 15 / 19 | no | Lower missingness than per-eye columns, so OU complaints were probably copied to both eyes **[INFERENCE]** |
| `Ocular_History_*`, `Medical_History_*` | History | text / float | 76–92 | no | |
| `UCVA_Distance_logMAR`, `BCVA_Distance_logMAR` | Pre-op VA for this eye | float | 9 / 7 | no | CF/HM → NaN |
| `DSph_Clean`, `DCyl_Clean`, `Axis_Clean` | Pre-op refraction | float | 6 / 66 / 66 | no | |
| `Lens_Status` | Lens | text | 15 | no | Not normalised |
| `K1_Clean`, `K2_Clean`, `K_Axis_Clean` | Keratometry | float | 83 / 83 / 98 | no | |
