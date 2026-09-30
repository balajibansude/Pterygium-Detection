# Pterygium Detection — Final Research Package

**Date:** 2026-09-30.

**Status:** research experimentation complete; **internal validation only**. This is not a clinically validated system.

This folder is the entry point to the finished research. Every number here comes from saved, verified outputs in `research/results/` and `research/reports/`.

| File | Purpose |
|---|---|
| `FINAL_RESEARCH_SUMMARY.md` | The complete project summary |
| `MODEL_RESULTS_TABLE.md` | All models: dev OOF, 3-seed stability and locked test, with CIs |
| `RESEARCH_METHODOLOGY.md` | Reproducible methodology, step by step |
| `CLINICAL_LIMITATIONS_AND_VALIDATION.md` | Limitations and the validation still required |
| `ML_DL_USAGE_IN_PROJECT.md` | How machine learning and deep learning are used, and why there is no multimodal model |
| `PAPER_READY_TABLES.md` | Publication-ready tables 1–8 |
| `PAPER_FIGURE_PLAN.md` | Paper figures: existing paths, and those still pending |
| `RESEARCH_CLAIMS_AND_NONCLAIMS.md` | What may and may not be claimed |
| `FINAL_RESEARCH_STATUS.md` | Status and next phase |

---

## 1. What the project does

The project develops and **internally** evaluates AI methods for two things:
1. **Detecting pterygium** in external eye photographs (deep learning).
2. **Exploring** whether pre-operative clinical variables relate to a hospital's **recorded** pterygium grade labels (machine learning).

A minimal demonstration app (`demo_app/`) runs the final image model on an uploaded photograph and shows an AI screening result, a Grad-CAM attention map and a printable report. It gives **no** severity, surgery or treatment output.

## 2. Dataset

- **BR-Pterygium** (Roboflow, CC BY 4.0): 338 unique images, 138 *Pterygium* / 200 *No Pterygium*.
  - Folder labels only: no patient IDs, no severity, no laterality.
  - It contains 61 **suspected** same-person pairs, which are unconfirmed.
  - 22 labels are ambiguous.
- **HVD hospital clinical sheet:** 259 records with an MRD, and 295 graded eye rows (217 patients).
  - Recorded grades `1`, `1-2`, `2`, `2-3`, `3`, `4` on an **undocumented** scale.
  - It is a surgical cohort only, with no images.
- **Not available locally:** SLID, and hospital images.

Details are in `FINAL_RESEARCH_SUMMARY.md` §2–§4 and `research/reports/MASTER_DATA_AUDIT_REPORT.md`.

## 3. Research methodology (short)

- **Split:** person-grouped. A locked test set of 67 images (28 P / 39 N) and a dev set of 271 images in 5 `StratifiedGroupKFold` folds.
- **Models:** 6 ImageNet-pretrained CNNs fine-tuned with one identical recipe, plus 3 baselines.
- **Selection:** by **dev out-of-fold ROC-AUC only**; the threshold is Youden J on dev OOF. The protocol was frozen before the test set was opened, and the test set was evaluated **once**.
- **Follow-up analyses:** 3-seed stability (12 runs), Grad-CAM, occlusion sanity test and flagged-image error analysis, all on frozen models.
- **Tabular:** MRD-grouped repeated CV, with fixed hyperparameters.

The full description is in `RESEARCH_METHODOLOGY.md`.

## 4. ML component

- **Models:** logistic regression, **proportional-odds ordinal** logistic regression, random forest, **LightGBM** and RBF-SVM, plus majority and random baselines.
- **Data:** pre-operative structured variables: age, sex, UCVA/BCVA logMAR, near VA, sphere, cylinder, lens status, complaint duration.
- **Protocol:** preprocessing inside the pipeline, fitted per training fold; 5-fold CV **grouped by patient (MRD)** × 5 seeds.
- **Metrics:** macro-F1 (primary), QWK and balanced accuracy.
- **Purpose:** to explore associations with the **recorded** grade labels. See `ML_DL_USAGE_IN_PROJECT.md` Part B.

## 5. DL component

- **Architectures:** transfer learning from **ImageNet** weights with end-to-end fine-tuning of **ResNet18, ResNet50, DenseNet121, EfficientNet-B0, MobileNetV3-Large and ConvNeXt-Tiny**.
- **Preprocessing:** RGB → 256 → 224 → ImageNet normalisation.
- **Augmentation:** mild, with no hue change.
- **Loss:** class-weighted cross-entropy with early stopping.
- **Final model per architecture:** a 5-fold checkpoint ensemble.
- **Analyses:** Grad-CAM and occlusion. See `ML_DL_USAGE_IN_PROJECT.md` Part A.

## 6. Final selected model

**ConvNeXt-Tiny** was selected under the predefined development-only model-selection protocol, because it achieved the highest development OOF ROC-AUC; the test set was not consulted. The three-seed stability analysis confirmed that it had the highest and most consistent development OOF AUC across all three seeds (0.948 ± 0.010). On the locked test set it was not statistically distinguishable from DenseNet121 (§7).

