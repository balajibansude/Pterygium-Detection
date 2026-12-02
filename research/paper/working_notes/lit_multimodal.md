# Literature search: image + structured clinical fusion for pterygium (and analogues)
Search date: 2026-10-03. Searcher: Claude subagent. Read-only for the project.
Verification: "VERIFIED" = DOI resolved via api.crossref.org/works/<DOI> on 2026-10-03, and title/journal/year matched. arXiv DOIs are registered with DataCite, not Crossref (marked accordingly).
Access level: FT = full text read (Europe PMC fullTextXML/PMC); ABS = PubMed abstract only; SNIP = search snippet only.
Category key: 1 image-only detection; 2 image severity/grading; 3 segmentation/geometry; 4 clinical-tabular; 5 records clinical but image-only model; 6 genuine image+structured fusion; 7 broader multimodal ophthalmology; 8 CDSS with human review. (Guidelines/reviews listed separately.)

## 1. Query log
Hit counts = total records reported by the API (PubMed esearch `count`; Europe PMC `hitCount`). Europe PMC queries without field tags search full text.

| Source | Exact query string | Date | Hits |
|---|---|---|---|
| PubMed (esearch) | `pterygium clinical features machine learning` | 2026-10-03 | 2 |
| PubMed (esearch) | `pterygium demographic clinical parameters prediction` | 2026-10-03 | 1 |
| PubMed (esearch) | `pterygium multimodal learning` | 2026-10-03 | 4 |
| PubMed (esearch) | `pterygium recurrence prediction` | 2026-10-03 | 36 |
| PubMed (esearch) | `pterygium nomogram` | 2026-10-03 | 5 |
| PubMed (esearch) | `pterygium deep learning` | 2026-10-03 | 33 |
| PubMed (esearch) | `pterygium artificial intelligence` | 2026-10-03 | 48 |
| PubMed (esearch) | `pterygium AND (astigmatism) AND (prediction OR regression OR predict)` | 2026-10-03 | 30 |
| PubMed (esearch) | `pterygium AND (logistic regression) AND risk factors` | 2026-10-03 | 62 |
| PubMed (esearch) | `pterygium AND (machine learning OR neural network OR random forest OR XGBoost)` | 2026-10-03 | 36 |
| PubMed (esearch) | `pterygium AND (clinical data OR clinical information OR metadata) AND (deep learning OR artificial intelligence)` | 2026-10-03 | 9 |
| PubMed (esearch) | `pterygium AND (risk score OR prediction model OR predictive model)` | 2026-10-03 | 373 |
| Europe PMC (REST) | `TITLE_ABS:"pterygium" AND ("multimodal" OR "multi-modal" OR "fusion")` | 2026-10-03 | 136 |
| Europe PMC (REST) | `"pterygium" AND ("deep learning" OR "convolutional") AND ("clinical metadata" OR "tabular" OR "clinical variables" OR "multimodal fusion" OR "late fusion" OR "early fusion")` | 2026-10-03 | 25 |
| Europe PMC (REST) | `TITLE_ABS:"pterygium" AND ("machine learning" OR "random forest" OR "support vector" OR "XGBoost" OR "nomogram" OR "decision tree")` | 2026-10-03 | 41 |
| Europe PMC (REST) | `TITLE_ABS:"pterygium" AND TITLE_ABS:("recurrence") AND TITLE_ABS:("predict*" OR "model")` | 2026-10-03 | 35 |
| Europe PMC (REST) | `"pterygium" AND ("concatenated" OR "concatenation") AND ("clinical" ) AND ("deep learning")` | 2026-10-03 | 8 |
| Europe PMC (REST) | `"pterygium" AND "multilayer perceptron"` | 2026-10-03 | 20 |
| Europe PMC (REST) | `(TITLE_ABS:"slit lamp" OR TITLE_ABS:"anterior segment photograph*" OR TITLE_ABS:"ocular surface image*") AND TITLE_ABS:("clinical data" OR "clinical information" OR "clinical features" OR "metadata" OR "demographic") AND TITLE_ABS:("deep learning" OR "fusion" OR "multimodal")` | 2026-10-03 | 23 |
| Europe PMC (REST) | `TITLE_ABS:"keratitis" AND TITLE_ABS:("deep learning" OR "machine learning") AND TITLE_ABS:("clinical features" OR "clinical information" OR "clinical data" OR "medical history" OR "metadata")` | 2026-10-03 | 7 |
| Europe PMC (REST) | `ophthalmology image tabular data fusion` | 2026-10-03 | 174 |
| Europe PMC (REST) | `anterior segment image clinical metadata fusion` | 2026-10-03 | 303 |
| Europe PMC (REST) | `multimodal ophthalmic diagnosis` | 2026-10-03 | 5490 |
| Europe PMC (REST) | `TITLE_ABS:(ophthalm* OR fundus OR retina* OR cornea* OR keratoconus OR glaucoma) AND TITLE_ABS:("multimodal" OR "fusion") AND TITLE_ABS:("clinical data" OR "tabular" OR "clinical variables" OR "demographic" OR "metadata" OR "electronic health record*") AND TITLE_ABS:("deep learning")` | 2026-10-03 | 64 |
| Europe PMC (REST) | `TITLE_ABS:"keratoconus" AND TITLE_ABS:("deep learning" OR "machine learning") AND TITLE_ABS:("clinical data" OR "demographic" OR "multimodal" OR "fusion")` | 2026-10-03 | 22 |
| Europe PMC (REST) | `TITLE_ABS:"dry eye" AND TITLE_ABS:("deep learning" OR "machine learning") AND TITLE_ABS:("multimodal" OR "fusion" OR "clinical data")` | 2026-10-03 | 5 |
| Europe PMC (REST) | `pterygium AND (SRC:PPR)` | 2026-10-03 | 79 |
| Europe PMC (REST) | `"pterygium" AND ("XGBoost" OR "random forest" OR "LightGBM" OR "gradient boosting")` | 2026-10-03 | 82 |
| Europe PMC (REST) | `"pterygium" AND ("SHAP" OR "nomogram") AND ("recurrence" OR "surgery" OR "astigmatism")` | 2026-10-03 | 52 |
| Europe PMC (REST) | `"pterygium" AND ("visual acuity" OR "astigmatism") AND ("deep learning") AND ("age" ) AND ("input")` | 2026-10-03 | 44 |
| PubMed (esearch) | `(pterygium[tiab]) AND (machine learning[tiab] OR deep learning[tiab] OR artificial intelligence[tiab] OR neural network[tiab]) AND (clinical[tiab] OR demographic[tiab] OR age[tiab])` | 2026-10-03 | 28 |
| WebSearch | `pterygium deep learning images combined with clinical data age multimodal fusion model` | 2026-10-03 | 9 links (only pterygium hit: Hung 2022) |
| WebSearch | `pterygium recurrence prediction machine learning nomogram clinical features` | 2026-10-03 | 9 links (pterygium: Hung 2022, Gan 2022) |
| WebSearch | `pterygium multimodal learning anterior segment image and clinical parameters` | 2026-10-03 | 9 links (all image-only pterygium papers + Hung 2022) |
| WebSearch | `deep learning predict astigmatism from pterygium photographs` | 2026-10-03 | 10 links (Han 2016 Cornea image-analysis regression; no DL astigmatism model) |
| WebSearch | `pterygium "machine learning" risk factors questionnaire ultraviolet exposure prediction model` | 2026-10-03 | 9 links (epidemiology only; no ML risk model) |
| WebSearch | `IEEE pterygium classification clinical metadata deep learning conference` | 2026-10-03 | 10 links (image-only Springer/IEEE conference papers) |
| Crossref (query.bibliographic) | guideline titles (CLAIM 2024, TRIPOD+AI, STARD-AI, TRIPOD-LLM, DECIDE-AI, CONSORT-AI, SPIRIT-AI, PROBAST+AI), fusion reviews, CDSS papers | 2026-10-03 | 4 rows each (used to locate DOIs) |

