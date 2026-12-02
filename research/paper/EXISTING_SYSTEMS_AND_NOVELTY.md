# Existing Systems and Novelty Assessment

**Date:** 2026-10-03. Stage 1 draft for review by the project guide.

**Basis:**
- **Search and coverage:** `LITERATURE_SEARCH_PROTOCOL.md` describes the search and its coverage limits.
- **Per-paper evidence:** `LITERATURE_MATRIX.csv`.
- **Full-text summaries of the local PDFs:** `working_notes/papers_summary.md`.
- **Our own results:** `research/final/` only. No new experiments were run for this document.

**Evidence labels used throughout:**

| Label | Meaning |
|---|---|
| **[Article]** | Stated in the cited paper, in a part we accessed |
| **[Access: FT/ABS]** | We read the full text / the abstract only |
| **[Interp]** | Our interpretation |
| **[Open]** | An unresolved question |

**Citation years:** papers are cited by issue year, which can differ from the online-first year in Crossref (e.g. Fang 2022 = online 2021; Liu 2024 = online 2023).

**Scope of every novelty statement:** novelty statements are **relative to the searched sources** (PubMed, Europe PMC, Crossref, web search; 2015 to 3 October 2026). They are **not** claims of global novelty.

---

## 1. Taxonomy: what goes into the model

Studies are classified by what their methods say **enters the trained model**. A demographic table is not a model input.

| Code | Category | Rows in matrix (primary category)* | Representative studies (DOI) |
|---|---|---:|---|
| **C1** | Image-only **detection** | 31 | Fang 2022, *BJO* (10.1136/bjophthalmol-2021-318866) [FT]; Casagrande 2025, *Arq Bras Oftalmol* (10.5935/0004-2749.2025-0053) [FT]; Sakata 2026, *AJO* (10.1016/j.ajo.2026.02.033) [ABS]; Zamani 2020, *IEEE Access* (10.1109/ACCESS.2020.3030787) [ABS]; Moreno-Lozano 2024, *Diagnostics* (10.3390/diagnostics14182026) [FT] |
| **C2** | Image-based **grading or extent** | 16 | Xu 2021, *Front Psychol* (10.3389/fpsyg.2021.759229) [FT, local r3]; Hung 2022, *Diagnostics* (10.3390/diagnostics12040888) [FT, local r4]; Gan 2022, *Front Neurosci* (10.3389/fnins.2022.1084118) [FT]; Liu 2024, *BJO* (10.1136/bjo-2022-322552) [FT] |
| **C3** | **Segmentation and geometric measurement** | 12 | Ji 2025, *Front Med* (10.3389/fmed.2025.1507226) [FT, local r1=r5]; Wan 2022, *Front Med* (10.3389/fmed.2022.819971) [FT]; Abdani 2021, *Diagnostics* (10.3390/diagnostics11061104); Zhu 2022, *J Healthc Eng* (10.1155/2022/3942110); Tian 2026, *Int Ophthalmol* (10.1007/s10792-026-04243-z) [ABS] |
| **C4** | **Clinical-tabular** models | 13 | Jais 2021, *Sci World J* (10.1155/2021/6211006): SVM on lesion attributes → change in visual acuity, n = 93. Recurrence logistic-regression studies (Chen 2025, Kocamış 2026, Zhu 2026, Pardo-Bayona 2026). Astigmatism regressions (Han 2016, Tang 2020, Pujol 2014). Details are in the matrix. |
| **C5** | Clinical data **recorded**, but the model is **image-only** | 1 coded as primary (many C1/C2 studies also report demographics without using them) | e.g. Casagrande 2025: age and sex analysed separately with logistic regression, not as model inputs [FT] |
| **C6** | **Image + structured data in one trained model** | **1** | **Hung 2022**: a recurrence multilayer perceptron (MLP) (§3) |
| **C7** | Wider multimodal ophthalmology | 23 (illustrative, not exhaustive) | Hartmann 2024, *TVST* (10.1167/tvst.13.5.7), keratoconus; Prajna 2025, *Ophthalmol Sci* (10.1016/j.xops.2024.100665), keratitis; Wang MT 2024, *Sci Rep* (10.1038/s41598-024-66608-7), corneal ulcer |
| **C8** | Decision support with human review | 4 | e.g. Wu 2019, *BJO*; Lin 2019 randomised trial, *EClinicalMedicine* [metadata/ABS] |

