# Clinical Limitations and Validation Requirements

**Date:** 2026-09-30.

**Sources:**
- `research/reports/CLINICAL_AND_LABEL_VALIDATION_CHECKLIST.md`, which holds the full question lists: H1–H28 for the hospital data and B1–B13 for BR.
- `MASTER_DATA_AUDIT_REPORT.md`, `TARGET_DEFINITION_REPORT.md`, `MULTIMODAL_FEASIBILITY_REPORT.md`, `FLAGGED_IMAGE_ANALYSIS.md`.

> Every result in this project is **internal validation on retrospective data**. None of the items below has been resolved yet. Each one limits what the results can mean clinically.

---

## 1. BR-Pterygium label provenance

- **What is documented:**
  - The images come from Roboflow Universe (`mauro-gobira/br-pterygium-dataset`), "Provided by a Roboflow user", under CC BY 4.0.
  - There are 338 images, labelled in folder format, auto-oriented and stretch-resized to 640×640.
- **What is unknown:**
  - who labelled the images, and the diagnostic reference standard (slit-lamp examination or photo review);
  - the definitions of "Pterygium" and "No Pterygium";
  - whether there were multiple graders, and how disagreements were resolved;
  - acquisition device, sessions, site and population;
  - the original resolution;
  - consent by the original collector.
- **Consequence:**
  - The models learned **the uploader's folder labels**, not a verified clinical diagnosis.
  - "No Pterygium" is **not** documented as "healthy". The audit saw other findings in some of those images (arcus, lens opacity, pinguecula-like lesions, injection). The task is therefore *pterygium vs no-labelled-pterygium*.
  - The images are external close-up photographs. Results must not be transferred to slit-lamp imaging.

## 2. Suspected same-person groups

- **The problem:** BR has **no patient IDs and no laterality**. Non-clinical visual screening found **61 suspected same-person pairs**: 41 high, 14 moderate and 6 low confidence. 5 of these pairs cross labels.
- **How the splits handle it:** splits group the high + moderate pairs, giving 283 groups. One test image has a low-confidence link to a dev image and is analysed separately.
- **The groups are not confirmed**, and their recall is unknown. Any undetected same-person pair across dev and test would **inflate** the test results.
- **Mixed-label pair:** in pair P#127 / N#192, the model gives both eyes a nearly identical probability (0.17 / 0.18). This is consistent with person-level appearance influencing predictions.
- **Required:** two independent human reviewers mark each pair SAME / DIFFERENT / UNSURE and add missed pairs (checklist §2.3). If the groups change materially, the pipeline must be re-run as a **new, versioned** experiment.

## 3. Ambiguous and low-quality images

- **Flags:** 35 images are flagged for review, and **22 are label-ambiguous**:
  - 7 "Pterygium, lesion not apparent";
  - 10 "possible limbal lesion in No Pterygium";
  - 5 "lesion uncertain".
- There are also 4 blur flags. **No label was changed.**
- **Where the models err:** ConvNeXt-Tiny's dev error rate is 32% on label-ambiguous images, against 7% on unflagged images. This is consistent with label noise or genuinely hard cases, but it cannot tell which. Only an ophthalmologist can decide.
- **Test false positives:** 2 of ConvNeXt's 3 test FPs are blur-flagged, and 2 are lid-retraction (finger) images.
- **Required:** an ophthalmologist reviews the 22 ambiguous images (checklist §2.1), confirms the 4 blur flags as usable or not, and defines the "No Pterygium" class (B3).

## 4. No image-to-hospital-patient linkage

- The hospital data contains **no images** and no image references. BR contains **no patient, eye or clinical data**. The two datasets share **no key**.
- A multimodal image + clinical model therefore **cannot be trained or evaluated**. None was trained, and no pairing was fabricated.
- The image experiment (BR, presence/absence) and the tabular experiment (hospital, recorded grade among operated eyes) answer **different questions on different populations**. Their metrics must not be compared or combined.
- **Required:**
  - The hospital confirms that anterior-segment photographs exist (H23).
  - Each photograph is keyed by MRD + eye + visit date, taken at the visit where the grade was recorded (H24).
  - Ethics approval covers the images (H25–H27).

## 5. Undocumented hospital grade semantics

