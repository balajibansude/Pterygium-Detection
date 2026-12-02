# RAW RESEARCH PAPER DRAFT — NOT FOR SUBMISSION

> **Status:** raw working draft, generated 2026-10-08 from the files in this repository. It has not been reviewed by the project guide.
>
> **Sources:**
> - Every number comes from `research/final/`, `research/reports/`, `research/results/` or `research/paper/`.
> - Every citation comes from `research/paper/LITERATURE_MATRIX.csv` (see `RAW_PAPER_REFERENCE_LIST.md`).
>
> **What was not done:** no experiment was run and no existing file was changed for this draft.
>
> **Before this draft is used anywhere:** check every placeholder in square brackets, the Draft Verification Notes at the end, and the Questions for the Project Guide.

---

## TITLE

**Working title (from the project brief):**
Deep Learning-Based Automated Pterygium Detection Using Anterior Segment Eye Images: A Comparative and Leakage-Aware Evaluation

**[GUIDE APPROVAL REQUIRED]** The term "anterior segment eye images" may need changing.
- Our audit describes the BR-Pterygium images as external close-up photographs of the eye and periocular region. They were **not** confirmed to be slit-lamp images, and the acquisition device is undocumented.
- A more precise alternative: *"Deep Learning-Based Automated Pterygium Detection from External Eye Photographs: A Comparative and Leakage-Aware Evaluation on a Public Dataset"*.

**Authors:** [AUTHOR INFORMATION]
**Affiliations:** [INSTITUTION INFORMATION]
**Corresponding author:** [AUTHOR INFORMATION]

---

## ABSTRACT

**Background.** Pterygium is a common fibrovascular growth of the conjunctiva onto the cornea. Many deep-learning studies report very high accuracy for detecting it from eye photographs. However, a recent meta-analysis rated every included study at high risk of bias in the index-test domain, mainly because decision thresholds were not pre-specified. Patient-level separation is rarely reported, and external validation is uncommon.

**Objective.** We compared six convolutional neural network (CNN) architectures for automated pterygium detection on a small public image dataset. We used an evaluation protocol designed to limit information leakage and optimistic bias.

**Methods.**
- **Data:** we used the public BR-Pterygium dataset: 338 unique 640×640 images, 138 labelled *Pterygium* and 200 *No Pterygium*.
- **Audit:** before modelling, we audited the dataset for:
  - duplicates;
  - label-encoding filenames;
  - suspected images of the same person (61 suspected pairs, none clinically confirmed);
  - label ambiguity.
- **Split:** images were grouped by suspected person. They were then split into a development set (n = 271) and a locked internal test set (n = 67; 28 Pterygium, 39 No Pterygium).
- **Models:** six ImageNet-pretrained CNNs (ResNet18, ResNet50, DenseNet121, EfficientNet-B0, MobileNetV3-Large, ConvNeXt-Tiny) and three baselines. All were trained with one recipe in grouped five-fold cross-validation on the development set.
- **Model selection:** the rule was fixed in advance: the highest development out-of-fold (OOF) ROC-AUC. The operating threshold was set by Youden's J on development data. The protocol was frozen before the test set was used, and the test set was evaluated once.
- **Additional analyses:**
  - three-seed stability;
  - Grad-CAM;
  - an occlusion test;
  - an audit of 44 low-level image properties for source confounding.

**Results.**
- **Development:** ConvNeXt-Tiny had the highest development OOF AUC (0.957, 95% CI 0.928–0.981) and was selected. Across three seeds its mean development AUC was 0.948 ± 0.010, and it ranked first at every seed.
- **Locked test:**
  - ConvNeXt-Tiny: AUC 0.969 (0.924–0.997), sensitivity 0.857 and specificity 0.923 (TP 24, FN 4, TN 36, FP 3).
  - DenseNet121: AUC 0.967 (0.915–0.999).
  - The paired AUC difference was +0.002 (−0.035 to +0.045), so the test set could not separate the two models.
