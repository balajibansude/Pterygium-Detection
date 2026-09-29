# Pterygium Detection and Severity Assessment

Development and evaluation of AI methods for pterygium detection and severity assessment using anterior-eye images and structured clinical information.

## Current status

**Stage: Dataset audit completed; model training not started.**

No models have been trained, no train/test splits have been created, and no data has been preprocessed. No results exist yet.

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
├── reports/         # dataset audit reports, data dictionary, manifest, cleaning plan
└── data_analysis/   # read-only audit scripts and their aggregate outputs
```

Start with `research/reports/MASTER_DATA_AUDIT_REPORT.md`.
