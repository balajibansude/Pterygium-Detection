# Literature search: image-based AI for pterygium (2015–2026)

Search date: 2026-10-03. Compiled by a literature-search subagent. Working files (raw JSON, abstracts, full-text extracts) are in `scratchpad/litimg/`.

**How to read the "Access" field**
- **FT**: open-access full text pulled from Europe PMC (fullTextXML). I read the abstract, methods and results sections through targeted extraction (keyword and sentence pulls plus section reads). This is not a word-for-word read of every page.
- **ABS**: PubMed, Crossref, Semantic Scholar or OpenAlex abstract only.
- **SNIP**: web-search snippet or metadata only.
- **META**: title and metadata only. Not read.

**Other conventions**
- **DOI**: VERIFIED means the DOI resolved on api.crossref.org/works/<DOI> and the returned title matched (all 72 DOIs checked on 2026-10-03 resolved; title similarity was at least 0.99 for every PubMed record).
- **NR** = "not reported in accessed text".

---

## 1. Query log

### 1a. Required and supplementary queries (all run 2026-10-03; Europe PMC = all-field search, which includes full text; PubMed = default esearch)

| # | Exact query string | Europe PMC hits | PubMed hits |
|---|---|---|---|
| 1 | `pterygium deep learning` | 403 | 33 |
| 2 | `pterygium artificial intelligence` | 427 | 48 |
| 3 | `pterygium detection anterior segment photographs` | 202 | 7 |
| 4 | `pterygium severity grading CNN` | 42 | 0 |
| 5 | `pterygium semantic segmentation` | 34 | 6 |
| 6 | `pterygium slit-lamp photographs` | 516 | 20 |
| 7 | `explainable AI pterygium` | 26 | 1 |
| 8 | `pterygium external validation` | 498 | 13 |
| 9 | `pterygium systematic review meta-analysis deep learning` | 69 | 1 |
| 10 | `pterygium machine learning` | 278 | 31 |
| 11 | `pterygium convolutional neural network` | 129 | 7 |
| 12 | `pterygium smartphone` | 143 | 8 |
| 13 | `pterygium recurrence prediction machine learning` | 50 | 3 |
| 14 | `pterygium segmentation` | 281 | 255 (noisy: "anterior segment") |
| 15 | `pterygium neural network` | 350 | 21 |
| 16 | `pterygium automated detection` | 346 | 13 |
| 17 | `pterygium image classification` | 572 | 25 |

Europe PMC counts are high because the all-field search matches full text, where pterygium appears as a passing mention. PubMed counts are closer to the relevant set.

### 1b. Screening queries (used to build the candidate list)

| Source | Exact query | Hits | Notes |
|---|---|---|---|
| Europe PMC | `(TITLE:"pterygium" OR ABSTRACT:"pterygium" OR TITLE:"pterygia") AND ("deep learning" OR "artificial intelligence" OR "machine learning" OR "neural network" OR "convolutional" OR "segmentation" OR "computer vision" OR "computer-aided" OR "automated" OR "transformer" OR "YOLO" OR "classification") AND PUB_YEAR:[2015 TO 2026]` | 308 | All titles screened. |
| Europe PMC | `"pterygium" AND (TITLE:"slit-lamp" OR TITLE:"slit lamp" OR TITLE:"anterior segment" OR TITLE:"ocular surface" OR TITLE:"eye disease" OR TITLE:"eye diseases" OR TITLE:"smartphone" OR TITLE:"external eye" OR TITLE:"corneal") AND (TITLE:"deep learning" OR TITLE:"artificial intelligence" OR TITLE:"neural network" OR TITLE:"machine learning" OR TITLE:"automated" OR TITLE:"AI") AND PUB_YEAR:[2015 TO 2026]` | 62 | Finds multi-disease models that mention pterygium. |
| Europe PMC | `"pterygium" AND SRC:PPR AND ("deep learning" OR "artificial intelligence" OR "neural network" OR "machine learning")` | 3 | Preprints. None relevant. |
| Europe PMC | `TITLE:"pterygium" AND (TITLE:"transformer" OR TITLE:"foundation" OR TITLE:"OCT" OR TITLE:"tomography") AND ("deep learning" OR "artificial intelligence") AND PUB_YEAR:[2018 TO 2026]` | 1 | Not AI (SII/AS-OCT). |
| Crossref | `query.bibliographic=pterygium`, `filter=from-pub-date:2015-01-01` (all 2,285 records pulled; titles filtered by regex for AI, segmentation and detection terms) | 2,285 | Main route to IEEE, Springer, SPIE and regional-journal papers that PubMed does not index. |
| Crossref | `query.bibliographic=algorithm measuring pterygium progress already diagnosed eyes Mesquita` | — | Used to trace the origin of the "Brazil Pterygium" database. |

### 1c. General web searches (WebSearch, 2026-10-03; these return no hit counts)
- `BR-Pterygium dataset 640x640 pterygium images Brazil`
- `pterygium dataset Roboflow OR Kaggle OR Mendeley "pterygium" images`
- `"BR-Pterygium" Gobira roboflow`
- `universe.roboflow.com BR-Pterygium Dataset Mauro Gobira`
- `"Cópia de" pterygium dataset images`
- `"Brazil Pterygium" database images Zaki UBIRIS MILES Australia pterygium`
- `kaggle pterygium dataset "pterygium" eye images classification Brazil`
- `Gobvision AI pterygium Gobira Casagrande smartphone deep learning`
- `Pterygium-Net deep learning pterygium detection localization Zulkifley`
- `pterygium deep learning arXiv 2024 2025 segmentation classification`
- `pterygium YOLO detection deep learning IEEE conference`
- `pterygium recurrence prediction deep learning slit lamp photographs`
- `pterygium Grad-CAM explainable transfer learning classification 2025`
- `Ueno smartphone deep learning triage cataract corneal diseases pterygium British Journal of Ophthalmology`
- `pterygium deep learning 2026 external validation multicenter anterior segment photographs`

**Access barriers**
- Roboflow Universe returned HTTP 403 (Cloudflare) to both WebFetch and curl.
- Springer link pages redirected to a login (idp.springer.com). As a result, Springer chapters are SNIP or META only.
- Metadata and abstracts came from Semantic Scholar and OpenAlex where possible.

---

## 2. BR-Pterygium dataset: origin (findings and uncertainty)

**Source 1: Roboflow "BR-Pterygium Dataset" by Mauro Gobira.**
- Search snippets describe it as "338 images, 1 model, classes: No Pterygium / Pterygium". Most snippets call it a classification dataset; one says object detection.
- I could not open the page (HTTP 403), so I could not confirm the licence, the image size or the file naming.
- 640×640 is Roboflow's default "Resize" preprocessing, which is consistent with a Roboflow export. This is an **inference, not verified**.

**Most likely linked paper: Casagrande D, Gobira M, et al., Arq Bras Oftalmol 2025** (Barcelos, Brazilian Amazon; entry P15).
- Mauro Gobira is the second author. The model was built on his "Gobvision AI" platform (MobileNet-V2).
- The paper's dataset statement only says the data "are available". It does **not** name Roboflow or "BR-Pterygium" in the text I accessed.
- The Roboflow count (338) does not match the paper's numbers: 170 training images from 85 patients, plus a test set of 124 images from 62 patients, of which 76 eyes from 38 patients were analysed.
- **The link between BR-Pterygium and this paper is therefore UNCONFIRMED.**

