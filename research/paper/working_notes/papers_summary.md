# Structured summaries of Research Papers r1–r10

Source folder: `/home/balaji/Desktop/Pterygium Detection/Research Papers/`
How the text was read: `pdftotext -layout` (plus plain `pdftotext` for reading order). I read every page of r1–r9. For r10 (46 pages) I read the body text (pp.1–11), the whole pterygium section (pp.6–7) and Table 3 "Pterygium" (pp.30–32) closely; I skimmed the other tables (keratoconus, keratitis, dry eye, FECD, miscellaneous, transplant) and the reference pages.
Page numbers ("p.X") are **PDF page indices**. For journal pages I give the printed page number in brackets where it helps.

**Labels:** "**Direct (p.X)**" means the information is stated in the article. "**Our interpretation**" means it is my reading or inference. "Not reported" means the article doesn't give it.

---

## 0. File inventory and duplicate check

| File | MD5 | Paper |
|---|---|---|
| r1.pdf | 3d6edd3d488584b2750647c43ee2ade3 | Ji et al. 2025, Front Med (semantic segmentation grading) |
| **r5.pdf** | **3d6edd3d488584b2750647c43ee2ade3** | **Byte-identical duplicate of r1.** I read it once and summarise it under r1. |
| r2.pdf | 52517437… | Fang et al. 2022, BJO |
| r3.pdf | 58503377… | Xu et al. 2021, Front Psychol |
| r4.pdf | 4482ed7f… | Hung et al. 2022, Diagnostics |
| r6.pdf | e6d0f253… | Shao et al. 2023, IJO guideline |
| r7.pdf | 4f470705… | Abdani et al. 2022, Diagnostics review |
| r8.pdf | 171cdc3e… | Chen et al. 2023, IJO review |
| r9.pdf | 0426bdf4… | Tiong et al. 2025, Comput Biol Med systematic review + meta-analysis |
| r10.pdf | 9fbcee14… | Nguyen et al. 2024, Cont Lens Anterior Eye narrative review (author manuscript) |

Our project, for reference: ConvNeXt-Tiny (etc.) pterygium vs no-pterygium classification on 338 BR-Pterygium close-up eye photos (640×640), plus a **separate** tabular ML model on hospital clinical grades 1–3 (277 eyes / 207 patients). There is **no image–clinical linkage**.

---

## r1 (= r5) — Ji et al. 2025, semantic-segmentation grading system

- **File(s):** r1.pdf, r5.pdf (identical)
- **Title:** "A semantic segmentation-based automatic pterygium assessment and grading system"
- **Authors (as printed):** Qingbo Ji†, Wanyang Liu†, Qingfeng Ma, Lijun Qu*, Lin Zhang and Hui He (†equal first authors; *corresponding)
- **Journal / year / volume / article no.:** Frontiers in Medicine, 2025, 12:1507226 (published 13 March 2025)
- **DOI (as printed):** 10.3389/fmed.2025.1507226
- **Article type:** Original research ("TYPE Original Research", p.1)
- **Objective (Direct, p.1):** "develop an automated grading system combining deep learning and image processing techniques for precise pterygium evaluation."
- **Dataset:**
  - Direct (p.2): Ophthalmology Department, Second Affiliated Hospital of Harbin Medical University, China. "434 anterior segment images containing pterygium of varying degrees", 2,256×1,504 px, "taken with a slit-lamp microscope under diffused light mode".
  - Patients: not reported. Eyes: not reported.
  - Every image contains pterygium. There are **no normal eyes**.
  - Grading-evaluation set (Direct, p.7): "we additionally collected anterior segment images containing pterygium from 125 cases". Table 3 (p.9) gives Grade 1 = 46, Grade 2 = 65, Grade 3 = 14.
- **Clinical variables collected vs model input:**
  - Direct (p.2): any patient information was removed.
  - Model input: **image only**. No clinical variables were used.
  - The authors list this as a limitation (Direct, p.9): "The lack of utilization of patient medical history also reduces the reliability of auxiliary diagnosis."
- **Architecture classification:** image-only. Deep learning segmentation is followed by a rule-based geometric step (IRLS curve fitting).
- **Model:**
  - TransUNet (ResNetV2 + 12 Transformer layers) with a new CSAM attention module (channel + "shape" attention) in the skip connections.
  - Input resized to 512×512. Loss = 0.5·CE + 0.5·Dice. Adam, lr 1e-4, 150 epochs, RTX2080 (p.5).
  - Severity module: IRLS with Tukey weights reconstructs the cornea/pupil contours. It then computes the invaded-area ratio α = Ap/Ac and the invasion depth β (p.4), assuming a corneal diameter L of 11.5–12.5 mm (p.7).
- **Label / reference standard:**
  - Segmentation masks for pupil, cornea and pterygium: "manually annotated … under the guidance of professional physicians" (p.5).
  - Grades: "graded by experienced ophthalmologists" (p.7). The number of graders and the adjudication method are not reported.
  - Grading scheme (Direct, p.7): "Grade 1: pterygium invades the cornea ≤3 mm; Grade 2: … >3 mm but does not reach the pupil margin; Grade 3: pterygium has covered the pupil".
- **Split / patient-level separation / external validation:**
  - Direct (p.5): "randomly divided into training and testing sets at a ratio of 85:15. The training set consists of 368 images, while the testing set contains 66 images."
  - Patient-level separation: **unclear / not reported**. The split is image-level.
  - External validation: **no**. The 125-case grading set comes from the same hospital (Direct, p.9: "The system was further evaluated on additional patient images"). Whether it overlaps patients in the segmentation set is not reported.
- **Main metrics (Direct). No confidence intervals are reported anywhere.**
  - Segmentation, 66 test images (Table 1, p.7):

    | Class | IoU | Precision | Recall | Dice |
    |---|---|---|---|---|
    | Pterygium | 82.50 | 91.11 | 89.73 | 90.41 |
    | Pupil | 94.09 | 96.11 | 97.81 | 96.95 |
    | Cornea | 95.33 | 97.75 | 97.47 | 97.61 |

  - Mean IoU 90.59, average Dice 94.89 (Table 2, p.7). The abstract gives an "average Dice coefficient of 0.9489 (0.9041 specifically for pterygium class)" (p.1).
  - Grading on 125 cases at L = 11.5 mm: Accuracy 0.9360, weighted F1 0.9363, Kappa 0.8908 (Table 4, p.10).
  - Internal discrepancy: the body text on p.7 says Kappa "0.8909", while the abstract and Table 4 say 0.8908.
- **Explainability:** No saliency method. The segmentation masks and the area/depth outputs (Fig. 9) act as an inherently interpretable output. *(Our interpretation.)*
- **Limitations — authors' (Direct, pp.8–10):**
  - Single device model, single region.
  - Annotation subjectivity and inter-observer variability.
  - Assumes a 12 mm circular cornea.
  - Ignores colour and transparency (redness).
  - No patient history used.
  - Consent-based inclusion may cause selection bias.
- **Limitations — our interpretation:**
  - No normal eyes, so the system cannot be used for detection.
  - Image-level random split, and the patient count is unknown.
  - The test set is small (66 images).
  - The 125-case "clinical validation" is internal.
  - Grade 3 has only n = 14.
  - The reference diameter L was selected on the same 125 evaluation cases ("11.5 mm may be the most optimal", p.7). That is post-hoc threshold tuning on the evaluation set.
  - No CIs.
- **Relevance to our project (Our interpretation):**
  - The 3-grade definition (≤3 mm / >3 mm not reaching the pupil / covering the pupil) is a useful published anchor when we describe hospital grades 1–3. **But we must not assume our hospital uses this exact scheme.** Its definition has to be confirmed from the hospital source.
  - It shows that grading needs geometric information (corneal invasion). Our 640×640 close-up classifier is detection only.
  - Its reporting gaps (no patient counts, no CIs) are exactly what we should avoid.
- **Must NOT be copied/assumed:**
  - Do not cite it as external validation or as a detection model.
  - Do not quote "Kappa 0.8909" (the table says 0.8908).
  - Do not assume its 12 mm cornea scaling applies to our 640×640 crops: we have no pixel→mm calibration.

---

## r2 — Fang et al. 2022, SEED deep learning with slit-lamp and hand-held cameras

- **Title:** "Deep learning algorithms for automatic detection of pterygium using anterior segment photographs from slit-lamp and hand-held cameras"
- **Authors (as printed):** Xiaoling Fang, Mihir Deshmukh, Miao Li Chee, Zhi-Da Soh, Zhen Ling Teo, Sahil Thakur, Jocelyn Hui Lin Goh, Yu-Chi Liu, Rahat Husain, Jodhbir Mehta, Tien Yin Wong, Ching-Yu Cheng, Tyler Hyungtaek Rim, Yih-Chung Tham (XF & MD joint first; TR & Y-CT joint senior)
- **Journal / year / volume / pages:** Br J Ophthalmol 2022;106:1642–1647 (Published Online First 9 July 2021)
- **DOI (as printed):** 10.1136/bjophthalmol-2021-318866
- **Article type:** Original research ("Clinical science")
- **Objective (Direct, p.1):** "To evaluate the performances of deep learning (DL) algorithms for detection of presence and extent pterygium, based on colour anterior segment photographs (ASPs) taken from slit-lamp and hand-held cameras."
- **Dataset (Direct, pp.1–3, Table 1):**
  - Development and internal test data come from the Singapore Epidemiology of Eye Diseases (SEED), a population-based cohort in Singapore. 16,636 eligible participants; 1,366 pterygium eyes and 1,566 randomly selected non-pterygium eyes were chosen "for the purpose of data balancing".

    | Set | Subjects | Eyes | Images | Any pterygium | Referable pterygium |
    |---|---|---|---|---|---|
    | Training (development) | 1,474 | 2,057 | 2,198 | — | — |
    | Tuning (development) | 211 | 287 | 305 | — | — |
    | Internal test | 421 | 588 | 629 | 51.0% | 8.4% |
    | External set 1 (SNEC clinic study, slit-lamp) | 1,001 | 1,947 | 2,610 | 2.8% | 0.7% |
    | External set 2 (Outram Polyclinic study, hand-held) | 1,904 | 3,493 | 3,701 | 2.5% | 0.9% |

  - Devices:
    - SEED and external set 1: slit-lamp attached Topcon DC-1 with FD-21 flash, diffuse illumination at 45°, ×16.
    - External set 2: hand-held MEC-5-ASL-D7100-N85 (Miles Research) with side illuminators at 60°.
    - All images were resized to 224×224 (p.2).