Required-query note: "pterygium multimodal learning" returned 4 PubMed records - all LLM/MLLM or reviews, none a trained image+tabular model. "pterygium nomogram" returned 5 - all transcriptomic biomarker/cytokine nomograms, none clinical-image.

## 2. Key finding (short)
Only ONE peer-reviewed pterygium paper was found that feeds an image-derived output and structured clinical variables into a single trained predictive model: Hung et al. 2022 (Diagnostics) - recurrence MLP using DL grading output + age, gender, laterality, grade, operation type, clock-hour area. Very small (test set 25 patients, 3 recurrences), no external validation, fusion details thin. The rest are either image-only, clinical/tabular-only, handcrafted image measurements entered into classical regression (Han 2016 x2), or zero-shot multimodal LLM evaluations given photos + structured clinical data (Liu 2026 Am J Pathol; not a trained pterygium model).

## 3. Paper entries

### A. Pterygium - genuine / borderline image + structured fusion (cat 6)

**A1. Application of a Deep Learning System in Pterygium Grading and Further Prediction of Recurrence with Slit Lamp Photographs**
- Authors: Hung KH, Lin C, Roan J, Kuo CF, Hsiao CH, Tan HY, Chen HC, Ma DH, Yeh LK, Lee OK
- Year/Journal: 2022, Diagnostics (Basel) 12(4):888
- DOI: 10.3390/diagnostics12040888 - VERIFIED
- URL: https://www.ncbi.nlm.nih.gov/pmc/articles/PMC9029774/
- Category: 6 (recurrence model) + 2/3 (grading pipeline)
- Inputs actually used: frontal + lateral slit-lamp photos -> classification + U-Net segmentation -> grading (3 grade-pair subnets, voting). Recurrence: grading result + clinical parameters into an MLP. Methods quote: "Demographic data, such as age, gender, laterality, grading, type of operation, and area of pterygium in clock hours were included as clinical parameters to predict recurrence after pterygium excision." Results: "we further combined clinical parameters with our grading result to predict pterygium recurrence". Fig 2 legend: "In the training set, data were oversampled, followed by the multilayer perceptron (MLP) and prediction. In the testing data, images were processed through the MLP". Exact fusion point and whether the grade fed to the MLP was the DL output or the manual grade is not stated unambiguously.
- Task: presence; grade 0-3; post-excision recurrence
- Dataset: 141 patients / 258 eyes screened; 134 patients / 237 eyes enrolled (176 pterygium). Grading train/test 189/48 images. Recurrence: 108 non-recurrent (86 train/22 test), 15 recurrent (12 train/3 test)
- Validation: single centre (Chang Gung Linkou), random split, no external set
- Metrics: presence sens/spec/acc 0.917; grading acc 86.7-90.6%; recurrence sens 66.67% (95% CI 9.43-99.16), spec 81.82%, PPV 33.33%, NPV 94.74%, acc 80%
- No image-only vs fused ablation for recurrence. Access: FT