\* Counts from `LITERATURE_MATRIX.csv`: 130 rows in total, also including 13 reviews, 12 reporting guidelines and 4 dataset/other rows. Each paper is counted once, under its primary category; secondary categories are in the `notes` column.

**Access levels across the matrix:** 31 read in full text, 45 abstract only, 54 metadata or snippet only.

**Other image-related items:**
- **Multi-disease models with a pterygium class** (about 10), e.g. Liu 2026, *BMC Med* (10.1186/s12916-026-04905-w), a smartphone model with real-world external validation [ABS].
- **Zero-shot evaluation of multimodal large language models** (LLMs) given photographs and structured data: Liu Z 2026, *Am J Pathol* (10.1016/j.ajpath.2026.04.004) [ABS; full text blocked]. No pterygium model is trained, so this is **not C6**.

## 2. Comparison of key existing systems with our work

All metrics below come from the **primary paper**, not from reviews.

| Study | Input to model | Task | Data (acquisition) | Patient-level split | External validation | Headline result [Article] | Explainability |
|---|---|---|---|---|---|---|---|
| **Fang 2022** [FT] | Image | Any / referable pterygium | About 10,000 images. SEED population cohort (Topcon DC-1 slit lamp) plus 2 external sets (slit lamp; hand-held camera). Singapore. | **Yes** ("no overlap of data of the same individual") | **Yes**, 2 sets | Any pterygium: internal AUC 99.5% (99.0–99.9); external AUC 99.1% and 99.7%. Precision low at 2.5–2.8% prevalence. | Saliency maps |
| **Liu 2024** [FT] | Image (slit lamp + smartphone "fusion" training) | Detection → segmentation → grading I–III | 20,987 slit-lamp + 1,094 smartphone images. China. | Not stated (image-level 70/30) | No | Grading AUC 0.9295; smartphone detection mAcc 95.24% | NR |
| **Hung 2022** [FT] | Image (grading); **image-derived grade + clinical variables (recurrence)** | Presence, grade 1–3, recurrence | 237 eyes / 134 patients, slit lamp. Taiwan. | NR (grading); by case (recurrence) | No | Recurrence test set: 25 patients, 3 recurrences; sensitivity 66.67% (95% CI 9.43–99.16), specificity 81.82% | Heatmaps |
| **Xu 2021** [FT] | Image | Normal / observation / surgery | 1,220 eyes, slit lamp. Nanjing. | One eye per patient | No | 3-class accuracy reported (see matrix) | NR |
| **Gan 2022** [FT] | Image (CNN-feature ensemble + LASSO + MLP) | Surgery vs non-surgery | 172 images, one slit-lamp device. China. | **Yes** | No | Test AUC 0.980, accuracy 94.12% (n = 34) | **Grad-CAM** |
| **Ji 2025** [FT] | Image | Segmentation + geometric grade | 434 slit-lamp images. Harbin. | NR | No | Grade agreement κ 0.89 | NR |
| **Moreno-Lozano 2024** [FT] | Image | 3-class severity; **5 CNN architectures compared** | 540 images (480 slit lamp, 60 mobile), partly pooled from earlier datasets. Peru. | NR (70/15/15 split) | No | Best SE-ResNeXt50: accuracy 92%, recall 92% | NR |
| **Casagrande 2025** [FT] | Image (MobileNet-V2, Gobvision AI) | Pterygium detection, field setting | Smartphone photos taken by nursing technicians. Brazilian Amazon. | **Yes**; prospective test patients | Prospective, same region | AUC 0.91 (see matrix for CI) | NR |
| **Sakata 2026** [ABS] | Image (YOLOv5) | Multi-condition detection incl. pterygium | 299 external images | NR (abstract) | **Yes** | Pterygium AUC 0.984 | NR |
| **Tiong 2025** meta-analysis [FT, local r9] | — | 20 studies pooled | 45,913 images, ≥4,460 patients | — | — | Detection: sensitivity 98.1% (96.4–99.1), specificity 99.1% (98.0–99.6), 14 studies. Grading: 91.2% / 92.9%, 8 studies. | — |
| **This project** | **Image only** (BR-Pterygium); **tabular only, separately** (hospital) | Presence vs "No Pterygium" label; separate exploratory analysis of recorded grade | 338 close-up eye photographs (Roboflow; not confirmed slit lamp); 277 eyes / 207 patients (tabular) | **Yes**, by *suspected* person (unconfirmed); grouped by medical record number (MRD) for tabular | **No** | ConvNeXt-Tiny locked-test AUC 0.969 [0.924, 0.997]; not distinguishable from DenseNet121 | Grad-CAM + occlusion sanity test |

