# Research Claims and Non-Claims

**Date:** 2026-09-30.

Every supported claim cites its verified source. Each claim holds **only** as stated: on BR-Pterygium, as internal validation, with suspected (unconfirmed) person grouping.

---

## SUPPORTED CLAIMS

| # | Claim | Evidence |
|---|---|---|
| 1 | **ConvNeXt-Tiny was selected under the predefined, development-only model-selection protocol, because it achieved the highest development OOF ROC-AUC among six fine-tuned CNNs.** The protocol was frozen before the locked test set was opened. The later three-seed stability analysis confirmed that it had the highest and most consistent development OOF AUC at every seed. On the locked test set, its ROC-AUC was **not statistically distinguishable** from DenseNet121's (paired difference +0.002 [−0.035, +0.045]). | `artifacts/image/PROTOCOL_FROZEN.json` (frozen 2026-09-29 18:37:24 UTC; test evaluated 18:39:47 UTC); `POST_TRAINING_VERIFICATION.md` §2 |
| 2 | ConvNeXt-Tiny achieved a **mean dev OOF ROC-AUC of 0.948 ± 0.010 across three seeds** (0.957 / 0.937 / 0.949; range 0.937–0.957). | `image_seed_stability.csv`; 12/12 runs re-verified from raw OOF files |
| 3 | Its **locked-test ROC-AUC was 0.969 [95% CI 0.924–0.997]** (n = 67, evaluated once). | `image_final_comparison.csv` |
| 4 | At the frozen dev-derived threshold (0.373), locked-test **sensitivity was 0.857** [0.708–0.967] and **specificity was 0.923** [0.833–1.000]: TP 24, FN 4, TN 36, FP 3. | `image_final_comparison.csv` |
| 5 | ConvNeXt-Tiny ranked first at every seed. Its lowest seed AUC exceeded every other model's highest. | `IMAGE_SEED_STABILITY.md` |
| 6 | Training was deterministic: re-training at the primary seed reproduced the stored OOF probabilities exactly. | `image_seed_rerun_reproducibility.csv` |
| 7 | Fine-tuned CNNs performed well above the baselines. Hand-crafted colour/texture features gave test AUC 0.566 and frozen ImageNet features 0.762. | `image_final_comparison.csv` |
| 8 | **According to the occlusion analysis, the central ocular region contained the important predictive signal.** Hiding it reduced test ROC-AUC to 0.471–0.535 (chance). Keeping only the centre preserved AUC at 0.960–0.976. | `occlusion_sanity.csv`, `OCCLUSION_SANITY_REPORT.md` |
| 9 | **Grad-CAM provided qualitative localisation evidence.** For all 24 true-positive test images, ConvNeXt-Tiny's attention peak lay inside the central eye-region proxy, and 64% of CAM mass was in that proxy (uniform: 31%). | `gradcam_region_summary.csv`, `EXPLAINABILITY_REPORT.md` |
| 10 | Model errors concentrated on images the audit had flagged as label-ambiguous: a dev error rate of 32% against 7% on unflagged images. | `flagged_image_summary.csv` |
| 11 | In the hospital data, pre-operative clinical variables carried **modest rank-order information** about the **recorded** grade labels: macro-F1 ≈ 0.43–0.47 and QWK ≈ 0.33–0.40, against baselines of 0.24–0.33 and ≈ 0. No model exceeded majority-class accuracy (0.574). | `tabular_model_comparison.csv`, `SEVERITY_EXPERIMENT_REPORT.md` |
| 12 | A valid multimodal model is **not possible** with the current data, because no image-to-patient/eye linkage exists. | `MULTIMODAL_FEASIBILITY_REPORT.md` |

**Required qualifiers whenever claims 1–4 are stated:**
- internal validation on a single, small public dataset;
- person groups inferred, not confirmed;
- labels of unknown provenance;
- **not distinguishable from DenseNet121 on the locked test set** (paired AUC difference +0.002 [−0.035, +0.045]).

---

## CLAIMS WE MUST NOT MAKE

| # | Do NOT claim | Why |
|---|---|---|
| 1 | **Clinical deployment readiness**, or screening or diagnostic readiness | Internal validation only; no external or prospective evaluation; no regulatory or clinical validation |
| 2 | **That the system diagnoses patients** | It reproduces the BR folder labels, whose reference standard is unknown. Results are "AI screening results for research", to be reviewed by an ophthalmologist. |
| 3 | **That the model determines surgery**, or that surgery is or isn't required | There are no surgery-indication labels, and the hospital data has no non-surgical controls (surgery fields record treatment received) |
| 4 | **That medicine will cure the condition**, or any treatment or cure claim | No treatment or outcome data was modeled; treatment is outside scope |
| 5 | **That an image predicts Grade 1 / 2 / 3**, or any image-based severity or extent | The image dataset has **no severity labels** |
| 6 | **That hospital Grade 1 / 2 / 3 means mild / moderate / severe** | The grading scale is undocumented (H1, H2). The grades are ordered labels only. |
| 7 | **Multimodal (image + clinical) performance** | No model was trained; no linkage exists; no pairs were fabricated |
| 8 | **That ConvNeXt-Tiny is clinically superior to DenseNet121** | The test set cannot separate them (every paired CI includes 0), and DenseNet121 had higher test sensitivity (0.964 vs 0.857) |
| 9 | **Generalisation** to other hospitals, cameras, slit-lamp images or populations not represented in the dataset | Single undocumented source; no external validation |
| 10 | That "No Pterygium" images are healthy eyes | Undocumented; some show other findings |
| 11 | That Grad-CAM or occlusion **proves** the model uses the lesion | Both are consistent with ocular-region reliance only. There are no lesion masks, and fingers and conjunctival redness overlap the region. |
| 12 | That the tabular model is a validated severity classifier, or that visual acuity *determines* grade | Associational; undocumented labels; it doesn't beat majority accuracy |
| 13 | That BR images come from unique patients, or that the person groups are confirmed | No patient IDs; the groups come from non-clinical screening |
| 14 | That model probabilities are clinical risk estimates | Calibration was measured on n = 67 only, and it depends on the prevalence in this dataset |
| 15 | That ethics approval is in place for the hospital data | Not yet confirmed (H25) |