**A2. Risk Factors for Recurrence After Pterygium Surgery: An Image Analysis Study**
- Authors: Han SB, Jeon HS, Kim M, Lee SJ, Yang HK, Hwang JM, Kim KG, Hyon JY, Wee WR
- Year/Journal: 2016, Cornea 35(8):1097-1103
- DOI: 10.1097/ICO.0000000000000853 - VERIFIED
- URL: https://pubmed.ncbi.nlm.nih.gov/27100658/
- Category: borderline 4/6 - handcrafted image measurements + demographics, classical statistics (not a learned fusion model)
- Inputs: age, sex; automated image analysis of preop anterior-segment photos: relative length, relative width, relative area, vascularity index (VI). Abstract: "Demographic variables including age and sex were collected. Image analysis was performed ... to measure relative length ... relative width ... relative area ... and vascularity index". Univariate + multivariate analysis. Unclear whether age/sex entered multivariate model (non-significant univariately).
- Task: 1-year recurrence risk factors. Dataset: 149 eyes/149 patients; 28 recurrences (18.8%)
- Validation: none (association study). Result: only VI significant in multivariate; VI>=30 recurrence 33.3% vs 8.1%. Access: ABS

### B. Pterygium - clinical / tabular prediction (cat 4)

**B1. Postsurgery Classification of Best-Corrected Visual Acuity Changes Based on Pterygium Characteristics Using the Machine Learning Technique** - Jais FN, Che Azemin MZ, Hilmi MR, Mohd Tamrin MI, Kamal KM. 2021, Scientific World Journal 2021:6211006. DOI 10.1155/2021/6211006 VERIFIED. https://pmc.ncbi.nlm.nih.gov/articles/PMC8608506/ . Cat 4. Inputs (FT quote): "six attributes ... Donald's pterygium grading ... fibrovascular redness (scales 1-3), thickness (mm), length (mm), total area (px), and dry weight (mcg)" - no demographics, no images directly (area in px is image-derived). Task: BCVA improved yes/no after surgery. n=93 (secondary dataset). RapidMiner: decision tree, SVM, LR, Naive Bayes + ensembles; train/test split. SVM acc 94.44% +/- 5.86%, spec 100%, sens 92.14%. No external validation. Access: FT.

**B2. Quantification of Astigmatism Induced by Pterygium Using Automated Image Analysis** - Han SB et al. 2016, Cornea 35(3):370-376. DOI 10.1097/ICO.0000000000000728 VERIFIED. https://pubmed.ncbi.nlm.nih.gov/26684048/ . Cat 4 (image-derived measurements -> multiple regression). Inputs: RL, RW, RA, VI from photos; outcome pterygium-induced astigmatism (topography pre vs 3 mo post). Model: "PIA = 0.080 x RL (%) + 0.039 x VI - 0.823 (r = 0.502...)". n=97 eyes. No validation. Access: ABS.

**B3. Influences of the three-dimensional parameters of pterygium on corneal astigmatism and the intraocular lens power calculation** - Tang Y, Qian D, Wei L, et al. 2020, Sci Rep 10:5017. DOI 10.1038/s41598-020-61959-3 VERIFIED. Cat 4. Slit-lamp photo + Scheimpflug measured length/width/area/height/cross-sectional area vs PIA and IOL power change; multivariable regression. n=81 eyes. Access: ABS.

**B4. Threshold to Predict Astigmatism Reduction after Pterygium Excision** - Pujol P, Julio G, de Carvalho AM, Kostov B, Marti-Huguet T. 2014, Optom Vis Sci 91(7):747-751. DOI 10.1097/OPX.0000000000000307 VERIFIED. Cat 4. Preop corneal astigmatism ROC threshold 1.05 D (sens 82.5%, spec 80.5%). n=60 eyes. Access: ABS.

**B5. Risk factors for pterygium recurrence based on a retrospective study of 196 patients** - Chen S, Zhang M, Lin Y, et al. 2025, Sci Rep 15:6646. DOI 10.1038/s41598-025-90433-1 VERIFIED. Cat 4. Demographic/clinical + blood indices; multivariate logistic regression: NLR OR 4.35, grade OR 6.08. n=196, 15 recurrences. Access: ABS.

