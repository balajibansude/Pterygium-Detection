# Pterygium Detection and Severity Assessment

Development and evaluation of AI methods for pterygium detection and severity assessment using anterior-eye images and structured clinical information.

## Current status

**Stage: research experimentation complete — internal validation only. Clinical/label validation items are still open; this is not a clinically validated system.**

- **Image model:** ConvNeXt-Tiny was selected under the predefined development-only protocol for BR-Pterygium binary detection. Dev OOF AUC 0.948 ± 0.010 (3 seeds); locked-test ROC-AUC 0.969 [0.924, 0.997]. It is not statistically distinguishable from DenseNet121 on the locked test set.
- **Hospital data:** the recorded-grade (1 / 2 / 3) experiment is exploratory only.
- **Multimodal:** not possible with the current data.

Start with `research/final/README.md`.

## Datasets

| Dataset | Description | Local status |
|---|---|---|
| Hospital / HVD clinical dataset | Pterygium surgical cohort: demographics, pre-op examination, grades, surgery, follow-up. No images. | Present (not tracked in Git) |
| BR-Pterygium | 338 external eye photographs, binary folder labels (Pterygium / No Pterygium), Roboflow export, CC BY 4.0 | Present (not tracked in Git) |
| SLID (Slit-Lamp Image Dataset) | Slit-lamp images with lesion annotations | **Currently unavailable locally** |

All datasets live in `Datasets/`, which is excluded from version control. Patient data, images, spreadsheets and model weights are never committed (see `.gitignore`).

## Repository layout

```
research/
├── final/           # final research package: summary, results tables, methodology, claims, status
├── reports/         # dataset audit and experiment reports
├── results/         # aggregate result CSVs/JSON and ROC/calibration figures (no patient-level rows)
├── modeling/        # splits, image and tabular pipelines, post-training analyses
└── data_analysis/   # read-only audit scripts and their aggregate outputs
demo_app/            # one-page research demonstration (frozen ConvNeXt-Tiny); see research/final/README.md §11–§12
```

Model checkpoints and per-image artifacts live in `artifacts/`, and patient-level tables in `data/`. Both are git-ignored.