- **Clinical variables collected vs model input:**
  - Collected and reported in Table 1 (p.3): age, male gender, digital camera type. A dilated vs non-dilated subgroup is in the supplement.
  - **Model input = image only.** Direct (p.2): "The primary inputs to each of the DL algorithms were the ASPs, and the relevant clinical labels (ie, pterygium status)."
  - Age and sex are descriptive only.
- **Architecture classification:** image-only.
- **Model (Direct, p.2):**
  - Two separate models: any pterygium, and referable pterygium.
  - VGG16 with batch normalisation, ImageNet initialisation. Last-layer activations are average-pooled and fed to an MLP head (4096-4096-2).
  - Augmentation: flip, ±10° rotation, shear, 0.8–1.2 scaling. Adam, weighted CE, early stopping on the tuning set. Class penalties for the referable model.
  - Code: github.com/SERI-EPI-DS/pterygium_detection.
- **Label / reference standard (Direct, p.2):**
  - "Presence of pterygium was determined from colour ASPs by a single examiner (XLF), across all datasets", cross-referenced with clinical slit-lamp records, with adjudication by ST and C-YC when ambiguous.
  - Intragrader agreement 0.87 (95% CI 0.83 to 0.97); intergrader 0.80 (0.65 to 0.95).
  - Pterygium definition: "fibrovascular subepithelial growth extending across the limbus onto the cornea".
  - Referable pterygium: ">2.50 mm encroachment onto the cornea (measured from the limbus) or base width (at limbus) of >5.00 mm". Measured with the slit-lamp graticule; hand-held images used pixel→mm scale factors.
  - Images with pinguecula or mild conjunctival naevus were included as negatives.
- **Split / patient-level separation / external validation:**
  - Patient-level separation: **yes.** Direct (p.2): "randomly distributed into a development set (N=1685; 2344 eyes) and an internal test set (N=421; 588 eyes) based on a 80:20 ratio at individual level, ensuring that was no overlap of data of the same individual across the development and internal test set."
  - Development was then split into training (70%) and tuning (10%).
  - "The internal test set was not accessed during model development."
  - External validation: **yes**, two independent studies (external 1 slit-lamp clinic; external 2 hand-held polyclinic).
  - Decision threshold: Youden's index on the tuning set, 0.361 for any pterygium and 0.271 for referable (p.3).
  - CIs: bootstrap, 2,000 replicates.
- **Main metrics (Direct, Table 2 p.3, Table 3 p.4):**
  - Any pterygium:

    | Test set | AUC % (95% CI) | Sensitivity % | Specificity % | Accuracy % | MCC |
    |---|---|---|---|---|---|
    | Internal | 99.5 (99.0–99.9) | 98.6 (97.0–99.7) | 99.0 (97.7–100.0) | 98.8 (98.0–99.7) | 0.976 |
    | External 1 | 99.1 (97.4–99.9) | 95.9 (89.2–100.0) | 98.5 (97.8–98.9) | 98.4 (97.8–98.9) | 0.782 |
    | External 2 | 99.7 (99.4–99.8) | 100.0 (100.0–100.0) | 88.3 (87.2–89.4) | 88.6 (87.5–89.7) | 0.400 |

  - Referable pterygium:

    | Test set | AUC % (95% CI) | Sensitivity % | Specificity % | Accuracy % | MCC |
    |---|---|---|---|---|---|
    | Internal | 98.5 (96.6–99.6) | 94.0 (85.7–100.0) | 95.3 (93.3–96.8) | 95.2 (93.3–96.8) | 0.745 |
    | External 1 | 99.7 (99.3–100.0) | 87.2 (63.6–100.0) | 99.3 (98.9–99.6) | 99.3 (98.9–99.6) | 0.660 |
    | External 2 | 99.0 (97.4–99.8) | 94.3 (84.2–100.0) | 98.0 (97.5–98.4) | 98.0 (97.5–98.4) | 0.536 |

  - Discrepancies:
    - The p.3 body text gives the internal referable AUC CI as "96.4% to 99.6%", but Table 3 says 96.6 to 99.6.
    - The abstract gives external-1 referable specificity as 99.4%, but Table 3 says 99.3.
  - Precision (PPV): 97% for any pterygium and 66.2% for referable (internal). Precision was poorer in the external sets "due to the small number of positive cases" (p.3).
- **Explainability:** Grad-CAM saliency maps (pp.3–4, Figs 1–2). Highlighted regions "corresponded well with the actual site of pterygium".
  - False negatives were translucent pterygia.
  - False positives came from corneal arcus and iris atrophy (p.5).
- **Limitations — authors' (Direct, p.5):**
  - Asian eyes only.
  - Few referable cases in the external sets.
  - Youden threshold rather than a deployment-specific threshold.
  - The referable definition ignores area and fleshiness.
  - Other limbal disorders were not included.
- **Limitations — our interpretation:**
  - The development set was balanced by sampling (case-control-like), and r9 rates it case-control.
  - A single grader produced the labels.
  - At 224×224 resolution fine detail is lost.
  - Low PPV at real-world prevalence (MCC 0.40 on external set 2) shows that AUC alone is misleading.
- **Relevance to our project (Our interpretation):**
  - This is the methodological gold standard among the primary studies. It has an individual-level split, a locked internal test set ("not accessed during model development"), external tests, bootstrap CIs, a threshold chosen on the tuning set, MCC/PPV reporting, Grad-CAM, and error analysis.
  - Our locked-test, single-use protocol matches this practice. We should report bootstrap CIs, a threshold fixed before testing, and PPV/MCC as well as AUC.
  - It also shows that "pinguecula/naevus as negatives" matters: hard negatives should be described.
- **Must NOT be copied/assumed:**
  - Do not claim our dataset is comparable in size or population.
  - Do not cite a "referable" capability: our task is binary presence only.
  - Do not borrow its numbers as a benchmark without stating the different resolution, device and prevalence.
  - It is **not** a fusion model, even though age and sex appear in Table 1.

---

## r3 — Xu et al. 2021, EfficientNet-B6 three-class system

- **Title:** "Implementation and Application of an Intelligent Pterygium Diagnosis System Based on Deep Learning"
- **Authors (as printed):** Wei Xu†, Ling Jin†, Peng-Zhi Zhu†, Kai He, Wei-Hua Yang* and Mao-Nian Wu* (†shared first authorship)
- **Journal / year / volume / article:** Frontiers in Psychology, 2021, 12:759229 (published 22 October 2021; section Perception Science)
- **DOI (as printed):** 10.3389/fpsyg.2021.759229
- **Article type:** Original research
- **Objective (Direct, p.1):** "implement and investigate the application of a special intelligent diagnostic system based on deep learning in the diagnosis of pterygium using anterior segment photographs."
- **Dataset (Direct, p.2):**
  - Affiliated Eye Hospital of Nanjing Medical University, China, December 2019 to May 2021.
  - "1,220 patients (1,220 eyes) … Only one image was selected from each patient". The worse eye was used for pterygium patients and a random eye for normals.
  - Device: Canon EOS 600D DSLR integrated with the SLM-7E digital slit-lamp, diffuse illumination, ×10, 5,184×3,456 px.
  - Exclusions: other ocular surface diseases, pseudopterygium, prior keratitis or refractive surgery, corneal scar or haze, poor-quality photos.
- **Clinical variables vs model input:**
  - Direct (p.2): photographs "contained no information about the patients other than their diagnoses".
  - Model input: **image only.** No demographics are reported at all.
- **Architecture classification:** image-only.
- **Model (Direct, p.3):** EfficientNet-B6, ImageNet transfer learning, SGD, batch 4, 50 epochs, lr 0.01 with cosine annealing, random horizontal flip.
- **Label / reference standard (Direct, pp.2–4):**
  - Three classes: normal; observation (head extends <3 mm beyond the limbus); operation (≥3 mm). Lin and Stern 1998 and CMA 2007 guidelines are cited.
  - Three eye-surface specialists graded independently. A majority of two decided; a third broke disagreements.
  - "The size of the pterygium was measured by the length of the slit light band of the slit lamp" (p.4).
- **Split / patient-level separation / external validation:**
  - Direct (p.2): "randomly allocated into training samples (750 eyes) and the test set (470 eyes)". Training was split 9:1 into training and validation.
  - Training had "250 eyes in each group" (p.3).
  - Patient-level separation: **effectively yes**, because each patient contributes one image. An explicit patient-split statement is not otherwise given.
  - External validation: **no.**
  - Test composition (p.5): 189 normal, 171 observation, 110 operation.