**B6. Preoperative systemic inflammatory indices and tear film parameters as predictors of pterygium recurrence: A matched case-control study** - Kocamis SI, Biskiner E, Kesimal B, Dogan AS. 2026, Eur J Ophthalmol 36(5):1283-1290. DOI 10.1177/11206721261436135 VERIFIED. Cat 4. NLR, PLR, MLR, SII, TBUT, Schirmer; logistic + ROC. 94 eyes (47/47). Access: ABS.

**B7. Characteristics and risk factors of recurrent pterygium underwent excision combined with limbal conjunctival autograft in southern rural China** - Zhu X, Fan M, Luo J, et al. 2026, Front Med 13:1799127. DOI 10.3389/fmed.2026.1799127 VERIFIED. Cat 4. Age, education, sunlight hours, BCVA etc.; multivariable logistic: age only independent factor. n=200. Access: ABS.

**B8. Recurrence rate, time to recurrence, and associated factors after primary pterygium excision with conjunctival-limbal autograft: a prospective cohort study** - Pardo-Bayona M, et al. 2026, BMC Ophthalmol 26:263. DOI 10.1186/s12886-026-04776-y VERIFIED. Cat 4 (bivariate only). n=91; younger age associated. Access: ABS.

**B9. Clinical profile of pterygium in patients seeking eye care in India: EMR-driven big data analytics report III** - Das AV, Podila S, Prashanthi GS, Basu S. 2020, Int Ophthalmol 40:1553-1563. DOI 10.1007/s10792-020-01326-3 VERIFIED. Cat 4 (EMR logistic regression risk factors for presence). n=1,610,843 new patients; 168,807 with pterygium. Access: ABS.

**B10. Refractive outcomes after cataract surgery in eyes with pterygium: validation of a regression-based keratometric prediction model** - Sato K, Kawamatsu A, et al. 2026, Front Ophthalmol 6:1759853. DOI 10.3389/fopht.2026.1759853 VERIFIED. Cat 4 (regression K from CASIA2 AS-OCT parameters). n=20 eyes. Access: ABS.

**B11. Prospective Study: Utility of AS-OCT to Identify Predictive Factors of Recurrence in Pterygium Surgery** - Aguilar-Gonzalez M, et al. 2024, J Clin Med 13:4769. DOI 10.3390/jcm13164769 VERIFIED. Cat 4 (AS-OCT thickness measurements -> discriminant models). n=50 eyes, 8 recurrences. Access: ABS.

(Other population risk-factor logistic regression studies, e.g. Singapore, Korea KNHANES, India SURE RISK, were retrieved in the "logistic regression AND risk factors" query (62 hits) but are epidemiological association studies, not prediction models; not itemised.)

### C. Pterygium - image-only models (cat 1/2/3), incl. those recording clinical data (cat 5)

**C1. Deep learning algorithms for automatic detection of pterygium using anterior segment photographs from slit-lamp and hand-held cameras** - Fang X, Deshmukh M, Chee ML, ... Rim TH, Tham YC. 2022 (online 2021), Br J Ophthalmol 106(12):1642-1647. DOI 10.1136/bjophthalmol-2021-318866 VERIFIED. Cat 1/2. Image-only. Dev 2503 SEED images; internal 629; external 2610 (slit-lamp) + 3701 (hand-held). AUROC any 99.5/99.1/99.7%; referable 98.5/99.7/99.0%. Access: ABS.

**C2. Diagnostic accuracy of a deep learning model for pterygium detection in Barcelos, Brazilian Amazon** - Casagrande D, Gobira M, et al. 2025, Arq Bras Oftalmol 88(6):e20250053. DOI 10.5935/0004-2749.2025-0053 VERIFIED. Cat 5: image-only MobileNet-V2; age/gender recorded and analysed separately ("Logistic regression revealed no statistically significant association between pterygium and demographic variables such as age or gender"). 38 participants/76 eyes; sens 91.43%, spec 90.24%, AUC 0.91. Access: ABS.

**C3. Application of AI models for detecting the pterygium that requires surgical treatment based on anterior segment images** - Gan F, Chen WY, Liu H, Zhong YL. 2022, Front Neurosci 16:1084118. DOI 10.3389/fnins.2022.1084118 VERIFIED. Cat 2 (surgery vs non-surgery). Image-only ensemble (ResNet18/AlexNet/GoogLeNet/VGG11). 172 images. Test acc 94.12%, AUC 0.980. Access: ABS.

**C4. Accurate detection and grading of pterygium through smartphone by a fusion training model** - Liu Y, Xu C, Wang S, ... Liu Z. 2024 (online 2023), Br J Ophthalmol 108(3):336-342. DOI 10.1136/bjo-2022-322552 VERIFIED. Cat 2/3. NOTE "fusion" = mixing slit-lamp (20,987) and smartphone (1,094) images in training, NOT clinical-data fusion. Access: ABS.

