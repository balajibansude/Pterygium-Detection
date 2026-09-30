# How Machine Learning and Deep Learning Are Used in This Project

**Date:** 2026-09-30.

This project has **two separate AI components**. They were developed and evaluated on **different datasets, answering different questions**:

| | Deep learning (DL) component | Machine learning (ML) component |
|---|---|---|
| Question | Does an eye photograph carry the BR label *Pterygium* or *No Pterygium*? | Do pre-operative clinical variables relate to the hospital's **recorded** grade label (1 / 2 / 3)? |
| Data | BR-Pterygium: 338 images | HVD hospital sheet: 277 eyes / 207 patients (strict set) |
| Input | Pixels (RGB image) | Structured, tabular clinical measurements |
| Output | Probability of *Pterygium* | Predicted recorded-grade category (exploratory) |
| Status | Internal validation with a locked test set | Exploratory, associational |

> **There is no validated multimodal image + clinical model.** The datasets have no reliable image → patient → eye linkage. The hospital sheet has no images, and the BR images have no patient or clinical data. The two components were therefore evaluated separately and **must not be combined** into a single prediction.

---

## Part A — Deep learning (image-based pterygium detection)

The task is **CNN-based binary image classification**: each photograph is classified as *Pterygium* or *No Pterygium* by a convolutional neural network.

### A.1 Why deep learning suits this task
- The signal is **visual and spatial**: a fibrovascular wedge of conjunctival tissue growing across the limbus onto the cornea. It varies in size, shape, redness, position and illumination.
- **Convolutional neural networks (CNNs)** learn hierarchical visual features (edges → textures → structures) directly from pixels, without hand-designed rules.
- **The experiment confirms it:**
  - **hand-crafted** colour/texture features with logistic regression are near chance (test AUC 0.566);
  - **frozen generic** CNN features reach only 0.762;
  - **fine-tuned** CNNs reach 0.80–0.97.
  - Most of the performance therefore comes from learning task-specific visual features.

### A.2 Transfer learning and ImageNet initialisation
- With only 271 development images, training a CNN from scratch would overfit. **Transfer learning** starts from networks pretrained on ImageNet (1.28 M natural images), which already encode general visual features.
- All six architectures were initialised from **torchvision ImageNet weights**: ResNet18/DenseNet121/EfficientNet-B0/ConvNeXt-Tiny `IMAGENET1K_V1`; ResNet50/MobileNetV3-Large `IMAGENET1K_V2`.
- The 1000-class ImageNet head was replaced by a **2-class head** (No Pterygium / Pterygium).
- **Fine-tuning:** all layers were trained end to end with a small learning rate (AdamW, 1e-4, warm-up + cosine), so the pretrained features adapt without being destroyed.

### A.3 CNN architectures compared

| Architecture | Design idea | Dev OOF AUC (seed 1) | 3-seed mean ± SD | Locked-test AUC |
|---|---|---:|---|---:|
| ResNet18 | Residual (skip) connections; 18 layers | 0.833 | – | 0.892 |
| ResNet50 | Deeper residual network with bottleneck blocks | 0.884 | 0.898 ± 0.014 | 0.922 |
| DenseNet121 | Dense connectivity: each layer receives all earlier feature maps | 0.892 | 0.904 ± 0.010 | 0.967 |
| EfficientNet-B0 | Compound scaling of depth, width and resolution; MBConv blocks | 0.834 | 0.844 ± 0.009 | 0.797 |
| MobileNetV3-Large | Lightweight depthwise-separable blocks for mobile devices | 0.852 | – | 0.936 |
| **ConvNeXt-Tiny** | Modernised CNN (large 7×7 kernels, LayerNorm, inverted bottlenecks; transformer-inspired design) | **0.957** | **0.948 ± 0.010** | **0.969** |

**ConvNeXt-Tiny was selected** under the **predefined, development-only model-selection protocol**, because it achieved the highest development out-of-fold ROC-AUC; the test set was not consulted. The three-seed stability analysis then confirmed that it had the highest and most consistent development OOF AUC across all three seeds (0.948 ± 0.010). On the small locked test set, its ROC-AUC is **not statistically distinguishable** from DenseNet121's (paired difference +0.002 [−0.035, +0.045]).

### A.4 Image preprocessing (identical in research and in the demo app)
1. Decode the image and convert it to **RGB**.
2. **Resize to 256 × 256** (bicubic; aspect ratio stretched, as in the training images).
3. **Resize to 224 × 224** (antialiased).
4. Scale to [0, 1] and apply **ImageNet normalisation**: mean (0.485, 0.456, 0.406), std (0.229, 0.224, 0.225).

### A.5 Augmentation (training only)
- **Applied, all mild:** random resized crop (scale 0.85–1.0), horizontal flip, ±10° rotation, 5% translation, and brightness/contrast (0.15) and saturation (0.10) jitter.
- **Hue is never changed**, because redness and vascularity are part of the lesion appearance.
- **No blur or noise** is added, which preserves fine fibrovascular detail.
- Augmentation improves robustness to pose and lighting without creating synthetic patients.

### A.6 Training and evaluation safeguards
- **Loss and stopping:** class-weighted cross-entropy for the 110 / 161 imbalance; early stopping on validation loss, keeping the best checkpoint.
- **Grouped CV:** 5-fold cross-validation **grouped by suspected person**, so images of the same person never sit in both training and validation.
- **Final model and threshold:** the mean probability of the 5 fold models. The threshold is Youden J on dev OOF (0.373 for ConvNeXt-Tiny).
- **Locked test:** a person-grouped set, evaluated **once** after the protocol was frozen.
- **Seed stability:** 12 runs showed an AUC SD of about 0.01, and exact reproducibility at the primary seed.