**"Cópia de" prefix.**
- This is Portuguese for "Copy of" and is what Google Drive adds to duplicated files in a Portuguese-language interface. It supports a Brazilian or Portuguese-speaking curator. No web page links the prefix to a specific dataset.

**Older and separate source: the "Brazil Pterygium" database.**
- It belongs to Prof. Rafael G. Mesquita (Centro de Informática, UFPE, Recife).
- First used in Mesquita & Figueiredo, ICASSP 2012, doi:10.1109/icassp.2012.6287988 (VERIFIED, pp. 733–736).
- It was then reused by the UKM Malaysia group:
  - Wan Zaki 2018 CMPB.
  - Ahmad 2019 J Kejuruteraan, which calls it "RAFAEL".
  - Zaki's dataset as described in the 2022 review by Abdani et al.: 30 Brazil images at **308×231** px.
- The Peruvian group (Moreno-Lozano 2024; Ticlavilca-Inche 2024) built their 540-image set partly from images supplied by "external authors" (Zamani 2020, Saad 2019, Ahmad 2019, Zamani …). This means Brazil and Australia images probably propagate into later datasets, which is a dataset-overlap risk.
- **No paper I found uses the name "BR-Pterygium".**

**Related public sets.**
- Mendeley "Eye Disease Image Dataset" (data.mendeley.com/datasets/s9bfhswzjb/1; Bangladesh, Faridpur hospitals): 5,335 original images. It mixes fundus images with about 102 external-eye pterygium images. Rieck 2025 and Santo 2026 (entries M8 and M9) use it and note that the pterygium class is a different image type from the others. That is a shortcut-learning confound.
- SLID (Xu 2025, entry M4) is a public slit-lamp dataset with 163 pterygium-labelled images.

---

## 3. Paper entries

Inputs are coded **IMG** (image only) or **IMG+CLIN** (images plus structured clinical variables). Only papers whose accessed text explicitly describes structured inputs are marked IMG+CLIN.

### A. Primary studies: pterygium-specific, indexed in PubMed/Europe PMC

**P1. Fang X, Deshmukh M, Chee ML, Soh ZD, Teo ZL, Thakur S, … Tham YC. "Deep learning algorithms for automatic detection of pterygium using anterior segment photographs from slit-lamp and hand-held cameras."**
- Journal: Br J Ophthalmol 2022;106:1642–1647 (online 2021).
- DOI: 10.1136/bjophthalmol-2021-318866 (VERIFIED). PMID 34244208; PMC9685734. https://pubmed.ncbi.nlm.nih.gov/34244208/
- Country/setting: Singapore. Development data from the population-based SEED cohort; external sets were clinic-based (SERI clinical study; Outram Polyclinic).
- Data:
  - Development: 2,503 images, split 80:20 at individual level into a development set (N=1,685; 2,344 eyes) and an internal test set (N=421; 588 eyes; 629 images).
  - External set 1: 2,610 slit-lamp images (1,001 subjects).
  - External set 2: 3,701 hand-held camera images (1,904 subjects).
  - About 10,000 images in total.
- Devices: Topcon DC-1 slit-lamp camera (SEED and external set 1); hand-held MEC-5-ASL-D7100-N85 camera (Miles Research). Images resized to 224×224.
- Task: any pterygium, and referable pterygium (>2.50 mm corneal encroachment or >5.00 mm limbal base width).
- Model: CNN feature extractor (VGG16 mentioned) plus MLP head. Class penalties used for the referable model.
- Inputs: IMG.
- Patient-level split: **Yes**, explicitly ("no overlap of data of the same individual").
- External validation: **Yes**, two independent external sets, one on a different device.
- Metrics (95% CI by bootstrap):
  - Any pterygium: internal AUC 99.5% (99.0–99.9), sensitivity 98.6%, specificity 99.0%. External 1: AUC 99.1% (97.4–99.9), sensitivity 95.9%, specificity 98.5%. External 2: AUC 99.7% (99.4–99.8), sensitivity 100%, specificity 88.3%, MCC 0.40.
  - Referable pterygium: internal AUC 98.5% (96.4–99.6). External 1: 99.7%. External 2: 99.0%.
  - Precision was poor on the external sets because prevalence was low (2.5–2.8%).
- Explainability: saliency maps.
- Limitations: single grader (XLF); low prevalence in the external sets; Asian population only; poor-quality images excluded.
- Access: FT.

