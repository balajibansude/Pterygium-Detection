# Multimodal (Image + Clinical) Feasibility Report

**Date:** 2026-09-29 · **Decision: multimodal training is NOT performed.** No linkage was fabricated.

## Requirement

A multimodal model needs, for each training example, a verified chain:

`image → patient → eye → clinical record (same visit) → label`

## What exists locally [VERIFIED]

| Link | Hospital (HVD) | BR-Pterygium | SLID |
|---|---|---|---|
| Images | **None**: no image files and no image-reference column | 338 images | Not present locally |
| Patient identifier | `MRD_No` | **None**: filenames only; `patient_00x` numbering is per class, not a shared ID | – |
| Eye / laterality | OD/OS per record | **None** (BR-PREP §1) | – |
| Clinical parameters | Yes (pre-op VA, refraction, lens, …) | **None** | – |
| Shared key between datasets | – | – | – |

- **The two local datasets have no common key.** The hospital data comes from Pune district, India. BR is a Roboflow upload whose population is undocumented.
- Pairing BR images with hospital records (e.g. by label, or at random) would create **fabricated patients**. Any "multimodal" result from such pairs would be meaningless, so it is not done.

## Consequences

- An *image-only vs clinical-only vs multimodal* comparison on identical splits cannot be run.
- The image experiment (BR, presence/absence) and the tabular experiment (hospital, grade among operated pterygium eyes) answer **different questions on different populations**. Their metrics must not be compared as if they were alternative modalities for the same task.

## What would make multimodal modeling possible

1. **The hospital confirms that anterior-segment photographs exist** (slit-lamp or camera) for these patients (checklist H23).
2. Each photo is keyed to **MRD + eye + visit date**, taken at the pre-operative visit where the grade and clinical parameters were recorded (H24).
3. Ethics approval covers images (H25–H27), and de-identification replaces MRD with a salted hash (DATA_CLEANING_PLAN H17).
4. The grading scale is documented (H1–H7), so the image and clinical label mean the same thing.
5. The linked set is then split **by patient**, with a held-out set that is never used for tuning.

## Architecture proposed for that future dataset (design only, not implemented)

```
image (pre-op photo) ─► CNN encoder (e.g. the strongest BR backbone, fine-tuned) ─► 256-d
clinical pre-op vars ─► imputation (train-fold) + MLP (2 x 64) ────────────────────► 64-d
                          concatenate ─► dropout ─► linear head (grade classes / ordinal cutpoints)
```

It would be compared on identical patient-grouped splits against:
- image-only (the same encoder with the head);
- clinical-only (the best `research/modeling/tabular/` model);
- multimodal (late fusion, as above).

Post-operative variables stay excluded.