**C5. A Novel System for Measuring Pterygium's Progress Using Deep Learning** - Wan C, Shao Y, Wang C, Jing J, Yang W. 2022, Front Med 9:819971. DOI 10.3389/fmed.2022.819971 VERIFIED. Cat 3 (attention U-Net++; width/area measurement; "only needs to input the anterior segment images"). Kappa 0.918 vs doctors. Access: ABS.

**C6. A semantic segmentation-based automatic pterygium assessment and grading system** - Ji Q, Liu W, Ma Q, Qu L, Zhang L, He H. 2025, Front Med 12:1507226. DOI 10.3389/fmed.2025.1507226 VERIFIED. Cat 3/2. TransUnet + curve fitting; Dice 0.9489; grading acc 0.936, kappa 0.8908. Access: ABS.

**C7. Implementation and Application of an Intelligent Pterygium Diagnosis System Based on Deep Learning** - Xu W, Jin L, Zhu PZ, He K, Yang WH, Wu MN. 2021, Front Psychol 12:759229. DOI 10.3389/fpsyg.2021.759229 VERIFIED. Cat 2 (normal/observation/surgery). 1220 images (750/470). Acc 94.68%. Access: ABS.

**C8. Research on an Intelligent Lightweight-Assisted Pterygium Diagnosis Model Based on Anterior Segment Images** - Zheng B, Liu Y, He K, et al. 2021, Dis Markers 2021:7651462. DOI 10.1155/2021/7651462 VERIFIED. Cat 2. 436 images; test 188; MobileNet2 acc 85.11%. Access: ABS.

**C9. Intelligent diagnostic model for pterygium by combining attention mechanism and MobileNetV2** - Wu MN, He K, Yu YB, et al. 2024, Int J Ophthalmol 17(7):1184-1192. DOI 10.18240/ijo.2024.07.02 VERIFIED. Cat 2. 1220 images; test 470; acc 92.77%. Access: ABS.

**C10. Pterygium Screening and Lesion Area Segmentation Based on Deep Learning** - Zhu S, Fang X, Qian Y, et al. 2022, J Healthc Eng 2022:3942110. DOI 10.1155/2022/3942110 VERIFIED. Cat 1/3. VGG16 acc 99%; PSPNet MIoU 86.57%. Access: ABS.

**C11. Automated pterygium detection method of anterior segment photographed images** - Wan Zaki WMD, Mat Daud M, Abdani SR, Hussain A, Mutalib HA. 2018, Comput Methods Programs Biomed 154:71-78. DOI 10.1016/j.cmpb.2017.10.026 VERIFIED. Cat 1 (handcrafted shape features + SVM/ANN). Access: ABS.

**C12. Deep Learning-Based Diagnostic Model for Ocular Surface Neoplastic Diseases** - Sakata R, Shijo T, Ueno Y, ... Yamaguchi T. 2026, Am J Ophthalmol 286:184-195. DOI 10.1016/j.ajo.2026.02.033 VERIFIED. Cat 1 (7-class incl. pterygium, 1,118 pterygium images of 1,491; YOLOv5; 5-fold CV; 299 external images vs 23 clinicians). Pterygium AUC 0.984. Access: ABS.

**C13. Deep learning for diagnosing and grading pterygium: A systematic review and meta-analysis** - Tiong EWW, Soon CYS, Ong ZZ, Liu SH, Qureshi R, Rauz S, Ting DSJ. 2025, Comput Biol Med 196:110743. DOI 10.1016/j.compbiomed.2025.110743 VERIFIED. Review: 20 studies, 45,913 photos; "No studies provided external validation data"; pooled diagnosis sens 98.1%/spec 99.1%; grading 91.2%/92.9%; high risk of bias. Abstract does not mention any clinical-data fusion study. Access: ABS.

**C14. Artificial intelligence assisted pterygium diagnosis: current status and perspectives** - Chen B, Fang XW, Wu MN, et al. 2023, Int J Ophthalmol 16(9):1386-1394. DOI 10.18240/ijo.2023.09.04 VERIFIED. Review (image ML/DL/CV). Access: ABS.

### D. Pterygium / ocular surface - LLM / vision-language (cat 7; relevant to "image + structured")

**D1. Evaluating the Accuracy, Safety, and Equity of Multimodal Large Language Models for Real-World Ocular Surface Disease Diagnosis** - Liu Z, Qian S, Bao X, Li S, Chen W, Liu Z. 2026, Am J Pathol 196(10):2187-2203. DOI 10.1016/j.ajpath.2026.04.004 VERIFIED. Cat 7 (closest "photo + structured clinical data" for pterygium, but zero-shot evaluation of general MLLMs, not a trained model). Abstract: "using a retrospective multimodal data set of 259 representative cases from Aksu, China, including anterior segment photographs and structured clinical data". Models: GPT-5, Gemini-2.5 Pro/Flash, GLM-4.5V, Claude-Sonnet-4.5. Overall acc 77.50-83.73%; "pterygium sensitivity declining to 0.0% to 57.7%"; unsafe recommendations 24-45%; "age-related shortcut learning in pseudophakia misclassification"; recommends human oversight. Structured fields not specified in abstract (full text 403). Access: ABS.