- **Main metrics (Direct, Table 2 p.6):**

  | Class | Sensitivity | Specificity | F1 | AUC (95% CI) | Kappa |
  |---|---|---|---|---|---|
  | Normal | 100.00% | 99.64% | 99.74% | 0.998 (0.994–1) | 0.996 |
  | Observation | 90.06% | 97.32% | 92.49% | 0.937 (0.909–0.965) | 0.884 |
  | Operation | 92.73% | 95.56% | 89.47% | 0.941 (0.911–0.972) | 0.861 |

  - Overall accuracy 94.68% (445/470).
  - Confusion matrix (Table 1, p.6): only 1 observation eye was predicted normal; 16 observation eyes were predicted operation; 8 operation eyes were predicted observation.
  - Inconsistency: the abstract says AUC "approached 100% in group 1 and 95% in the other two groups", while the results text says "approaches 90%".
- **Explainability:** none.
- **Limitations — authors' (Direct, p.6):**
  - Less sensitive for grading.
  - All grading mismatches were 2.5–3.5 mm, near the 3 mm cut-off.
  - Need more samples and better image quality.
  - No preprocessing or localisation.
- **Limitations — our interpretation:**
  - The test is enriched (40% normal), with a balanced training set, so this is a case-control-like design.
  - Single centre. No CIs for sensitivity or specificity.
  - Six later studies reuse Nanjing data (per r9), so there is a risk of dataset overlap across the literature.
- **Relevance to our project (Our interpretation):**
  - Selecting **one image per patient** is the simplest way to avoid leakage. It is worth stating whether BR-Pterygium has multiple images per patient (probably unknown).
  - The normal-vs-pterygium sub-task is near-perfect even here. Most difficulty sits at grade boundaries, which supports keeping our image task binary.
- **Must NOT be copied/assumed:**
  - Do not equate its "observation/operation" 3 mm classes with our hospital grades 1–3.
  - r7 claims these images were "obtained from [22]" (Fang). That is wrong: r3 states Nanjing (p.2).

---

## r4 — Hung et al. 2022, deep learning grading plus recurrence prediction (the closest to image + clinical)

- **Title:** "Application of a Deep Learning System in Pterygium Grading and Further Prediction of Recurrence with Slit Lamp Photographs"
- **Authors (as printed):** Kuo-Hsuan Hung, Chihung Lin, Jinsheng Roan, Chang-Fu Kuo, Ching-Hsi Hsiao, Hsin-Yuan Tan, Hung-Chi Chen, David Hui-Kang Ma, Lung-Kun Yeh* and Oscar Kuang-Sheng Lee*
- **Journal / year / volume / article:** Diagnostics 2022, 12, 888 (published 2 April 2022)
- **DOI (as printed):** https://doi.org/10.3390/diagnostics12040888
- **Article type:** Original research ("Article"; single-centre retrospective)
- **Objective (Direct, p.1):** "evaluate the efficacy of a deep learning system in pterygium grading and recurrence prediction."
- **Dataset (Direct, pp.2, 4):**
  - Chang Gung Memorial Hospital, Linkou, Taiwan.
  - 141 patients (258 eyes) were surveyed. After exclusions, "134 patients (237 eyes) were enrolled": 73 pterygium patients and 61 without; 176 pterygium eyes and 61 non-pterygium eyes.
  - Patients were 71 male; mean age 57.91 ± 14.81 years.
  - "Frontal and lateral slit-lamp photographs" were taken. The camera model is not reported.
  - Discussion: "at least two images of the frontal and lateral view of each eye" (p.6).
- **Clinical variables collected vs model input:**
  - Collected (Direct, p.1): "Demographic data, including age, gender, laterality, grading, and pterygium area, recurrence, and surgical methods were recorded."
  - **Grading models (detection and grades): image only.**
  - **Recurrence model:** Direct (p.3): "Demographic data, such as age, gender, laterality, grading, type of operation, and area of pterygium in clock hours were included as clinical parameters to predict recurrence after pterygium excision."
  - Also (p.4): "we further combined clinical parameters with our grading result to predict pterygium recurrence".
  - The recurrence model is an MLP trained after oversampling (Fig. 2).
  - The Fig. 2 caption (p.3) says "In the testing data, images were processed through the MLP to predict pterygium recurrence". It is **not specified** whether raw image features, the DLS-predicted grade, or the clinician grade enters the MLP.
- **Architecture classification (Our interpretation):**
  - Grading = image-only (classifier → U-Net segmentation → pairwise grade sub-models with voting).
  - Recurrence = **hybrid, structured-data MLP**: clinical/tabular inputs plus a grade that is, or may be, derived from images. It is better described as late/decision-level combination than as a genuine joint image-embedding + structured fusion network. The paper gives too little detail to confirm true end-to-end fusion.
  - **It is the only primary pterygium study in this folder that puts structured clinical variables (age, gender, laterality, operation type, clock-hour area) into one model together with image-based grading.**
- **Model (Direct, p.3):**
  - Model 1 classifies presence.
  - Model 2 segments "the sclera part" with U-Net. The flowchart says pterygium is segmented with U-Net.
  - Model 3 has three pairwise subunits (1 vs 2, 2 vs 3, 1 vs 3) with voting.
  - A limbal-area crop is applied before grading (p.6).
  - Heat-maps are used. The backbone CNN is not named.
- **Label / reference standard (Direct, p.2):**
  - "classified according to the published grading system for pterygium by single ophthalmologist (K.H.H)", following Huang et al. [7]: "based on the color and visibility of pterygium vasculature in the limbal area".
  - Grades 0–3 were used; there was no grade 4.
  - Recurrence label: recorded recurrence history. The study is cross-sectional, so future recurrences are unknown (p.7).