[Interp]
- **Our AUC is not better than published results.** Our test set is far smaller and our CIs far wider. Performance is therefore **not** a contribution, and no superiority claim can be made: there is no head-to-head comparison on shared data.
- **Most published studies use slit-lamp images from known clinics.** BR-Pterygium has undocumented provenance and acquisition. That is a limitation, and also the motivation for our dataset audit.

## 3. Is there an image + structured-clinical system? (Question Q2)

**Answer:** a trained model that combines anterior-segment or eye **images** with **structured clinical parameters** to predict pterygium **presence, extent or severity** was **not identified in the searched sources**.

| Candidate | What it actually does | Classification |
|---|---|---|
| **Hung 2022** [FT] | [Article, p.3] "Demographic data, such as age, gender, laterality, grading, type of operation, and area of pterygium in clock hours were included as clinical parameters to predict recurrence after pterygium excision". These go to an MLP, together with the deep-learning grading output. | **C6, but for postoperative recurrence**, not presence or severity. [Open] It is unclear whether the grade input is the model's output or the clinician's grade. The test set is tiny (3 recurrences) and there is no image-only comparator. |
| Han 2016, *Cornea* (10.1097/ICO.0000000000000853) [ABS] | Image-derived measurements (length, width, area, vascularity index) analysed with univariate and multivariate statistics for recurrence | Statistical association, not a trained fusion model. Borderline C4. |
| Amulya 2026 (conference) [ABS] | Claims recurrence forecasting on a cohort of apparently the same size as Hung's; inputs NR | [Open] Inputs unknown |
| Jais 2021 [FT] | SVM on lesion attributes (redness, thickness, length, area, dry weight; grade in some descriptions) predicting visual-acuity gain | C4. r10 calls it "multimodal clinical data", but no image enters the model. |
| Liu 2024 *BJO* "fusion training model" [FT] | Training mixes slit-lamp and smartphone **images** | Multi-source images, **not** clinical fusion |
| Liu Z 2026 *Am J Pathol* [ABS] | General multimodal LLMs, prompted without training, with photographs and "structured clinical data" (259 cases). Pterygium sensitivity 0–57.7%. | Not a trained pterygium model. [Open] Fields not verified (full text blocked). |

**Closest analogues outside pterygium (C7):**

| Study | Design | Result | What it means for us [Interp] |
|---|---|---|---|
| **Hartmann 2024, *TVST*** (keratoconus progression) | Images + tabular data | Accuracy: images 0.77, tabular 0.82, fused 0.83 | Fusion **gains can be small** |
| **Prajna 2025, *Ophthalmol Sci*** (keratitis) | Image and clinical feature vectors concatenated | Fused model **did not beat** image-only | Fusion gains can be **absent** |
| **Wang MT 2024, *Sci Rep*** (corneal ulcer) | Image-derived measurements + gender, age, visual acuity, ulcer type → gradient boosting | — | Closest anterior-segment analogue |

