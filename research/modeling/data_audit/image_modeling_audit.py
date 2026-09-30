"""Modeling-oriented re-audit of BR-Pterygium (read-only with respect to Datasets/).

Verifies before training: image counts per class, decodability (corruption), size/mode, exact
duplicates (SHA-256), v1 == v2 identity, and perceptual near-duplicates (pHash + dHash, own
implementation). Writes the image index (with paths, git-ignored) and an aggregate summary (tracked).

Usage: .venv/bin/python research/modeling/data_audit/image_modeling_audit.py
"""
import sys
from itertools import combinations
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image
from scipy.fft import dctn

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import BR_DIR, DATASETS, PROCESSED, RESULTS, br_index, sha256_file, write_json  # noqa: E402

NEAR_DUP_MAX_HAMMING = 4   # strict threshold for "visually near-identical" (64-bit hashes)
REVIEW_HAMMING = 8         # the earlier audit's candidate threshold (all 18 candidates were different people)


def phash(img: Image.Image) -> np.ndarray:
    a = np.asarray(img.convert("L").resize((32, 32), Image.LANCZOS), dtype=np.float64)
    d = dctn(a, norm="ortho")[:8, :8]
    return (d > np.median(d[1:].ravel())).ravel()


def dhash(img: Image.Image) -> np.ndarray:
    a = np.asarray(img.convert("L").resize((9, 8), Image.LANCZOS), dtype=np.float64)
    return (a[:, 1:] > a[:, :-1]).ravel()


def main():
    idx = br_index()
    recs = []
    for _, r in idx.iterrows():
        info = {"image_id": r.image_id, "decodable": True}
        try:
            with Image.open(r.path) as im:
                im.verify()
            with Image.open(r.path) as im:
                im.load()
                info.update(width=im.width, height=im.height, mode=im.mode,
                            phash=phash(im), dhash=dhash(im), phash_mirror=phash(im.transpose(Image.FLIP_LEFT_RIGHT)))
        except Exception as e:  # noqa: BLE001
            info.update(decodable=False, error=str(e))
        recs.append(info)
    meta = pd.DataFrame(recs)
    idx = idx.merge(meta, on="image_id")

    v1 = sorted(sha256_file(p) for p in (DATASETS / "BR-Pterygium Dataset.v1i.folder").glob("*/*/*.jpg"))
    ph, dh, pm = (np.stack(idx[c].values) for c in ("phash", "dhash", "phash_mirror"))
    pairs = []
    for i, j in combinations(range(len(idx)), 2):
        p, d, m = int((ph[i] != ph[j]).sum()), int((dh[i] != dh[j]).sum()), int((ph[i] != pm[j]).sum())
        if min(p, d, m) <= REVIEW_HAMMING:
            pairs.append({"image_id_a": idx.image_id[i], "image_id_b": idx.image_id[j],
                          "label_a": idx.label[i], "label_b": idx.label[j], "phash": p, "dhash": d, "phash_mirror": m})
    pairs = pd.DataFrame(pairs)
    near = pairs[(pairs[["phash", "dhash"]].max(axis=1) <= NEAR_DUP_MAX_HAMMING)] if len(pairs) else pairs

    summary = {
        "source": str(BR_DIR.relative_to(DATASETS.parent)),
        "images": int(len(idx)),
        "class_counts": idx.label_name.value_counts().to_dict(),
        "roboflow_v2_split_by_class": idx.groupby(["roboflow_split_v2", "label_name"]).size().rename("n").reset_index().to_dict("records"),
        "decodable": int(idx.decodable.sum()), "corrupted": int((~idx.decodable).sum()),
        "sizes": idx.groupby(["width", "height"]).size().rename("n").reset_index().to_dict("records"),
        "modes": idx["mode"].value_counts().to_dict(),
        "unique_sha256": int(idx.sha256.nunique()),
        "v1_identical_to_v2": sorted(idx.sha256) == v1,
        "hash_pairs_within_review_threshold(<=8)": int(len(pairs)),
        "near_duplicates(phash<=4 and dhash<=4)": int(len(near)),
        "mirror_phash_pairs(<=8)": int((pairs.phash_mirror <= REVIEW_HAMMING).sum()) if len(pairs) else 0,
        "filename_prefix_encodes_label": bool((idx.filename.str.startswith("Co-pia-de-") == (idx.label == 1)).all()),
    }
    out = PROCESSED / "br"
    out.mkdir(parents=True, exist_ok=True)
    idx.drop(columns=["phash", "dhash", "phash_mirror"]).to_parquet(out / "image_index.parquet", index=False)  # git-ignored
    pairs.to_csv(out / "hash_candidate_pairs.csv", index=False)
    write_json(RESULTS / "br_modeling_audit_summary.json", summary)
    print(summary)


if __name__ == "__main__":
    main()