| Item | Value |
|---|---|
| Checkpoints | `artifacts/image/convnext_tiny/fold0.pt` … `fold4.pt` (git-ignored; never committed) |
| Inference | Mean softmax P(Pterygium) of the 5 fold models, fp32 |
| Threshold | **0.37327594**: Youden J on dev OOF, from `artifacts/image/PROTOCOL_FROZEN.json` |
| Protocol frozen | 2026-09-29 18:37:24 UTC; config SHA-256 `d14713a5…`, manifest SHA-256 `8159deb5…` |

## 7. Results (verified)

| | ConvNeXt-Tiny | DenseNet121 (comparator) |
|---|---|---|
| Dev OOF ROC-AUC, 3 seeds (mean ± SD) | **0.948 ± 0.010** (0.957 / 0.937 / 0.949) | 0.904 ± 0.010 |
| Locked-test ROC-AUC [95% CI] | **0.969 [0.924, 0.997]** | 0.967 [0.915, 0.999] |
| Locked-test sensitivity [95% CI] | 0.857 [0.708, 0.967] | 0.964 [0.885, 1.000] |
| Locked-test specificity [95% CI] | 0.923 [0.833, 1.000] | 0.795 [0.650, 0.929] |

- The paired test AUC difference is +0.002 [−0.035, +0.045]. The two models are **not distinguishable** on the test set.
- All models and the baselines are listed in `MODEL_RESULTS_TABLE.md`.

## 8. Explainability

- **Grad-CAM:** for ConvNeXt-Tiny, the attention peak lay in the central eye-region proxy for 24/24 true-positive test images.
- **Occlusion:** hiding the central ocular region drops test AUC to chance (0.47–0.54). Keeping only the centre preserves it (0.96–0.98).
- **Interpretation:** both are **consistent with** reliance on the ocular region. Neither proves the model uses the lesion.

See `research/reports/EXPLAINABILITY_REPORT.md` and `OCCLUSION_SANITY_REPORT.md`.

## 9. Clinical severity experiment

- **Scope:** exploratory, on the recorded grades `"1"` < `"2"` < `"3"` (277 eyes / 207 patients). They are **never** called mild / moderate / severe.
- **Result:** the learned models reach macro-F1 ≈ 0.43–0.47 and QWK ≈ 0.33–0.40, against baselines of 0.24–0.33 and ≈ 0. **None beats majority-class accuracy (0.574).**
- **No final tabular model was fitted or saved,** because the experiment produced cross-validated estimates only. Deploying one would require a new, separately validated fit. The demo app therefore **documents** this component and **does not** offer a live clinical-severity prediction.

## 10. Current limitations

- **Data:** a single small, undocumented image source; a 67-image test set; unconfirmed person groups; BR labels of unknown provenance, including 22 ambiguous ones.
- **Hospital data:** undocumented grades; a surgical cohort only; no image-to-patient linkage (so no multimodal model).
- **Validity:** no external validation; confounders include lid retraction, blur and scale.
- **Ethics** for the hospital data is not confirmed.

See `CLINICAL_LIMITATIONS_AND_VALIDATION.md`.

## 11. Frontend demonstration (`demo_app/`)

A single analysis page runs this pipeline:

```
upload ─► image quality check ─► preprocessing ─► ConvNeXt-Tiny (5-fold ensemble) ─► Pterygium / No Pterygium
       ─► probability + Grad-CAM attention map ─► printable report
```

| File | Role |
|---|---|
| `demo_app/backend/inference.py` | Loads the frozen model. It **imports** `preload`, `eval_transform`, `build_model`, `gradcam_layer` and `cam_for` from `research/modeling`, so there is no re-implementation. Before loading, it asserts that the config SHA-256 matches the frozen protocol and that the protocol selected ConvNeXt-Tiny. |
| `demo_app/backend/quality.py` | Heuristic quality checks: decodability, resolution, aspect ratio, EXIF orientation, colour, and the audit's blur/brightness/contrast metrics against the dev-image distribution. Advisory only; it never alters the model input. |
| `demo_app/backend/quality_reference.json` | Dev-split percentiles of those metrics, from `build_quality_reference.py`. Aggregate numbers only; the locked test set was not used. |
| `demo_app/backend/server.py` | Standard-library HTTP server bound to 127.0.0.1. `GET /api/info` returns model details and headline numbers, **read from the result CSVs**. `POST /api/analyze` takes the raw image bytes. |
| `demo_app/backend/verify_parity.py` | Pipeline-equivalence check against the stored one-time test predictions (below) |
| `demo_app/frontend/` | `index.html`, `styles.css`, `app.js`: one page, no external dependencies |