**P2. Liu Y, Xu C, Wang S, Chen Y, Lin X, Guo S, … Liu Z. "Accurate detection and grading of pterygium through smartphone by a fusion training model."**
- Journal: Br J Ophthalmol 2024;108:336–342 (online 2023).
- DOI: 10.1136/bjo-2022-322552 (VERIFIED). PMID 36858799; PMC10894821.
- Country/setting: China (Xiamen Eye Center; Xiang'an Hospital of Xiamen University).
- Data:
  - Slit-lamp set: 20,987 images (8,845 pterygium, 10,096 other abnormalities, 2,046 normal).
  - Smartphone set: 1,094 images (Huawei, iPhone, Xiaomi; 563 pterygium).
  - Patients and eyes: NR.
- Tasks: detection, then segmentation of cornea and pterygium, then measurement of width, length and area with OpenCV, then grading I–III.
- Models: Faster R-CNN with ResNet101 backbone (detection); U-Net with SE-ResNeXt50 backbone, "SRU-Net" (segmentation). The "fusion" model is trained on slit-lamp plus smartphone images.
- Inputs: IMG.
- Patient-level split: **Not stated**. Images were split randomly 70/30 ("the image in the training/validation set will not appear in the test set" is image-level wording).
- External validation: No. Performance is reported across smartphone brands.
- Metrics:
  - Detection: mAcc 95.24% on smartphone images.
  - Fusion segmentation/grading: micro F1 0.8981, sensitivity 0.8709, specificity 0.9668, AUC 0.9295.
  - Same-patient comparison: smartphone F1 0.9313, AUC 0.9426, accuracy 92.38%, against the slit-lamp model's AUC 0.9569.
- Explainability: NR.
- Limitations: small smartphone set (118 training images); random image-level split.
- Access: FT.

**P3. Hung KH, Lin C, Roan J, Kuo CF, Hsiao CH, Tan HY, … Lee OK. "Application of a Deep Learning System in Pterygium Grading and Further Prediction of Recurrence with Slit Lamp Photographs."**
- Journal: Diagnostics 2022;12:888.
- DOI: 10.3390/diagnostics12040888 (VERIFIED). PMID 35453936; PMC9029774.
- Country/setting: Taiwan (Chang Gung Memorial Hospital, Linkou). Single-centre, retrospective.
- Data: 141 patients surveyed; 134 patients and 237 eyes enrolled (176 pterygium, 61 non-pterygium). Train/test: 189/48 photographs. Frontal and lateral slit-lamp photographs.
- Device: slit-lamp photography; camera model NR.
- Tasks: presence; grading (translucency/vascularity grades 1–3, after Huang et al.); **recurrence prediction**.
- Models:
  - Model 1: presence classifier.
  - Model 2: U-Net segmentation of the sclera.
  - Model 3: pairwise grade classifiers combined by voting.
  - Recurrence: oversampling followed by an MLP.
- Inputs: grading is IMG. **Recurrence is IMG-derived grade plus CLIN.** The text says "Demographic data, such as age, gender, laterality, grading, type of operation, and area of pterygium in clock hours were included as clinical parameters to predict recurrence". The recurrence MLP therefore takes structured variables together with the DL-derived grade. Whether raw image features also enter the MLP is not clearly stated.
- Patient-level split: NR for grading. For recurrence, the split is by case (98 train / 25 test).
- External validation: No.
- Metrics:
  - Presence: sensitivity, specificity and accuracy 0.917; F1 0.846.
  - Grading: sensitivity 80–89.3%, specificity 91.7–100%, accuracy 86.7–90.6%.
  - Recurrence (15 recurrent of 123 cases): sensitivity 66.67% (95% CI 9.43–99.16), specificity 81.82% (59.72–94.81), PPV 33.33%, NPV 94.74%, accuracy 80% (59.30–93.17).
- Explainability: heatmaps highlighting the pterygium head.
- Limitations: very small sample (3 recurrent cases in the test set); single grader; no grade 4.
- Access: FT.

**P4. Xu W, Jin L, Zhu PZ, He K, Yang WH, Wu MN. "Implementation and Application of an Intelligent Pterygium Diagnosis System Based on Deep Learning."**
- Journal: Front Psychol 2021;12:759229.
- DOI: 10.3389/fpsyg.2021.759229 (VERIFIED). PMID 34744935; PMC8569253.
- Country/setting: China (Affiliated Eye Hospital of Nanjing Medical University), Dec 2019 – May 2021.
- Data: 1,220 patients / 1,220 eyes / 1,220 images; train 750, test 470.
- Device: Canon EOS 600D on an SLM-7E slit lamp; diffuse illumination; 10×.
- Task: 3-class (normal / observation / surgery).
- Model: EfficientNet-B6 (ImageNet pre-trained).
- Inputs: IMG.
- Patient-level split: one eye per patient, so effectively yes.
- External validation: No (compared with 3 experts).
- Metrics: accuracy 94.68%; kappa >0.85 in all three groups. Sensitivity, specificity and F1: normal 100/99.64/99.74%; observation 90.06/97.32/92.49%; surgery 92.73/95.56/89.47%.
- Explainability: NR.
- Limitations: single centre.
- Access: FT.

**P5. Zheng B, Liu Y, He K, Wu M, Jin L, Jiang Q, … Yang W. "Research on an Intelligent Lightweight-Assisted Pterygium Diagnosis Model Based on Anterior Segment Images."**
- Journal: Dis Markers 2021:7651462.
- DOI: 10.1155/2021/7651462 (VERIFIED). PMID 34367378; PMC8342163.
- Country/setting: China (Nanjing Medical University Eye Hospital).
- Data: 436 training images (142/144/150 by class); 188 test images.
- Device: two models of slit-lamp digital microscope; 10× diffuse illumination.
- Task: 3-class (normal / observation / surgery).
- Models: MobileNetV2 (best), compared with MobileNetV1, AlexNet, VGG16 and ResNet18.
- Inputs: IMG.
- Patient-level split: NR.
- External validation: No.
- Metrics (MobileNetV2): normal sensitivity 96.72%, specificity 98.43%, AUC 0.976; observation sensitivity 83.7%, AUC 0.872; surgery sensitivity 84.62%, AUC 0.891.
- Explainability: NR.
- Access: FT.

**P6. Wan C, Shao Y, Wang C, Jing J, Yang W. "A Novel System for Measuring Pterygium's Progress Using Deep Learning."**
- Journal: Front Med 2022;9:819971.
- DOI: 10.3389/fmed.2022.819971 (VERIFIED). PMID 35237630; PMC8882585.
- Country/setting: China (Nanjing Medical University Eye Hospital).
- Data: 489 images (244 normal, 245 pterygium); train 250, test 239.
- Device: Canon EOS 600D slit-lamp camera; 10×.
- Task: segmentation of cornea and pterygium, and **measurement of the width of corneal invasion** (surgical threshold >3 mm).
- Model: U-Net (cornea); improved U-Net++ with attention gates (pterygium).
- Inputs: IMG.
- Patient-level split: NR.
- External validation: No.
- Metrics: Dice 0.9620 (cornea), 0.9020 (pterygium); kappa against doctors' visual assessment 0.918.
- Explainability: attention gates only.
- Access: FT.

**P7. Zhu S, Fang X, Qian Y, He K, Wu M, Zheng B, … Song J. "Pterygium Screening and Lesion Area Segmentation Based on Deep Learning."**
- Journal: J Healthc Eng 2022:3942110.
- DOI: 10.1155/2022/3942110 (VERIFIED). PMID 36451763; PMC9705081.
- Country/setting: China (Nanjing Medical University Eye Hospital).
- Data: 367 normal + 367 pterygium images for training; test 150 + 150.
- Device: two brands of slit-lamp digital microscope.
- Tasks: binary classification; segmentation.
- Models: AlexNet, VGG16 (best), ResNet18, ResNet50; improved PSPNet ("double phase-fusion").
- Inputs: IMG. The paper states no age or sex information was included.
- Patient-level split: NR.
- External validation: No.
- Metrics: VGG16 accuracy 99%, kappa 98%; segmentation MIoU 86.57%, IoU 78.1%.
- Access: FT.

**P8. Gan F, Chen WY, Liu H, Zhong YL. "Application of artificial intelligence models for detecting the pterygium that requires surgical treatment based on anterior segment images."**
- Journal: Front Neurosci 2022;16:1084118.
- DOI: 10.3389/fnins.2022.1084118 (VERIFIED). PMID 36605553; PMC9808075.
- Country/setting: China (Jiangxi Provincial People's Hospital), 2017–2022.
- Data: 172 images of pterygium eyes; train 136, test 34 (stratified 8:2).
- Device: a single slit-lamp digital microscope.
- Task: surgery vs non-surgery.
- Model: ensemble of ResNet18, AlexNet, GoogLeNet and VGG11 deep features, with LASSO feature selection and an MLP. The LASSO step selects CNN features, not clinical variables.
- Inputs: IMG.
- Patient-level split: **Yes**, stated ("no overlap between the same person's data").
- External validation: No.
- Metrics: test accuracy 94.12%, AUC 0.980.
- Explainability: **Grad-CAM**.
- Limitations: very small dataset.
- Access: FT.

**P9. Abdani SR, Zulkifley MA, Zulkifley NH. "Group and Shuffle Convolutional Neural Networks with Pyramid Pooling Module for Automated Pterygium Segmentation."**
- Journal: Diagnostics 2021;11:1104.
- DOI: 10.3390/diagnostics11061104 (VERIFIED). PMID 34204479; PMC8235574.
- Country/setting: Malaysia (UKM). Data from the Australian Pterygium Centre (Prof. L. Hirst).
- Data: 328 frontal eye images of pterygium patients; random 3:1 train/test split.
- Device: described as "standard mobile phone camera input" (target use case); the acquisition camera for the dataset is NR.
- Task: semantic segmentation.
- Model: Group-PPM-Net (FC-DenseNet-style encoder-decoder with group and shuffle convolutions and a pyramid pooling module).
- Inputs: IMG.
- Patient-level split: NR (random image split).
- External validation: No.
- Metrics: mean accuracy 0.9330, mIoU 0.8640, Hausdorff 11.55, Jaccard 0.7966.
- Access: FT.

**P10. Wan Zaki WMD, Mat Daud M, Abdani SR, Hussain A, Mutalib HA. "Automated pterygium detection method of anterior segment photographed images."**
- Journal: Comput Methods Programs Biomed 2018;154:71–78.
- DOI: 10.1016/j.cmpb.2017.10.026 (VERIFIED). PMID 29249348.
- Country/setting: Malaysia. Datasets: UBIRIS and MILES (normal); Australia Pterygium and **Brazil Pterygium** (pterygium).
- Data: NR in the abstract. The 2022 review (R2) reports 120 images, 30 from each source.
- Task: binary detection.
- Model: classical pipeline (HSV-sigmoid enhancement, corneal segmentation, shape features) with SVM or ANN.
- Inputs: IMG.
- External validation: No.
- Metrics: SVM sensitivity 88.7%, specificity 88.3%, AUC 95.6%.
- Limitations: normal and pterygium images come from different databases, so the source acts as a confound.
- Access: ABS.

**P11. Wu MN, He K, Yu YB, Zheng B, Zhu SJ, Hong XQ, … Zhang Z. "Intelligent diagnostic model for pterygium by combining attention mechanism and MobileNetV2."**
- Journal: Int J Ophthalmol 2024;17:1184–1192.
- DOI: 10.18240/ijo.2024.07.02 (VERIFIED). PMID 39026919.
- Country/setting: China (Nanjing Medical University Eye Hospital).
- Data: 1,220 images, 470 for testing. This is the same size and source as P4, so the dataset is probably reused.
- Task: 3-class.
- Model: MobileNetV2 with SENet, ECA, CBAM or self-attention.
- Inputs: IMG.
- Patient-level split: NR.
- External validation: No.
- Metrics: accuracy 92.77%, kappa 88.92%; AUC 1.00 (normal), 0.967 (observation), 0.973 (surgery).
- Explainability: heat maps.
- Access: ABS.

**P12. Moreno-Lozano MI, Ticlavilca-Inche EJ, Castañeda P, Wong-Durand S, Mauricio D, Oñate-Andino A. "A Performance Evaluation of Convolutional Neural Network Architectures for Pterygium Detection in Anterior Segment Eye Images."**
- Journal: Diagnostics 2024;14:2026.
- DOI: 10.3390/diagnostics14182026 (VERIFIED). PMID 39335704; PMC11431507.
- Country/setting: Peru (UPC Lima).
- Data: 540 images (480 slit-lamp, 60 mobile). Sources: the Peruvian Pterygium Center plus images from "external authors" (Zamani 2020, Saad 2019, Ahmad 2019, and others; likely including the Australia and Brazil sets).
- Task: 3-class severity.
- Models: ResNet101, ResNeXt101, SE-ResNeXt50 (best), ResNeXt50, MobileNetV2.
- Inputs: IMG.
- Split: 70/15/15. Patient-level: NR.
- External validation: No.
- Metrics: SE-ResNeXt50 precision 93%, recall 92%, accuracy 92%.
- Limitations stated by the authors: small, non-public dataset; data available on request.
- Access: FT.

**P13. Ji Q, Liu W, Ma Q, Qu L, Zhang L, He H. "A semantic segmentation-based automatic pterygium assessment and grading system."**
- Journal: Front Med 2025;12:1507226.
- DOI: 10.3389/fmed.2025.1507226 (VERIFIED). PMID 40151829; PMC11949100.
- Country/setting: China (2nd Affiliated Hospital of Harbin Medical University).
- Data: 434 slit-lamp images (train 368 / test 66, 85:15), plus an additional 125-case grading evaluation set (G1 46, G2 65, G3 14) from the same setting as far as stated.
- Device: one slit-lamp model; diffuse illumination.
- Task: segmentation of pupil, cornea and pterygium, then **geometric grading by invasion depth** using curve fitting, with a reference corneal diameter of 11.5–12.5 mm.
- Model: improved TransUNet.
- Inputs: IMG.
- Patient-level split: NR.
- External validation: No (single device, single region, acknowledged).
- Metrics: mean Dice 0.9489 (pterygium 0.9041); grading accuracy 0.9360; weighted F1 0.9363; kappa 0.8908.
- Access: FT.

**P14. Ramezani F, Azimi H, Delfanian B, Amanollahi M, Saeidian J, Masoumi A, … Khodaparast M. "Classification of ocular surface diseases: Deep learning for distinguishing ocular surface squamous neoplasia from pterygium."**
- Journal: Graefes Arch Clin Exp Ophthalmol 2025;263:2289–2298.
- DOI: 10.1007/s00417-025-06804-x (VERIFIED). PMID 40186633.
- Country/setting: Iran (Kermanshah).
- Data: 162 patients (77 OSSN, 85 pterygium images).
- Device: slit photographs; model NR.
- Task: OSSN vs pterygium.
- Model: EfficientNet-B7 segmentation, then GoogLeNet classification; 10-fold cross-validation.
- Inputs: IMG. Age differed between groups (63 vs 47 years) but was not stated as a model input.
- External validation: No.
- Metrics: AUC 98%; sensitivity, F1 and accuracy 94%; MCC 88%.
- Access: ABS.

**P15. Casagrande D, Gobira M, Fernandes AG, Cohen MJ, Marinho PM, Carvalho KWP, … Belfort R Jr. "Diagnostic accuracy of a deep learning model for pterygium detection in Barcelos, Brazilian Amazon."**
- Journal: Arq Bras Oftalmol 2025;88(6):e2025-0053.
- DOI: 10.5935/0004-2749.2025-0053 (VERIFIED). PMID 41172514; PMC12997579.
- Country/setting: Brazil (Barcelos, Amazonas; basic health units; nursing technicians took the photos).
- Data:
  - Training: 170 images from 85 patients.
  - Test: 124 images from 62 patients (124 eyes) were enrolled; the final analysis covered 38 patients / 76 eyes.
- Device: Samsung Galaxy A55 smartphone, with an auxiliary flashlight at 45° added from day 2. Images resized to 224×224.
- Task: binary presence (≥50% threshold). Reference standard: ophthalmologist slit-lamp examination.
- Model: Gobvision AI web platform (MobileNet-V2; default settings of 50 epochs, batch size 16, learning rate 0.001).
- Inputs: IMG. Age and sex were analysed by a separate logistic regression, not as model inputs.
- Patient-level split: **Yes**, training and test patients described as "completely independent".
- External validation: test participants were prospectively recruited and separate from training, but came from the same region.
- Metrics (95% CI by bootstrap): sensitivity 91.43% (76.94–98.20), specificity 90.24% (76.87–97.28), PPV 88.46%, NPV 92.79%, F1 0.901, AUC 0.91.
- Explainability: none beyond example true/false cases.
- Limitations: tiny sample; selection bias; the platform is unregulated and unvalidated. There are internal inconsistencies: the text reports both 46% prevalence and "38 patients diagnosed with pterygium".
- Data statement: "available". **Possible source of the Roboflow BR-Pterygium set (unconfirmed).**
- Access: FT.

**P16. Zulkifley MA. "Automated segmentation of pterygium lesions using multiscale deep learning networks."**
- Journal: Exp Eye Res 2026;266:110928.
- DOI: 10.1016/j.exer.2026.110928 (VERIFIED). PMID 41687801.
- Country/setting: Malaysia (UKM).
- Data: NR in the abstract.
- Task: segmentation of lesion extent.
- Model: U-Net with SPP or ASPP bottleneck modules (equal-flow and waterfall-flow variants).
- Inputs: IMG.
- External validation: NR.
- Metrics: best (EF-ASPP, 3 paths) Hausdorff distance 16.75 px.
- Access: ABS.

**P17. Tian J, Wang F, Yu H, Yang C. "Coordinate-conditioned feature enhancement and progressive distance-field boundary supervision for pterygium segmentation in anterior segment images."**
- Journal: Int Ophthalmol 2026;46:355.
- DOI: 10.1007/s10792-026-04243-z (VERIFIED). PMID 42665735.
- Country/setting: China (Taiyuan University of Technology).
- Data: 303 anterior-segment images; source NR in the abstract.
- Task: segmentation.
- Model: DeepLabV3+ with Xception backbone and a CCFE module; Focal + Dice + boundary loss; 5 random seeds.
- Inputs: IMG.
- External validation: **No** (stated as needed).
- Metrics: mIoU 93.26±0.22%, foreground IoU 89.34%, HD95 11.51 px, Boundary F1 0.49. Beat Swin-UMamba.
- Access: ABS.

**P18. Lin Y, Zhang L, Wu W. "Anisotropy-Aware Cellular Automaton Framework for AI-Powered Pterygium Screening."**
- Journal: Transl Vis Sci Technol 2026;15(6):26.
- DOI: 10.1167/tvst.15.6.26 (VERIFIED). PMID 42334129.
- Country/setting: China (Sichuan Provincial People's Hospital).
- Data: NR in the abstract.
- Task: detection without positive samples; synthetic pterygium lesions are generated by a cellular automaton on a segmentation-derived ocular surface atlas.
- Inputs: IMG.
- Metrics: not quantified in the abstract ("surpassing conventional training approaches").
- Access: ABS.

**P19. Wan C, Mao Y, Xi W, Zhang Z, Wang J, Yang W. "DBPF-net: dual-branch structural feature extraction reinforcement network for ocular surface disease image classification."**
- Journal: Front Med 2023;10:1309097.
- DOI: 10.3389/fmed.2023.1309097 (VERIFIED). PMID 38239621; PMC10794599.
- Country/setting: China (Shenzhen funding).
- Data: 2,855 ocular surface images in 4 classes (normal, subconjunctival haemorrhage, pterygium-observe, pterygium-surgery).
- Task: 4-class.
- Model: Conformer-based dual-branch network with a PFM block; compared with VGG16, ResNet50 and EfficientNetB7.
- Inputs: IMG.
- Patient-level split: NR.
- External validation: No.
- Metrics: accuracy 0.9789, kappa 0.9681. Pterygium-observe: sensitivity 0.9723, AUC 0.9869. Pterygium-surgery: sensitivity 0.9210, AUC 0.9776.
- Access: FT (abstract plus key lines).

### B. Primary studies: pterygium-specific, not in PubMed (IEEE, Springer, SPIE, regional journals)

**N1. Zulkifley MA, Abdani SR, Zulkifley NH. "Pterygium-Net: a deep learning approach to pterygium detection and localization."**
- Journal: Multimed Tools Appl 2019;78:34563–34584.
- DOI: 10.1007/s11042-019-08130-x (VERIFIED).
- Country: Malaysia.
- Task: detection and localization (candidate boxes).
- Model: fully convolutional network with 3 convolutional layers and 3 fully connected layers. Synthetic images and pre-training were used to offset limited data.
- Device: works with mobile phone images.
- Metrics: NR in accessed text.
- Access: SNIP.

**N2. Lopez YP, Aguilera LR. "Automatic Classification of Pterygium-Non Pterygium Images Using Deep Learning."**
- Book: Lect Notes Comput Vis Biomech (VipIMAGE) 2019:391–400.
- DOI: 10.1007/978-3-030-32040-9_40 (VERIFIED).
- Country: NR. The snippet says it acknowledges a Brazilian pterygium database.
- Model: CNN.
- Metrics: AUC 99.4% (snippet).
- Access: SNIP.

**N3. Abdani SR, Zulkifley MA, Hussain A. "Compact CNN for pterygium classification using transfer learning."**
- Venue: IEEE ICSIPA 2019:140–143.
- DOI: 10.1109/icsipa45851.2019.8977757 (VERIFIED).
- Model: 2 convolutional + 2 fully connected layers, with VGG-M transfer.
- Metrics: accuracy 0.9833; AUC 0.9865.
- Inputs: IMG.
- Access: ABS.

**N4. Zamani NSM, Zaki WMDW, Huddin AB, Hussain A, Mutalib HA, Ali A. "Automated Pterygium Detection Using Deep Neural Network."**
- Journal: IEEE Access 2020;8:191659–191672.
- DOI: 10.1109/access.2020.3030787 (VERIFIED).
- Country: Malaysia.
- Model: VggNet16-wbn, chosen from 6 pre-trained CNNs.
- Metrics: accuracy 99.22%, sensitivity 98.45%, specificity and AUC 1.0.
- External validation: No.
- Access: ABS.

**N5. Saad AH. "Automated Pterygium Detection in Anterior Segment Photographed Images using Deep Convolutional Neural Network."**
- Journal: IJATCSE 2019;8:225–232.
- DOI: 10.30534/ijatcse/2019/3481.62019 (VERIFIED).
- Model: 6-layer DCNN; k-fold cross-validation.
- Metrics: accuracy 94.09%, F1 93.93%, MCC 88.32%, AUC about 95%.
- Access: ABS.

**N6. Abdani SR, Zulkifley MA, Moubark AM. "Pterygium Tissues Segmentation using Densely Connected DeepLab."**
- Venue: IEEE ISCAIE 2020:229–232.
- DOI: 10.1109/iscaie47305.2020.9108822 (VERIFIED).
- Model: DeepLab V1/V2 with dense layers.
- Metrics: accuracy 0.9202; IoU 0.8381.
- Access: ABS.

**N7. Guo X, Wang Z, Hao H, Zheng Q, Zhang J, Chen W. "Structure Constrained Diffusion Models for Pterygium Segmentation."**
- Venue: IEEE ISBI 2023:1–5.
- DOI: 10.1109/isbi53787.2023.10230558 (VERIFIED).
- Country: China.
- Task: segmentation of pterygium, cornea and pupil with a conditional diffusion model.
- Metrics: NR numerically in the abstract.
- Access: ABS.

**N8. Zamani NSM, Zaki WMDW, Huddin AB, et al. "Pterygium Classification Using Deep Patch Region-based Anterior Segment Photographed Images."**
- Journal: J Kejuruteraan 2023;35:823–830.
- DOI: 10.17576/jkukm-2023-35(4)-04 (VERIFIED).
- Method: VggNet16wbn on 85×85 patches; 10-fold cross-validation.
- Metrics: >99% accuracy, sensitivity, specificity and precision. Patch-level, so leakage risk.
- Access: ABS.

**N9. Ahmad SNA, Wan Zaki WMD, Zamani NSM, et al. "A Pterygium Disease Screening System for Anterior Segment Photographed Images."**
- Journal: J Kejuruteraan 2019;31:99–105.
- DOI: 10.17576/jkukm-2019-31(1)-12 (VERIFIED).
- Data: UBIRIS, MILES, **RAFAEL (Brazil)** and QPEI databases.
- Method: classical corneal radius ratio.
- Metrics: TP 90.6%, TN 77.24%.
- Access: ABS.

**N10. Vijaya Kumar HS, Jayaram MA. "Machine Learning Techniques for Severity Assessment of Pterygium."**
- Venue: ICIICS 2023.
- DOI: 10.1109/iciics59993.2023.10420970 (VERIFIED).
- Country: India.
- Method: HOG + SVM for detection; BPNN or CNN for severity.
- Metrics: CNN accuracy 90–96%.
- Access: ABS.

**N11. Vijaya Kumar HS. "Comprehensive System for Detection of Pterygium from Healthy Eye."**
- Venue: ICSSES 2024.
- DOI: 10.1109/icsses62373.2024.10561341 (VERIFIED).
- Method: median filter, HOG, SVM.
- Metrics: accuracy 97.24%.
- Access: ABS.

**N12. Vijaya Kumar HS, Jayaram MA. "Grading Severity of Pterygium using Fuzzy Reasoning."**
- Venue: IEEE ICDSIS 2022.
- DOI: 10.1109/icdsis55133.2022.9916017 (VERIFIED).
- Method: 3 image-measured features, including redness, fed to a fuzzy inference system.
- Metrics: accuracy 91.4%.
- Access: ABS.

**N13. Ticlavilca-Inche EJ, Moreno-Lozano MI, Castañeda P, Wong-Durand S, Oñate-Andino A. "Mobile Application Based on CNN for Pterygium Detection in Anterior Segment Eye Images at Ophthalmological Medical Centers."**
- Journal: iJOE 2024;20(8):115–138.
- DOI: 10.3991/ijoe.v20i08.48421 (VERIFIED).
- Country: Peru.
- Models: ResNeXt50 (best), ResNet50, MobileNetV2, DenseNet201. Same dataset as P12.
- Metrics: precision, recall and specificity >85%.
- Access: ABS.

**N14. Withunchettanan T, Charoenruengkit W. "Design and Development of a Mobile Application for Accessible Pterygium Screening Using Pre-trained Deep Learning Models."**
- Book: LNCS 2025:348–359.
- DOI: 10.1007/978-981-96-0695-5_28 (VERIFIED).
- Country: Thailand (inferred from author names; NR).
- Models: EfficientNetB0, ResNet50, VGG16; 5-fold cross-validation.
- Explainability: **Grad-CAM**.
- Metrics: NR in snippet.
- Access: SNIP.

**N15. Ma Q, Ji Q, Qu L. "Precision pterygium segmentation using hybrid encoder and multiscale deep learning."**
- Venue: Proc SPIE (2nd Int Conf Image Processing and AI) 2025.
- DOI: 10.1117/12.3072350 (VERIFIED).
- Country: China (Harbin Engineering University; probably the same group as P13).
- Data: 520 images.
- Model: TransUNet with CNN+ViT encoder, LGAG and MSDCB.
- Metrics: IoU 83.41% (baseline 81.26%).
- Access: ABS (OpenAlex).

**N16. Wan Zaki WMD, Ramlan LA, Zamani NSM, Mat Daud M, Mutalib HA. "Smartphone-Based Detection of Cataract and Pterygium Using MobileNet: A Unified Approach for Anterior Segment Photographed Images."**
- Book: CCIS 2025:330–342.
- DOI: 10.1007/978-3-032-01169-5_20 (VERIFIED).
- Country: Malaysia.
- Access: META only. Details NR.

**N17. Salcedo-Enriquez JO, Yataco-Argomedo KG, Flores-Castañeda RO. "Web System Based on CNN to Support Early Identification of Ocular Pterygium."**
- Journal: IJACSA 2026;17(3).
- DOI: 10.14569/ijacsa.2026.0170358 (VERIFIED).
- Country: Peru (inferred).
- Data: 100 images (50 pterygium / 50 healthy).
- Metrics: sensitivity 96%, specificity 98%, accuracy 97%.
- Access: ABS.

**N18. Amulya KEVS, Al-Omari OMA, Shivapanchakshari TG, Shalini K, et al. "A Computer-Aided Detection of Pterygium Grading Using CNN and Sparse Residual Network."**
- Venue: ICIETSD 2026.
- DOI: 10.1109/icietsd68684.2026.11584813 (VERIFIED).
- Data: "141 patients (258 eyes)". This is **identical to the Hung 2022 cohort (P3)**, so either the dataset or its description was reused. Treat with caution.
- Tasks: detection, segmentation, severity and recurrence forecasting.
- Models: VGG, ResNet-152, Inception, SRN.
- Explainability: Grad-CAM.
- Inputs for recurrence: NR in abstract.
- Metrics: NR numerically.
- Access: ABS.

**N19. Tippin A, Janhom N, Sirikul P, Suphasueb N, et al. "A Smart Attention Approach for Automated Identification of Pterygium and Pinguecula in Ocular Images."**
- Venue: JCSSE 2026:103–108.
- DOI: 10.1109/jcsse68839.2026.11596645 (VERIFIED).
- Country: Thailand (inferred).
- Data: images from public sources and related research.
- Models: DenseNet121, EfficientNet-B4, ResNet50.
- Explainability: **Grad-CAM**.
- Metrics: accuracy 99.85%.
- Access: ABS.

**N20. Deng X, Liu Z, Zhang H, Chen S, Wang Y. "Ptery-MSGNet: A Lightweight Dual-Branch Network with Multi-Scale Fusion for Pterygium Classification."**
- Venue: ICBASE 2026.
- DOI: 10.1109/icbase70763.2026.11619500 (VERIFIED).
- Data: 675 slit-lamp images.
- Task: observation vs surgery.
- Model: MobileNetV2 dual branch (RGB + edge) with CBGA; 5-fold cross-validation.
- Metrics: accuracy 95.08%, F1 95.10%.
- Access: ABS.

**N21. Mesquita RG, Figueiredo EMN. "An algorithm for measuring pterygium's progress in already diagnosed eyes."**
- Venue: ICASSP 2012:733–736.
- DOI: 10.1109/icassp.2012.6287988 (VERIFIED).
- Country: Brazil (UFPE).
- Relevance: pre-2015, but this is the **origin of the "Brazil Pterygium" database**.
- Access: META.

Additional non-DL image-analysis items, all META or ABS:
- Abdani 2015 ISCAIE, iris segmentation in pterygium images: 10.1109/iscaie.2015.7298330 (VERIFIED).
- Ramlee 2019 JARDCS, bag-of-features classification: 10.5373/jardcs/v11sp12/20193278 (VERIFIED).
- Hanifah 2018 ICCEREC, Viola-Jones plus a symptom expert system, 76%: 10.1109/iccerec.2018.8712102 (VERIFIED).
- Tanazri 2021 CyMaEn, Hough transform, 82.5%: 10.1109/cymaen50288.2021.9497292 (VERIFIED).
- Hilmi 2020 Sains Malaysiana, Pterygium Redness Grading Software, 93 patients: 10.17576/jsm-2020-4905-06 (VERIFIED).
- Azemin 2016 Adv Sci Lett, redness grading reliability: 10.1166/asl.2016.7125 (VERIFIED).
- Ha J et al. 2016 Ophthalmology 123:2435–2436, automated grading on Scheimpflug imaging (letter; no abstract): 10.1016/j.ophtha.2016.06.024 (VERIFIED).

### C. Multi-disease or general models that include a pterygium class

**M1. Sakata R, Shijo T, Ueno Y, Oda M, Kitaguchi Y, Taki Y, … Yamaguchi T. "Deep Learning-Based Diagnostic Model for Ocular Surface Neoplastic Diseases."**
- Journal: Am J Ophthalmol 2026;286:184–195.
- DOI: 10.1016/j.ajo.2026.02.033 (VERIFIED). PMID 41748055.
- Country: Japan.
- Data: 1,491 slit-lamp images, 7 classes, of which 1,118 are pterygium.
- Model: YOLOv5; 5-fold cross-validation.
- Validation: **299 external validation images**, compared with 23 clinicians.
- Pterygium metrics: AUC 0.984 (95% CI 0.976–0.992), sensitivity 0.991, specificity 0.898, PPV 96.7%.
- Inputs: IMG.
- Access: ABS.

**M2. Liu Y, Xu C, Wu S, Wang Y, Guan W, Wang S, … Liu Z. "Smartphone-based lightweight AI system for real-time multiple anterior segment disease screening: development and real-world validation."**
- Journal: BMC Med 2026;24:381.
- DOI: 10.1186/s12916-026-04905-w (VERIFIED). PMID 42098713; PMC13334931.
- Country: China, 3 tertiary hospitals (same senior author as P2).
- Data: 24,671 images (17,853 slit-lamp + 6,818 smartphone).
- Model: Eye-YOLO; WeChat mini-program.
- Validation: real-world external validation, accuracy 98.25%.
- Overall metrics: accuracy 93.5%, AUC 0.9837.
- Pterygium-specific metrics: NR in the lines extracted. Split 8:2; patient-level NR.
- Inputs: IMG.
- Access: FT (partial).

**M3. Li Z, Wang Z, Xiu L, Zhang P, Wang W, Wang Y, … Chen W. "Large language model-based multimodal system for detecting and grading ocular surface diseases from smartphone images" (MOSAIC).**
- Journal: Front Cell Dev Biol 2025;13:1600202.
- DOI: 10.3389/fcell.2025.1600202 (VERIFIED). PMID 40486905; PMC12141289.
- Country: China.
- Data: 375 smartphone images from 290 eyes (UCSI dataset, multiple centres).
- Models: GPT-4-turbo, Claude-3-opus, Gemini-1.5-pro; zero-shot and few-shot.
- Metrics: **pterygium grading accuracy 66.67% (5-shot)**.
- Explainability: natural-language explanations (ROUGE-L 0.70–0.78).
- Inputs: IMG (plus prompts).
- Access: FT.

**M4. Xu M, Sun Y, Cheng H, Zhou Y, Maimaiti N, Chen P, … Ye J. "SLID: a slit-lamp image dataset for deep learning-based anterior eye anatomical segmentation and multi-lesion detection."**
- Journal: Front Digit Health 2025;7:1716501.
- DOI: 10.3389/fdgth.2025.1716501 (VERIFIED). PMID 41602210; PMC12832839.
- Country: China (Zhejiang University Second Affiliated Hospital).
- Data: 2,617 images from 1,119 patients; 13 lesion classes; pterygium 163 labelled images (92 images / 63 eyes / 51 patients in single-disease cases).
- Model: YOLOv8 baseline.
- Notes: a **public** dataset. Pterygium and pinguecula showed lower annotation consistency because of indistinct boundaries.
- Access: FT (partial).

**M5. Ye X, Shen Y, Chen Q, He X, Lu X, Grzybowski A, … Xie W. "Report Generation System for Slit-Lamp Image Interpretation Using Vision-Language Models."**
- Journal: Ophthalmol Ther 2026;15:1509–1522.
- DOI: 10.1007/s40123-026-01352-x (VERIFIED). PMID 41831132; PMC13046889.
- Models: fine-tuned LLaVA and Qwen2.5-VL.
- Metrics: pterygium diagnostic accuracy ≥0.9; pterygium is 3.3% (77) of 2,333 reports.
- Access: FT (partial).

**M6. Zhang K, Liu X, Liu F, He L, Zhang L, Yang Y, … Lin H. "An Interpretable and Expandable Deep Learning Diagnostic System for Multiple Ocular Diseases: Qualitative Study."**
- Journal: J Med Internet Res 2018;20:e11144.
- DOI: 10.2196/11144 (VERIFIED). PMID 30429111; PMC6301833.
- Country: China (Zhongshan Ophthalmic Center).
- Data: 1,513 images, 5 classes including pterygium.
- Method: localization and segmentation of pterygium; AI treatment advice given only for pterygium, with accuracy >95%.
- Explainability: an "interpretable" multi-stage design.
- Access: FT (partial).

**M7. Cui Z, Cheng Y, Pan S, Zhu Y, Dai W. "A deep learning-driven cataract screening model derived from multicenter real-world dataset."**
- Journal: Front Med 2025;12:1691419.
- DOI: 10.3389/fmed.2025.1691419 (VERIFIED). PMID 41393146; PMC12695777.
- Country: China, 21 institutions.
- Data: 22,094 slit-lamp images.
- Relevance: includes a **pterygium-screening stage** (balanced subset of 3,783 images, 2,034 pterygium).
- Patient-level split: **Yes**, stated.
- Pterygium-stage metrics: NR in the extracted lines.
- Access: FT (partial).

**M8. Rieck C, Eisentraut L, Buettner R. "Broad-spectrum eye disease classification using a deep learning-based tailored software lens."**
- Journal: PLoS One 2025;20:e0335419.
- DOI: 10.1371/journal.pone.0335419 (VERIFIED). PMID 41196894.
- Data: Mendeley Bangladesh dataset; pterygium 102 samples.
- Metrics: 100% pterygium accuracy. The authors note pterygium is "a completely different image type", which makes this a confounded result.
- Access: FT (partial).

**M9. Santo MMH, Bhoyan FH, Farhad FIJ, et al. "MaxGRNet: A multi-axis vision transformer … explainable AI with insertion-deletion …"**
- Journal: PLoS One 2026;21:e0346329.
- DOI: 10.1371/journal.pone.0346329 (VERIFIED). PMID 41950248.
- Data: the same Mendeley dataset; only **17 real pterygium images**, augmented to 2,000.
- Explainability: XAI with insertion-deletion metrics.
- Access: FT (partial).

**M10. Gu H, Guo Y, Gu L, Wei A, Xie S, Ye Z, … Hong J. "Deep learning for identifying corneal diseases from ocular surface slit-lamp photographs."**
- Journal: Sci Rep 2020;10:17851.
- DOI: 10.1038/s41598-020-75027-3 (VERIFIED). PMID 33082530.
- Relevance: tangential. A heat map is shown for a pterygium case; pterygium is not a primary evaluated class in the abstract.
- Access: FT (partial).

### D. Systematic reviews and narrative reviews

**R1. Tiong EWW, Soon CYS, Ong ZZ, Liu SH, Qureshi R, Rauz S, … Ting DSJ. "Deep learning for diagnosing and grading pterygium: A systematic review and meta-analysis."**
- Journal: Comput Biol Med 2025;196:110743.
- DOI: 10.1016/j.compbiomed.2025.110743 (VERIFIED). PMID 40644893. Protocol: OSF ytpb3.
- Scope: 20 studies; 45,913 photographs; >4,460 patients; 13 case-control designs.
- Risk of bias (QUADAS-2): high in patient selection (65%) and index test (100%).
- Pooled diagnosis (14 studies): sensitivity 98.1% (96.4–99.1), specificity 99.1% (98.0–99.6).
- Pooled grading (8 studies): sensitivity 91.2% (87.7–93.7), specificity 92.9% (88.4–95.8).
- The review states "no studies provided external validation data". Note that Fang 2022 (P1) **did** report external test sets, so the review must apply a stricter definition or classify P1 differently. Worth checking in the full text.
- Also flags image-level analysis that ignores within-individual correlation.
- Access: ABS.

**R2. Abdani SR, Zulkifley MA, Shahrimin MI, Zulkifley NH. "Computer-Assisted Pterygium Screening System: A Review."**
- Journal: Diagnostics 2022;12:639.
- DOI: 10.3390/diagnostics12030639 (VERIFIED). PMID 35328192; PMC8947201.
- Content: reviews classification, localization and segmentation. Describes the Zaki dataset composition (UBIRIS, MILES, Australia, Brazil).
- Access: ABS + snippet.

**R3. Chen B, Fang XW, Wu MN, Zhu SJ, Zheng B, Liu BQ, … Yang WH. "Artificial intelligence assisted pterygium diagnosis: current status and perspectives."**
- Journal: Int J Ophthalmol 2023;16:1386–1394.
- DOI: 10.18240/ijo.2023.09.04 (VERIFIED). PMID 37724272.
- Access: ABS.

**R4. Shao Y, Jie Y, Liu ZG, et al. "Guidelines for the application of artificial intelligence in the diagnosis of anterior segment diseases (2023)."**
- Journal: Int J Ophthalmol 2023;16:1373–1385.
- DOI: 10.18240/ijo.2023.09.03 (VERIFIED). PMID 37724278.
- Access: META.

Other relevant reviews (all META, not read):
- Ji Y et al. 2022, Front Cell Dev Biol 10:1107689: 10.3389/fcell.2022.1107689 (VERIFIED).
- Zhang Z et al. 2023, Front Cell Dev Biol 11:1133680: 10.3389/fcell.2023.1133680 (VERIFIED).
- Jin K et al. 2024, smartphone + AI systematic review, Adv Ophthalmol Pract Res 4:120–127: 10.1016/j.aopr.2024.03.003 (VERIFIED).
- Liu YH et al. 2024, Int J Ophthalmol 17:1743–1751: 10.18240/ijo.2024.09.23 (VERIFIED).
- Jin K & Grzybowski A 2025, Curr Opin Ophthalmol 36:335–342: 10.1097/ICU.0000000000001150 (VERIFIED).
- Lu TC et al. 2025, Diagnostics 15:3199: 10.3390/diagnostics15243199 (VERIFIED).
- Liu X et al. 2026, smartphone slit-lamp review, Ophthalmol Ther 15:945–965: 10.1007/s40123-026-01312-5 (VERIFIED).
- Almobayed A et al. 2026, J Clin Med 15:1741: 10.3390/jcm15051741 (VERIFIED).

### E. Adjacent studies (not image-based DL, but relevant to clinical-variable or recurrence questions)

**E1. Jais FN, Che Azemin MZ, Hilmi MR, Mohd Tamrin MI, Kamal KM. "Postsurgery Classification of BCVA Changes Based on Pterygium Characteristics Using the Machine Learning Technique."**
- Journal: Sci World J 2021:6211006.
- DOI: 10.1155/2021/6211006 (VERIFIED). PMID 34819813.
- Country: Malaysia.
- Data: 93 patients.
- **Inputs: TABULAR only.** Six attributes: Tan grade, redness (1–3, partly image-derived through PRGS), thickness (mm), length (mm), total area (px), dry weight (µg).
- Model: SVM (best), via RapidMiner.
- Metrics: accuracy 94.44% ± 5.86%.
- Access: FT.

**E2. Kim JH, Kim YJ, Lee YJ, Hyon JY, Han SB, Kim KG. "Automated histopathological evaluation of pterygium using artificial intelligence."**
- Journal: Br J Ophthalmol 2023;107:627–634.
- DOI: 10.1136/bjophthalmol-2021-320141 (VERIFIED). PMID 35017158.
- Country: Korea.
- Data: histology images (400 images from 40 patients); radiomics with a bagging tree.
- Metrics: external validation TPR 81.3%, PPV 82.0%.
- Access: ABS.

Excluded after screening (examples): transcriptomics or ML-biomarker papers; AS-OCT morphometry without AI (Niu 2025, 10.3389/fmed.2025.1758913); OSSN-only AS-OCT or UBM AI studies (no pterygium class or only a comparator); epidemiology papers.

---

## 4. Summary tables

**Counts**
- Included records: 71.
  - Primary pterygium-specific: 19 indexed in PubMed + 21 not indexed = 40. Of the 21 non-indexed, about 6 are classical or non-DL methods (N9–N12; N21 is the dataset-origin paper).
  - Additional classical image items listed under B: 7.
  - Multi-disease models: 10.
  - Reviews: 1 systematic review with meta-analysis + 11 narrative reviews or guidelines.
  - Adjacent: 2.
- DOIs: all 72 checked DOIs VERIFIED on Crossref.

**Image AND structured clinical variables (strict)**
- Only **Hung 2022 (P3)**, for its recurrence model: age, gender, laterality, DL-derived grade, operation type, and area in clock hours, fed to an MLP.
- Amulya 2026 (N18) claims recurrence forecasting on an apparently identical cohort, but its inputs are NR.
- Jais 2021 (E1) is tabular only.
- Every other study is IMAGE-ONLY in the text I accessed.

**Patient-level split explicitly stated:** Fang 2022 (P1), Gan 2022 (P8), Casagrande 2025 (P15), Cui 2025 (M7). Xu 2021 (P4) used one eye per patient. All other studies: NR or random image-level split.

**External validation:**
- Fang 2022 (P1): 2 external sets, one on a hand-held camera.
- Sakata 2026 (M1): 299 external images, with a clinician comparison.
- Liu 2026 (M2): real-world deployment.
- Casagrande 2025 (P15): prospective, separate patients, same region.
- Kim 2023 (E2): histology only.

**Explainability:**
- Saliency maps: P1.
- Heatmaps: P3, P11.
- Grad-CAM: P8, N14, N18, N19.
- LLM text rationales: M3.
- Insertion-deletion XAI: M9.

**Geometric measurement or extent:**
- P1 (referable thresholds in mm).
- P2 (width, length and area with OpenCV).
- P6 (invasion width >3 mm).
- P13 (invasion depth by curve fitting, calibrated on corneal diameter).
- P9, P16, P17, N6, N7, N15 (segmentation only).