**D2. Large language model-based multimodal system for detecting and grading ocular surface diseases from smartphone images (MOSAIC)** - Li Z, Wang Z, Xiu L, ... Chen W. 2025, Front Cell Dev Biol 13:1600202. DOI 10.3389/fcell.2025.1600202 VERIFIED. Cat 7 ("multimodal" = image + text prompt; images only as patient data). 375 images/290 eyes; pterygium grading acc 66.67% (5-shot). Access: ABS.

**D3. Accuracy of ChatGPT in differentiating ocular surface neoplasms using text-based summaries: pterygium, pseudopterygium, and CIN** - De Luca L, Carla MM, Menna F, Lupo S, Mancini M, Meduri A. 2026, Int Ophthalmol 46:122. DOI 10.1007/s10792-026-03938-7 VERIFIED. Cat 4/7 (text only): "ChatGPT analyzed only structured multimodal textual summaries derived from clinical examination, AS-OCT, and IVCM descriptions, and did not process raw clinical images." n=60 vignettes; pterygium correct 75%. Access: ABS.

**D4. Report Generation System for Slit-Lamp Image Interpretation Using Vision-Language Models** - Ye X, Shen Y, Chen Q, He X, Lu X, Grzybowski A, Jin K, Xie W. 2026, Ophthalmol Ther 15(4):1509-1522. DOI 10.1007/s40123-026-01352-x VERIFIED. Cat 7 (image -> text report; LLaVA/Qwen2.5-VL). 1612 internal + 100 external images; disease acc 0.87-0.88; pterygium >=0.9. Access: ABS.

### E. Broader multimodal ophthalmology - image + tabular fusion (cat 7; closest analogues)

**E1. Establishment of a corneal ulcer prognostic model based on machine learning** - Wang MT, Cai YR, Jang V, Meng HJ, Sun LB, Deng LM, Liu YW, Zou WJ. 2024, Sci Rep 14:16154. DOI 10.1038/s41598-024-66608-7 VERIFIED. Closest anterior-segment analogue. Quote: "clinical data (name, gender, age, best corrected visual acuity, and type of corneal ulcer) of 240 patients ... and respective 1010 slit lamp images ... were then quantified hierarchically ... Combining the above clinical data, the features were used to build the final prognostic model system ... using ... XGBoost, LightGBM." Part 1: 4973 images, 3 centres (segmentation). Perforation/visual impairment AUC 0.77-0.98. Access: FT (abstract+intro checked).

**E2. Multimodal Deep Learning for Differentiating Bacterial and Fungal Keratitis Using Prospective Representative Data** - Prajna NV, Assaf J, Acharya NR, Rose-Nussbaumer J, Lietman TM, Campbell JP, Keenan JD, Song X, Redd TK. 2025, Ophthalmol Sci 5(2):100665. DOI 10.1016/j.xops.2024.100665 VERIFIED. Intermediate fusion: "concatenating the output features vectors of the clinical data model feedforward neural network and the EfficientNet CNN, followed by 2 additional hidden dense layers". n=599 (MADURAI); 70/30 split, 5-fold CV. Image model AUPRC 0.94; "The multimodal model did not substantially improve performance compared with the computer vision model." (useful negative result). Access: FT.

**E3. Keratoconus Progression Determined at the First Visit: A Deep Learning Approach With Fusion of Imaging and Numerical Clinical Data** - Hartmann LM, Langhans DS, Eggarter V, et al. 2024, TVST 13(5):7. DOI 10.1167/tvst.13.5.7 VERIFIED. "Scheimpflug images and numerical tabular data were processed separately in two networks. Then, they were concatenated and processed in a multilayer perceptron." 570 eyes; 80/10/10 split. Acc fused 0.83, tabular-only 0.82, image-only 0.77; ablation (age, posterior elevation most influential). Access: FT.

**E4. Automated Triage for New Keratoconus Referrals Using Multimodal Deep Learning** - Balal S, Kandakji L, Leucci M, Keane PA, Gore D, Pontikos N, Allan BD. 2026, Ophthalmol Sci 6(7):101208. DOI 10.1016/j.xops.2026.101208 VERIFIED. AS-OCT + Placido + tabular; 7396 eyes internal, 963 external; AUROC 0.84 single visit, 0.93 with LSTM sequential visits; simulated triage. Access: ABS.

**E5. Enhancing Early Keratoconus Detection With Multimodal Machine Learning: Integrating Tomography, Biomechanics, and Clinical Risk Factors** - Du K, Peng R, Chen Y, ... Hong J. 2025, Am J Ophthalmol 280:334-346. DOI 10.1016/j.ajo.2025.08.035 VERIFIED. Device-derived numeric parameters (not raw images) + demographic/lifestyle CRF; LASSO + CatBoost; 1035 eyes, 5 centres, internal + external test; FFKC AUROC 0.975 vs CRF-only 0.856. Access: ABS.