- The recorded grades are `1`, `1-2`, `2`, `2-3`, `3` and `4`. **No document defines the scale** (H1, H2).
- The grader, the protocol and inter-grader agreement are unknown (H6, H7). The intermediate grades may be "between grades" or grader uncertainty (H3).
- **This project therefore:**
  - uses grades only as **ordered label names** `"1" < "2" < "3"`;
  - **never calls them mild / moderate / severe**;
  - does not use an undocumented binary severity cut-off;
  - reads MAE and QWK only as rank-agreement summaries.
- **Surgical cohort only:** 0 records document "no surgery". The grade distribution may not reflect an unselected clinic population.
- **Required:** the clinical team documents the scale, the grader and the handling of intermediate grades and grade 4. Ethics approval for the hospital data must also be confirmed (H25).

## 6. Small locked test set

- The test set is **67 images** (28 P / 39 N; 56 groups). The CIs are wide:
  - ConvNeXt-Tiny sensitivity 0.857 [0.708, 0.967];
  - specificity 0.923 [0.833, 1.000];
  - ROC-AUC 0.969 [0.924, 0.997].
- The test set **cannot separate ConvNeXt-Tiny from DenseNet121**. The paired AUC difference is +0.002 [−0.035, +0.045], and every paired CI includes 0.
- The test set has now been used once. **It must not be reused for model selection, threshold tuning or re-training decisions.**

## 7. Dataset size

- **Images:** 338 in total (271 dev), from one undocumented source.
- **Clinical:** 277 eyes / 207 patients in the strict tabular set, with ~60 eyes each in grades 1 and 3. Cylinder is 65% missing, keratometry is unusable, and CF/HM acuity is uncoded.
- **Consequences:**
  - Estimates are unstable. Three seeds give an AUC SD of about 0.01, but split-to-split variability was not measured, because all seeds share the same folds.
  - Further tuning on 271 images would mostly fit noise.
- **No external validation:** SLID is not available locally, and no independent image set exists.

## 8. Ophthalmologist validation needed

No output of this project has been reviewed against an ophthalmologist's reference standard. Before any clinical interpretation:

1. **BR labels:** review of the 22 ambiguous images and definition of the negative class.
2. **Person groups:** two-reviewer confirmation of the suspected same-person pairs.
3. **Hospital grades:** scale, grader, protocol and ethics.
4. **Prospective or independent evaluation:** the **frozen** ConvNeXt-Tiny, with DenseNet121 as the pre-declared comparator, is evaluated **once** on new, independently labelled images, without re-tuning.
5. **Explainability check:** ophthalmologist-drawn lesion regions, so that Grad-CAM overlap can be quantified. Without them, Grad-CAM remains qualitative.

## 9. Treatment cannot be inferred from an image alone

- The image model outputs **only** a probability for the BR label *Pterygium* versus *No Pterygium*.
- It has **no** severity, extent, corneal-involvement, activity, progression or recurrence output. **BR contains no severity labels.**
- **The hospital data cannot support a surgery decision either:**
  - every record is a surgical case;
  - `Surgery_Type` / `Surgery_Date` record **treatment received**, not an indication;
  - there are no non-surgical controls.
  - A surgery-necessity model is therefore impossible with the current data (H9, H10).
- **Treatment decisions depend on factors this project does not measure from an image,** for example:
  - clinical slit-lamp examination;
  - symptoms and irritation;
  - visual acuity and induced astigmatism;
  - corneal involvement and encroachment towards the visual axis;
  - documented progression;
  - recurrence history;
  - patient-specific factors.
- **The system must never state** "operation required", "medicine is enough", or any cure or treatment claim. The only supported next step is **clinical evaluation by an ophthalmologist**.

## 10. Other confounders and threats to validity

| Threat | Evidence | Status |
|---|---|---|
| Lid retraction with fingers | 2 of ConvNeXt's 3 test FPs; fingers overlap the central region | Unresolved |
| Blur and acquisition quality | 2/3 blur-flagged test images misclassified (FP) | Unresolved |
| Apparent age / skin texture | Visual audit observation; occlusion shows the periphery alone gives chance-level AUC | Partly addressed |
| Scale and framing | DenseNet121 specificity 0.795 → 0.513 under central crop; ConvNeXt 0.923 → 0.872 | Documented |
| Stretch-resize (aspect ratio lost) | All BR images are 640×640 | Documented; the demo app reproduces the same stretch |
| Out-of-distribution inputs | The model has no OOD or "not an eye" detector | **The demo app warns users; it cannot reject non-eye images** |
| Optimism of dev OOF | Each validation fold also drove early stopping and the threshold | Documented; affects all models alike |
