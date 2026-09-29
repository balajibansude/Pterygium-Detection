"""Build research/reports/DATASET_MANIFEST.json: SHA-256 + metadata for every file under Datasets/.

Read-only with respect to Datasets/. Re-run after any change to Datasets/ and diff the output.
Usage: python research/data_analysis/build_manifest.py
"""
import datetime
import hashlib
import json
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "Datasets"
OUT = ROOT / "research" / "reports" / "DATASET_MANIFEST.json"

DATASETS = {
    "HVD_hospital": {
        "name": "HVD hospital pterygium surgical cohort",
        "source": "Hospital records (HVD), provided by the project team",
        "license": "Private clinical data - ethics approval / data-use terms REQUIRE CONFIRMATION",
        "provenance": "Google-Sheets-style export dated 12.09.2025; cleaned/eye-level derivatives produced by an unknown, undocumented process",
        "contains_identifiers": ["MRD_No (direct identifier)", "Area (quasi-identifier)", "Age+Sex+dates (quasi-identifiers)"],
        "labels": "Per-eye pterygium Grade (1-4, plus '1-2'/'2-3'; scale UNDOCUMENTED), Type (morphology), Surgery type/date, follow-up complications (free text)",
    },
    "BR_Pterygium": {
        "name": "BR-Pterygium Dataset (Roboflow Universe)",
        "source": "https://universe.roboflow.com/mauro-gobira/br-pterygium-dataset",
        "license": "CC BY 4.0 (per README.dataset.txt)",
        "provenance": "Roboflow export; images pre-resized to 640x640 (stretch), EXIF stripped, no augmentation. v1 and v2 contain byte-identical images with different splits.",
        "labels": "Folder classification: 'Pterygium' / 'No Pterygium'. No boxes, masks, severity, or patient IDs.",
    },
    "SLID": {
        "name": "SLID (Slit-Lamp Image Dataset)",
        "source": "https://github.com/xumingyu-hub/SLID (per ~/Downloads/download_slid.sh)",
        "license": "None found in repository per earlier download notes - REQUIRES CONFIRMATION",
        "provenance": "NOT PRESENT in Datasets/ - neither images nor Annotations.csv exist locally",
        "labels": "UNVERIFIED",
    },
}


def classify(rel: Path):
    s = str(rel)
    if s.startswith("BR-Pterygium Dataset.v1i"):
        return "BR_Pterygium", "raw (Roboflow export v1, 2-way split)"
    if s.startswith("BR-Pterygium Dataset.v2i"):
        return "BR_Pterygium", "raw (Roboflow export v2, 3-way split; same images as v1)"
    if s.startswith("Data-HVD"):
        return "HVD_hospital", "raw"
    if s.startswith("CLEANED_PATIENT_DATA"):
        return "HVD_hospital", "cleaned (undocumented, derived from raw CSV text)"
    if s.startswith("EYE_LEVEL_MODEL_DATA"):
        return "HVD_hospital", "derived eye-level table (undocumented; contains label transformations)"
    return "UNKNOWN", "UNKNOWN - REQUIRES CONFIRMATION"


def sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def main():
    files = []
    by_hash = {}
    for p in sorted(DATA.rglob("*")):
        if not p.is_file():
            continue
        rel = p.relative_to(DATA)
        ds, status = classify(rel)
        entry = {"path": f"Datasets/{rel}", "dataset": ds, "status": status, "type": p.suffix.lower().lstrip("."),
                 "bytes": p.stat().st_size, "sha256": sha256(p)}
        if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"}:
            parts = rel.parts
            entry.update(split=parts[1], label=parts[2])
        elif p.suffix.lower() in {".xlsx", ".xls"}:
            xl = pd.ExcelFile(p)
            entry["sheets"] = {s: list(xl.parse(s, header=None).shape) for s in xl.sheet_names}
        elif p.suffix.lower() == ".csv":
            entry["shape_no_header"] = list(pd.read_csv(p, header=None, dtype=str).shape)
        by_hash.setdefault(entry["sha256"], []).append(entry["path"])
        files.append(entry)
    for e in files:
        others = [x for x in by_hash[e["sha256"]] if x != e["path"]]
        if others:
            e["identical_to"] = others

    manifest = {
        "generated_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "generator": "research/data_analysis/build_manifest.py",
        "root": "Datasets/",
        "datasets": DATASETS,
        "summary": {
            "files": len(files),
            "by_dataset": pd.Series([f["dataset"] for f in files]).value_counts().to_dict(),
            "duplicate_hash_groups": sum(1 for v in by_hash.values() if len(v) > 1),
        },
        "files": files,
    }
    OUT.write_text(json.dumps(manifest, indent=1))
    print(json.dumps(manifest["summary"], indent=1))
    for v in by_hash.values():
        if len(v) > 1 and not v[0].endswith(".jpg"):
            print("identical:", v)


if __name__ == "__main__":
    main()