**Page sections:**
- **Header:** the research disclaimer.
- **Upload:** drag-and-drop, choose, preview, remove.
- **Progress:** 5 steps, with the server's timings.
- **Result card:** probability bar with the threshold marker, classification, agreement of the 5 fold models, and a note when the probability is within 0.10 of the threshold (a display convention, not validated).
- **Images:** the uploaded image, the model input and the **"Model attention visualization"** (Grad-CAM).
- **Quality details.**
- **Clinical interpretation:** "AI screening result", plus the ophthalmologist-review statement.
- **Severity / extent:** "Image-based severity assessment: Not validated in the current dataset", with the exploratory clinical model shown as documentation only.
- **Treatment decision support:** "Treatment cannot be determined from this image alone", the factors an ophthalmologist considers, and "Recommended next step: Clinical evaluation by an ophthalmologist".
- **Detailed report:** printable, and can be saved as a PDF from the browser.
- **How AI is used.**

**Privacy:**
- Uploads are processed **in memory only**. Nothing is written to disk, and request logging is disabled.
- The browser **does not send the file name**, and the page never displays it.
- The image ID is `sha256[:12]` of the file bytes.
- The server listens on localhost only. There are no API keys, secrets or external services.

**Parity check** (`verify_parity.py`, run 2026-09-30 on CUDA):
- **Scope:** it re-scores the 67 stored locked-test images through the demo path and compares the results with the stored one-time predictions. No metric is computed, nothing is tuned, and the test lock is untouched.
- **Probabilities:** max |Δ probability| = **1.3e-5** (mean 2.0e-6), which comes from CSV rounding and single-image vs batch inference.
- **Decisions:** the threshold decision is **identical for 67/67** images.
- **Inputs:** an upload (bytes) and a file path give **bit-identical** model inputs.
- **Grad-CAM:** the demo's maps, computed on the same 256 → 224 input as the prediction, correlate with the research maps, computed on images preloaded directly at 224, with median Pearson r = **0.988** (minimum 0.909).

## 12. How to run the application

**Requirements:**
- The research venv `.venv`; see `research/modeling/README.md`. No extra packages are needed.
- The five ConvNeXt-Tiny fold checkpoints in `artifacts/image/convnext_tiny/`. They are local artifacts and are not in git.
- `artifacts/image/PROTOCOL_FROZEN.json`.
- A CUDA GPU is used if present; otherwise inference runs on the CPU (slower).
- `build_model` constructs the torchvision ImageNet architecture first. Its pretrained weights are cached in `~/.cache/torch/hub/checkpoints/`, or downloaded once, before being overwritten by the fold checkpoint.

```bash
cd "/home/balaji/Desktop/Pterygium Detection"
.venv/bin/python demo_app/backend/server.py            # add --port 8080 to change the port
# open http://127.0.0.1:8000
```

**Optional checks:**

```bash
.venv/bin/python demo_app/backend/verify_parity.py            # demo path vs stored test predictions
.venv/bin/python demo_app/backend/build_quality_reference.py  # rebuild quality_reference.json (dev split only)
```

The installed FastAPI package is incompatible with the pydantic version in this Python environment. The server therefore uses only the standard library (`http.server`); the environment was not modified.

## 13. Research-validated vs exploratory

| Component | Standing |
|---|---|
| ConvNeXt-Tiny Pterygium / No-Pterygium detection on BR-Pterygium | **Internally validated.** Person-grouped CV, frozen protocol and a one-time locked test. **Not** clinically or externally validated. |
| Model selection (ConvNeXt-Tiny) | Predefined, development-only; stable across 3 seeds |
| Decision threshold 0.373 | Fixed on dev OOF; never tuned on test data or on uploads |
| Grad-CAM attention maps | Qualitative interpretability aid only |
| Occlusion findings | Sanity-level robustness evidence |
| Image quality checks in the demo | Heuristic; not validated |
| "Close to threshold" note in the demo | Display convention; not validated |
| Hospital recorded-grade models | **Exploratory and associational**; not deployed |
| Image-based severity | **Not possible:** no labels |
| Surgery or treatment recommendation | **Not supported** by any data or model |
| Multimodal image + clinical model | **Not possible:** no linkage; not trained |

## 14. Future work

1. **Clinical validation:** ophthalmologist review of the ambiguous BR labels; two-reviewer confirmation of the person groups; documentation of the hospital grading scale; ethics confirmation.
2. **Independent evaluation:** hospital anterior-segment photographs keyed by MRD + eye, or SLID with a confirmed licence. On that data, a single evaluation of the **frozen** ConvNeXt-Tiny, with DenseNet121 as the pre-declared comparator.
3. **Multimodal model:** only with linked image + clinical data from the same visit, following the design in `research/reports/MULTIMODAL_FEASIBILITY_REPORT.md`, split by patient.
4. **Explainability:** ophthalmologist-drawn lesion regions, so that Grad-CAM overlap can be quantified.
5. **Paper figures:** produce the pending figures from saved results (`PAPER_FIGURE_PLAN.md`).
6. **Re-running the pipeline:** if validation changes labels or groups, re-run it as a **new, versioned** experiment. Never overwrite the current one, and never reuse the current locked test set for selection.