- **Baselines:** hand-crafted colour/texture features reached a test AUC of 0.566.
- **Occlusion:** hiding the central eye region reduced ConvNeXt-Tiny's test AUC to 0.471–0.535.
- **Source-confounding audit:** no medium or large class difference in low-level image properties (largest |Cliff's δ| = 0.21). Because the public export had re-encoded and resized all images, source confounding cannot be excluded.

**Conclusions.** Under a group-aware, pre-specified protocol, fine-tuned CNNs discriminated the dataset's pterygium labels well above simple baselines. The evidence is internal only. It comes from one small dataset whose provenance is undocumented and whose person grouping is unconfirmed. External validation and clinician review of labels are needed before any clinical use.

**[VERIFY]** Abstract word count against the target journal's limit.

## Keywords

pterygium; deep learning; convolutional neural network; anterior segment; eye photograph; data leakage; model evaluation; Grad-CAM; reproducibility

---

## 1. INTRODUCTION

### 1.1 Background

Automated analysis of eye photographs is an active area of ophthalmic artificial intelligence (AI). Conditions of the anterior segment are attractive targets: they are visible without specialised retinal imaging, and in principle they can be photographed with slit lamps, hand-held cameras or smartphones [1, 12, 13]. Pterygium is one of the conditions most often studied in this setting [7, 8, 16].

### 1.2 Pterygium and clinical significance

Pterygium is a fibrovascular subepithelial growth that extends across the limbus onto the cornea [1]. When it encroaches on the cornea it can induce corneal astigmatism [2, 3]. It is treated surgically when indicated, and recurrence after excision is a recognised problem [4].
- [REFERENCE TO VERIFY]: prevalence, ultraviolet exposure and geographic distribution. No source for these is in the literature matrix, so no figures are given here.
- [REFERENCE TO VERIFY]: a clinical source for the indications for surgery.

Diagnosis is clinical, usually by slit-lamp examination [REFERENCE TO VERIFY]. Screening by photograph could, in principle, help in settings with limited access to ophthalmologists [13]. **[GUIDE APPROVAL REQUIRED]** Whether to include this screening motivation, given that our study does not evaluate screening.

### 1.3 Role of artificial intelligence in ophthalmology

Deep learning has been applied widely to anterior segment disease, including keratitis, keratoconus and pterygium [5, 6].
- A 2023 expert guideline on AI for anterior segment diagnosis calls for:
  - attention to image quality;
  - external validation;
  - explainability [5].
- A narrative review of corneal AI reports limited validation and non-standardised imaging as common weaknesses [6].
- A review of pterygium AI points to the lack of a standardised grading system and the scarcity of high-quality data [7].

### 1.4 Deep learning for pterygium detection

CNN-based pterygium detection is well established:
- Fang et al. trained deep-learning models on slit-lamp photographs from a Singaporean population study. They reported internal and external ROC-AUCs above 0.99 for detecting any pterygium, with a test set separated at the individual level and two external test sets [1].
- Other studies used:
  - slit-lamp images from single hospitals [9, 10];
  - mixed slit-lamp and smartphone images [11, 12] (for [11], the acquisition details come from a review, not the primary paper [VERIFY]);
  - smartphone photographs taken in a field setting in the Brazilian Amazon [13].
- Multi-disease systems that include pterygium as one class have also been reported [14, 15].
- A 2025 systematic review and meta-analysis pooled 14 diagnostic studies. It reported a pooled sensitivity of 98.1% (95% CI 96.4–99.1) and specificity of 99.1% (98.0–99.6) [16].

### 1.5 Limitations in existing research

Reported accuracies are high, but the same meta-analysis rated the index-test domain at high risk of bias in all 20 included studies. The main reason was the lack of pre-specified diagnostic thresholds [16]. The review also noted three further problems [16]:
- most studies used a case-control design;
- images, not patients, were usually the unit of analysis;
- several studies reused the same image collections.

In the primary papers we were able to access, separation of training and test data at the patient level was stated explicitly in only a few pterygium studies [1, 13, 18]. External validation was reported clearly in only a small number [1, 14, 15].

Public eye-image datasets add a further risk. In one public multi-class dataset, the authors of a later study noted that the pterygium images were "a completely different image type" from the other classes [30]. This means a classifier could separate the classes by image source rather than by disease.

### 1.6 Research gap

Within the sources we searched (PubMed, Europe PMC, Crossref and web search, 2015 to 3 October 2026), we did not identify:
- a published audit of the public BR-Pterygium dataset;
- a pterygium detection study that combines all of the following:
  - group-aware splitting;
  - a decision threshold fixed before testing;
  - a single-use locked test set;
  - run-to-run (seed) variance;
  - a check of what image regions the model depends on.

This is a gap in *evaluation practice*, not in detection accuracy. We do not claim that our accuracy is better than published results. Our test set is far smaller than those of the larger studies, and no head-to-head comparison on shared data was performed.

**[GUIDE APPROVAL REQUIRED]** Wording of the research gap.

### 1.7 Study objectives and contributions

The primary objective was to develop and internally evaluate CNN models for automated pterygium detection on the BR-Pterygium dataset, using an evaluation design that limits leakage and optimistic bias.

The contributions are:
1. A comparative evaluation of six ImageNet-pretrained CNN architectures and three baselines for pterygium detection, under one identical training recipe. The architectures themselves are standard and are not claimed as new.
2. A leakage-aware investigation of the BR-Pterygium dataset. It covers duplicates, label-encoding filenames, suspected same-person images and label ambiguity.
3. Group-aware separation of development and test data, with a locked test set evaluated once.
4. Development-only model selection and threshold setting, with the rules fixed in advance.
5. A three-seed stability assessment of the four leading architectures.
6. Complementary Grad-CAM and occlusion analyses. These are reported as non-causal evidence of which image regions the models depend on.
7. A source-confounding audit of 44 low-level image properties.
8. Transparent reporting of uncertainty and limitations.

---

## 2. RELATED WORK

The literature search is described in `LITERATURE_SEARCH_PROTOCOL.md`. It was a structured scoping search, **not** a systematic or PRISMA review. It had one screener, no second reviewer and no registered protocol.

It identified 130 relevant records, screened at different depths:
- 31 read in full text;
- 45 as abstracts only;
- 54 at metadata or search-snippet level only.

Statements below about what a study's model uses come from the parts of each paper we accessed.

### 2.1 Deep learning for pterygium detection

**Fang et al. [1]**
- **Data:** slit-lamp photographs from the Singapore Epidemiology of Eye Diseases study, about 9,400 images in total. The development set was separated from the internal test set at the individual level.
- **Model:** a VGG16-based network.
- **Threshold:** chosen with Youden's index on a tuning set.
- **External validation:** two external test sets, one taken with a slit lamp and one with a hand-held camera.
- **Results:** AUC for any pterygium was 99.5% internally and 99.1% and 99.7% externally. On the hand-held external set, specificity fell to 88.3%. The Matthews correlation coefficient there was 0.40, which reflects low precision at the low prevalence of that set.
- **Why it is our base reference:** its design (individual-level split, an internal test set not accessed during development, a threshold set on separate data, bootstrap CIs and external testing) is the closest published precedent for the evaluation approach used here. **[GUIDE APPROVAL REQUIRED]**

**Other image-only detection studies**
- Zhu et al. compared AlexNet, VGG16, ResNet18 and ResNet50 on slit-lamp images, with VGG16 performing best [10].
- Zamani et al. selected a VGG16 variant from six pre-trained CNNs and reported an AUC of 1.0. We read this paper as an abstract only [11].
- Casagrande et al. evaluated a MobileNet-V2-based platform on smartphone photographs taken by nursing technicians. Training and test patients were kept separate, and the reported AUC was 0.91 [13]. One co-author of that study is the user who uploaded the BR-Pterygium dataset to Roboflow (see Section 3.2).
- Multi-disease systems with a pterygium class have also been evaluated:
  - Sakata et al. reported external validation with a pterygium AUC of 0.984. We read this as an abstract only [14].
  - Liu et al. reported a smartphone-based system with real-world external validation [15].

### 2.2 Pterygium grading and extent estimation

Several studies go beyond detection to grading or treatment-related categories:
- **Xu et al. [9]:** classified 1,220 slit-lamp images, one per patient, as normal, "observation" or "operation" with EfficientNet-B6. Accuracy was 94.68%. Most errors were near the 3 mm cut-off.
- **Liu et al. [12]:** combined detection, segmentation and grades I–III using slit-lamp and smartphone images. Their "fusion training" refers to mixing image sources, not to adding clinical data. The split was described at image level.
- **Gan et al. [18]:** used an ensemble of CNN features with LASSO and a multilayer perceptron to identify pterygium requiring surgery, on 172 images. The test set had 34 images, the reported AUC was 0.980, and the paper includes Grad-CAM.
- **Hung et al. [19]:** graded pterygium from slit-lamp photographs.
- **Clinical grading systems** have also been proposed, for example the SLIT2 system [20]. We have only metadata for this paper.

### 2.3 Segmentation and geometric approaches

Segmentation-based methods measure how far the lesion encroaches on the cornea:
- **Ji et al. [21]:** an improved TransUNet that segments the pupil, cornea and pterygium, followed by geometric grading by invasion depth. Grade agreement with clinicians reached κ = 0.89.
- **Wan et al. [22]:** measured corneal invasion width with a U-Net++ variant.
- **Abdani et al. [23]:** proposed a CNN segmentation architecture for pterygium tissue.

These approaches need pixel-level annotation, which the BR-Pterygium dataset does not provide.

### 2.4 CNN architecture comparison

Comparing several CNN backbones is common in this literature:
- Moreno-Lozano et al. compared five architectures for three-class severity classification on 540 images. SE-ResNeXt50 performed best, with 92% accuracy [17].
- Zhu et al. compared four CNNs for binary detection [10].
- Zamani et al. compared six [11].

Architecture comparison is therefore **not** new. What differs in the present study is how the comparison is made:
- all models are trained with one identical recipe;
- model selection uses development data only, with the rule fixed in advance;
- the final comparison is made on a test set that is locked and evaluated once, with paired, group-level confidence intervals.

### 2.5 Image and clinical-data approaches

**Pterygium**
- Most image-based pterygium models do not use clinical variables, even when they are recorded. For example, Casagrande et al. analysed age and sex separately from the model [13], and Fang et al. used images only [1].
- **Clinical-data-only models** exist, for example:
  - a support vector machine (SVM) that predicts change in visual acuity after surgery from lesion attributes [24];
  - statistical analyses of risk factors for recurrence [4, 25].
- **Hung et al. [19]:** the only pterygium study we identified that feeds structured clinical variables into a trained model together with image-derived information.
  - **Inputs:** age, sex, laterality, grade, type of operation and lesion area in clock hours, combined in a multilayer perceptron.
  - **Target:** recurrence after excision, not presence or severity.
  - **Test set:** only three recurrences.
  - **Unclear:** whether the grade input came from the model or from a clinician.
- **Zero-shot evaluation of multimodal large language models:** these models have been evaluated on ocular surface photographs together with clinical data, but they were not trained pterygium models [29]. We read this as an abstract only.

**Wider ophthalmology.** Fusion results are mixed:
- In keratoconus, fused image and tabular data gave an accuracy of 0.83, against 0.82 for tabular data alone and 0.77 for images alone [26].
- In keratitis, an intermediate-fusion model did not substantially improve on the image-only model [27].
- In a corneal ulcer prognosis model, quantified image features were combined with clinical variables in gradient-boosting models [28].

Within the searched sources, we did not identify a trained model that combines eye images with structured clinical variables to predict pterygium presence or severity. **We did not build such a model either** (Sections 3.19 and 6).

### 2.6 Evaluation bias, leakage and reproducibility

Tiong et al. [16] identified several risks in pterygium deep-learning studies:
- thresholds not pre-specified;
- case-control sampling;
- images used as the unit of analysis;
- reuse of datasets across studies.

They recommended "appropriate handling of correlated data" and adherence to reporting guidelines such as CLAIM and STARD-AI [16]. The relevant reporting guidelines are CLAIM 2024 [31], TRIPOD+AI [32] and STARD-AI [33]. **[VERIFY]** We have only verified the bibliographic metadata of these guidelines; their contents have not yet been checked against our methods. Source confounding in public datasets is a further documented risk [30].

### 2.7 Positioning of the present study

Our study is a pterygium detection study. It does not improve on the accuracy of large clinical studies such as Fang et al. [1], and it is not designed to. It applies standard CNNs to a small public dataset, with emphasis on how the evaluation is done:
- the dataset is audited before modelling;
- images are kept in suspected-person groups across splits;
- model selection and thresholds use development data only;
- the test set is evaluated once;
- uncertainty and limitations are reported openly.

Table 2 summarises selected related studies.

**Table 2. Summary of selected related pterygium AI studies.** Values are from the primary papers as recorded in `LITERATURE_MATRIX.csv`. NR = not reported in the text we accessed.

| Study | Access | Task | Images / data | Acquisition | Patient-level separation | External validation | Headline result |
|---|---|---|---|---|---|---|---|
| Fang 2022 [1] | Full text | Any / referable pterygium | ~9,443 images (dev 2,503; internal test 629; external 2,610 + 3,701) | Slit lamp; hand-held camera | Yes | Yes (2 sets) | Any-pterygium AUC: internal 99.5%; external 99.1% and 99.7% |
| Xu 2021 [9] | Full text | Normal / observation / operation | 1,220 (1 per patient) | Slit-lamp camera | Effectively (1 image per patient) | No | Accuracy 94.68% |
| Zhu 2022 [10] | Full text | Detection + segmentation | 734 train / 300 test | Slit lamp | NR | No | VGG16 accuracy 99% |
| Liu 2024 [12] | Full text | Detection, segmentation, grading I–III | 20,987 slit-lamp + 1,094 smartphone | Slit lamp + smartphone | Not stated (image-level split) | No | Grading AUC 0.9295 |
| Moreno-Lozano 2024 [17] | Full text | 3-class severity; 5 CNNs | 540 | Slit lamp + mobile | NR | No | SE-ResNeXt50 accuracy 92% |
| Gan 2022 [18] | Full text | Surgery vs non-surgery | 172 | Slit lamp | Yes | No | Test AUC 0.980 (n = 34) |
| Hung 2022 [19] | Full text | Presence, grade, recurrence | 237 eyes / 134 patients | Slit lamp | NR | No | Recurrence sensitivity 66.67% (95% CI 9.43–99.16; 3 recurrences in test) |
| Ji 2025 [21] | Full text | Segmentation + geometric grade | 434 + 125-case grading set | Slit lamp | NR (image-level) | No | Grade κ 0.89 |
| Casagrande 2025 [13] | Full text | Detection, field setting | 170 train / 124 test | Smartphone | Yes | Prospective, same region | AUC 0.91 |
| Sakata 2026 [14] | Abstract | Multi-condition incl. pterygium | 1,491 + 299 external | Slit lamp | NR | Yes | Pterygium AUC 0.984 |
| Tiong 2025 [16] | Full text | Meta-analysis, 20 studies | 45,913 images | Mixed | — | — | Detection sensitivity 98.1%, specificity 99.1% |
| **This study** | — | Pterygium vs "No Pterygium" label | 338 (dev 271, test 67) | External eye photographs; device undocumented | By *suspected* person (unconfirmed) | No | ConvNeXt-Tiny test AUC 0.969 (0.924–0.997) |

**[VERIFY]** The Fang image total. `EXISTING_SYSTEMS_AND_NOVELTY.md` gives "about 10,000"; the matrix gives ~9,443. The matrix value is used here.

---

## 3. MATERIALS AND METHODS

### 3.1 Study overview

This is a retrospective, internal-validation study of binary image classification: *Pterygium* versus *No Pterygium*, as labelled in the source dataset. The workflow had five stages (Figure 1):
1. A dataset audit.
2. A group-aware split into a development set and a locked test set.
3. Training and five-fold cross-validation of six CNNs and three baselines on the development set.
4. Freezing of the selection protocol, then one evaluation on the locked test set.
5. Post-hoc analyses that did not alter the frozen models: seed stability, Grad-CAM, occlusion, error analysis and a source-confounding audit.

A separate, exploratory analysis of a hospital clinical dataset is described in Section 3.19. It is not linked to the image data.

**Software and hardware**
- Python 3.10, PyTorch 2.5.1 (CUDA 12.4), torchvision 0.20.1, scikit-learn 1.6.0 and LightGBM 4.7.0.
- A single NVIDIA RTX 2050 GPU (4 GB).

**[VERIFY]** Whether code will be released, and where.

### 3.2 Dataset

We used the BR-Pterygium dataset, exported from Roboflow Universe (`universe.roboflow.com/mauro-gobira/br-pterygium-dataset`, CC BY 4.0) [34].
- **Exports:** two exports (v1 and v2) were available locally. They are byte-identical and differ only in their train/valid/test assignment.
- **Content:** 338 unique images, 138 in the *Pterygium* folder and 200 in the *No Pterygium* folder.
- **Labels:** folder-level presence or absence only. There are no severity labels, lesion masks, patient identifiers, laterality or clinical data.
- **Pre-processing already applied by Roboflow** (from the export README):
  - auto-orientation with stripping of EXIF orientation data;
  - stretching of every image to 640×640;
  - no augmentation.

**What is unknown.** The dataset's provenance is undocumented. We do not know:
- the acquisition device or devices;
- the clinical setting;
- who assigned the labels, or what reference standard they used;
- whether consent was obtained.

Our visual inspection suggests close-up external photographs of the eye and periocular region rather than slit-lamp images. This is an observation, not documentation. The "No Pterygium" class is not documented as "healthy"; some of its images show other findings (Section 4.2).

**Possible link to a published study.** The uploader's name matches a co-author of Casagrande et al. [13]. However, the image counts reported in that study (170 training and 124 test images) do not match the 338 images here, and we could not confirm any relationship. An older "Brazil Pterygium" image database [35] differs in resolution. Its relationship to BR-Pterygium is also unconfirmed. **[REFERENCE TO VERIFY]** We could not access the Roboflow page itself.

### 3.3 Dataset quality assessment

**Integrity checks.** All 338 images were checked for decodability, format and dimensions. Their SHA-256 hashes were also computed.

**Filename check.** Filenames were inspected for information about the label.

**Non-clinical visual review of labels.** Every image was reviewed at thumbnail resolution, and flagged images were re-reviewed as 640-pixel eye-region crops.
- The reviewer was not clinical, and the review was AI-assisted. **[VERIFY wording]**
- Images were flagged for ophthalmologist review when:
  - the labelled lesion was not apparent;
  - the label was uncertain;
  - a "No Pterygium" image showed a possible limbal lesion or another finding;
  - the image was blurred.
- **No label was changed** as a result of this review.

### 3.4 Duplicate and suspected person-overlap investigation

**Duplicate screening.** All 56,953 image pairs were compared using:
- cryptographic hashes (MD5 and SHA-256);
- perceptual hashes (pHash, dHash, aHash and wHash);
- the pHash of the mirrored image;
- normalised cross-correlation of 64×64 thumbnails.

In addition, ORB keypoint matching with RANSAC homography was run on the 20,022 pairs that were closest on any of these signals. This step detects crops, resizes and re-shots of the same scene.

**Suspected same-person images.** The dataset has no patient identifiers. We therefore looked for suspected same-person images, for example both eyes of one person, using three sources of evidence:
1. adjacent sequence numbers within a class, together with `patient_N_left/right` naming;
2. mutual nearest neighbours under a colour and texture descriptor (HSV and local binary patterns), including pairs across the two classes;
3. visual comparison of every candidate: 323 adjacent pairs and 199 appearance-based pairs.

Each suspected pair was rated high, moderate or low confidence. **This screening was non-clinical, and none of the pairs is confirmed.** Pairs outside adjacent numbers and outside the top appearance neighbours were not compared systematically, so recall is unknown.

### 3.5 Leakage-aware dataset splitting

**Groups.** Suspected-person groups were formed as connected components of the high- and moderate-confidence pairs. All other images were singletons. This gave 283 groups.

**Locked test set.** One fold of a five-fold `StratifiedGroupKFold` (shuffled, random state 20260929) was held out as the locked test set: 67 images (28 Pterygium, 39 No Pterygium) in 56 groups.

**Development set.** The remaining 271 images (110 Pterygium, 161 No Pterygium; 227 groups) were divided into five grouped, stratified cross-validation folds (random state 20260930) of 51–57 images each.

**Checks and flags.**
- The splitting script asserts that no group crosses the development/test boundary or any cross-validation fold.
- One test image has a low-confidence suspected link to a development image. It was flagged for a sensitivity analysis but not moved.

**Discarded splits.** The original Roboflow splits were not used:
- the v2 validation split contains only 2 Pterygium images;
- 27 high- or moderate-confidence suspected pairs cross the v1 train/valid boundary, and 28 cross the v2 splits.

Filenames were never stored in the split manifest or passed to any model.

**Freeze record.** The SHA-256 of the split manifest (`8159deb5…`) was recorded in the frozen protocol.

### 3.6 Image preprocessing

The same preprocessing was used for development evaluation and test evaluation:
1. Each image was decoded and converted to RGB.
2. It was resized to 256×256 with bicubic interpolation. The aspect ratio was not preserved, which is consistent with the already-stretched source images.
3. It was then resized to 224×224 with antialiasing, converted to floating point, and normalised with ImageNet mean and standard deviation.

### 3.7 Data augmentation

Augmentation was applied to training images only:
- random resized crop to 224 pixels (scale 0.85–1.0, aspect ratio 0.95–1.05);
- horizontal flip (p = 0.5);
- random affine transformation (rotation ±10°, translation 5%);
- colour jitter: brightness 0.15, contrast 0.15, saturation 0.10.

Two transformations were deliberately not used:
- **Hue was not changed**, because redness and vascularity are part of the lesion's appearance.
- **No blur or noise was added**, so that fine fibrovascular detail was preserved.

No resampling or synthetic data were used.

### 3.8 CNN architectures

Six torchvision architectures were initialised with ImageNet weights. In each, the final classification layer was replaced by a two-class linear layer.

| Architecture | ImageNet weights | New head |
|---|---|---|
| ResNet18 | IMAGENET1K_V1 | Linear(512, 2) |
| ResNet50 | IMAGENET1K_V2 | Linear(2048, 2) |
| DenseNet121 | IMAGENET1K_V1 | Linear(1024, 2) |
| EfficientNet-B0 | IMAGENET1K_V1 | Linear(1280, 2) |
| MobileNetV3-Large | IMAGENET1K_V2 | Linear(1280, 2) |
| ConvNeXt-Tiny | IMAGENET1K_V1 | Linear(768, 2) |

[REFERENCE TO VERIFY] The original papers for ResNet, DenseNet, EfficientNet, MobileNetV3, ConvNeXt and ImageNet are not in the literature matrix and still need to be added.

### 3.9 Baseline models

Three baselines were run on the same folds:
1. **Majority class:** predicts the prevalence of the training fold.
2. **Hand-crafted colour and texture features with logistic regression:**
   - features: HSV histograms, CIELAB a* redness, brightness, contrast and sharpness;
   - the features were standardised and fed to a class-balanced logistic regression.
3. **Frozen ImageNet ResNet18 features with logistic regression:** penultimate-layer features from a ResNet18 that was not fine-tuned.

### 3.10 Model training

All six CNNs were fine-tuned end to end with one identical recipe:
- **Optimiser:** AdamW, learning rate 1×10⁻⁴, weight decay 1×10⁻⁴.
- **Schedule:** linear warm-up for 2 epochs, then cosine decay over at most 30 epochs.
- **Batch and precision:** batch size 16, with mixed precision.
- **Loss:** cross-entropy, weighted by the inverse class frequency of each training fold.
- **Early stopping:** on validation loss with a patience of 8 epochs. The checkpoint with the lowest validation loss was kept.
- **Determinism:** seeds were fixed per fold, and cuDNN ran in deterministic mode.

The locked test images were never loaded during training. No hyperparameter search was performed. **[VERIFY]** Whether the recipe values were taken from a prior source or chosen a priori. The repository records them as fixed in the configuration file; it does not state where they came from.

### 3.11 Model selection

Each development image received an out-of-fold (OOF) probability from the fold model that had not seen it. Metrics were computed on the 271 pooled OOF predictions.

**Selection rule (fixed in advance).** Choose the fine-tuned CNN with the highest development OOF ROC-AUC. Development sensitivity, specificity and Brier score were secondary criteria.

**Operating threshold.** For each model, the threshold was set by Youden's J on its pooled development OOF predictions. [REFERENCE TO VERIFY: Youden 1950] The threshold was never tuned on test data.

**Freeze.** The thresholds, the selected model, and the SHA-256 hashes of the configuration file and split manifest were written to a protocol file at 2026-09-29 18:37:24 UTC. This was before the locked test set was evaluated. ConvNeXt-Tiny was selected, with a threshold of 0.37327594.

### 3.12 Five-fold ensemble

For each architecture, the final model is the mean predicted probability of its five fold checkpoints. This ensemble was used for the locked test evaluation, and its output was compared with the frozen threshold.

Development OOF predictions, by contrast, each come from a single fold model. Development and test estimates are therefore not directly comparable (see Section 5.3).

### 3.13 Multi-seed stability analysis

**Design.** The four leading architectures (ConvNeXt-Tiny, DenseNet121, ResNet50, EfficientNet-B0) were re-run with seeds 20261001 (the primary seed), 20261002 and 20261003, giving 12 runs. Only the seed changed; the splits, folds, preprocessing, augmentation, recipe and threshold rule were identical.

**Reported per model:** the mean and SD (ddof = 1) of development OOF AUC and secondary metrics across seeds, and paired AUC differences with group-bootstrap CIs.

**Timing.** This analysis was run **after** the locked test evaluation, on development data only. It did not influence model selection, and the test set was not used. **[VERIFY]** That reviewers will accept this ordering; it is stated here for transparency.

### 3.14 Locked-test evaluation

The evaluation script checks three things before running:
- the protocol file exists;
- the configuration hash is unchanged;
- the test set has not been evaluated before.

All nine models were then scored once on the 67 test images with their frozen thresholds, and a lock file was written (2026-09-29 18:39:47 UTC). Further evaluation runs are refused.

Two subsets were pre-specified for sensitivity analysis:
- excluding the 3 label-ambiguous test images;
- excluding the 1 image with a low-confidence link to development data.

Both were computed from the stored predictions, without re-running any model.

### 3.15 Statistical analysis

**Metrics.**
- Threshold-free: ROC-AUC and PR-AUC (average precision).
- At the frozen threshold: sensitivity, specificity, PPV, NPV, F1, accuracy and balanced accuracy.
- Calibration: Brier score and expected calibration error (10 bins).

**Confidence intervals.** 95% CIs are percentile intervals from 2,000 bootstrap resamples. Whole suspected-person groups were resampled, so that correlated images were not treated as independent; resamples containing a single class were skipped.

**Paired comparisons.** Paired differences between models used the same resampled groups for both models. The primary ConvNeXt-Tiny versus DenseNet121 comparison used 5,000 resamples.

**No formal hypothesis tests** were run across seeds, because three seeds are too few.

### 3.16 Grad-CAM analysis

**Method.** Grad-CAM maps were computed for the *Pterygium* logit at the last spatial feature stage of ConvNeXt-Tiny and DenseNet121 [REFERENCE TO VERIFY: Selvaraju et al., Grad-CAM]. They were upsampled to 224 pixels, normalised, and averaged over the five fold models, on the 67 test images.

**Region statistics.** No lesion masks exist, so we used geometric proxies:
- the share of map mass inside a central ellipse used as an eye-region proxy (semi-axes 40% of width and 25% of height);
- the share inside a central 60% box;
- the share inside the outer 10% border band;
- whether the map's peak fell inside the ellipse.

**Visual review.** A non-clinical reviewer examined every false positive and false negative, plus six random true positives and six random true negatives.

**Preprocessing note.** The research Grad-CAM script loaded test images directly at 224 pixels, while predictions used the 256→224 path. The two differ only in resampling. **[VERIFY]** The size of the resulting difference is recorded in `research/final/README.md` §11.

### 3.17 Occlusion analysis

The frozen fold checkpoints were applied to perturbed copies of each image, which were held in memory only. Masked pixels were filled with the image's own mean colour. Six perturbations were tested:

| Code | Perturbation |
|---|---|
| A | Central 60% crop, resized back to 224 pixels |
| B | Keep the central 60% box only |
| C | Keep the eye-ellipse proxy only |
| D | Mask a 10% border band |
| E | Hide the central 60% box |
| F | Hide the eye ellipse |

**Parity check.** Before any perturbation, the unperturbed condition had to reproduce the stored predictions: to within 1×10⁻⁴ on the test set, and to within 0.003 on the development set because of mixed-precision differences.

**Evaluation.** The analysis was run on the development set (OOF) and the test set. Metrics were computed at the frozen thresholds. This is a derived analysis; nothing was selected from it.

### 3.18 Source-confounding audit

We tested whether the two classes differ in low-level properties that could reflect acquisition or processing rather than disease. The audit made no model prediction.

**Properties measured.** Forty-four properties in six families:
- file and encoding;
- geometry and resampling, including a spectral "stretch signature";
- brightness and exposure;
- colour;
- sharpness and noise;
- border and framing.

Filenames were not used as features.

**Statistics.**
- **Effect size:** Cliff's δ (2·AUC − 1). [REFERENCE TO VERIFY: Cliff's δ magnitude thresholds, Romano et al. 2006]
- **Confidence intervals:** 95% CIs from 2,000 suspected-person-group bootstrap resamples.
- **Testing:** Mann–Whitney U tests, with Benjamini–Hochberg false-discovery-rate correction across the 36 non-constant numeric features. [REFERENCE TO VERIFY: Benjamini–Hochberg 1995]
- **Decision rule (fixed before the run):** a feature counted as a material confounding signal only if its effect was at least medium (|δ| ≥ 0.33) **and** it survived FDR correction.