**Overall:** any future multimodal pterygium study must pre-specify image-only and clinical-only comparators on the same patients. It must not assume that fusion helps.

**Coverage caveat:** many C1/C2 papers were read as abstracts only, and IEEE, Springer and Chinese-language sources were not searched natively. A model that uses clinical inputs mentioned only in a methods section we could not access could have been missed.

## 4. What is NOT novel about our work

Each point is **established in the literature**:

1. **CNN-based detection of pterygium** from eye photographs: about 30 studies, including smartphone and hand-held images (Fang 2022; Liu 2024; Casagrande 2025).
2. **Comparing several CNN architectures** for pterygium: Moreno-Lozano 2024 compared 5 CNNs for 3-class severity, and several C1 studies compare backbones.
3. **ImageNet transfer learning and fine-tuning.** This is standard in nearly every included study.
4. **Grad-CAM or saliency maps:** Fang 2022 (saliency), Gan 2022 (Grad-CAM) and at least 3 others.
5. **High discrimination.** Pooled detection sensitivity and specificity are about 98–99% (Tiong 2025). Our 0.969 AUC on 67 images is in line with, not better than, published results.
6. **Image + clinical fusion for pterygium:** we have **none**, so we cannot claim it. Hung 2022 already reports a (weak) recurrence fusion model.
7. **A demonstration app.** Mobile and platform deployments exist (Casagrande 2025; Liu 2024; Liu 2026).

## 5. What may be defensibly new, or at least uncommon

Each of the following is **[Interp]**, scoped to the searched sources, and **to be confirmed by the guide**.

| # | Candidate contribution | Evidence that it is uncommon | Strength |
|---|---|---|---|
| N1 | **A pre-specified, frozen evaluation protocol.** Selection on development data only, a Youden threshold fixed before testing, protocol and manifest SHA-256 values recorded, and **one** time-stamped locked-test evaluation. | Tiong 2025 (QUADAS-2) rated **all 20** included studies at high risk of bias in the index-test domain, largely because thresholds were not pre-specified [Article, local r9]. Our protocol targets exactly that criticism. | **Strong.** This is the core methodological contribution. |
| N2 | **A leakage audit of a public pterygium dataset:** <ul><li>a filename prefix perfectly confounded with the label (138/138 vs 0/200);</li><li>61 suspected same-person pairs crossing Roboflow's own splits;</li><li>Roboflow splits that cannot be used (2 Pterygium images in `valid`);</li><li>22 ambiguous labels;</li><li>a source-confounding audit (`working_notes/BR_DATASET_SOURCE_CONFOUNDING_AUDIT.md`).</li></ul> | In the accessed texts, a patient-level split is stated explicitly in only 3 of about 40 pterygium-specific primary studies (Fang 2022, Gan 2022, Casagrande 2025). Xu 2021 used one eye per patient, and one multi-disease cataract model (Cui 2025) also states a patient-level split [notes]. Dataset-artifact problems in public pterygium benchmarks are documented (r7; the Mendeley Bangladesh dataset). We found no published audit of BR-Pterygium; no paper names the dataset. | **Strong** as a reproducibility and data-quality contribution |
| N3 | **Variance and stability reporting:** 3-seed stability (12 runs), paired group-bootstrap differences, a deterministic re-run, and the explicit finding that **the test set cannot separate the top two models** | Seed variance and paired model comparisons were not seen in the pterygium texts we accessed. [Open] Many papers were abstract-only. | Moderate |
| N4 | **A falsification-style check of what the model relies on:** occlusion, where hiding the centre drops AUC to chance, alongside Grad-CAM; plus errors concentrated on ambiguous labels (32% vs 7%) | Explainability in this literature is mostly qualitative heat maps. No occlusion or quantitative region analysis was seen in the accessed texts. | Moderate. It must be framed as non-causal. |
| N5 | **Honest exploratory evidence** that pre-operative structured variables carry only **modest** rank-order information about **undocumented** recorded grades: no model beats the majority class on accuracy, with grouped repeated cross-validation | We found no model predicting a recorded pterygium grade from pre-operative visual acuity, refraction or lens status. The closest is Jais 2021, which goes the other way (lesion → visual acuity). | **Weak.** The grades are undocumented, it is a surgical cohort only, and ethics approval is unconfirmed. Best as a secondary or separate analysis. |
| N6 | **A clear specification of what a valid multimodal study would require:** linkage, same visit, a patient-level split, pre-specified comparators | Builds on Hung 2022, Hartmann 2024 and Prajna 2025 | Discussion-level only. **Not** an experimental contribution. |

