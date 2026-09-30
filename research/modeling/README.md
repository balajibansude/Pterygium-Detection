# Modeling pipeline

This README covers reproduction. The findings are in `research/reports/` (see "Reports" below).

**Environment.** The project venv reuses the pyenv Python 3.10 PyTorch install:

```bash
~/.pyenv/versions/3.10.14/bin/python3 -m venv --system-site-packages .venv
.venv/bin/pip install -r research/modeling/requirements.txt --index-url https://download.pytorch.org/whl/cu124 --extra-index-url https://pypi.org/simple
```

**Run order.** Each step reads only raw `Datasets/` and earlier outputs:

| Step | Command | Writes |
|---|---|---|
| 1 | `.venv/bin/python research/modeling/data_audit/hospital_modeling_audit.py` | `data/processed/hospital/eyes_preop.parquet` (ignored), `reports/MODELING_DATA_DICTIONARY.md`, `results/hospital_*` |
| 2 | `.venv/bin/python research/modeling/data_audit/image_modeling_audit.py` | `data/processed/br/image_index.parquet` (ignored), `results/br_modeling_audit_summary.json` |
| 3 | `.venv/bin/python research/modeling/splits/make_br_splits.py` | `splits/manifests/br_split_primary.csv` (tracked; image_id only) |
| 4 | `.venv/bin/python research/modeling/image_pipeline/train_cv.py` | fold checkpoints and OOF predictions in `artifacts/image/` (ignored), `results/image_training_history.csv` |
| 5 | `.venv/bin/python research/modeling/image_pipeline/baselines.py` | baseline OOF predictions and dev fits |
| 6 | `.venv/bin/python research/modeling/image_pipeline/evaluate.py --stage dev` | dev metrics; **freezes the protocol** (thresholds, selected model, config hash) |
| 7 | `.venv/bin/python research/modeling/image_pipeline/evaluate.py --stage test` | **one-time** locked-test evaluation (refuses a second run) |
| 8 | `.venv/bin/python research/modeling/image_pipeline/gradcam.py --models <m> ...` | heatmaps (ignored) and `results/gradcam_attention_summary.csv` |
| 9 | `.venv/bin/python research/modeling/image_pipeline/error_analysis.py --models <m> ...` | `results/image_error_analysis.csv` |
| 10 | `.venv/bin/python research/modeling/tabular/run_tabular.py` | `results/tabular_*` |

**Data safety:**
- **Nothing in `Datasets/` is ever written.**
- Tables that contain MRD numbers live only in `data/processed/` and `artifacts/`, and both are git-ignored.
- Split manifests carry `image_id = sha256[:12]` and never the label-encoding filename.

**Reports:**
- `research/reports/TRAINING_DATA_READINESS_REPORT.md`
- `MODELING_DATA_DICTIONARY.md`
- `TARGET_DEFINITION_REPORT.md`
- `IMAGE_MODEL_COMPARISON.md`
- `SEVERITY_EXPERIMENT_REPORT.md`
- `MULTIMODAL_FEASIBILITY_REPORT.md`