**Data.** All 338 images were analysed, including the locked test images. This was allowed because the audit measures a property of the dataset and applies no model. The development split alone (n = 271) was also analysed.

### 3.19 Exploratory clinical-data analysis

> **[GUIDE APPROVAL REQUIRED]** Recommendation: move this section and Section 4.11 to **supplementary material**, or to a separate short report. The analysis uses a different population, has a different target and no images, and its ethics status is unconfirmed. Keeping it in the main text risks confusing the paper's focus on detection.

**Data.** A hospital clinical spreadsheet was available, with pre-operative clinical variables for pterygium patients who had surgery. [INSTITUTION INFORMATION] [ETHICS INFORMATION REQUIRED]
- It contains **no images** and no references to images.
- It **cannot be linked** to BR-Pterygium: the two datasets have no common patient, eye or visit identifier.
- The recorded grading scale (values 1, 1-2, 2, 2-3, 3, 4) is **not documented**. We treated the grades only as ordered labels and did **not** interpret them as mild, moderate or severe.
- All records are surgical cases; there is no non-surgical comparison group.

**Analysis set.** After rows without a medical record number and duplicate eye rows were excluded, the strict set contained 277 eyes from 207 patients with recorded grades 1, 2 or 3.

**Models.** We compared, in exploratory fashion, how well pre-operative variables predict the recorded grade:
- baselines: majority class and stratified random;
- multinomial logistic regression;
- proportional-odds ordinal logistic regression;
- random forest;
- LightGBM;
- RBF-kernel SVM.