**E6. Multimodal AI Models Predicting Glaucoma Progression Using EHR and RNFL Scans** - Koornwinder A, Zhang Y, Ravindranath R, Chang RT, Bernstein IA, Wang SY. 2025, TVST 14(3):27. DOI 10.1167/tvst.14.3.27 VERIFIED. EHR (demographics, eye exam) + RNFL OCT features; TabNet fusion AUROC 0.832 vs EHR-only 0.764, RNFL-only 0.624. n=1472. Access: ABS.

**E7. Automated Detection of Glaucoma With Interpretable Machine Learning Using Clinical Data and Multimodal Retinal Images** - Mehta P, Petersen C, Wen J, et al. 2021, Am J Ophthalmol 231:154-169. DOI 10.1016/j.ajo.2021.04.021 VERIFIED. (UK Biobank; clinical + OCT + fundus). Access: SNIP (title/journal via Crossref only; details UNREAD).

**E8. A deep learning system for predicting time to progression of diabetic retinopathy (DeepDR Plus)** - Dai L, Sheng B, Chen T, et al. 2024, Nat Med 30:584-594. DOI 10.1038/s41591-023-02702-z VERIFIED. Fundus + clinical metadata for time-to-progression. Access: SNIP (details from memory not re-read; treat as UNVERIFIED content).

**E9. EED-Astig: A Multimodal Dataset for Pediatric Astigmatism Severity Prediction** - Liu H, Li S, Lv Y, et al. 2026, Sci Data 13:993. DOI 10.1038/s41597-026-07330-z VERIFIED. Smartphone periocular images (640 children) + "behavioral and demographic metadata (e.g., screen time, birth history)" - dataset, not a validated model. Access: ABS.

**E10. A Mixture-of-Experts Network for Infectious Keratitis Classification Using Multimodal Slit-Lamp Images** - Li FF, Li GX, Yu XX, et al. 2026, TVST 15(6):31. DOI 10.1167/tvst.15.6.31 VERIFIED. Multi-illumination image fusion only (no clinical data) - example of "multimodal" meaning multi-image. Acc 87.40% internal, 83.49% external. Access: ABS.

### F. Reviews: multimodal fusion (strategies, missing modality)
- **Huang SC, Pareek A, Seyyedi S, Banerjee I, Lungren MP.** Fusion of medical imaging and electronic health records using deep learning: a systematic review and implementation guidelines. npj Digit Med 2020;3:136. DOI 10.1038/s41746-020-00341-z VERIFIED. (early / joint / late fusion taxonomy). Access: SNIP.
- **Acosta JN, Falcone GJ, Rajpurkar P, Topol EJ.** Multimodal biomedical AI. Nat Med 2022;28:1773-1784. DOI 10.1038/s41591-022-01981-2 VERIFIED. Access: SNIP.
- **Kline A, Wang H, Li Y, et al.** Multimodal machine learning in precision health: A scoping review. npj Digit Med 2022;5:171. DOI 10.1038/s41746-022-00712-8 VERIFIED. Access: SNIP.
- **Soenksen LR, Ma Y, Zeng C, et al.** Integrated multimodal artificial intelligence framework for healthcare applications (HAIM). npj Digit Med 2022;5:149. DOI 10.1038/s41746-022-00689-4 VERIFIED. Access: SNIP.
- **Wang S, He X, Jian Z, et al.** Advances and prospects of multi-modal ophthalmic artificial intelligence based on deep learning: a review. Eye Vis (Lond) 2024;11:38. DOI 10.1186/s40662-024-00405-1 VERIFIED. Covers "forms of fusion between modalities". Access: ABS.
- **Wu R, Wang H, Chen HT, Carneiro G.** Deep Multimodal Learning with Missing Modality: A Survey. arXiv:2409.07825 (v1 2024-09-12, v4 2026-02-04; "Accepted by TMLR" per arXiv page). DOI 10.48550/arXiv.2409.07825 - DataCite DOI (Crossref 404, arXiv page checked). Access: SNIP (arXiv abstract page).
- **Shi D, Zhang W, Yang J, et al.** A multimodal visual-language foundation model for computational ophthalmology (EyeCLIP). npj Digit Med 2025;8:381. DOI 10.1038/s41746-025-01772-2 VERIFIED. Image + text. Access: SNIP.
- **Almobayed A, Badla O, Muthu PJ, Alba D, Antonietti M, Galor A, Karp CL.** Artificial Intelligence for Diagnostic Guidance in Ocular Surface Disorders. J Clin Med 2026;15:1741. DOI 10.3390/jcm15051741 VERIFIED. Calls for "multimodal integration, and prospective trials that assess human-AI cooperation". Access: ABS.