### A.7 Explainability: Grad-CAM
- **What it does:** Grad-CAM weights the last convolutional feature maps by the gradient of the *Pterygium* score. It highlights the image regions that most increased that score.
- **Findings:** for correctly detected pterygium images, ConvNeXt-Tiny's attention peak was inside the central eye region in 24/24 test images. For true negatives, attention is diffuse.
- **Limit:** Grad-CAM is a **qualitative interpretability aid**. It is low-resolution (7×7), and it **does not prove** that the model uses the lesion itself.

### A.8 Robustness: occlusion analysis
- **Method:** regions of the image were masked, and the frozen model re-scored.
- **Hiding the central eye region:** test AUC dropped from 0.969 to about **0.47–0.54 (chance)**.
- **Keeping only the centre:** AUC stayed at 0.96–0.98.
- **Interpretation:** the predictive signal lies in the central ocular region, not in the periocular skin or background. The test is still geometric and non-causal.

---

## Part B — Machine learning (structured clinical data and the recorded hospital grade)

### B.1 Why classical ML suits this task
- The hospital data is **tabular**: a few dozen structured variables per eye, with missing values and mixed numeric and categorical types.
- On small tabular datasets (277 eyes), **classical ML models** are usually as accurate as deep networks, more data-efficient and easier to interpret: linear models, tree ensembles and kernel methods.
- The goal was **exploratory prediction of the hospital's recorded grade labels (Grade 1 / Grade 2 / Grade 3)**: to measure whether pre-operative variables carry information about the *recorded* grade, not to build a clinical severity tool.

### B.2 Structured clinical variables used (pre-operative only)
- **Numeric:** age, uncorrected and best-corrected distance visual acuity (UCVA, BCVA, as logMAR), near visual acuity (N), sphere, cylinder, complaint duration (months).
- **Flags:** CF/HM acuity (not converted to logMAR), near acuity below N36, refraction placeholder.
- **Categorical:** sex, lens status.
- **Excluded as leakage or identifiers:** MRD, eye/laterality, area, surgery date and type, all follow-up variables, and pterygium type (a same-exam lesion descriptor).

### B.3 Models

| Model | Kind | Why included |
|---|---|---|
| Majority class, stratified random | Baselines | Reference floor |
| Multinomial logistic regression | Linear | Transparent, calibrated baseline |
| **Proportional-odds ordinal logistic regression** | Linear, ordinal | Respects the *order* 1 < 2 < 3 without assuming equal spacing |
| Random forest | Tree ensemble (bagging) | Non-linear interactions; robust to scale |
| **LightGBM** | Gradient-boosted trees | Strong tabular learner; handles non-linearity |
| RBF-SVM | Kernel method | Non-linear margin-based classifier |

Hyperparameters were **fixed before running**, with no tuning, so the CV estimates are not optimistically selected.

### B.4 Preprocessing inside folds
- **Fitted on training folds only:** median imputation with missing-value indicators, standardisation, and one-hot encoding (rare categories pooled). All of it sits **inside an sklearn Pipeline**, so it is fitted on each **training fold only**.
- This prevents information from validation eyes leaking into the preprocessing, for example through the imputation median.

### B.5 Patient-grouped cross-validation
- Patient-grouped: 5-fold **`StratifiedGroupKFold` grouped by MRD** (patient), repeated with 5 seeds.
- Both eyes of a patient are always in the same fold. The code asserts that no MRD crosses the train/validation split.

### B.6 Metrics
- **Macro-F1 (primary):** the average F1 over the three grade classes, which weights the small grades 1 and 3 equally with grade 2.
- **Quadratic-weighted kappa (QWK):** agreement in *rank order*, where large disagreements (1 ↔ 3) are penalised more.
- **Also reported:** balanced accuracy, accuracy, rank-MAE and macro one-vs-rest AUC.
- **Uncertainty:** SD over seeds, plus a 95% patient bootstrap CI.

### B.7 What was found (associations only)
- **Better than chance:** the learned models reach macro-F1 ≈ 0.43–0.47 and QWK ≈ 0.33–0.40, against 0.24–0.33 and ≈ 0 for the baselines. So pre-operative variables carry **modest rank-order information** about the recorded grade.
- **Not better than always guessing the commonest grade:** **no model beats the majority-class accuracy (0.574)**, which comes from always predicting grade 2.
- **Models are indistinguishable** from one another.
- **Most informative feature:** BCVA logMAR, by permutation importance. This is an association within operated eyes, not a causal mechanism.
- **The grades are recorded labels on an undocumented scale.** They are not "mild / moderate / severe", and this component is **not a validated severity classifier**.
- **No final fitted tabular model was saved or deployed.** The experiment produced cross-validated estimates only. The demo application therefore shows this component as **documentation, not as a live prediction** (see `README.md` §9).

---

## Part C — Why there is no multimodal model

A valid multimodal model needs, for every example, a verified chain:

```
image  →  patient  →  eye  →  clinical record (same visit)  →  label
```

| Link | Hospital (HVD) | BR-Pterygium |
|---|---|---|
| Images | **None** | 338 |
| Patient ID | MRD | **None** |
| Eye / laterality | Yes | **None** |
| Clinical variables | Yes | **None** |
| Shared key | – | – |

- **Why pairing is not an option:** pairing BR images with hospital records, whether by label or at random, would create **fabricated patients**, and any "multimodal" performance would be meaningless.
- **What the demo application does:**
  - it runs **only** the image model;
  - it states that image-based severity is **not validated**;
  - it does **not** merge the image result with any clinical prediction.
- **Future multimodal design:** a design for when linked hospital photographs exist is given in `research/reports/MULTIMODAL_FEASIBILITY_REPORT.md`. It is a design only and is not implemented.