**Features:** age, sex, visual acuity, refraction, lens status and symptom duration.

**Validation:** five-fold cross-validation grouped by patient, repeated with five seeds. Hyperparameters were fixed in advance, and all preprocessing was fitted inside each training fold.

**Metrics:** the primary metric was macro-F1. Quadratic-weighted kappa (QWK), balanced accuracy and accuracy were also reported.

**What was not produced:**
- **No final clinical model was fitted or saved**; only cross-validated estimates were produced.
- **No multimodal image + clinical model was trained.** A valid one would need image, patient, eye and visit linkage, which does not exist.

### 3.20 Ethical considerations and data limitations

**BR-Pterygium.** It is a public dataset released under CC BY 4.0. Its original collection, consent and labelling procedures are undocumented. **[ETHICS INFORMATION REQUIRED]** Whether institutional review is needed for secondary use of this public dataset.

**Figures with eye images.** Figures containing BR eye images should not be published until licence, attribution and consent have been confirmed.

**Hospital data.** **[ETHICS INFORMATION REQUIRED]** Ethics approval or waiver, consent, and data-use permission for the hospital clinical data have **not** been confirmed in the project records. The hospital analysis must not be published until they are.

---

## 4. RESULTS

### 4.1 Dataset characteristics

**Table 1. Dataset characteristics.**

| Item | Value |
|---|---|
| Source | BR-Pterygium, Roboflow Universe, CC BY 4.0 [34] |
| Unique images | 338 (unique SHA-256) |
| Pterygium / No Pterygium | 138 / 200 |
| Image size | 640×640 RGB (stretched by the export) |
| Metadata | None (EXIF stripped); no patient ID, laterality or device |
| Labels | Folder-level presence/absence; labeller and reference standard undocumented |
| Suspected same-person pairs | 61 (41 high, 14 moderate, 6 low confidence); not confirmed |
| Pairs used for grouping | 55 (high + moderate), involving 108 images |
| Suspected-person groups | 283; 5 contain both labels |
| Development set | 271 images (110 P / 161 N), 227 groups, 5 folds |
| Locked test set | 67 images (28 P / 39 N), 56 groups |
| Images flagged for label review | 35, of which 22 label-ambiguous; 4 blur flags; no labels changed |

### 4.2 Dataset quality and leakage audit

**Integrity.** All images decoded correctly, and all 338 SHA-256 hashes were unique.

**Duplicates.**
- No identical files, resized copies, renamed copies or near-identical images were found.
- The highest number of ORB inliers for any pair was 28, and the top pair showed two different people.
- Eighteen pairs fell within a pHash distance of 8. On visual inspection, all 18 showed different people; these were false positives caused by the uniform framing of the images.

**Filenames.** A filename prefix meaning "copy of" (`Cópia de`, transliterated to `Co-pia-de-`) appeared on all 138 Pterygium files and on none of the 200 No Pterygium files. Any pipeline that reads filenames could therefore learn the label directly. Filenames were excluded from all manifests and models.

**Suspected same-person images.**
- 61 pairs were identified (41 high, 14 moderate, 6 low confidence).
- Five pairs, all at high or moderate confidence, cross the two classes. This would fit unilateral disease, with one eye labelled Pterygium and the other No Pterygium.
- Many No-Pterygium images came in consecutive same-person pairs. This would fit both eyes of control subjects being photographed.
- The original Roboflow splits separated 27–28 of the high- or moderate-confidence pairs across their train/validation/test boundaries.

**Label review.** 35 images were flagged for ophthalmologist review. Of these, 22 were label-ambiguous:
- Pterygium images in which the lesion was not apparent or was uncertain;
- No Pterygium images with a possible limbal lesion.

Four images were blur-flagged. Fingers retracting the eyelids were visible in about 27 images, in similar proportions in both classes.

### 4.3 CNN comparison

Table 3 reports development OOF and locked-test performance.

On the development set:
- ConvNeXt-Tiny had the highest OOF AUC (0.957, 95% CI 0.928–0.981), followed by DenseNet121 (0.892) and ResNet50 (0.884). ConvNeXt-Tiny was therefore selected under the pre-specified rule.
- At its development threshold, ConvNeXt-Tiny had a sensitivity of 0.909, a specificity of 0.919 and a Brier score of 0.071.

**Table 3. Comparison of CNN architectures and baselines.** AUC with 95% group-bootstrap CI. Development: OOF predictions, n = 271, primary seed. Test: locked set, n = 67, evaluated once. Thresholds are each model's frozen Youden threshold on development data.

| Model | Threshold | Dev OOF AUC [95% CI] | Dev sens / spec | Dev Brier | Test AUC [95% CI] |
|---|---:|---|---|---:|---|
| **ConvNeXt-Tiny** (selected) | 0.373 | **0.957 [0.928, 0.981]** | 0.909 / 0.919 | 0.071 | **0.969 [0.924, 0.997]** |
| DenseNet121 | 0.327 | 0.892 [0.850, 0.929] | 0.882 / 0.745 | 0.130 | 0.967 [0.915, 0.999] |
| ResNet50 | 0.586 | 0.884 [0.837, 0.924] | 0.736 / 0.901 | 0.137 | 0.922 [0.842, 0.980] |
| MobileNetV3-Large | 0.584 | 0.852 [0.802, 0.896] | 0.609 / 0.938 | 0.153 | 0.936 [0.859, 0.989] |
| EfficientNet-B0 | 0.535 | 0.834 [0.782, 0.885] | 0.673 / 0.851 | 0.160 | 0.797 [0.670, 0.899] |
| ResNet18 | 0.566 | 0.833 [0.782, 0.879] | 0.764 / 0.783 | 0.172 | 0.892 [0.798, 0.964] |
| Frozen ResNet18 + LR | 0.437 | 0.757 [0.697, 0.815] | 0.718 / 0.702 | 0.232 | 0.762 [0.644, 0.865] |
| Hand-crafted + LR | 0.498 | 0.527 [0.455, 0.595] | 0.500 / 0.627 | 0.290 | 0.566 [0.420, 0.715] |
| Majority class | 0.500 | 0.463 † | 0.000 / 1.000 | 0.242 | 0.500 |

† The majority baseline outputs each training fold's prevalence as a constant. Pooling these fold-specific constants gives an AUC slightly below 0.5.

[TABLE TO INSERT] The full version, with PR-AUC, PPV, NPV, F1, balanced accuracy, ECE and confusion counts, is in `research/final/MODEL_RESULTS_TABLE.md`, Tables 1 and 3. It may go in the supplement.

### 4.4 Baseline comparison

All six fine-tuned CNNs outperformed the three baselines on development AUC:
- **Hand-crafted colour/texture baseline:** close to chance (development 0.527; test 0.566).
- **Frozen ImageNet features with logistic regression:** intermediate (development 0.757; test 0.762).
- **Majority baseline:** no discrimination.

These results suggest that simple global colour and texture statistics separate the classes only weakly, and that fine-tuning adds substantially over generic ImageNet features on this dataset.

### 4.5 Multi-seed stability

