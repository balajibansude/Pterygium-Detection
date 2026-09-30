# Final Research Status

**Date:** 2026-09-30.

| Area | Status |
|---|---|
| Dataset audit (BR + HVD) | ✅ Complete (`MASTER_DATA_AUDIT_REPORT.md`, `TRAINING_DATA_READINESS_REPORT.md`) |
| Target definition | ✅ Complete (`TARGET_DEFINITION_REPORT.md`) |
| Person-grouped split and locked test set | ✅ Complete; manifest SHA-256 `8159deb5…` verified unchanged |
| Image model training (6 CNNs + 3 baselines, 5-fold CV) | ✅ Complete |
| Protocol freeze | ✅ 2026-09-29 18:37:24 UTC |
| Locked-test evaluation | ✅ Done **once**, 2026-09-29 18:39:47 UTC; the lock is in place |
| Seed stability (4 models × 3 seeds) | ✅ **12/12 runs complete**, re-verified from raw OOF files |
| Post-training verification | ✅ Complete (`POST_TRAINING_VERIFICATION.md`) |
| Grad-CAM explainability | ✅ Complete (`EXPLAINABILITY_REPORT.md`) |
| Occlusion sanity test | ✅ Complete (`OCCLUSION_SANITY_REPORT.md`) |
| Flagged-image error analysis | ✅ Complete (`FLAGGED_IMAGE_ANALYSIS.md`) |
| Hospital recorded-grade experiment | ✅ Complete, exploratory (`SEVERITY_EXPERIMENT_REPORT.md`) |
| Multimodal feasibility | ✅ Assessed: **not feasible** with the current data (`MULTIMODAL_FEASIBILITY_REPORT.md`) |
| **Final model selection** | ✅ **ConvNeXt-Tiny**: predefined development-only protocol (highest dev OOF AUC; highest and most consistent across 3 seeds); 5-fold ensemble; threshold 0.37327594. Not statistically distinguishable from DenseNet121 on the locked test set (AUC difference +0.002 [−0.035, +0.045]). |
| **Final research artifacts** | ✅ Complete (`research/final/`) |
| Minimal demonstration frontend | ✅ Built (`demo_app/`; see `README.md` §11–§12) |
| Clinical validation | ❌ **Not started.** It depends on the external items below. |

## Experiments complete

All planned experiments are complete. **No further training experiment is scientifically justified**:
- the development ranking is stable across seeds;
- the locked test set cannot resolve the remaining differences, and it has already been used once;
- further tuning on 271 images would fit noise.

The limiting factors are labels, grouping and independent data.

## Remaining clinical validation requirements (outside the codebase)

Details and question IDs are in `CLINICAL_AND_LABEL_VALIDATION_CHECKLIST.md` §4 and `CLINICAL_LIMITATIONS_AND_VALIDATION.md`.

1. **Ethics:** approval, consent or waiver, and data-use terms for the HVD hospital data (H25–H27).
2. **BR labels:** ophthalmologist review of the 22 label-ambiguous images, and a definition of the "No Pterygium" class (B3).
3. **BR person groups:** two-reviewer confirmation of the 61 suspected same-person pairs.
4. **Hospital grading scale:** definition, grader, protocol, and the handling of intermediate grades and grade 4 (H1–H7).
5. **BR provenance:** labeller, reference standard, licence and consent, and attribution (B4–B7, B12, B13).
6. **Independent evaluation data:** hospital photographs keyed by MRD + eye, or SLID with a confirmed licence. On it, evaluate the **frozen** ConvNeXt-Tiny once, with DenseNet121 as the pre-declared comparator.
7. **Re-running the pipeline:** only if items 2–3 change labels or groups materially, and then as a new versioned experiment. The current results must not be overwritten.

## Next phase

A **minimal research-demonstration frontend**: one analysis page that runs the frozen ConvNeXt-Tiny with the exact evaluation preprocessing and threshold, shows a Grad-CAM attention map, and produces a printable report with explicit research and validation disclaimers. **It makes no severity, surgery or treatment output.** It is implemented in `demo_app/` and documented in `research/final/README.md`.
