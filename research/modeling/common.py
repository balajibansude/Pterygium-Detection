"""Shared paths and small helpers for the modeling pipeline.

Raw data under Datasets/ is only ever read. Patient-level intermediate tables go to
data/processed/ and experiment artifacts to artifacts/; both are git-ignored.
Tracked outputs (research/results/, research/reports/, split manifests) contain no MRD numbers.
"""
import hashlib
import json
import random
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DATASETS = ROOT / "Datasets"
HOSPITAL_CSV = DATASETS / "Data-HVD 12.09.2025 - Sheet1.csv"   # canonical raw source (MASTER §1 item 7)
CLEANED_XLSX = DATASETS / "CLEANED_PATIENT_DATA.xlsx"          # used only for column names (positions verified in MASTER §4.1)
BR_DIR = DATASETS / "BR-Pterygium Dataset.v2i.folder"            # authoritative BR copy (v1 is byte-identical)
BR_REVIEW_DIR = ROOT / "research" / "data_analysis" / "outputs" / "br"

PROCESSED = ROOT / "data" / "processed"          # git-ignored, may hold MRD-level rows
ARTIFACTS = ROOT / "artifacts"                   # git-ignored: checkpoints, per-sample predictions, heatmaps
RESULTS = ROOT / "research" / "results"          # tracked aggregate results
FIGURES = RESULTS / "figures"
REPORTS = ROOT / "research" / "reports"
SPLITS = ROOT / "research" / "modeling" / "splits" / "manifests"
CONFIGS = ROOT / "research" / "modeling" / "configs"

BR_LABELS = {"No Pterygium": 0, "Pterygium": 1}


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with open(path, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def seed_everything(seed: int) -> None:
    random.seed(seed)
    np.random.seed(seed)
    try:
        import torch
        torch.manual_seed(seed)
        torch.cuda.manual_seed_all(seed)
        torch.backends.cudnn.deterministic = True
        torch.backends.cudnn.benchmark = False
    except ImportError:
        pass


def write_json(path: Path, obj) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(obj, indent=2, default=str))


def br_index():
    """Image index of the authoritative BR copy: image_id (sha256[:12]), label, path.

    The path is kept only in memory / git-ignored files, because BR filenames encode the label.
    """
    import pandas as pd
    rows = []
    for label in BR_LABELS:
        for p in sorted(BR_DIR.glob(f"*/{label}/*.jpg")):
            digest = sha256_file(p)
            rows.append({"image_id": digest[:12], "sha256": digest, "label": BR_LABELS[label],
                         "label_name": label, "roboflow_split_v2": p.parent.parent.name,
                         "filename": p.name, "path": str(p)})
    df = pd.DataFrame(rows)
    assert df.image_id.is_unique, "image_id prefix collision"
    return df