Results are in Table 4. In summary:
- ConvNeXt-Tiny ranked first at all three seeds. Its lowest seed AUC (0.937) was higher than the highest seed AUC of any other model (0.913).
- EfficientNet-B0 ranked last at every seed.
- DenseNet121 and ResNet50 swapped second and third place and could not be told apart.
- AUC standard deviations across seeds were 0.009–0.014.
- Re-training at the primary seed reproduced the stored OOF probabilities exactly (maximum absolute difference 0.0).

**Paired margins.** Of the nine paired seed-level comparisons between ConvNeXt-Tiny and the other three models, eight had 95% CIs excluding zero. The exception was ConvNeXt-Tiny versus DenseNet121 at seed 20261002: +0.026 (−0.010 to +0.059).

**Table 4. Three-seed stability (development OOF, n = 271 per run; 12 of 12 runs completed).**

| Model | AUC by seed (20261001 / 02 / 03) | AUC mean ± SD | Sensitivity mean ± SD | Specificity mean ± SD | Brier mean ± SD |
|---|---|---|---|---|---|
| **ConvNeXt-Tiny** | 0.957 / 0.937 / 0.949 | **0.948 ± 0.010** | 0.921 ± 0.014 | 0.890 ± 0.026 | 0.077 ± 0.005 |
| DenseNet121 | 0.892 / 0.911 / 0.909 | 0.904 ± 0.010 | 0.876 ± 0.010 | 0.799 ± 0.047 | 0.122 ± 0.007 |
| ResNet50 | 0.884 / 0.898 / 0.913 | 0.898 ± 0.014 | 0.791 ± 0.066 | 0.872 ± 0.061 | 0.127 ± 0.011 |
| EfficientNet-B0 | 0.834 / 0.853 / 0.844 | 0.844 ± 0.009 | 0.730 ± 0.055 | 0.830 ± 0.026 | 0.153 ± 0.007 |

ResNet18 and MobileNetV3-Large were run at the primary seed only.

**Paired ConvNeXt-Tiny AUC margin per seed** [95% group-bootstrap CI]:

| Comparison | Seed 20261001 | Seed 20261002 | Seed 20261003 |
|---|---|---|---|
| − DenseNet121 | +0.065 [+0.035, +0.098] | +0.026 [−0.010, +0.059] | +0.040 [+0.011, +0.073] |
| − ResNet50 | +0.073 [+0.040, +0.110] | +0.039 [+0.001, +0.071] | +0.036 [+0.009, +0.067] |
| − EfficientNet-B0 | +0.123 [+0.081, +0.166] | +0.085 [+0.045, +0.128] | +0.105 [+0.062, +0.149] |

### 4.6 Locked-test performance

Results for all nine models are in Table 5. The selected model, ConvNeXt-Tiny, reached:
- AUC 0.969 (0.924–0.997);
- sensitivity 0.857 (0.708–0.967);
- specificity 0.923 (0.833–1.000);
- 24 true positives, 4 false negatives, 36 true negatives and 3 false positives (Figure 5).

**Pre-specified subsets:**
- Excluding the 3 label-ambiguous test images: sensitivity 0.852, specificity 0.919.
- Excluding the 1 image with a low-confidence link to development data: sensitivity 0.857, specificity 0.921.

**Higher test than development AUC.** Several CNNs scored higher on test than on development; for example, ResNet18 scored 0.892 on test against 0.833 on development. Two factors probably contribute: the test set is small, with CIs spanning 0.1–0.2 in AUC, and test predictions come from a five-model ensemble while development predictions come from single fold models.

**Table 5. Locked-test performance (n = 67; 28 Pterygium / 39 No Pterygium; evaluated once on 2026-09-29).** 95% CIs from 2,000 group-bootstrap resamples. Thresholds frozen on development data.

| Model | ROC-AUC [95% CI] | Sensitivity [95% CI] | Specificity [95% CI] | PPV | NPV | Brier | TP / FN / TN / FP |
|---|---|---|---|---:|---:|---:|---|
| **ConvNeXt-Tiny** (selected) | **0.969 [0.924, 0.997]** | 0.857 [0.708, 0.967] | 0.923 [0.833, 1.000] | 0.889 | 0.900 | 0.066 | 24 / 4 / 36 / 3 |
| DenseNet121 | 0.967 [0.915, 0.999] | 0.964 [0.885, 1.000] | 0.795 [0.650, 0.929] | 0.771 | 0.969 | 0.079 | 27 / 1 / 31 / 8 |
| MobileNetV3-Large | 0.936 [0.859, 0.989] | 0.821 [0.682, 0.958] | 0.872 [0.767, 0.970] | 0.821 | 0.872 | 0.119 | 23 / 5 / 34 / 5 |
| ResNet50 | 0.922 [0.842, 0.980] | 0.679 [0.500, 0.849] | 0.923 [0.838, 1.000] | 0.864 | 0.800 | 0.116 | 19 / 9 / 36 / 3 |
| ResNet18 | 0.892 [0.798, 0.964] | 0.750 [0.571, 0.926] | 0.821 [0.682, 0.946] | 0.750 | 0.821 | 0.142 | 21 / 7 / 32 / 7 |
| EfficientNet-B0 | 0.797 [0.670, 0.899] | 0.643 [0.448, 0.826] | 0.718 [0.564, 0.854] | 0.621 | 0.737 | 0.190 | 18 / 10 / 28 / 11 |
| Frozen ResNet18 + LR | 0.762 [0.644, 0.865] | 0.643 [0.454, 0.815] | 0.667 [0.515, 0.811] | 0.581 | 0.722 | 0.265 | 18 / 10 / 26 / 13 |
| Hand-crafted + LR | 0.566 [0.420, 0.715] | 0.607 [0.429, 0.781] | 0.564 [0.400, 0.739] | 0.500 | 0.667 | 0.261 | 17 / 11 / 22 / 17 |
| Majority class | 0.500 | 0.000 | 1.000 | – | 0.582 | 0.243 | 0 / 28 / 39 / 0 |

### 4.7 ConvNeXt and DenseNet comparison

**Development.** ConvNeXt-Tiny was ahead of DenseNet121 on the primary seed:
- AUC difference +0.065 (+0.035 to +0.097);
- specificity difference +0.174 (+0.109 to +0.241);
- Brier difference −0.058 (−0.080 to −0.038).

**Locked test.** No difference could be resolved:
- AUC difference +0.002 (−0.035 to +0.045);
- sensitivity difference −0.107 (−0.240 to 0.000);
- specificity difference +0.128 (0.000 to +0.283).

Every paired CI on the test set included zero.

**Operating points.** At their development-derived thresholds, the two models make different trade-offs. DenseNet121 missed one pterygium image but produced eight false positives. ConvNeXt-Tiny missed four but produced three false positives.

We therefore **do not claim** that ConvNeXt-Tiny is statistically superior to DenseNet121 on the test set. It was selected by the pre-specified development rule, and that rule is the basis of the selection.

### 4.8 Grad-CAM findings

**ConvNeXt-Tiny, true positives (n = 24):**
- The peak of the map fell inside the eye-region ellipse in 24 of 24 images.
- On average, 64% of the map's mass lay inside the ellipse. Uniform attention would put 31% there.
- 11% of the mass lay in the border band.

DenseNet121 showed the same pattern: 65% of the mass in the ellipse, with the peak inside it in 26 of 27 true positives.

**ConvNeXt-Tiny, true negatives.** Maps were weak and diffuse over periocular skin, brow and image corners, with 26% of the mass in the ellipse.

**ConvNeXt-Tiny, errors (non-clinical visual review):**
- **False positives:** two of the three were lid-retraction images, and two of the three were blur-flagged.
- **False negatives:** attention often fell off the lesion, onto the eyelid, brow or lateral canthus.

**Limits.** At this resolution (a 7×7 feature grid upsampled to 224 pixels), the conjunctiva, limbus and cornea cannot be distinguished reliably. Grad-CAM is a qualitative aid. It **does not show** that the model uses the lesion itself.

### 4.9 Occlusion findings

Results for ConvNeXt-Tiny on the test set are in the table below.
- **Hiding the centre** (E: central box; F: eye ellipse) reduced AUC to 0.535 and 0.471, which is chance level.
- **Keeping only the centre** (B, C, D) left AUC within about 0.02 of the original.
- The development set and DenseNet121 showed the same pattern: AUC with the centre hidden was 0.47–0.54 for both models on both sets.

| ConvNeXt-Tiny, locked test | ROC-AUC | Sensitivity | Specificity | Flip rate |
|---|---:|---:|---:|---:|
| Original | 0.969 | 0.857 | 0.923 | 0 |
| A: central crop, resized | 0.972 | 0.893 | 0.872 | 0.045 |
| B: keep central box | 0.960 | 0.893 | 0.872 | 0.045 |
| C: keep eye ellipse | 0.961 | 0.857 | 0.897 | 0.015 |
| D: mask 10% border | 0.976 | 0.893 | 0.923 | 0.015 |
| **E: hide central box** | **0.535** | 0.964 | 0.077 | 0.567 |
| **F: hide eye ellipse** | **0.471** | 0.893 | 0.154 | 0.522 |

**DenseNet121 and framing.** DenseNet121 was more sensitive to framing than ConvNeXt-Tiny. Under the central crop (A), its test specificity fell from 0.795 to 0.513 and its development specificity from 0.745 to 0.416. ConvNeXt-Tiny's test specificity under the same crop fell only from 0.923 to 0.872.

**Interpreting the hidden-centre outputs.** With the centre hidden, both models produced outputs on images unlike anything seen in training. Their thresholded predictions there (for example, ConvNeXt-Tiny specificity 0.08–0.28) do not measure a lesion signal.

[FIGURE TO INSERT] Figure 7.

### 4.10 Source-confounding audit

**File and encoding.** Every image in both classes had the same dimensions, JPEG quantisation table and chroma subsampling, and none had EXIF or ICC data. Because the public export re-encoded every image, this tells us nothing about the original sources.

**Naming series.** Both of the dataset's naming series occurred in both classes. The "copy of" prefix occurred only in the Pterygium class.

