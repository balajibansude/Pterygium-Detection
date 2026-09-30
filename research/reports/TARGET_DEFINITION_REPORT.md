# Target Definition Report

**Date:** 2026-09-29.

**Principle:** a target is used only if the local data supports it. No grade is given a clinical meaning, no intermediate grade is silently rounded, and no surgery label is invented.

## A. Binary image classification: Pterygium vs No Pterygium (BR-Pterygium) — **USED**

| Item | Decision |
|---|---|
| Source | Folder labels of `BR-Pterygium Dataset.v2i.folder` (v1 is identical). Labels are **not changed**. |
| Positive class (1) | Folder `Pterygium`: 138 images |
| Negative class (0) | Folder `No Pterygium`: 200 images. **Not "healthy":** the audit saw other findings in some (checklist B3 is open). The task is therefore *pterygium vs no-labelled-pterygium*. |
| Questionable labels | The 35 audit-flagged images stay in the data with their original labels. Metrics are also reported on the test set with the 22 label-ambiguous images excluded (a sensitivity analysis only). |
| Unit / grouping | Image. Grouped by suspected person (283 groups). |

## B. Hospital grade classification — **USED as an ordinal label, without clinical interpretation**

**What the data shows** [VERIFIED]:
- Eye-level raw grades (after removing 5 exact-duplicate rows, n = 290): `1` 62, `1-2` 5, `2` 159, `2-3` 6, `3` 56, `4` 2.
- The scale is **undocumented** (checklist H1–H2).

**What we do NOT assume:**
- We do not assume grade 1 = mild, 2 = moderate, 3 = severe or 4 = very severe.
- We do not assume the numeric distance between grades is clinically meaningful.
- The labels are used as **ordered category names** `"1" < "2" < "3"`. The order is taken from the numbering itself; this is the only structural assumption, and it is stated here.

| Experiment | Label set | n eyes / patients | Status |
|---|---|---|---|
| **B-strict (primary)** | `1`, `2`, `3` only. Intermediate grades and grade 4 are excluded. | 277 / 207 | Primary |
| B-sens-down | `1-2` → `1`, `2-3` → `2` (plus strict) | 288 | Sensitivity only |
| B-sens-up | `1-2` → `2`, `2-3` → `3` (plus strict). This matches the undocumented rounding in `EYE_LEVEL_MODEL_DATA`. | 288 | Sensitivity only |
| Intermediate as own classes | `1-2` (5) and `2-3` (6) | – | **Not run:** 5 and 6 examples can't be learned or evaluated |
| Grade 4 as own class | `4` (2) | – | **Not run:** n = 2 |

- The sensitivity experiments test whether conclusions depend on how the 11 intermediate eyes are handled. **Neither mapping is endorsed.**
- **Multiclass vs ordinal:** both are compared (see `SEVERITY_EXPERIMENT_REPORT.md`).
  - Ordinal metrics (MAE, quadratic-weighted kappa) are reported as *agreement in rank order*.
  - The size of an MAE carries no clinical meaning, because the grade spacing is undocumented.

## C. Binary severity (e.g. {1,2} vs {3,4}) — **NOT USED**

- The existing `Pterygium_Severity_Binary_Target` cut-off is undocumented and has no clinical justification (checklist H4). Using it would turn an unverified threshold into ground truth.
- Rank-order information is still captured by the ordinal models in B.

## D. Other candidate targets

| Candidate | Decision | Reason |
|---|---|---|
| Surgery needed / not needed | **Not used** | 0 non-surgical records; `Surgery_Type` is treatment received (MASTER §7) |
| Surgery type | **Not used** | ~97% one procedure family; descriptive only |
| Pterygium presence (hospital) | **Not used** | No negatives |
| Pterygium type | **Not used** | >94% Nasal; vocabulary undefined |
| Post-operative VA change / complications | **Not used in this stage** | Post-operative outcome. It would need a separate, pre-registered outcome study with coded complications (the "n"/"??" codes are undefined). |
| Recurrence | **Not used** | 98% missing |
| Image severity | **Not possible** | No graded images |
