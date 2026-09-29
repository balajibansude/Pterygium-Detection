"""Read-only audit of the BR-Pterygium image exports (v1i, v2i).

Computes per-image metadata, exact (MD5) and perceptual (pHash/dHash) hashes,
then reports duplicates within/between exports, splits and classes.
Nothing under Datasets/ is modified.

Usage: python research/data_analysis/audit_images.py
Outputs: research/data_analysis/outputs/br_images.csv, br_near_dup_pairs.csv, br_image_summary.json
"""
import hashlib
import itertools
import json
import re
from collections import Counter, defaultdict
from pathlib import Path

import imagehash
import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "Datasets"
OUT = ROOT / "research" / "data_analysis" / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
NEAR_DUP_THRESHOLD = 8  # pHash Hamming distance (64-bit); <=8 treated as near-duplicate candidate

STEM_RE = re.compile(r"^(?P<copy>Co-pia-de-)?(?P<base>.+?)_(?P<ext>jpg|jpeg|png)\.rf\.(?P<rf>[0-9a-f]+)\.jpg$", re.I)


def md5(path):
    return hashlib.md5(path.read_bytes()).hexdigest()


def record(path):
    rel = path.relative_to(DATA)
    version, split, label = rel.parts[0], rel.parts[1], rel.parts[2]
    m = STEM_RE.match(path.name)
    row = {
        "path": str(rel), "version": "v1" if ".v1i." in version else "v2",
        "split": split, "label": label, "filename": path.name,
        "bytes": path.stat().st_size, "md5": md5(path),
        "is_copy_prefixed": bool(m and m["copy"]),
        "source_stem": m["base"] if m else None,
        "source_number": (re.search(r"\((\d+)\)|-(\d+)-?$", m["base"]) if m else None),
    }
    sn = row["source_number"]
    row["source_number"] = int(next(g for g in sn.groups() if g)) if sn else None
    try:
        with Image.open(path) as im:
            im.verify()
        with Image.open(path) as im:
            row.update(width=im.width, height=im.height, mode=im.mode, format=im.format,
                       has_exif=bool(im.getexif()))
            rgb = im.convert("RGB")
            row["phash"] = str(imagehash.phash(rgb))
            row["dhash"] = str(imagehash.dhash(rgb))
            arr = np.asarray(rgb.convert("L"), dtype=np.float32)
            row["mean_brightness"] = round(float(arr.mean()), 1)
            row["contrast_std"] = round(float(arr.std()), 1)
            row["corrupt"] = False
    except Exception as e:  # noqa: BLE001 - we want to record any decode failure
        row.update(corrupt=True, error=str(e))
    return row


def main():
    files = sorted(p for p in DATA.glob("BR-Pterygium*/*/*/*") if p.suffix.lower() in {".jpg", ".jpeg", ".png", ".webp"})
    df = pd.DataFrame([record(p) for p in files])
    df.to_csv(OUT / "br_images.csv", index=False)

    summary = {"total_files": len(df), "corrupt": int(df.corrupt.sum())}
    for v, g in df.groupby("version"):
        summary[v] = {
            "images": len(g),
            "by_split_label": g.groupby(["split", "label"]).size().to_dict().__repr__(),
            "dimensions": Counter(zip(g.width, g.height)).most_common(5).__repr__(),
            "formats": g.format.value_counts().to_dict(), "modes": g["mode"].value_counts().to_dict(),
            "copy_prefixed": g.groupby("label").is_copy_prefixed.sum().to_dict(),
            "exact_dup_groups": int((g.md5.value_counts() > 1).sum()),
            "unique_source_stems": int(g.source_stem.nunique()),
        }

    # Near-duplicate pairs (all images, both exports).
    hashes = [imagehash.hex_to_hash(h) for h in df.phash]
    pairs = []
    for i, j in itertools.combinations(range(len(df)), 2):
        d = hashes[i] - hashes[j]
        if d <= NEAR_DUP_THRESHOLD:
            a, b = df.iloc[i], df.iloc[j]
            pairs.append({"a": a.path, "b": b.path, "phash_dist": d,
                          "same_version": a.version == b.version, "same_split": a.split == b.split,
                          "same_label": a.label == b.label, "same_md5": a.md5 == b.md5,
                          "same_source_stem": a.source_stem == b.source_stem})
    pairs = pd.DataFrame(pairs)
    pairs.to_csv(OUT / "br_near_dup_pairs.csv", index=False)

    within = pairs[pairs.same_version] if len(pairs) else pairs
    for v in ("v1", "v2"):
        w = within[within.a.str.contains(f".{v}i.", regex=False)] if len(within) else within
        summary[f"{v}_near_dup_pairs"] = {
            "total": len(w),
            "exact_md5": int(w.same_md5.sum()) if len(w) else 0,
            "cross_split": int((~w.same_split).sum()) if len(w) else 0,
            "cross_label (label conflict)": int((~w.same_label).sum()) if len(w) else 0,
            "dist_hist": w.phash_dist.value_counts().sort_index().to_dict() if len(w) else {},
        }
        # connected components -> estimated number of distinct underlying images
        g = df[df.version == v]
        parent = {p: p for p in g.path}

        def find(x):
            while parent[x] != x:
                parent[x] = parent[parent[x]]
                x = parent[x]
            return x
        for a, b in zip(w.a, w.b) if len(w) else []:
            parent[find(a)] = find(b)
        comps = defaultdict(list)
        for p in g.path:
            comps[find(p)].append(p)
        summary[f"{v}_near_dup_clusters"] = {
            "distinct_after_clustering": len(comps),
            "cluster_size_hist": Counter(len(c) for c in comps.values()).__repr__(),
        }

    # v1 <-> v2 correspondence via source stem.
    v1 = df[df.version == "v1"].set_index("source_stem")
    v2 = df[df.version == "v2"].set_index("source_stem")
    common = v1.index.intersection(v2.index)
    j = v1.loc[common, ["split", "label", "phash", "md5"]].join(v2.loc[common, ["split", "label", "phash", "md5"]], lsuffix="_v1", rsuffix="_v2")
    j["phash_dist"] = [imagehash.hex_to_hash(a) - imagehash.hex_to_hash(b) for a, b in zip(j.phash_v1, j.phash_v2)]
    summary["v1_v2"] = {
        "v1_stems": int(v1.index.nunique()), "v2_stems": int(v2.index.nunique()), "common_stems": len(common),
        "duplicate_stems_within_v1": int(v1.index.duplicated().sum()), "duplicate_stems_within_v2": int(v2.index.duplicated().sum()),
        "label_changed": int((j.label_v1 != j.label_v2).sum()),
        "split_transition": j.groupby(["split_v1", "split_v2"]).size().to_dict().__repr__(),
        "identical_md5": int((j.md5_v1 == j.md5_v2).sum()),
        "phash_dist_hist": j.phash_dist.value_counts().sort_index().to_dict(),
    }

    # External single image in project root.
    ext = ROOT / "pterygium.jpg"
    if ext.exists():
        h = imagehash.phash(Image.open(ext).convert("RGB"))
        dists = [h - x for x in hashes]
        summary["project_pterygium_jpg_min_phash_dist_to_BR"] = int(min(dists))

    (OUT / "br_image_summary.json").write_text(json.dumps(summary, indent=2, default=str))
    print(json.dumps(summary, indent=2, default=str))


if __name__ == "__main__":
    main()