### G. CDSS / human-in-the-loop, anterior segment (cat 8)
- **Wu X, Huang Y, Liu Z, et al.** Universal artificial intelligence platform for collaborative management of cataracts. Br J Ophthalmol 2019;103:1553-1560. DOI 10.1136/bjophthalmol-2019-314729 VERIFIED. Slit-lamp AI with tiered referral to ophthalmologists. Access: SNIP.
- **Lin H, Li R, Liu Z, et al.** Diagnostic Efficacy and Therapeutic Decision-making Capacity of an AI Platform for Childhood Cataracts in Eye Clinics: A Multicentre Randomized Controlled Trial. EClinicalMedicine 2019;9:52-59. DOI 10.1016/j.eclinm.2019.03.001 VERIFIED. Access: SNIP.
- **Li Z, Jiang J, Chen K, et al.** Preventing corneal blindness caused by keratitis using artificial intelligence. Nat Commun 2021;12:3738. DOI 10.1038/s41467-021-24116-6 VERIFIED. Image-only DL (slit-lamp + smartphone). Access: SNIP.
- **Parikh KS, Shuff J, Reddy K, ... Shekhawat NS.** Development and validation of a user-friendly smartphone imaging and telemedicine platform for remote diagnosis of anterior segment eye disease. medRxiv 2025 (preprint, not peer reviewed). DOI 10.1101/2025.11.11.25339801 VERIFIED. "anterior segment images and clinical data uploaded to a cloud-based database for remote ophthalmologist (RO) review"; N=1093; pterygium agreement kappa 0.47 (PA 94%). No AI model: human review of images + clinical data. Access: ABS.
- Liu Z et al. 2026 (D1) also concludes MLLMs need "human oversight ... supervised triage workflows".

## 4. Reporting guidelines (all VERIFIED via Crossref unless noted)
| Guideline | Citation | DOI |
|---|---|---|
| CLAIM 2024 update | Tejani AS, Klontzas ME, Gatti AA, et al. Checklist for Artificial Intelligence in Medical Imaging (CLAIM): 2024 Update. Radiol Artif Intell 2024;6(4):e240300 | 10.1148/ryai.240300 |
| CLAIM original (2020) | Mongan J, Moy L, Kahn CE Jr. Radiol Artif Intell 2020;2(2):e200029 | 10.1148/ryai.2020200029 |
| CLAIM E&E (new, 2026-09-30) | "Checklist for Artificial Intelligence in Medical Imaging (CLAIM): Explanation, Elaboration, and Examples". Radiol Artif Intell 2026; e260835 (authors not checked) | 10.1148/ryai.260835 (Crossref listing only) |
| TRIPOD+AI | Collins GS, Moons KGM, Dhiman P, et al. BMJ 2024;385:e078378 | 10.1136/bmj-2023-078378 |
| STARD-AI (published) | Sounderajah V, Guni A, Liu X, et al. The STARD-AI reporting guideline for diagnostic accuracy studies using artificial intelligence. Nat Med 2025;31:3283-3289 (published 2025-09-15) | 10.1038/s41591-025-03953-8 |
| STARD-AI author correction | Nat Med 2026;32:3493 | 10.1038/s41591-026-04570-9 |
| STARD-AI (radiology co-publication/commentary) | Hutfluss E, Islam N, McInnes M, et al. Can Assoc Radiol J 2026 (online 2026-06-15) - nature (co-publication vs commentary) not checked | 10.1177/08465371261456263 |
| TRIPOD-LLM | Gallifant J, Afshar M, Ameen S, et al. Nat Med 2025;31:60-69 | 10.1038/s41591-024-03425-5 |
| DECIDE-AI | Vasey B, Nagendran M, Campbell B, et al. Nat Med 2022;28:924-933; also BMJ 2022;377:e070904 | 10.1038/s41591-022-01772-9 ; 10.1136/bmj-2022-070904 |
| CONSORT-AI | Liu X, Cruz Rivera S, Moher D, et al. Nat Med 2020;26:1364-1374; BMJ 2020;370:m3164 | 10.1038/s41591-020-1034-x ; 10.1136/bmj.m3164 |
| SPIRIT-AI | Cruz Rivera S, Liu X, Chan AW, et al. Nat Med 2020;26:1351-1363; BMJ 2020;370:m3210 | 10.1038/s41591-020-1037-7 ; 10.1136/bmj.m3210 |
| PROBAST+AI | Moons KGM, Damen JAA, Kaul T, et al. BMJ 2025;388:e082505 | 10.1136/bmj-2024-082505 |
(BMJ volume 370 for CONSORT-AI/SPIRIT-AI not returned by Crossref - volume field empty; article numbers m3164/m3210 verified.)

## 5. Limitations
- No access to Google Scholar, Scopus, Web of Science, IEEE Xplore or CNKI/Wanfang APIs; IEEE/Springer conference proceedings covered only through general web search and Europe PMC (which indexes few CS proceedings). Chinese-language journals not searched directly.
- Europe PMC full-text search covers only open-access full texts; paywalled methods sections (e.g., Liu 2026 Am J Pathol, 403) could not be checked for structured-field details.
- Several broader-analogue entries (E7, E8, F, G) are cited from Crossref metadata only; their content descriptions are from abstracts or general knowledge and should be re-read before quoting.
- "Hits" for very broad Europe PMC free-text queries (e.g., "multimodal ophthalmic diagnosis" = 5490) are dominated by irrelevant "multimodal imaging" case reports; only top 30-50 by relevance were screened.