**Pixel-level properties.**
- No feature reached a medium or large effect.
- The largest effect was the red/green ratio (Cliff's δ = +0.207, 95% CI +0.069 to +0.336). This corresponds to a single-feature AUC of about 0.60.
- Ten features had small effects (|δ| ≥ 0.147) with FDR q < 0.10. They covered redness, contrast, shadow level, a spectral stretch index and sharpness (Table 6). All other features were negligible.
- On the development split alone, the same features led, with similar sizes (largest δ = +0.251 for the red/green ratio). Again, no feature reached a medium or large effect.
- Distributions of the leading features were unimodal in both classes and overlapped heavily.

**Table 6. Source-confounding audit: features with small effects (full dataset, n = 338, 283 groups; |δ| ≥ 0.147 and FDR q < 0.10).** No feature reached a medium or large effect.

| Feature | Family | Median No / Pterygium | Cliff's δ [95% group-bootstrap CI] | BH q |
|---|---|---|---|---:|
| R/G ratio | Colour | 1.258 / 1.278 | +0.207 [+0.069, +0.336] | 0.029 |
| Border band a* (redness) | Border | 11.38 / 12.54 | +0.190 [+0.053, +0.324] | 0.029 |
| L* SD (global contrast) | Exposure | 16.77 / 16.23 | −0.188 [−0.319, −0.063] | 0.029 |
| L* 1st percentile (shadows) | Exposure | 13.58 / 15.56 | +0.187 [+0.056, +0.315] | 0.029 |
| a* mean (redness) | Colour | 11.91 / 13.07 | +0.184 [+0.043, +0.320] | 0.029 |
| G mean | Colour | 137.7 / 135.3 | −0.177 [−0.299, −0.036] | 0.034 |
| Log spectral cut-off ratio x/y (stretch signature) | Resampling | −0.357 / −0.337 | +0.174 [+0.035, +0.297] | 0.034 |
| HSV saturation | Colour | 0.273 / 0.286 | +0.157 [+0.010, +0.286] | 0.060 |
| Tenengrad (sharpness) | Sharpness | 9,086 / 9,743 | +0.155 [+0.025, +0.283] | 0.060 |
| Horizontal spectral cut-off | Resampling | 0.234 / 0.244 | +0.153 [+0.020, +0.285] | 0.060 |

### 4.11 Exploratory clinical-data findings

> **[GUIDE APPROVAL REQUIRED]** Recommended for supplementary material (see Section 3.19). **[ETHICS INFORMATION REQUIRED]** before any publication.

**Results.** On the strict set (277 eyes, 207 patients), the learned models beat both baselines on balanced accuracy, macro-F1 and QWK.
- **Best macro-F1:** random forest, 0.474 ± 0.022.
- **Best QWK:** ordinal logistic regression, 0.396 ± 0.021.
- **No learned model** beat the accuracy of always predicting the majority class (0.574).
- The learned models' confidence intervals overlapped, so they could not be distinguished from one another.
- By permutation importance, best-corrected visual acuity was the most informative feature. This is an association only.

**Interpretation.** Pre-operative variables appear to carry modest rank-order information about the recorded grade. This is not a validated severity classifier, and the clinical meaning of the grades is unknown.

**Supplementary Table S1. Exploratory recorded-grade models (strict set, 277 eyes / 207 patients).** Values are 5-seed means; the macro-F1 CI comes from a 2,000-resample patient bootstrap at seed 11.

| Model | Accuracy | Balanced accuracy | Macro-F1 (mean ± SD) [95% CI] | QWK (mean ± SD) |
|---|---:|---:|---|---|
| Majority baseline | 0.574 | 0.333 | 0.243 ± 0.000 [0.226, 0.259] | 0.000 |
| Stratified random | 0.414 | 0.327 | 0.326 ± 0.023 [0.288, 0.401] | −0.028 ± 0.056 |
| Multinomial logistic | 0.430 | 0.491 | 0.433 ± 0.019 [0.370, 0.491] | 0.362 ± 0.035 |
| Ordinal logistic (proportional odds) | 0.462 | 0.517 | 0.463 ± 0.016 [0.399, 0.524] | 0.396 ± 0.021 |
| Random forest | 0.506 | 0.482 | 0.474 ± 0.022 [0.406, 0.538] | 0.365 ± 0.029 |
| LightGBM | 0.488 | 0.482 | 0.463 ± 0.015 [0.409, 0.532] | 0.327 ± 0.018 |
| SVM (RBF) | 0.443 | 0.500 | 0.445 ± 0.015 [0.394, 0.513] | 0.367 ± 0.013 |

---

## 5. DISCUSSION

### 5.1 Principal findings

On a small public dataset, six ImageNet-pretrained CNNs fine-tuned with one recipe discriminated the dataset's pterygium labels far better than hand-crafted or frozen-feature baselines.

**ConvNeXt-Tiny**
- It was selected by a development-only rule fixed in advance.
- It ranked first at every seed.
- On the locked test set it reached an AUC of 0.969 (0.924–0.997), with sensitivity 0.857 and specificity 0.923.

**Comparison with DenseNet121.** The locked test set could not separate ConvNeXt-Tiny from DenseNet121. At their frozen thresholds, the two models offer different trade-offs between sensitivity and specificity.

**Occlusion and audit.** The occlusion analysis showed that both models need the central eye region; the periphery alone gave chance-level performance. The source-confounding audit found only small class differences in low-level image properties.

### 5.2 Comparison with previous pterygium detection studies

Our test AUC is similar to values reported elsewhere, for example AUC 0.99 or higher in Fang et al. [1], and pooled sensitivity and specificity of about 98–99% in Tiong et al. [16]. It is not better.

Direct comparison is not appropriate, for several reasons:
- **Images:** our images are external photographs from an undocumented source, not slit-lamp images from a characterised population.
- **Test size:** our test set has 67 images, against hundreds to thousands in larger studies [1].
- **CIs:** our confidence intervals are wide.
- **No shared data:** no model was evaluated on a common dataset.

Fang et al. [1] remain the strongest reference point for this task: individual-level separation, a test set not accessed during development, a threshold set on separate data, and two external test sets. Our protocol follows the same principles at a much smaller scale, adding grouped bootstrap intervals and seed variance. It lacks external validation, which is the most important feature of their design.

### 5.3 Interpretation of model performance

Three points affect how the numbers should be read:

1. **Development estimates are mildly optimistic.** The validation fold was used both for early stopping and for setting the threshold. This affects all models alike, so it should not change their ranking.

2. **Test and development estimates are not directly comparable.** Test predictions come from a five-model ensemble; development predictions come from single fold models. The test set is also small. Higher test than development AUC (Section 4.6) should not be read as evidence of better generalisation.

3. **Errors cluster on uncertain labels.** On the development set, ConvNeXt-Tiny's error rate was 32% (6/19) on label-ambiguous images and 7% (17/244) on unflagged images. This fits either label noise or genuinely hard cases. Only ophthalmologist review can tell which.

### 5.4 Importance of leakage-aware evaluation

The audit found three routes by which a careless pipeline could have produced optimistic results on this dataset:
- **Filenames:** a prefix that perfectly encodes the label.
- **Person overlap:** suspected same-person images that the original public splits had placed on both sides of the train/validation boundary.
- **Validation split:** an original validation split with only two positive images.

None of these would show up in a standard image-level split that ignores filenames and grouping.

We did not run a "leaky" comparison to measure how much each route would inflate performance. The size of the effect on this dataset is therefore unknown. **[GUIDE APPROVAL REQUIRED]** Whether such a comparison is worth adding as a clearly labelled secondary experiment; it would need new training runs.

**Remaining limits of the grouping.**
- The groups come from non-clinical visual screening and have not been confirmed.
- Their recall is unknown, and same-person images within the Pterygium class are probably under-detected.
- One suspected mixed-label pair in the test set received nearly identical low probabilities from ConvNeXt-Tiny (0.17 and 0.18), and the Pterygium eye was missed. This is consistent with person-level appearance influencing the output, but one pair proves nothing.

### 5.5 Model stability

The three-seed analysis supports the stability of the development ranking at the top and bottom:
- ConvNeXt-Tiny's range (0.937–0.957) lies entirely above every other model's range.
- EfficientNet-B0 was last at every seed.

The margin over DenseNet121 was consistent in direction, but at one seed its CI included zero.

All seeds used the same folds and the same inferred groups, so this analysis does not capture variation due to the split itself. Three seeds are also too few for a formal test across seeds.

### 5.6 Interpretability findings

Grad-CAM and occlusion agree that correct positive predictions depend on the central eye region. They also argue against a pure shortcut from periocular skin, eyebrows or background, at least as far as a geometric proxy can test this.

However:
- the "eye region" is a central ellipse, not a lesion mask;
- in lid-retraction images, fingers can fall inside it;
- the conjunctiva, limbus, cornea, lids and lashes are all inside it.

Several false positives focused on the conjunctiva near the canthus of eyes with other findings. This is consistent with the models responding to conjunctival appearance generally, not only to pterygium.

Neither method establishes that the model uses the lesion. Ophthalmologist-drawn lesion outlines would allow quantitative overlap measures and are needed for a stronger claim.

### 5.7 Source-confounding implications

**What the audit lowers.** It reduces the concern that a simple acquisition shortcut explains the results:
- low-level class differences were at most small;
- the multivariate colour/texture baseline was near chance;
- hiding the periphery did not reduce discrimination.

**What the audit cannot remove.** Because the public export stretched every image to 640×640 and stripped EXIF metadata, the most diagnostic evidence is gone: device model, native resolution and original compression. A difference in device that does not show up in colour or sharpness would not be detected.

**Competing explanations for the small differences** in redness and in a spectral stretch index:
- the lesion itself;
- differences between the patient populations of the two classes;
- acquisition.

The audit cannot separate these.

**Further steps:**
- Obtaining the original images from the curator would allow a direct check. **[GUIDE APPROVAL REQUIRED]**
- A multivariate shortcut probe on the audit features, using development data only, has been proposed but not run.

### 5.8 Clinical relevance

This study does not establish clinical utility:
- **Labels:** the model reproduces folder labels of unknown provenance, not a clinical reference standard.
- **"No Pterygium" class:** it is not documented as healthy eyes.
- **Calibration:** it was measured on 67 images only and depends on this dataset's prevalence. The probabilities should not be read as clinical risk.
- **Severity and treatment:** the image data contain no severity labels, so the model cannot grade severity or indicate surgery.

Any clinical use would need to follow external validation and would have to keep an ophthalmologist responsible for diagnosis. **[GUIDE APPROVAL REQUIRED]** Whether to mention the research demonstration interface that was built in the project. It is not evaluated here.

### 5.9 Generalizability

All evidence is internal to one small dataset from an undocumented source. Generalisation is unknown to:
- other cameras;
- slit-lamp images;
- other populations;
- clinical settings.

The most important next step is a single evaluation of the frozen ConvNeXt-Tiny on independent data, with DenseNet121 as a pre-declared comparator and no re-tuning. Possible sources include hospital anterior-segment photographs linked to records, or a public slit-lamp dataset such as SLID [36] once its licence and suitability are confirmed. **[GUIDE APPROVAL REQUIRED]**

### 5.10 Implications for future pterygium AI research

From this work and the reviewed literature [1, 16], we suggest that future pterygium AI studies should:
- report how training and test data are separated at the person level;
- fix thresholds before testing;
- report confidence intervals that account for correlated images;
- report run-to-run variance;
- state how public datasets were checked for filename, duplicate and person leakage.

**Multimodal studies.** Studies combining images with clinical data need linked image, patient, eye and visit records. They should also pre-specify image-only and clinical-only comparators, because fusion gains reported elsewhere in ophthalmology have been small or absent [26, 27]. Our project could not perform such a study because no linkage exists.

---

## 6. LIMITATIONS

1. **Single small dataset with undocumented provenance.** The dataset has 338 images. The labeller, reference standard, device, setting and consent are unknown, and the images may not be slit-lamp images.
2. **Small test set.** With 67 images, confidence intervals are wide: the test AUC CIs of the six CNNs are roughly 0.07–0.23 wide. The test set cannot separate the two best models.
3. **No external validation.** All results are internal.
4. **Unconfirmed person grouping.** The 61 suspected same-person pairs come from non-clinical visual screening, and their recall is unknown. If the grouping is wrong, leakage may remain and the bootstrap CIs may be misestimated.
5. **Labels not reviewed by a clinician.** Twenty-two images are label-ambiguous, and no ophthalmologist has reviewed them.
6. **Source confounding not excluded.** Pre-processing in the public export removed the metadata needed for a direct check.
7. **Interpretability is non-causal.** Grad-CAM and occlusion use geometric proxies, not lesion masks.
8. **Optimism in development estimates.** The validation fold drove both early stopping and threshold choice.
9. **Seed stability ran after the locked test.** It used development data only and did not affect selection, but it was not part of the pre-test protocol.
10. **No leaky-pipeline comparison.** The size of the leakage effect on this dataset was not measured.
11. **Case-control-like composition.** The dataset is a curated set of pterygium and non-pterygium images, which carries the patient-selection risk noted for this field [16].
12. **Hospital analysis.** If it is included, it rests on undocumented grades, a surgical-only cohort and unconfirmed ethics approval. It is unlinked to the image data and has no saved final model.
13. **Literature search.** It was a structured scoping search, not a systematic review. One screener carried it out; Scopus, Web of Science, Embase and native IEEE Xplore were not searched; and most papers were assessed at abstract or metadata level only.

---

## 7. CONCLUSION

On the public BR-Pterygium dataset, fine-tuned CNNs detected the dataset's pterygium labels well above simple baselines, under a group-aware protocol with development-only selection and a single locked test.
- ConvNeXt-Tiny was selected in advance by development AUC and ranked first at every seed. It reached a locked-test AUC of 0.969 (0.924–0.997).
- It was not distinguishable from DenseNet121 on that test set.

The dataset audit found filename and person-overlap routes to leakage. These are relevant to anyone using this dataset. Occlusion and Grad-CAM were consistent with the models relying on the central eye region.

These are internal results on a small dataset of uncertain provenance. External validation, clinician review of labels and confirmation of person grouping are needed before any clinical claim.

---

## REFERENCES

Numbered references are listed with full metadata in `RAW_PAPER_REFERENCE_LIST.md`. All are taken from `LITERATURE_MATRIX.csv`, apart from [34], the dataset citation, which comes from the local Roboflow README.

1. Fang X, et al. 2022. *Br J Ophthalmol.* 10.1136/bjophthalmol-2021-318866
2. Han SB, et al. 2016. *Cornea.* 10.1097/ICO.0000000000000728
3. Tang Y, et al. 2020. *Sci Rep.* 10.1038/s41598-020-61959-3
4. Chen S, et al. 2025. *Sci Rep.* 10.1038/s41598-025-90433-1
5. Shao Y, et al. 2023. *Int J Ophthalmol.* 10.18240/ijo.2023.09.03
6. Nguyen T, et al. 2024. *Cont Lens Anterior Eye.* 10.1016/j.clae.2024.102284
7. Chen B, et al. 2023. *Int J Ophthalmol.* 10.18240/ijo.2023.09.04
8. Abdani SR, et al. 2022. *Diagnostics.* 10.3390/diagnostics12030639
9. Xu W, et al. 2021. *Front Psychol.* 10.3389/fpsyg.2021.759229
10. Zhu S, et al. 2022. *J Healthc Eng.* 10.1155/2022/3942110
11. Zamani NSM, et al. 2020. *IEEE Access.* 10.1109/access.2020.3030787
12. Liu Y, et al. 2024. *Br J Ophthalmol.* 10.1136/bjo-2022-322552
13. Casagrande D, et al. 2025. *Arq Bras Oftalmol.* 10.5935/0004-2749.2025-0053
14. Sakata R, et al. 2026. *Am J Ophthalmol.* 10.1016/j.ajo.2026.02.033
15. Liu Y, et al. 2026. *BMC Med.* 10.1186/s12916-026-04905-w
16. Tiong EWW, et al. 2025. *Comput Biol Med.* 10.1016/j.compbiomed.2025.110743
17. Moreno-Lozano MI, et al. 2024. *Diagnostics.* 10.3390/diagnostics14182026
18. Gan F, et al. 2022. *Front Neurosci.* 10.3389/fnins.2022.1084118
19. Hung KH, et al. 2022. *Diagnostics.* 10.3390/diagnostics12040888
20. Ting DSJ, et al. 2021. *Br J Ophthalmol.* 10.1136/bjophthalmol-2020-315831
21. Ji Q, et al. 2025. *Front Med.* 10.3389/fmed.2025.1507226
22. Wan C, et al. 2022. *Front Med.* 10.3389/fmed.2022.819971
23. Abdani SR, et al. 2021. *Diagnostics.* 10.3390/diagnostics11061104
24. Jais FN, et al. 2021. *Sci World J.* 10.1155/2021/6211006
25. Han SB, et al. 2016. *Cornea.* 10.1097/ICO.0000000000000853
26. Hartmann LM, et al. 2024. *Transl Vis Sci Technol.* 10.1167/tvst.13.5.7
27. Prajna NV, et al. 2025. *Ophthalmol Sci.* 10.1016/j.xops.2024.100665
28. Wang MT, et al. 2024. *Sci Rep.* 10.1038/s41598-024-66608-7
29. Liu Z, et al. 2026. *Am J Pathol.* 10.1016/j.ajpath.2026.04.004
30. Rieck C, et al. 2025. *PLOS One.* 10.1371/journal.pone.0335419
31. Tejani AS, et al. 2024. *Radiol Artif Intell.* (CLAIM 2024) 10.1148/ryai.240300
32. Collins GS, et al. 2024. *BMJ.* (TRIPOD+AI) 10.1136/bmj-2023-078378
33. Sounderajah V, et al. 2025. *Nat Med.* (STARD-AI) 10.1038/s41591-025-03953-8
34. BR-Pterygium Dataset (v2, exported 2025-05-31). Roboflow Universe, user `mauro-gobira`. CC BY 4.0. https://universe.roboflow.com/mauro-gobira/br-pterygium-dataset [REFERENCE TO VERIFY]
35. Mesquita RG, Figueiredo EMN. 2012. *ICASSP.* 10.1109/icassp.2012.6287988
36. Xu M, et al. 2026. *Front Digit Health.* 10.3389/fdgth.2025.1716501

**Needed but not yet in the literature matrix** (left uncited as [REFERENCE TO VERIFY]): epidemiology and aetiology of pterygium; surgical indications; ResNet; DenseNet; EfficientNet; MobileNetV3; ConvNeXt; ImageNet; AdamW; Grad-CAM; Youden's index; Cliff's δ (Romano et al. 2006); Benjamini–Hochberg; scikit-learn's `StratifiedGroupKFold`; PyTorch.

---

## FIGURE PLAN AND CAPTIONS

These figures are to be produced **only** from saved outputs; no model is to be re-run. Existing files are listed in `research/final/PAPER_FIGURE_PLAN.md`.

**Figure 1. Overall study workflow.** [FIGURE TO INSERT]
- **Status:** pending schematic.
- **Content:** dataset audit → group-aware split (development 271 / locked test 67) → 6 CNNs + 3 baselines in grouped 5-fold cross-validation → development-only selection and Youden threshold → protocol freeze → single locked-test evaluation → post-hoc analyses (seed stability, Grad-CAM, occlusion, error analysis, source-confounding audit).
- **Exploratory hospital track:** show it, if retained, as separate and unlinked.
- *Caption:* "Study workflow. The locked test set was evaluated once, after the selection protocol was frozen. Post-hoc analyses did not alter the frozen models."

**Figure 2. Dataset and leakage-audit workflow.** [FIGURE TO INSERT]
- **Status:** pending flow diagram.
- **Content:** 338 images → integrity and duplicate checks (0 duplicates) → filename label leak identified and filenames excluded → 61 suspected pairs (55 high/moderate used) → 283 groups → development 271 (5 folds) / test 67. Roboflow splits discarded.
- *Caption:* "Dataset audit and group-aware splitting. Suspected same-person pairs were identified by non-clinical screening and are not confirmed."

**Figure 3. CNN model comparison.** [FIGURE TO INSERT]
- **Status:** pending forest plot from `research/results/image_final_comparison.csv`.
- **Content:** development OOF AUC and locked-test AUC with 95% CIs for all 9 models, with the selected model marked.
- *Caption:* "Development out-of-fold and locked-test ROC-AUC with 95% group-bootstrap CIs. ConvNeXt-Tiny was selected on development AUC before the test set was used."

**Figure 4. ROC curves.**
- **Status:** these files already exist and can be used as they are or adapted:
  - `research/results/figures/roc_calibration_dev_oof.svg`
  - `research/results/figures/roc_calibration_locked_test.svg`
- *Caption:* "ROC and calibration curves on (a) development out-of-fold predictions (n = 271) and (b) the locked test set (n = 67, evaluated once). Internal validation only."

**Figure 5. Confusion matrices.** [FIGURE TO INSERT]
- **Status:** pending; plot directly from Table 5.
- **Content:** ConvNeXt-Tiny (TP 24, FN 4, TN 36, FP 3) and DenseNet121 (TP 27, FN 1, TN 31, FP 8).
- *Caption:* "Locked-test confusion matrices at frozen development-derived thresholds."

**Figure 6. Grad-CAM examples.** [FIGURE TO INSERT]
- **Status:** files exist but are **restricted**, because they contain eye images: `artifacts/image/gradcam/convnext_tiny_examples.png`.
- **Before publication:** confirm the licence, attribution and consent. Alternatively, publish only the region-statistics bar chart built from `research/results/gradcam_region_summary.csv`.
- *Caption:* "Grad-CAM maps for ConvNeXt-Tiny (5-fold average) on locked-test images. The maps are a qualitative interpretability aid and do not show that the model uses the lesion."

**Figure 7. Occlusion analysis.** [FIGURE TO INSERT]
- **Status:** pending plot from `research/results/occlusion_sanity.csv`. A mask-example panel exists but is restricted.
- **Content:** AUC per perturbation (A–F) for both models on development and test, with chance marked.
- *Caption:* "ROC-AUC under geometric occlusion. Hiding the central eye region reduced discrimination to chance. The test is non-causal and uses a geometric proxy, not lesion masks."

**Figure 8. Source-confounding audit.**
- **Status:** these files already exist (aggregate statistics only, no eye images):
  - `research/paper/working_notes/br_confounding/cliffs_delta_forest_full.png`
  - `research/paper/working_notes/br_confounding/top_feature_distributions.png`
- *Caption:* "Class differences in 44 low-level image properties (Cliff's δ with 95% group-bootstrap CIs). No property reached a medium or large effect. Source confounding cannot be excluded, because the public export removed acquisition metadata."

---

## TABLE 7. Summary of study contributions and limitations

| Contribution | What was done | Main limitation |
|---|---|---|
| Comparison of six CNNs | One identical recipe, grouped 5-fold CV, 3 baselines | Standard architectures; small dataset |
| Leakage-aware dataset investigation | Duplicate, filename, suspected-person and label audit | Person groups not confirmed; labels not reviewed by a clinician |
| Group-aware locked test | 67 images, evaluated once with frozen thresholds | Small; wide CIs; internal only |
| Pre-specified selection | Development OOF AUC; Youden threshold; protocol hashed before testing | Development estimates mildly optimistic |
| Seed stability | 4 models × 3 seeds; deterministic re-run | Same folds; run after the locked test; 3 seeds |
| Grad-CAM + occlusion | Region statistics and 6 perturbations | Geometric proxy; non-causal; no lesion masks |
| Source-confounding audit | 44 properties, group bootstrap, FDR correction | Export removed acquisition metadata |
| Transparent reporting | CIs, paired differences, claims and non-claims | No external validation |

---
---

# DRAFT VERIFICATION NOTES

## A. Numbers checked against the repository

Every number in the brief was cross-checked against `research/final/MODEL_RESULTS_TABLE.md`, `FINAL_RESEARCH_SUMMARY.md`, `IMAGE_SEED_STABILITY.md`, `OCCLUSION_SANITY_REPORT.md`, `EXPLAINABILITY_REPORT.md`, `BR_DATASET_SOURCE_CONFOUNDING_AUDIT.md` and `artifacts/image/PROTOCOL_FROZEN.json`.

**No numerical conflict was found.** The following clarifications or small differences were found and are reported here rather than resolved silently:

| # | Item | Finding | What the draft does |
|---|---|---|---|
| A1 | 61 suspected pairs vs grouping | Only the **55** high- and moderate-confidence pairs were used to form the 283 groups. The 6 low-confidence pairs were not used for grouping. | States both (Table 1, §3.5). |
| A2 | DenseNet121 development AUC | 0.892 in the main results; 0.893 for the "original" condition in the occlusion report. The occlusion re-run differs slightly because of mixed precision. | Uses 0.892 as authoritative. **[VERIFY]** |
| A3 | Seed-stability values | Quoted from `IMAGE_SEED_STABILITY.md` (full precision). Recomputing from the 4-decimal CSV can move the third decimal by 0.001. | Uses the report values. |
| A4 | "Largest \|δ\| = 0.21" | The exact value is 0.207 (R/G ratio, full dataset). On the development split alone it is 0.251. | Reports both. |
| A5 | Occlusion "0.471–0.535" | Matches the ConvNeXt-Tiny test values (F = 0.471, E = 0.535). Across both models and both sets the range is 0.471–0.535. | Correct as stated. |
| A6 | Fang 2022 image count | `EXISTING_SYSTEMS_AND_NOVELTY.md` says "about 10,000"; the matrix gives ~9,443. | Uses the matrix value. **[VERIFY]** |
| A7 | Fang 2022 explainability | The novelty document says "saliency maps"; the matrix says "Grad-CAM saliency maps". | Not stated in Table 2. **[VERIFY]** from the full text. |
| A8 | Timing of seed stability | It was run on 2026-09-30, **after** the locked test (2026-09-29). | Disclosed in §3.13 and Limitation 9. |
| A9 | Title wording | The brief says "anterior segment eye images", but the repository describes the images as external close-up photographs, not confirmed slit-lamp images. | Flagged at the title. **[GUIDE APPROVAL REQUIRED]** |
| A10 | Hospital cohort counts | 259 records with a medical record number (255 unique), 295 graded eye rows (217 patients), strict set 277 eyes / 207 patients. | Uses the strict set only. |

**Before submission:** re-check every table against `research/results/*.csv` directly.

## B. Statements requiring guide confirmation

- The final title, especially "anterior segment".
- Fang 2022 as the base reference (§2.1).
- The research-gap wording (§1.6) and the contribution list (§1.7).
- The framing of the paper: detection-centred, with evaluation methodology as the secondary contribution.
- Whether to include the screening motivation (§1.2).
- Whether the hospital analysis stays in the main text, moves to the supplement, or is removed (§3.19, §4.11). **Recommendation: supplement or a separate report.**
- Whether to mention the demonstration interface (§5.8).
- Whether to add a "leaky pipeline" comparison experiment (§5.4). It would need new training.
- Whether to run follow-up F3, the multivariate shortcut probe (§5.7).
- Whether to contact the dataset curator (§3.2, §5.7).
- The plan for external validation data (§5.9).

## C. Ethics-related statements requiring confirmation

- Ethics approval or waiver, consent, and data-use permission for the hospital data. These are **not confirmed** anywhere in the repository.
- Whether secondary use of BR-Pterygium needs institutional review.
- Licence, attribution and original-collector consent before publishing any figure with BR eye images (Figures 6 and 7 mask examples).
- The name and location of the hospital are left as [INSTITUTION INFORMATION].

## D. References requiring verification

- [34] The BR-Pterygium Roboflow page could not be accessed. The citation is based on the local export README only.
- [14] Sakata 2026, [11] Zamani 2020, [2] and [25] Han 2016, [3] Tang 2020, [4] Chen 2025, and [29] Liu Z 2026: these were read as **abstracts only**. Check each claim against the full text.
- [20] Ting 2021, [35] Mesquita 2012, and [31]–[33] (reporting guidelines): **metadata only**. The citations are for existence and title only. The guideline contents must be read before claiming adherence.
- [15] Liu Y 2026: full text read only partially. The pterygium-specific metrics were not extracted.
- [36] SLID: the year was corrected to 2026 per Crossref, but the DOI contains "2025". **[VERIFY]**
- Methods references not yet in the matrix (see the end of the reference list).
- Full metadata and caveats: `RAW_PAPER_REFERENCE_LIST.md`.

## E. Figures and tables still to be generated

- **Figures 1, 2:** schematics.
- **Figure 3:** forest plot.
- **Figure 5:** confusion matrices.
- **Figure 7:** occlusion plot.
- **Figure 6:** decide on the restricted image panel versus a statistics-only chart.
- **Figures 4 and 8:** exist; check formatting.
- **Tables:** check Tables 1–7 and S1 against the CSVs. A full supplementary metrics table is to be exported from `MODEL_RESULTS_TABLE.md`.

## F. Missing methodological details

- The justification for the training-recipe values: the repository records them, not where they came from.
- Wall-clock training time and number of epochs actually used per fold. These are available in `research/results/image_training_history.csv` but not summarised. **[VERIFY]**
- The exact feature list of the hand-crafted baseline. It is in `image_pipeline/baselines.py`; summarised here only.
- The size of the Grad-CAM preprocessing difference (`research/final/README.md` §11).
- The code and data availability statement.
- How the reviewer who flagged labels and suspected pairs is described. The repository says "non-clinical", "AI visual screening". **[VERIFY]** the wording for the paper.

## G. Places where cautious wording was intentional

- "Not identified in the searched sources", never "does not exist".
- "Consistent with", not "shows", for Grad-CAM and occlusion.
- "Suspected" for every person grouping.
- "Recorded grade 1/2/3", never mild/moderate/severe.
- "The dataset's pterygium labels", not "pterygium diagnosis".
- "Not distinguishable" for ConvNeXt-Tiny versus DenseNet121 on the test set.
- "Cannot be excluded" for source confounding.
- "Structured scoping search", not "systematic review".

## H. Claims that must NOT be made

- That this is the first CNN pterygium detection system, or that comparing CNN architectures is new.
- That our model beats published models.
- That ConvNeXt-Tiny is statistically better than DenseNet121.
- That the system is clinically validated, or ready for deployment or screening.
- That the model diagnoses patients, predicts severity, or determines surgery or treatment.
- That hospital grade 1/2/3 means mild/moderate/severe.
- That a multimodal image + clinical model was built, or that none exists anywhere.
- That the dataset is free of source confounding.
- That the 61 suspected pairs are confirmed.
- That Grad-CAM or occlusion proves the model uses the lesion.
- That the literature search was systematic or PRISMA.
- That ethics approval exists for the hospital data.
- That "No Pterygium" images are healthy eyes.
- That model probabilities are clinical risk estimates.
- That "130 papers were read". The correct statement is: 130 identified and screened at different depths, 31 read in full text.

---

# QUESTIONS FOR PROJECT GUIDE

1. **Title.** Approve the working title, or replace "anterior segment eye images" with "external eye photographs"? The images are not confirmed to be slit-lamp images.
2. **Base paper.** Approve Fang et al. 2022, *BJO* (10.1136/bjophthalmol-2021-318866), as the primary reference?
3. **Research gap.** Approve the gap as one of *evaluation practice* (leakage-aware, pre-specified, single-use test, variance reporting, a dataset audit), with no accuracy or novelty-of-architecture claim?
4. **Framing.** Approve a detection-centred paper with the evaluation methodology as the secondary contribution?
5. **Hospital analysis.** Keep it in the main text, move it to the supplement (recommended), or remove it into a separate study?
6. **Ethics.** What is the status of ethics approval or waiver, consent and data-use permission for the hospital data? Is review needed for secondary use of BR-Pterygium?
7. **Label review.** Can an ophthalmologist review the 22 label-ambiguous images (and the other 13 flagged ones)? If labels change materially, a new versioned experiment would be required.
8. **Person groups.** Can two reviewers confirm or reject the 61 suspected same-person pairs?
9. **Dataset curator.** May we contact the Roboflow uploader (`mauro-gobira`) to ask about provenance, device, labelling, consent and the original images?
10. **External validation.** Is external validation required before submission? Is there a realistic source, such as hospital photographs linked to records or a licensed public slit-lamp dataset?
11. **Target journal.** Which journal? Will its reviewers expect a systematic literature review, and which reporting checklist (CLAIM 2024 or STARD-AI) should we follow?