**Novelty statement for the manuscript** (draft; guide approval required):

> "Within the sources we searched, published pterygium AI studies seldom report patient-level separation, pre-specified operating thresholds or run-to-run variance, and we found no published audit of the public BR-Pterygium dataset. We contribute a leakage-aware, pre-specified and reproducible evaluation of six CNNs on this dataset, with a one-time locked internal test, seed-stability and occlusion analyses, and a transparent account of the dataset's limitations. We make no claim of superior accuracy or of multimodal modelling."

## 6. Separating evidence from interpretation

| Type | Statements |
|---|---|
| **Established findings** (primary papers) | <ul><li>Deep-learning detection of pterygium on slit-lamp images reaches very high internal and external discrimination in large, well-characterised cohorts (Fang 2022).</li><li>Smartphone and hand-held detection is feasible (Fang 2022; Liu 2024; Casagrande 2025).</li><li>Segmentation-based measurement of corneal encroachment is feasible (Ji 2025; Wan 2022; Liu 2024).</li></ul> |
| **Authors' claims needing caution** | <ul><li>Very high accuracies from small, image-level random splits (e.g. Liu 2024's split is not stated as patient-level).</li><li>Hung 2022's recurrence model: 3 recurrences in the test set.</li><li>Tiong 2025's "no external validation" statement, which conflicts with Fang 2022.</li></ul> |
| **Our interpretation** | <ul><li>The field's main weaknesses are methodological: leakage, thresholds, provenance and external validation. Accuracy is not the gap.</li><li>A rigor-focused paper on a small public dataset is defensible if it is framed honestly.</li></ul> |
| **Unresolved** | See §7 |

## 7. Unresolved questions

1. **BR-Pterygium provenance.** The uploader is `mauro-gobira` [VERIFIED from the local Roboflow README], and Mauro Gobira co-authored Casagrande 2025. The numbers don't match: that paper reports 170 training and 124 test images, against our 338. Is BR-Pterygium derived from that study? Who labelled it, with what device, and with what consent? → Contact the curator (guide approval needed).
2. **"Brazil Pterygium" overlap.** An older Brazilian database (Mesquita, ICASSP 2012, 10.1109/icassp.2012.6287988; 308×231 px) was reused by the Malaysian group, whose data then fed other sets. Is it related to BR-Pterygium? The resolution difference suggests not. Unconfirmed.
3. **Hung 2022's grade input.** Was the recurrence MLP fed the deep-learning grade or the clinician's grade? This matters for how the paper is described.
4. **Abstract-only C1/C2 papers** (IEEE, Springer, 2025–2026 conference papers): could any use clinical inputs? Full text is needed before submission.
5. **Sakata 2026 and Liu 2026:** confirm the external-validation details and the pterygium-specific metrics from the full text.
6. **Whether any journal requires a systematic search.** If reviewers expect a formal systematic review, the related-work section should keep calling the search a "structured search".
7. **Ethics approval for the hospital data.** This determines whether N5 can be published at all.

## 8. Implications for the paper framing (input to Stage 2; not decided here)

- The literature supports a **methodology and reproducibility framing** (framing A) built on N1–N4, with N5 as a clearly separate secondary analysis or a separate short report.
- A **multimodal framing (C) is not supported**: no linkage exists and no fusion model was trained.
- The **two-track framing (B)** is coherent only if the two analyses are presented as independent, on different populations and tasks, and only if ethics approval for the hospital data is confirmed.