- **Split / patient-level separation / external validation:**
  - Grading (Table 1, p.4): "0 and 1,2,3" 189 training / 48 test; "1 and 2" 104/35; "1 and 3" 59/15; "2 and 3" 75/32.
  - Patient-level separation: **not reported**, which makes it unclear. Two eyes per patient and multiple views per eye exist, so leakage is possible *(our interpretation)*.
  - Recurrence (p.4): 108 non-recurrence (86 training / 22 test) and 15 recurrence (12 training / 3 test). The text also says "train: validation set = 2:1" (p.3), which does not match the ~4:1 numbers.
  - External validation: **no** (authors' stated limitation, p.8).
- **Main metrics (Direct):**
  - Presence, 48 test images (p.4): sensitivity, specificity, accuracy 0.917 each; F1 0.846.
  - Grading (Table 2, p.4):

    | Comparison | Sensitivity | Specificity | F1 | Accuracy |
    |---|---|---|---|---|
    | 1 vs 2 | 0.8182 | 0.9167 | 0.8182 | 0.8857 |
    | 2 vs 3 | 0.8929 | 1.0000 | 0.9434 | 0.9063 |
    | 1 vs 3 | 0.8000 | 1.0000 | 0.8889 | 0.8667 |

  - Recurrence (Table 3, pp.5–6), 25 test patients:

    | Metric | Value (95% CI) |
    |---|---|
    | Sensitivity | 66.67% (9.43–99.16%) |
    | Specificity | 81.82% (59.72–94.81%) |
    | PPV | 33.33% (13.16–62.27%) |
    | NPV | 94.74% (78.21–98.90%) |
    | Accuracy | 80.00% (59.30–93.17%) |

  - Internal inconsistencies *(our interpretation, from the text)*:
    - The Discussion (p.7) gives different recurrence numbers: "specificity (86.11%) and NPV (98.93%) than sensitivity (51.72%) and PPV (48.27%)".
    - The abstract's grading sensitivity "80% to 91.67%" and accuracy "86.67% to 91.67%" fold in the presence model. The Results say grading sensitivity is 80–89.29% and accuracy 86.67–90.63%.
- **Explainability:** heat-maps on cropped images, highlighting the pterygium head (Fig. 4, p.5). The method is not named.
- **Limitations — authors' (Direct, pp.7–8):**
  - Low variety of ocular surface disease; few grade 4 cases.
  - Homogeneous ethnicity; few recurrent cases.
  - No external database. Not tested on smartphone or hand-held images.
  - The crop loses information; no thickness or size biology.
  - Cross-sectional design.
- **Limitations — our interpretation:**
  - Only 3 recurrent cases in the test set, so the sensitivity CI spans 9–99%. The recurrence model is essentially unvalidated.
  - Single grader. Patient/eye leakage cannot be excluded.
  - It is unclear whether the "grading" input to the recurrence MLP is predicted or ground truth.
  - r9 lists it as "MLP" and r10 as "ANN – multilayer perceptron". Neither review describes it as image + clinical fusion.
- **Relevance to our project (Our interpretation):**
  - This is the only pterygium precedent for combining clinical variables with image-derived grading, but for **recurrence**, not detection, and with an inadequate sample.
  - Our project has no image–clinical linkage, so we **cannot** replicate this. At most we can cite it as a direction for future work ("linked image + clinical records would be needed").
  - Our tabular grade-1–3 model is closer in spirit to the tabular half of Hung's recurrence model than to a fusion model.
- **Must NOT be copied/assumed:**
  - Do not describe Hung as a validated multimodal fusion detector.
  - Do not quote the Discussion recurrence numbers (86.11/98.93/51.72/48.27) as if they were the Table 3 results.
  - Do not use its 0–3 vascularity-based grading (Huang et al.) as equivalent to our hospital's grades 1–3.

---

## r6 — Shao et al. 2023, Guidelines for AI in diagnosing anterior segment diseases

- **Title:** "Guidelines for the application of artificial intelligence in the diagnosis of anterior segment diseases (2023)"
- **Authors (as printed):** Yi Shao, Ying Jie, Zu-Guo Liu, Expert Workgroup of Guidelines for the application of artificial intelligence in the diagnosis of anterior segment diseases (2023); Ophthalmic Imaging and Intelligent Medicine Branch of Chinese Medicine Education Association; Ophthalmology Committee of International Association of Translational Medicine; Chinese Ophthalmic Imaging Study Groups. The expert group member list is on pp.9–10.
- **Journal / year / volume / pages:** Int J Ophthalmol 2023;16(9):1373–1385. "Based on a study first reported in the Guoji Yanke Zazhi (Int Eye Sci) 2023;23(9):1421-1430" (p.1).
- **DOI (as printed):** 10.18240/ijo.2023.09.03
- **Article type:** Guideline / expert consensus. Registered: International Practice Guidelines Registration IPGRP-2023CN487 (p.2).
  - Method (Direct, p.2): literature examined on July 3, 2023, plus iterative expert email/WeChat/online review.
  - It is **not** a systematic review: there is no search strategy, no GRADE, and no evidence grading.
  - Disclaimer (p.10): "not meant to be prescriptive".
- **Pterygium content (Direct, pp.5–6, printed pp.1377–1378). Primary studies it covers:**

  | Study (ref) | Input | Task | Size | Metrics as stated by r6 | Reference as printed (no DOIs printed in r6) |
  |---|---|---|---|---|---|
  | Wan Zaki et al. [45] | ASP | pterygium vs normal; four modules (preprocessing, corneal segmentation, feature extraction, SVM/ANN classification) | not stated | sensitivity 88.7%, specificity 88.3%, AUC 95.6% | Comput Methods Programs Biomed 2018;154:71-78 |
  | Xu et al. [46] | ASP | normal / observation / surgery | 470 test images | accuracy 94.68% | Front Psychol 2021;12:759229 |
  | Zheng et al. [47] | ASP | lightweight transfer-learning 3-class model for mobile self-screening | not stated | not stated | Dis Markers 2021;2021:7651462 |
  | Gan et al. [48] | ASP | ensemble + Grad-CAM for pterygium needing surgery | not stated | not stated | Front Neurosci 2022;16:1084118 |

  - r6 describes **no pterygium study that combines images with structured clinical variables.**
  - Citation error *(our interpretation)*: ref [44], cited for "pterygium evaluation … subjective judgments", is actually a keratitis paper (Hung N et al., Diagnostics 2021;11(7):1246).
- **Image + structured-data content elsewhere (Direct):**
  - p.2: imaging modalities "are complemented by the use of structured data."
  - p.7: Lin et al. [59] congenital cataract risk model using "birth history, family history, and other environmental factors … (non-imaging)", random forest / AdaBoost, AUC 0.94–0.96.
  - p.7: Long et al. [60] "CC-guardian … fusion model" combining Bayesian and DL methods for prediction and follow-up. The paper does not describe it as an image + clinical fusion.
  - p.8: "Electronic health records, as a form of big data, constitute a largely untapped wellspring".
  - None of these involves pterygium.
- **Recommendations on datasets, labelling, validation and reporting (Direct, pp.7–8):**
  1. Standardise anterior-segment imaging, because beam magnification, contrast, angle, width and corneal transparency vary. Use semi-supervised or unsupervised learning when labels are scarce. Use large heterogeneous real-world datasets that comply with data-security rules.
  2. External validation faces obstacles. Performance "might degrade in real-world clinical scenarios due to variances in image quality, imaging equipment, and patient cooperation".
  3. Insufficient sample size gives unstable performance.
  4. Dataset bias: "AI models should focus on relevant factors and avoid confounding ones" ("garbage in, garbage out"). The ideal is high resolution and precision with "minimal inter-observer variability".
  5. Image-quality assessment before images enter a dataset (**Table 1, p.8**). Ten items, each scored 0/5/10:
     - resolution and colour depth;
     - image features (>80% / 40–80% / <40% recognisable);
     - image source (original vs non-original);
     - anatomical structure integrity;
     - distortion (<20% / 20–50% / >50%);
     - fidelity;
     - **annotation** ("10 = Completed by more than 2 qualified commentators; 5 = Completed by a qualified commentator; 0 = Completed by unqualified commentators"; and "made by a professionally certified and trained ophthalmologist");
     - format consistency;
     - description (standard diagnostic name, anatomy);
     - **source of information** ("10 Complete; 5 The patient information is incomplete; 0 The device information is incomplete").
  6. "Black box": explainability is "not just desirable but crucial".
  7. Future work: telemedicine integration, translational research, EHR use, continual learning.
  - Also (p.3–4): "Models trained using image-level classification tags integrated with anatomical and pathological tags have demonstrated superior performance compared to those relying solely on image-level classification tags".
- **Limitations — our interpretation:**
  - It is a consensus narrative without evidence grading. Its pterygium coverage is brief and gives incomplete numbers.
  - It has a reference mismatch ([44]).
  - Its self-description is promotional ("in line with the ethos of renowned journals such as Ophthalmology", p.1).
- **Relevance to our project (Our interpretation):**
  - Table 1 can serve as a **dataset-documentation checklist** for BR-Pterygium. For each item we should report what is known or unknown: device, original vs resized (our 640×640 crops are non-original), annotator count and qualification, and patient-level source information.
  - We should state honestly that BR-Pterygium annotator details and device information may be incomplete.
  - It supports including explainability (Grad-CAM) and a candid statement that external validation is missing.
- **Must NOT be copied/assumed:**
  - Do not present the Table 1 scoring as a validated instrument. It is expert opinion.
  - Do not cite r6 for fusion evidence in pterygium; there is none.

---

## r7 — Abdani et al. 2022, Computer-Assisted Pterygium Screening System: A Review

- **Title:** "Computer-Assisted Pterygium Screening System: A Review"
- **Authors (as printed):** Siti Raihanah Abdani†, Mohd Asyraf Zulkifley*†, Mohamad Ibrani Shahrimin and Nuraisyah Hani Zulkifley
- **Journal / year / volume / article:** Diagnostics 2022, 12, 639 (published 5 March 2022)
- **DOI (as printed):** https://doi.org/10.3390/diagnostics12030639
- **Article type:** Narrative review, not systematic. There is no search strategy. The authors are also the authors of several of the reviewed studies (Abdani/Zulkifley).
- **Objective (Direct, p.1):** summarise "the type, severity, risk factors, and existing state-of-the-art technology in automated pterygium screening systems", plus the available datasets.
- **Datasets covered (Direct, pp.6–8):**
  - **Zaki et al. [19]:** 120 images, 30 each from UBIRIS (normal, 200×150), MILES (normal, 1747×1180), "Australian Pterygium" (4064×2704) and "**Brazil Pterygium**" (308×231). Two optometrists annotated independently.
    - Important caveat (Direct, p.6): "the samples for normal cases were captured in a more standardized condition … These variations between normal and pterygium cases might lead the feature extraction module to learn the setup condition rather than the overgrowth of tissues".
  - **Fang et al. [22]:** 2,106 images, SEED. r7 mis-describes the referable class as "mild and severe cases" and resizing to 224×224.
  - **Abdani et al. [7] segmentation set:** 328 images from the Australian Pterygium Centre (Prof. Lawrence Hirst), downscaled 4064×2704 → 450×300, binary masks traced in GIMP.
  - **EyeHealer (Cai et al. [23]):** 3,813 images of 23 diseases, of which 482 are pterygium, 256×256, slit-lamp, no normal class.
- **Primary studies covered (Tables 3–4, pp.11, 14–15). r7 prints no DOIs except the Fang URL; DOIs below come from other PDFs and are marked.**

  Conventional methods:

  | Study [ref] | Input | Task | Size | Metrics / notes as stated by r7 |
  |---|---|---|---|---|
  | Hilmi et al. 2020 [25] | ASP redness | severity grading (atrophic / intermediate / fleshy) | 93 | ICC comparable to experts |
  | Mesquita & Figueiredo 2012 [27] | ASP | encroachment | 58 | — |
  | Gao et al. 2012 [28] | ASP | pterygium vs non-pterygium (vs cortical cataract) | 30 pterygium / 854 non | — |
  | Minami et al. 2018 [29] | corneal topography Fourier | growth | 456 | — |
  | Azemin et al. 2016 [30] | ANN, 5 colour features | grading | 68 | — |
  | Zaki et al. 2018 [19] | SVM/ANN, handcrafted shape features | pterygium vs normal | 60 + 60 | — |
  | **Jais et al. 2021 [31]** | **5 input attributes: "redness, thickness, length, total area, and dry weight", 93 samples; decision tree / SVM / logistic regression / Naive Bayes; SVM best** | post-surgery classification of BCVA change (per title) | 93 | — |
  | Radzi et al. 2019 [32] | — | lesion area | 120 | — |

  - Jais et al. is **tabular ML on lesion attributes**, not image + clinical fusion *(our interpretation)*.

  Deep learning:

  | Study [ref] | Model | Task | Size / metrics as stated by r7 |
  |---|---|---|---|
  | Lopez & Aguilera 2019 [34] | 1-layer CNN | classification | Table: "325 pterygium images and 2692 healthy"; accuracy 93.5% (p.12) |
  | Abdani et al. 2019 [35] | compact CNN | classification | 60 + 60; accuracy 98.33% |
  | Zheng et al. 2021 [38] | MobileNet | 3-class | 436 images; table: 142 / 144 / 150 |
  | Fang et al. [22] | VGG16 | classification | test 217 pterygium / 6094 healthy |
  | Xu et al. [43] | EfficientNet-B6 | 3-class | 750 training / 470 test |
  | Pterygium-Net (Zulkifley 2019) [4] | CNN | localisation | 60 pterygium images |
  | Abdani 2020 [33] | dense DeepLab | segmentation | 328 images; IoU 0.8250 (V1) / 0.8327–0.8381 (V2) |
  | Abdani 2021 [7] | Group-and-Shuffle FC-DenseNet + spatial pyramid pooling | segmentation | 328 images; IoU 0.8640 |
  | EyeHealer [23] | DeepLabV3 best of 4 | segmentation / classification | 482 images |

  - DOIs printed in r1, r3 or r10:
    - Zaki 2018: 10.1016/j.cmpb.2017.10.026 (r3, r10)
    - Jais 2021: 10.1155/2021/6211006 (r10)
    - Hilmi 2020: 10.17576/jsm-2020-4905-06 (r1)
    - Lopez 2019: 10.1007/978-3-030-32040-9_40 (r1)
    - Abdani 2019 ICSIPA: 10.1109/ICSIPA45851.2019.8977757 (r1)
    - Zheng 2021: 10.1155/2021/7651462 (r1)
    - Xu 2021: 10.3389/fpsyg.2021.759229 (r3)
    - Pterygium-Net: 10.1007/s11042-019-08130-x (r1)
    - Abdani 2020 ISCAIE: 10.1109/ISCAIE47305.2020.9108822 (r1)
    - Abdani 2021: 10.3390/diagnostics11061104 (r1)
    - Fang: 10.1136/bjophthalmol-2021-318866 (r7 itself prints the dx.doi.org URL)
    - EyeHealer, Precis Clin Med 2021;4:85–92: **DOI not printed** in any PDF.
- **Image + structured-clinical fusion:** **none** reported. r7 does state (Direct, p.5): "the reviewed images and their labels do not contain enough information to determine whether the detected cases are new or recurrent ones. More labeling information is needed".
- **Future directions (Direct, p.16):** a larger lesion dataset for severity (only 810 annotated lesion images in total); GAN augmentation; attention mechanisms.
- **Limitations — our interpretation:**
  - Narrative, with author self-citation.
  - Several factual errors:
    - says Xu's images were "obtained from [22]";
    - reports Fang's AUCs as "accuracy … 99.1% and 99.7%";
    - wrong referable definition;
    - Table 4 rows appear misaligned for the Zheng, Fang and Xu sample sizes.
  - Risk factors (Table 1) are epidemiological, not model inputs.
- **Relevance to our project (Our interpretation):**
  - **Very relevant caution:** r7 documents a "Brazil Pterygium" image source (308×231 px) used in the Zaki 120-image benchmark, where positives and negatives come from different sources. That creates shortcut learning, where the model learns the acquisition setup rather than the lesion.
  - If BR-Pterygium negatives and positives differ systematically (source, crop, lighting), our high metrics could partly reflect this shortcut. We should check and report it (for example with Grad-CAM, and with per-source or photometric statistics).
  - **We cannot confirm from these PDFs that "BR-Pterygium" is the same as r7's "Brazil Pterygium". Do not assert it.**
- **Must NOT be copied/assumed:**
  - Do not cite r7's numbers for Fang or Xu without checking the primary papers.
  - Do not present r7's severity scheme (trace / mild / moderate / severe, by vascularity) as our grade definition.

---

## r8 — Chen et al. 2023, AI-assisted pterygium diagnosis: current status and perspectives

- **Title:** "Artificial intelligence assisted pterygium diagnosis: current status and perspectives"
- **Authors (as printed):** Bang Chen, Xin-Wen Fang, Mao-Nian Wu, Shao-Jun Zhu, Bo Zheng, Bang-Quan Liu, Tao Wu, Xiang-Qian Hong, Jian-Tao Wang, Wei-Hua Yang
- **Journal / year / volume / pages:** Int J Ophthalmol 2023;16(9):1386–1394
- **DOI (as printed):** 10.18240/ijo.2023.09.04
- **Article type:** Narrative review. Search (Direct, p.3): Google Scholar with "Pterygium" as the only keyword, manual screening, 2011 to March 2023. 33 papers. No risk-of-bias assessment, no meta-analysis. Several authors (Wu, Zheng, Zhu, Yang) are authors of the reviewed Nanjing/Huzhou studies.
- **Objective (Direct, p.1):** an overview of AI techniques and the diagnostic performance of AI systems for pterygium detection, classification and segmentation.
- **Primary studies covered.** The tables print sample size, results and database. The reference list prints **no DOIs** (URLs only for IEEE papers).

  Table 1, traditional methods (p.4):

  | Year [ref] | Study | Task | Size | Result |
  |---|---|---|---|---|
  | 2011 [21] | Papa et al. | classification | 7,564 samples, 89 features | Acc 98.4%; data source N/A |
  | 2012 [27] | Mesquita | segmentation | 58 | Acc 63.4% |
  | 2012 [26] | Gao | segmentation | 30 | Sens 66.7%, Spec 80.33% |
  | 2015 [28] | Abdani | segmentation | 58 | Acc 77% |
  | 2015 [29] | Abdani | segmentation | 58 | Acc 88.18% |
  | 2016 [30] | Azemin | grading | 68 | ICC 0.898 |
  | 2016 [22] | Abdani | segmentation | 59 | Acc 94% |
  | 2018 [31] | Wan Zaki | classification | 325 | Sens 88.7%, Spec 88.3%, AUC 95.6% |
  | 2018 [33] | Hanifah | classification | 163 | Acc 76% |
  | 2019 [34] | Radzi | area measurement | 120 eyes | ICC 0.995 / 0.994 |
  | 2020 [35] | Hilmi PRGS | grading | 93 | ICC 0.91–0.954 |
  | **2021 [32]** | **Jais et al.** | classification | **93 samples of pterygium patients** | **Acc 94.44%, Sens 92.14%, Spec 100%** |
  | 2021 [36] | Ting et al. (SLIT2) | grading | 217 slit-lamp images, SNEC | intra-rater 0.54–0.92 |
  | 2021 [37] | Tanazri | classification | 60 | Hough 82.5%, expert system 100% |
  | 2022 [39] | Kumar | grading (fuzzy) | 100 | Acc 91.4% |
  | 2023 [38] | Kim et al. | histopathology grading | 400 images / 40 patients | AUC 0.84–0.95 |
  | 2023 [40] | Cai YC et al. | TRP genes / GEO microarray | — | AUC 0.93 |

  - Jais et al. is described as "Using traditional machine learning methods with attribute data to predict pterygium" and "Jais et al[32] used multiple machine learning models to classify postoperative data of pterygium" (p.4).
  - Ting et al.: "evaluated the features of pterygium by relying on external raters and then used machine learning methods to classify and predict the data" (p.4).

  Table 2, deep learning (p.6):

  | Year [ref] | Study | Task | Size | Result |
  |---|---|---|---|---|
  | 2019 [43] | Zulkifley, Pterygium-Net | classification | 60 | Sens 95%, Spec 98.3%, AUC 97% |
  | 2019 [44] | Abdani | classification | 60 | Acc 98.33%, AUC 98.65% |
  | 2019 [45] | Lopez | classification | 325 | AUC 99.4% |
  | 2019 [46] | Abdani & Zulkifley | classification | 60 | AUC 99.5% |
  | 2019 [47] | Saad | classification | 844 | Acc 94.09%, F1 93.93% |
  | 2020 [48] | Zamani | classification | 193 | Acc 99.22%, Sens 98.45%, Spec 100%, AUC 100% |
  | 2020 [56] | Abdani | segmentation | 60 | Acc 92.02%, "IoU=0.8381%" |
  | 2021 [49] | EyeHealer | classification + segmentation | 482 | F1 90.3%, IoU 0.699 |
  | 2021 [52] | Xu | — | 171 observation / 110 operation | Acc 94.68%, … |
  | 2021 [54] | Zheng | — | 144 / 150 | F1 96.72 / 82.54 / 85.94% |
  | 2021 [57] | Abdani | segmentation | 328 | IoU 0.8640 |
  | 2022 [53] | Hung | grading | 176 slit-lamp images | F1 81.82–94.34%, Sens 80–89.29%, Spec 91.67–100%, Acc 86.67–90.63% |
  | 2022 [50] | Fang | classification | 1,366 internal pterygium eyes / 5,440 external | Internal AUC 99.5%, external AUC 99.1% |
  | 2022 [51] | Gan | classification + segmentation | 172 | Acc 94.12%, AUC 0.980; Jiangxi Provincial People's Hospital |
  | 2022 [58] | Zhu | segmentation | 367 | classification F1 99%, Sens 98.67%, Spec 99.33%; MIoU 86.57%, IoU 78.1% |
  | 2023 [55] | Liu | classification | 8,845 slit-lamp + 563 smartphone | F1 0.8981, Sens 0.8709, Spec 0.9668, AUC 0.9295; Xiamen Eye Center |

  - Note: r8's "Liu et al. … fusion" (p.5) means **fusion training on slit-lamp + smartphone images**, **not** image + clinical fusion: "a hybrid model that combines slit-lamp image data and mobile phone image data for model training".
  - r8 describes **no image + structured-clinical fusion study.**
- **Challenges (Direct, p.7):** lack of high-quality data and confidentiality ("only conduct experiments on their own small datasets"); computational cost; lack of interpretability; **"Lack of standardized grading system"**.
- **Limitations — our interpretation:**
  - Single-keyword Google Scholar search and author overlap with the included studies.
  - Mix of tasks (including genes and histopathology).
  - Typographical errors ("IoU=0.8381%").
  - The Hung sample is given as 176 images, but the paper used 237 eyes.
- **Relevance to our project (Our interpretation):**
  - It supports our framing that grading lacks standardisation. That justifies keeping hospital grades 1–3 in a separate tabular analysis rather than training image-based grading.
  - Most reviewed deep learning studies use small single-source datasets, comparable to our 338 images.
- **Must NOT be copied/assumed:**
  - Do not treat r8's "fusion training model" (Liu 2023/2024) as multimodal clinical fusion.
  - Do not cite r8's Table values without checking the primary paper (for example, the Hung sample size).

---

## r9 — Tiong et al. 2025, Deep learning for diagnosing and grading pterygium: systematic review and meta-analysis

- **Title:** "Deep learning for diagnosing and grading pterygium: A systematic review and meta-analysis"
- **Authors (as printed):** Ethan W.W. Tiong (a,1), Carine Y.S. Soon (a,1), Zun Zheng Ong (b), Su-Hsun Liu (c), Riaz Qureshi (c), Saaeha Rauz (b,d), Darren S.J. Ting (b,d,e,f,g,*) (1 = joint first authors)
- **Journal / year / volume / article:** Computers in Biology and Medicine 196 (2025) 110743. Received 5 April 2025; accepted 7 July 2025; available online 11 July 2025.
- **DOI (as printed):** https://doi.org/10.1016/j.compbiomed.2025.110743
- **Article type:** Systematic review and diagnostic test accuracy meta-analysis. It follows the Cochrane DTA Handbook and PRISMA-DTA (p.2). Protocol on OSF: https://osf.io/ytpb3.
- **Objective (Direct, p.2):**
  1. examine deep learning performance in diagnosing and grading pterygium;
  2. assess the quality of the data;
  3. identify research opportunities.
- **Search strategy (Direct, p.2):**
  - Databases: "Embase (Ovid), MEDLINE (Ovid), Data Archiving and Networked Services (DANS) EASY Archive, and IEEE Xplore Library from the inception to 17 February 2025".
  - Registries: CENTRAL, ISRCTN, WHO ICTRP, ClinicalTrials.gov.
  - Reference lists of included papers.
  - "developed independently without consulting a librarian". The example strategy is in Supplementary Table 1, which is not in the PDF.
  - The abstract says "between 1974 and February 2025" (p.1).
  - No language or year limits (p.2).
- **Eligibility (Direct, p.2):**
  - Peer-reviewed clinical studies of AI diagnosing or grading pterygium.
  - **Index test = "image-based DL algorithms"**.
  - Segmentation-only or feature-extraction papers were excluded, as were reviews.
- **Selection, extraction and risk of bias (Direct, pp.2–3):**
  - Rayyan screening by two independent reviewers, with senior adjudication.
  - Single extraction with verification.
  - **Images were the unit of analysis.** When several models were reported, the model with the highest sensitivity was chosen.
  - QUADAS-2.
  - Bivariate random-effects model via "metandi" in Stata 18; SROC plots; no I².
  - Planned likelihood-ratio test on validation method (train-test vs k-fold vs bootstrap) as a covariate.
- **Results (Direct, pp.4, 1):**
  - 406 records → 306 screened → 27 full texts → **20 studies** (2018–2024): ≥4,460 patients and 45,913 anterior segment photographs.
  - Design: 13 case-control, 7 cross-sectional. All retrospective.
  - 11 studies reported images only, with no patient numbers.
  - Countries: 8 China (6 using Nanjing data), 3 Malaysia, 2 Australia, 1 each Singapore, Taiwan, Peru; 2 multi-country databases; 2 public image banks.
  - Devices: 17 slit lamp / digital camera, of which 4 also used smartphones; 3 smartphone only.
  - Reference standard: expert consensus in 7, single expert in 6, unclear in 7.
  - Models: 17 CNN, 1 MLP only (Hung), 1 CNN + MLP (Fang), 1 unspecified ANN.
  - Most common split: 70:30 (7 studies).
- **Pooled estimates (Direct, p.1 abstract; p.4):**
  - **Diagnosis** (14 internal-validation studies, 8,094 images, 2,354 patients): **sensitivity 98.1% (95% CI 96.4–99.1)**, **specificity 99.1% (95% CI 98.0–99.6)**.
  - **Severity grading** (8 studies, 1,631 images): **sensitivity 91.2% (95% CI 87.7–93.7)**, **specificity 92.9% (95% CI 88.4–95.8)**.
  - Internal inconsistency: the Discussion (p.8) says grading specificity is "92.4 % (95 % CI: 88.4–95.8)". The abstract and Results say 92.9%.
  - Six studies were excluded from the meta-analysis for lack of 2×2 data [33,45–49].
  - The validation-method subgroup showed no significant difference (p > 0.05).
  - **External validation:** abstract and Results say "No studies provided external validation data" / "None of the studies (0 %) used external validation" (pp.1, 4). But Table 1 lists Fang as "Yes (2 sets of data)" (p.6), and the Discussion says "All studies (except Fang 2022) lacked external validation" (p.10). This is an internal contradiction *(our interpretation: Fang did externally validate; see r2)*.
  - Human comparison: one study (Liu et al. [45]) compared deep learning with ophthalmologists: diagnosis 98.5% vs 100%, grading 88.5% vs 93.9% (p.4).
  - Worked example (p.8): at 10% prevalence in 10,000 people, about 81 false positives and 19 false negatives.
- **Risk of bias (QUADAS-2) (Direct, p.4):**

  | Domain | Finding |
  |---|---|
  | Patient selection | 13 (65%) high risk and applicability concern (diagnostic case-control); 6 (30%) unclear |
  | Index test | **20 (100%) high** risk, "primarily due to the lack of pre-specified diagnostic thresholds" |
  | Reference standard | 12 (60%) low; 8 (40%) unclear |
  | Flow and timing | 9 (45%) high or unclear |

  - Also (p.10): "Only one study [30] reported using Youden's index"; 60% gave insufficient detail on patient sampling.
  - **Dataset overlap / leakage concern** (p.10): six studies used Nanjing data; three used the myMata dataset (Malaysia); two used the same online sets "UBIRIS, MILES, BP and PA".
  - Images as the unit of analysis "may have led to overly narrow confidence intervals" (p.10).
- **Recommendations (Direct, p.10):** external validation; diverse populations; clear reference standards; "appropriate handling of correlated data"; CLAIM, CONSORT-AI, STARD-AI, QUADAS-AI; federated learning; foundation models; generative augmentation.
- **The 20 included primary studies.** Data are from r9 Table 1 (pp.5–8, read in layout mode). r9's reference list **prints no DOIs**; DOIs given here were printed in other PDFs in the folder, and the source is noted.

  | # | Study (r9 ref) | Country | Patients / images | Design | Task | Reference standard | Imaging | Model / split | Performance as reported by r9 | Citation as printed in r9; DOI if printed elsewhere |
  |---|---|---|---|---|---|---|---|---|---|---|
  | 1 | Abdani et al. 2019 [48] | Australia | NR / 120 | case-control | pterygium vs normal | NR | ASP digital camera | 2 CNN + 2 FC (VGG-M init); 5-fold, 80:20 | AUC 98.7%, Acc 96.7% | 2019 IEEE ICSIPA pp.140–143. DOI 10.1109/ICSIPA45851.2019.8977757 (r1) |
  | 2 | Fang et al. 2021/2022 [30] | Singapore | 2,106 / 3,132 | case-control | pterygium vs normal + grading | single examiner + adjudication | ASP | listed as "MLP"; 70:10:20; external yes | Table values partly mis-transcribed (see below) | Br J Ophthalmol 106 (2022) 1642–1647. DOI 10.1136/bjophthalmol-2021-318866 (r2) |
  | 3 | He et al. 2022 [44] | China | NR / 4,595 | case-control | pterygium vs normal + grading | consensus 2 + 3rd | ASP slit lamp | VGG16 / AlexNet / ResNet18 / MobileNetV2 / EfficientNetB0/B4/B7; 88:2:10 | Sens 91.8% classification / 89.1% grading; Spec 99.5% / 96.4% | Guoji Yanke Zazhi 22 (2022) 711–715 (Mandarin). DOI not printed |
  | 4 | Hung et al. 2022 [31] | Taiwan | 134 / 237 | cross-sectional | pterygium vs normal + grading | single ophthalmologist | ASP | MLP; 80:20 and 75:25 | Sens 91.7% classification; 81.8% / 89.3% / 80% pairwise | Diagnostics 12 (2022) 888. DOI 10.3390/diagnostics12040888 (r4) |
  | 5 | Kumar et al. 2023 [47] | public dataset and India | NR / 150 | case-control | pterygium vs normal + grading | NR | ASP | BPNN 3-9-1, AlexNet; 70:30 | Acc 98.9% training / 96.6% testing | 2023 ICIICS, IEEE, pp.1–6. DOI not printed |
  | 6 | Liu et al. 2023/2024 [45] | China | NR / 22,081 | cross-sectional | pterygium vs normal + grading | NR | slit lamp + smartphone | ResNet101; 70:12:18 | mAP / mIoU / mAcc; AUC 0.985; vs experts | Br J Ophthalmol 108 (2024) 336–342. DOI 10.1136/bjo-2022-322552 (r1, r10) |
  | 7 | Lopez et al. 2019 [33] | Brazil (data from Portugal, USA, Brazil, Australia) | NR / 3,992 | case-control | pterygium vs normal | NR | digital camera + smartphone | 1-layer CNN | AUC 0.994, Sens 88.2%, Spec 96.2% | VipIMAGE 2019, pp.391–400. DOI 10.1007/978-3-030-32040-9_40 (r1) |
  | 8 | Luo et al. 2024 [34] | China | 1,000 / 953 | cross-sectional | >12 ocular surface diseases vs normal | 3 ophthalmologists | smartphone | Bi-DenseNet-52; 70:30 | AUC 0.96, Sens 92.5%, Spec 90.0% | Biomed Signal Process Control 96 (2024) 106622. DOI not printed |
  | 9 | Saad et al. 2019 [49] | Malaysia | NR / 844 | case-control | pterygium vs normal | consensus + online ground truth | ASP | DCNN; 70:30 | Acc 94.1% | Int J Adv Trends Comput Sci Eng 8 (2019) 225–232. DOI 10.30534/ijatcse/2019/3481.62019 (r1) |
  | 10 | Ticlavilca-Inche et al. 2024 [35] | Peru | NR / 534 | case-control | pterygium vs normal + grading | single surgeon | slit lamp + smartphone | ResNet50 best; 70:15:15 | AUC 96%, Sens 96.8% / 74.4% | Int J Onl Eng 20 (2024) 115–138. DOI not printed |
  | 11 | Wan et al. 2024 [36] | China | NR / 2,855 | case-control | pterygium vs normal + grading | single expert | digital camera | DBPF-Net; 70:10:20 | Sens 99.2% / 94.7%, Spec 99.7% / 97.8% | Front Med 10 (2024) 1309097. DOI not printed |
  | 12 | Wu et al. 2024 [32] | China | NR / 4,595 | case-control | pterygium vs normal + grading | single expert | ASP | MobileNetV2 + self-attention; 88:2:10 | Sens 100% / 88.2%, Spec 99.5% / 88.2% | Int J Ophthalmol 17 (2024) 1184–1192. DOI not printed |
  | 13 | Xu et al. 2021 [37] | China | 1,220 / 1,220 | cross-sectional | pterygium vs normal (+ grading) | expert consensus | digital camera | EfficientNet-B6; 55:6:49 | Sens 99.6% / 92.7%, Spec 100% / 90.6% | Front Psychol 12 (2021) 759229. DOI 10.3389/fpsyg.2021.759229 (r3) |
  | 14 | Yoo et al. 2021 [38] | Internet | NR / 798 | case-control | pterygium vs conjunctival melanoma vs melanosis/nevus vs normal | 2 board-certified ophthalmologists | slit lamp / digital / smartphone | GoogleNet / InceptionV3 / NASNet / ResNet50 / MobileNetV2; 5-fold | Sens 93.3%, Spec 98.5% | Comput Methods Progr Biomed 205 (2021) 106086. DOI not printed |
  | 15 | Zaki et al. 2018 [46] | Portugal, USA, Brazil, Australia | NR / 3,017 | case-control | pterygium vs normal + segmentation | NR | digital cameras | ANN1–3 | AUC 0.887, Sens 88.3%, Spec 95.6% | Comput Methods Progr Biomed 154 (2018) 71–78. DOI 10.1016/j.cmpb.2017.10.026 (r3, r10) |
  | 16 | Zamani et al. 2020 [40] | Malaysia, Brazil | NR / 386 | case-control | pterygium vs normal | NR | slit lamp + smartphone | VggNet16-wbn; 5- and 10-fold | AUC 100%, Sens 98.5%, Spec 100% | IEEE Access 8 (2020) 191659–191672. DOI 10.1109/ACCESS.2020.3030787 (r1) |
  | 17 | Zamani et al. 2023 [43] | Malaysia | NR / 1,080 | case-control | pterygium vs normal | single expert | smartphone | VggNet16-wbn; 10-fold | AUC 99.6%, Sens / Spec 99.6% | Jurnal Kejuruteraan 35 (2023) 823–830. DOI not printed |
  | 18 | Zheng et al. 2021 [41] | China | NR / 4,984 | case-control | pterygium vs normal + grading | consensus 2 | ASP | MobileNet1 best | Sens 98.4% / 84.9%, Spec 96.7% / 81.2% | Dis Markers 2021 (2021) 1–8. DOI 10.1155/2021/7651462 (r1) |
  | 19 | Zhu et al. 2022 [42] | China | NR / 1,034 | case-control | pterygium vs normal | consensus 2 | slit lamp | VGG16 best; 64:7:29 | AUC 0.99, Sens 98.7%, Spec 99.3% | J Healthc Eng 2022 (2022) 3942110. DOI 10.1155/2022/3942110 (r1, r10) |
  | 20 | Zulkifley et al. 2019 [48 as printed; reference list is 39] | Australia | NR / 3,000 | case-control | pterygium vs normal + localisation | NR | digital camera | VGG-M; 5-fold | AUC 0.97, Sens 95.0%, Spec 98.3% | Multimed Tool Appl 78 (2019) 34563–34584. DOI 10.1007/s11042-019-08130-x (r1, r3, r10) |

  - Transcription issues in r9 Table 1 *(our interpretation)*:
    - The **Fang row** lists "Spec – 94 % (internal), 87.2 % (external 1), 94.3 % (external 2)". These are actually Fang's referable-pterygium **sensitivities** (r2 Table 3). Fang's real any-pterygium specificities were 99.0 / 98.5 / 88.3%.
    - The Fang row lists AI algorithm "MLP", while r2 used VGG16 + MLP head. The 2 CNN + 2 FC VGG-M description belongs to Abdani's row.
    - The Fang classification Sens "98.4% (internal)" is not in r2 (r2 says 98.6%).
    - Both Abdani 2019 and Zulkifley 2019 are labelled "[48]".
    - Image counts for Zaki (3,017) and Zulkifley (3,000) differ greatly from r7's 120 and 60. They probably count augmented images.
  - **Image + structured fusion in r9:** **none.** Eligibility required "image-based DL algorithms". Hung is included only for grading and is labelled "MLP". The recurrence (clinical) model is not discussed.
- **Limitations — authors' (Direct, p.10):**
  - No librarian; one Mandarin paper translated.
  - Poor primary reporting.
  - Highest-sensitivity model selection "could inflate accuracy".
  - Images as the unit of analysis, which ignores within-person correlation.
  - Heterogeneity explored only by validation method.
  - Authors of primary studies did not respond.
- **Limitations — our interpretation:**
  - The external-validation statements contradict each other.
  - Table 1 has transcription errors (above).
  - The pooled values come from mostly case-control, image-level, possibly overlapping datasets, so they are optimistic upper bounds.
- **Relevance to our project (Our interpretation):**
  - This is the best citation for the field-level context of high but biased internal accuracy.
  - Our study design addresses several of r9's QUADAS-2 criticisms:
    - a decision threshold fixed before the locked test (index-test domain);
    - a single-use locked test;
    - transparent reporting of the reference standard;
    - patient- or eye-level handling where possible.
  - BR-Pterygium is likely case-control-like (pterygium vs normal from a curated set), so it has r9's patient-selection risk. We should state this. Our image-level unit of analysis has the same CI-narrowness caveat unless patient IDs exist.
  - We must report that we have no external validation, as most of the field does.
- **Must NOT be copied/assumed:**
  - Do not quote "92.4%" for grading specificity; use 92.9% (abstract and Results) and note the discrepancy if needed.
  - Do not state flatly "no study ever externally validated": Fang 2022 did.
  - Do not reuse r9's Fang row numbers.
  - Do not present the pooled estimates as achievable real-world performance.

---

## r10 — Nguyen et al. 2024, Artificial Intelligence in Corneal Diseases: A Narrative Review (author manuscript)

- **Title:** "Artificial Intelligence in Corneal Diseases: A Narrative Review"
- **Authors (as printed):** Tuan Nguyen, PhD; Joshua Ong, MD; Mouayad Masalkhi; Ethan Waisberg, MB BCh BAO; Nasif Zaman, MS; Prithul Sarker, MS; Sarah Aman, MBBS; Haotian Lin, MD, PhD; Mingjie Luo, M.D.; Renato Ambrosio Jr, MD, PhD; Aydano P. Machado, MD, PhD; Darren S. J. Ting, FRCOphth, PhD; Jodhbir S. Mehta, FRCOphth, PhD; Alireza Tavakkoli, PhD; Andrew G. Lee, MD
- **Journal / year / volume / article:** Cont Lens Anterior Eye. 2024 December; 47(6): 102284. HHS Public Access author manuscript, "available in PMC 2025 December 01" (p.1).
- **DOI (as printed):** 10.1016/j.clae.2024.102284
- **Article type:** Narrative review. No search methods are reported. It covers keratoconus, infectious keratitis, pterygium, dry eye, FECD, multiple corneal diseases and transplantation. This is an unedited accepted manuscript.
- **Pterygium section (Direct, pp.6–7):**
  - Says AI models "(e.g., SVM, RF) can achieve high diagnostic performances, reaching AUROC>0.9".
  - Fang et al.: ">88%" accuracy across test sets.
  - Liu et al.: fusion training of slit-lamp + smartphone images, "accuracy of 92.38% and AUROC of 0.9426, comparable to experienced ophthalmologists".
  - "Apart from integrating anterior segment images, several studies have expanded AI application into the analysis of histopathological images and tear sample analysis (51, 52). Further AI applications have extended into the management of pterygium, such as predicting of its recurrence and best corrected visual acuity (BCVA) after surgery (52, 53)".
- **Table 3 "Pterygium" (pp.30–32). DOIs as printed in the r10 footnotes:**

  | Study | Data type | Size | Task | Method | Performance as printed | DOI as printed |
  |---|---|---|---|---|---|---|
  | Liu et al. 2023 | smartphone images | 22,081 | detection | RFRC (Faster RCNN on ResNet101) + SRU-Net (U-Net on SE-ResNeXt50) | smartphone: Acc 92.38%, Sens 93.6%, Spec 96.13%, AUROC 0.9426, F1 0.9313 | 10.1136/bjo-2022-322552 |
  | Kim et al. 2023 | histopathological images | 400 | grading | bagging tree, kNN | external: Sens 81.3%, PPV 82.0% | 10.1136/bjophthalmol-2021-320141 |
  | Zhu et al. 2022 | slit-lamp images | 734 | 2-class + segmentation | AlexNet / VGG16 / ResNet18 / ResNet50 | Acc 99%, Sens 98.67%, Spec 99.3%, AUROC 0.99, F1 0.99 | 10.1155/2022/3942110 |
  | Wan Q et al. 2022 | **tear samples (cytokines)** | 89 | diagnosis + recurrence prognosis | NB, kNN, LR, RF, DT, GBT + nomogram | diagnosis AUROC 0.99; recurrence AUROC 0.84 (1 y), 0.92 (2 y) | https://doi.org/10.1016/j.exer.2022.109140 |
  | Hung et al. 2022 | slit-lamp images | 237 | grading + recurrence | ANN – multilayer perceptron | grading Acc 86.67–91.67%, Sens 80–91.67%, Spec 91.67–100%; recurrence Sens 66.67%, Spec 81.82% | no DOI printed in r10 footnote (Diagnostics 12: 888) |
  | Wan C et al. 2022 | slit-lamp images | 489 | segmentation + progression | U-Net++ with attention gate | Dice 0.962 cornea / 0.902 pterygium; at the 3.17 mm threshold: Acc 92.37%, Sens 90.24%, Spec 93.51%, AUROC 0.9586, F1 0.8916 | 10.3389/fmed.2022.819971 |
  | **Jais et al. 2022 (ref says 2021)** | **"Multimodal clinical data"** | **93** | **prediction of BCVA after surgery** | SVM, DT, LR, NB | SVM: Acc 94.4%, Sens 92.14%, Spec 100%, AUROC 0.983 | 10.1155/2021/6211006 |
  | Fang et al. 2022 | slit-lamp + hand-held images | 2,503 | detection | VGG16, ImageNet | external values match r2 | 10.1136/bjophthalmol-2021-318866 |
  | Zulkifley et al. 2019 | "smartphone images" | 120 | detection | CNN | Sens 95%, Spec 98.3%; localisation Acc 81.1% | 10.1007/s11042-019-08130-x |
  | Wan Zaki et al. 2018 | hand-held smartphone and digital cameras | 3,017 | detection | SVM, ANN | Sens 88.7%, Spec 88.3%, AUROC 0.956 | https://doi.org/10.1016/j.cmpb.2017.10.026 |

  - r10 also cites Zhang K et al. 2018 (multi-disease slit-lamp CNN, "including pterygium"; 1,513 images; AUROC 0.9595; DOI 10.2196/11144).
  - r10 also cites Gu et al. 2020 (5,325 slit-lamp images, hierarchical deep learning; DOI 10.1038/s41598-020-75027-3).
- **Image + structured fusion:**
  - **In pterygium: none.** Jais et al. is "multimodal clinical data", which per r7 means five lesion attributes (redness, thickness, length, total area, dry weight). That is tabular ML, not fusion with raw images.
  - Wan Q et al. uses tear cytokines, which is tabular.
  - Hung uses an MLP: clinical parameters plus grading (see r4).
  - **Outside pterygium, r10 cites genuine image + numerical-clinical fusion, which is useful as a methodological precedent:**
    - **Hartmann et al. 2024**, keratoconus. Direct (r10 Table 1, p.21): "Multimodal clinical data (i.e., tomography and other clinical risk factors) 570 patients … MobileNet and a multilayer perceptron … The most important risk factors were age and posterior elevation". Accuracy 83% for tomography + clinical, 82% for numerical risk factors alone, 77% for tomography images alone.
      - Reference: "Keratoconus Progression Determined at the First Visit: A Deep Learning Approach With Fusion of Imaging and Numerical Clinical Data", TVST 13: 7–7, DOI 10.1167/tvst.13.5.7.
    - Kato et al. 2021: keratoconus progression from tomography maps "in conjunction with the patients' age" (p.4). DOI 10.3390/jcm10040844.
    - Wu J et al. 2023: "knowledge-enhanced transform-based multimodal classifier for microbial keratitis", DOI 10.1038/s41598-023-36024-4.
    - Kundu et al. 2022: IVCM + clinical features for ocular surface pain, DOI 10.1371/journal.pone.0277086.
    - Muijzer et al. 2022: non-imaging registry ML for graft detachment.
- **Limitations stated (Direct, pp.10–11):**
  - Limited internal and external validation; real-world heterogeneity.
  - Non-standardised anterior-segment imaging.
  - EHR non-standardisation.
  - Black box (XAI); scarce data for rare diseases.
  - Need for RCTs and CONSORT-AI.
- **Limitations — our interpretation:**
  - Unsystematic coverage, and errors in Table 3:
    - Liu's 22,081 images are labelled "smartphone images";
    - Zulkifley's images are labelled "smartphone";
    - Jais' year is given as 2022;
    - Fang is given as 2,503 images (development only).
  - The abstract claims AI "often outperform[s] human experts", which is broader than the cited pterygium evidence supports.
- **Relevance to our project (Our interpretation):**
  - It confirms that pterygium AI with clinical variables exists only as **separate tabular models** (Jais: BCVA; Wan Q: cytokines/recurrence; Hung: recurrence MLP).
  - This mirrors our design: an image classifier plus a separate tabular grade model.
  - Hartmann 2024 (keratoconus) is the cleanest published example of what an image + clinical fusion study looks like. It reports image-only, clinical-only and fused results, and the gain is modest (77 / 82 / 83%). It would be a good template for a future-work paragraph **if** linked data ever become available.
- **Must NOT be copied/assumed:**
  - Do not describe Liu's "fusion training model" or Jais' "multimodal clinical data" as image + clinical fusion.
  - Do not reuse r10's Table 3 sample sizes without checking the primary papers.

---

## Cross-paper synthesis (Our interpretation unless quoted)

### A. Image + structured-clinical fusion in pterygium: what exists

| Study | Inputs combined | Task | Genuine joint image + structured fusion? | Validation |
|---|---|---|---|---|
| Hung et al. 2022 (r4) | age, gender, laterality, grading (image-derived, or possibly clinician), operation type, clock-hour area → MLP | **recurrence** after excision | **Partial / late fusion at best.** Image information enters only as a grade; the details are ambiguous (Fig. 2 caption) | 25 test patients, 3 recurrent; no external validation |
| Jais et al. 2021 (r7, r8, r10) | redness, thickness, length, total area, dry weight (tabular lesion attributes; 93 samples) | post-surgery BCVA change | **No.** Tabular only | not reported in the reviews |
| Wan Q et al. 2022 (r10) | tear cytokines | diagnosis + recurrence nomogram | **No.** Tabular biomarkers | not detailed |
| Ting et al. SLIT2 (r8) | rater-scored conjunctival + corneal features → ML | grading | **No.** Tabular from human ratings | — |

- **No paper in the folder describes a pterygium **detection** model that fuses raw images with age, sex, VA, refraction or similar in one network.**
- r9's meta-analysis is restricted to image-based deep learning by its eligibility criteria.
- The only clean image + numerical-clinical fusion precedent in the folder is **outside pterygium**: Hartmann 2024, keratoconus (r10).

### B. Field-level evidence (r9)
- Pooled internal diagnosis: Sens 98.1% (96.4–99.1), Spec 99.1% (98.0–99.6). Pooled grading: Sens 91.2% (87.7–93.7), Spec 92.9% (88.4–95.8).
- Risk of bias: 100% high in the index-test domain (no pre-specified thresholds) and 65% high in patient selection (case-control).
- The only real external validation is Fang 2022 (r2).

### C. Practices to adopt
These are already consistent with a locked-test-once protocol.
1. Split at the individual level and lock the test set (r2 p.2).
2. Choose the threshold on validation data only (r2 Youden on tuning; r9 QUADAS-2 index-test domain).
3. Bootstrap CIs; also report PPV, NPV and MCC alongside AUC (r2).
4. Grad-CAM plus error analysis of false positives and false negatives (r2).
5. Document the dataset with the r6 Table 1 items: device, original vs resized, annotator number and qualification, source information.
6. State the case-control nature, the image-level unit of analysis, the single source and the missing external validation (r9).
7. Check for **shortcut learning** caused by source differences between positives and negatives (r7 p.6 on the Zaki / "Brazil Pterygium" benchmark).

### D. Pitfalls to avoid
- Calling our image model plus our tabular grade model a "multimodal" or "fusion" system. They are **unlinked**: different patients and different data.
- Equating any published grade scheme with our hospital's grades 1–3. Candidate schemes:
  - r1: ≤3 mm / >3 mm / covers the pupil;
  - r3 and r8: 3 mm observation vs surgery;
  - r2: referable >2.5 mm or base >5 mm;
  - r4: vascularity (Huang et al.);
  - r7: trace / mild / moderate / severe.
- Citing review-table numbers (r7, r8, r9, r10) without the primary source. Each review contains transcription errors, documented above.
