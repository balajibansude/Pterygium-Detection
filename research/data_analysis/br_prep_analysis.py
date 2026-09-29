"""BR-Pterygium experiment-preparation analysis (read-only; no model training).

Authoritative source: Datasets/BR-Pterygium Dataset.v2i.folder (byte-identical to v1).
Computes, per unique image:
  * quality metrics (resolution, brightness, contrast, blur, saturation, clipping, colour cast, JPEG quality)
  * multi-hash duplicate analysis (MD5, pHash/dHash/aHash/wHash, pHash of mirrored image)
  * ORB+RANSAC geometric matching (detects crops/resizes/re-shots of the same scene)
  * appearance descriptors used only to *rank* candidate related/bilateral pairs for manual review
  * class-difference statistics (Mann-Whitney U, single-feature AUC) for the confound check
Outputs: research/data_analysis/outputs/br/*.csv|json and review contact sheets.

Usage: python research/data_analysis/br_prep_analysis.py
"""
import hashlib
import json
import re
from itertools import combinations
from pathlib import Path

import cv2
import imagehash
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw
from scipy.stats import mannwhitneyu
from skimage.feature import local_binary_pattern

ROOT = Path(__file__).resolve().parents[2]
SRC = ROOT / "Datasets" / "BR-Pterygium Dataset.v2i.folder"
V1 = ROOT / "Datasets" / "BR-Pterygium Dataset.v1i.folder"
OUT = ROOT / "research" / "data_analysis" / "outputs" / "br"
SHEETS = OUT / "review_sheets"
SHEETS.mkdir(parents=True, exist_ok=True)
SEED = 0


def parse_name(fn):
    copy = fn.startswith("Co-pia-de-")
    base = fn[len("Co-pia-de-"):] if copy else fn
    base = base.split("_jpg.rf.")[0]
    m = re.match(r"image-Mauro-Gobira-(\d+)-$", base)
    p = re.match(r"patient_(\d+)_(left|right)$", base)
    return {
        "copy_prefix": copy, "orig_stem": base,
        "series": "image-Mauro-Gobira" if base.startswith("image-Mauro-Gobira") else ("patient" if p else "other"),
        "seq_no": int(m[1]) if m else (int(p[1]) if p else None),
        "side_in_name": p[2] if p else None,
    }


def jpeg_quality(im):
    """Rough IJG quality estimate from the luminance quantisation table."""
    q = getattr(im, "quantization", None)
    if not q:
        return None
    std = np.array([16, 11, 10, 16, 24, 40, 51, 61, 12, 12, 14, 19, 26, 58, 60, 55, 14, 13, 16, 24, 40, 57, 69, 56,
                    14, 17, 22, 29, 51, 87, 80, 62, 18, 22, 37, 56, 68, 109, 103, 77, 24, 35, 55, 64, 81, 104, 113, 92,
                    49, 64, 78, 87, 103, 121, 120, 101, 72, 92, 95, 98, 112, 100, 103, 99])
    t = np.array(q[0])
    s = np.mean(t * 100 / std)
    return int(round((200 - s) / 2 if s <= 100 else 5000 / s))


def metrics(path):
    with Image.open(path) as im:
        w, h, fmt, mode, jq = im.width, im.height, im.format, im.mode, jpeg_quality(im)
        rgb = np.asarray(im.convert("RGB"))
    gray = cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)
    hsv = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    gx, gy = cv2.Sobel(gray, cv2.CV_64F, 1, 0), cv2.Sobel(gray, cv2.CV_64F, 0, 1)
    c = gray[h // 4: 3 * h // 4, w // 4: 3 * w // 4]
    border = np.concatenate([gray[:32].ravel(), gray[-32:].ravel(), gray[:, :32].ravel(), gray[:, -32:].ravel()])
    # High-frequency energy in the periphery (skin texture/wrinkles proxy) vs centre (eye).
    hp = np.abs(gray.astype(np.float32) - cv2.GaussianBlur(gray, (0, 0), 3).astype(np.float32))
    mask_c = np.zeros_like(gray, bool)
    mask_c[h // 4: 3 * h // 4, w // 4: 3 * w // 4] = True
    return {
        "width": w, "height": h, "aspect": round(w / h, 3), "format": fmt, "mode": mode, "jpeg_quality_est": jq,
        "brightness": gray.mean(), "contrast_rms": gray.std(),
        "blur_laplacian_var": cv2.Laplacian(gray, cv2.CV_64F).var(),
        "tenengrad": np.mean(gx ** 2 + gy ** 2),
        "saturation": hsv[..., 1].mean(),
        "clip_dark_pct": (gray <= 5).mean() * 100, "clip_bright_pct": (gray >= 250).mean() * 100,
        "lab_a_redness": lab[..., 1].mean() - 128, "lab_b_yellowness": lab[..., 2].mean() - 128,
        "r_over_b": rgb[..., 0].mean() / max(rgb[..., 2].mean(), 1),
        "centre_brightness": c.mean(), "border_brightness": border.mean(), "border_std": border.std(),
        "centre_minus_border": c.mean() - border.mean(),
        "periph_texture": hp[~mask_c].mean(), "centre_texture": hp[mask_c].mean(),
        "entropy": float(-(lambda p: (p[p > 0] * np.log2(p[p > 0])).sum())(np.bincount(gray.ravel(), minlength=256) / gray.size)),
    }, rgb, gray


def descriptors(rgb, gray):
    small = cv2.resize(rgb, (128, 128), interpolation=cv2.INTER_AREA)
    hsv = cv2.cvtColor(small, cv2.COLOR_RGB2HSV)
    hist = cv2.calcHist([hsv], [0, 1, 2], None, [8, 8, 4], [0, 180, 0, 256, 0, 256]).ravel()
    hist /= hist.sum()
    lbp = local_binary_pattern(cv2.resize(gray, (256, 256)), 8, 1, "uniform")
    lh = np.bincount(lbp.astype(int).ravel(), minlength=10) / lbp.size
    return np.concatenate([np.sqrt(hist), np.sqrt(lh) * 2])


def single_feature_auc(x, y):
    """AUC of a single raw feature for Pterygium (1) vs No (0); 0.5 = no separation. No fitting involved."""
    u = mannwhitneyu(x[y == 1], x[y == 0]).statistic
    return u / ((y == 1).sum() * (y == 0).sum())


def main():
    files = sorted(p for p in SRC.glob("*/*/*.jpg"))
    rows, descs, grays, orb_feats = [], [], [], []
    orb = cv2.ORB_create(nfeatures=800)
    v1_split = {p.name: p.parts[-3] for p in V1.glob("*/*/*.jpg")}
    v1_md5 = {p.name: hashlib.md5(p.read_bytes()).hexdigest() for p in V1.glob("*/*/*.jpg")}
    for p in files:
        split, label = p.parts[-3], p.parts[-2]
        m, rgb, gray = metrics(p)
        pil = Image.fromarray(rgb)
        md5 = hashlib.md5(p.read_bytes()).hexdigest()
        r = {"image_id": md5[:12], "filename": p.name, "label": label, "y": int(label == "Pterygium"),
             "split_v2": split, "split_v1": v1_split.get(p.name), "md5": md5,
             "sha256": hashlib.sha256(p.read_bytes()).hexdigest(),
             "identical_in_v1": v1_md5.get(p.name) == md5, "bytes": p.stat().st_size, **parse_name(p.name), **m,
             "phash": str(imagehash.phash(pil)), "dhash": str(imagehash.dhash(pil)),
             "ahash": str(imagehash.average_hash(pil)), "whash": str(imagehash.whash(pil)),
             "phash_mirror": str(imagehash.phash(pil.transpose(Image.FLIP_LEFT_RIGHT)))}
        rows.append(r)
        descs.append(descriptors(rgb, gray))
        grays.append(cv2.resize(gray, (64, 64), interpolation=cv2.INTER_AREA).astype(np.float32))
        kp, de = orb.detectAndCompute(cv2.resize(gray, (320, 320)), None)
        orb_feats.append((kp, de))
    df = pd.DataFrame(rows)
    n = len(df)

    # ---- pairwise hash distances ----
    H = {k: [imagehash.hex_to_hash(h) for h in df[k]] for k in ("phash", "dhash", "ahash", "whash", "phash_mirror")}
    D = np.stack(descs)
    G = np.stack([(g - g.mean()) / (g.std() + 1e-6) for g in grays]).reshape(n, -1)
    ncc = (G @ G.T) / G.shape[1]  # normalised cross-correlation of 64x64 grayscale thumbnails
    desc_dist = np.sqrt(((D[:, None, :] - D[None, :, :]) ** 2).sum(-1))
    bf = cv2.BFMatcher(cv2.NORM_HAMMING)

    def orb_inliers(i, j):
        (k1, d1), (k2, d2) = orb_feats[i], orb_feats[j]
        if d1 is None or d2 is None or len(k1) < 8 or len(k2) < 8:
            return 0
        good = [m for m, s in (x for x in bf.knnMatch(d1, d2, k=2) if len(x) == 2) if m.distance < 0.75 * s.distance]
        if len(good) < 8:
            return len(good)
        src = np.float32([k1[m.queryIdx].pt for m in good])
        dst = np.float32([k2[m.trainIdx].pt for m in good])
        _, inl = cv2.findHomography(src, dst, cv2.RANSAC, 5.0)
        return int(inl.sum()) if inl is not None else 0

    pair_rows = []
    for i, j in combinations(range(n), 2):
        pd_ = H["phash"][i] - H["phash"][j]
        pm = min(H["phash_mirror"][i] - H["phash"][j], H["phash"][i] - H["phash_mirror"][j])
        pair_rows.append((i, j, pd_, H["dhash"][i] - H["dhash"][j], H["ahash"][i] - H["ahash"][j],
                          H["whash"][i] - H["whash"][j], pm, float(ncc[i, j]), float(desc_dist[i, j])))
    P = pd.DataFrame(pair_rows, columns=["i", "j", "phash", "dhash", "ahash", "whash", "phash_mirror", "ncc64", "desc_dist"])
    # ORB on a candidate subset (all pairs is ~57k; restrict to pairs close on any cheap signal).
    cand = P[(P.phash <= 20) | (P.phash_mirror <= 20) | (P.ncc64 >= 0.6) | (P.desc_dist <= P.desc_dist.quantile(0.02))]
    P["orb_inliers"] = np.nan
    P.loc[cand.index, "orb_inliers"] = [orb_inliers(i, j) for i, j in zip(cand.i, cand.j)]
    for side in ("i", "j"):
        for col in ("filename", "label", "split_v1", "split_v2", "series", "seq_no", "side_in_name"):
            P[f"{col}_{side}"] = df[col].values[P[side].values]

    # ---- duplicate categories ----
    dup = {
        "exact_md5_groups": int((df.md5.value_counts() > 1).sum()),
        "pairs_phash_le_4": int((P.phash <= 4).sum()), "pairs_phash_le_8": int((P.phash <= 8).sum()),
        "pairs_all_hashes_le_10": int(((P.phash <= 10) & (P.dhash <= 10) & (P.ahash <= 10) & (P.whash <= 10)).sum()),
        "pairs_ncc64_ge_0_9": int((P.ncc64 >= 0.9).sum()), "pairs_ncc64_ge_0_8": int((P.ncc64 >= 0.8).sum()),
        "pairs_orb_inliers_ge_25": int((P.orb_inliers >= 25).sum()), "pairs_orb_inliers_ge_15": int((P.orb_inliers >= 15).sum()),
        "pairs_mirror_phash_le_8": int((P.phash_mirror <= 8).sum()),
        "orb_evaluated_pairs": int(P.orb_inliers.notna().sum()),
        "orb_inlier_quantiles": P.orb_inliers.quantile([.5, .9, .99, .999, 1]).round(1).to_dict(),
        "ncc64_quantiles": P.ncc64.quantile([.5, .9, .99, .999, 1]).round(3).to_dict(),
    }
    near = P[(P.phash <= 10) | (P.ncc64 >= 0.8) | (P.orb_inliers >= 15) | (P.phash_mirror <= 8)].copy()
    near.to_csv(OUT / "duplicate_candidate_pairs.csv", index=False)

    # ---- related/bilateral candidates (for manual review) ----
    adj = P[(P.label_i == P.label_j) & (P.series_i == P.series_j) & (P.series_i == "image-Mauro-Gobira")
            & ((P.seq_no_i - P.seq_no_j).abs() == 1)].assign(source="adjacent_seq_no")
    pat = P[(P.series_i == "patient") & (P.series_j == "patient") & (P.seq_no_i == P.seq_no_j)].assign(source="same_patient_number")
    # mutual top-3 appearance neighbours (desc_dist), any class
    Dd = desc_dist.copy()
    np.fill_diagonal(Dd, np.inf)
    top = np.argsort(Dd, axis=1)[:, :3]
    mutual = {(min(i, j), max(i, j)) for i in range(n) for j in top[i] if i in top[j]}
    idx = P.set_index(["i", "j"]).index
    mut = P[idx.isin(list(mutual))].assign(source="mutual_top3_appearance")
    rel = pd.concat([adj, pat, mut]).groupby(["i", "j"], as_index=False).agg(
        {**{c: "first" for c in P.columns if c not in ("i", "j")}, "source": lambda s: "+".join(sorted(set(s)))})
    rel["cross_split_v1"] = rel.split_v1_i != rel.split_v1_j
    rel["cross_split_v2"] = rel.split_v2_i != rel.split_v2_j
    rel["cross_label"] = rel.label_i != rel.label_j
    rel = rel.sort_values(["source", "label_i", "seq_no_i"]).reset_index(drop=True)
    rel["pair_id"] = [f"R{k:03d}" for k in range(len(rel))]
    rel.to_csv(OUT / "related_candidate_pairs.csv", index=False)

    # ---- class-difference / confound statistics ----
    feats = ["brightness", "contrast_rms", "blur_laplacian_var", "tenengrad", "saturation", "clip_dark_pct",
             "clip_bright_pct", "lab_a_redness", "lab_b_yellowness", "r_over_b", "centre_brightness", "border_brightness",
             "border_std", "centre_minus_border", "periph_texture", "centre_texture", "entropy", "bytes", "jpeg_quality_est"]
    y = df.y.values
    conf = []
    for f in feats:
        x = df[f].astype(float).values
        p0, p1 = x[y == 0], x[y == 1]
        conf.append({"feature": f, "median_no": np.median(p0), "median_pt": np.median(p1),
                     "iqr_no": f"{np.percentile(p0, 25):.2f}-{np.percentile(p0, 75):.2f}",
                     "iqr_pt": f"{np.percentile(p1, 25):.2f}-{np.percentile(p1, 75):.2f}",
                     "auc_pt_vs_no": single_feature_auc(x, y), "mannwhitney_p": mannwhitneyu(p1, p0).pvalue})
    conf = pd.DataFrame(conf)
    conf["auc_distance_from_0.5"] = (conf.auc_pt_vs_no - 0.5).abs()
    conf["p_bonferroni"] = (conf.mannwhitney_p * len(feats)).clip(upper=1)
    conf.sort_values("auc_distance_from_0.5", ascending=False).round(4).to_csv(OUT / "class_difference_stats.csv", index=False)

    # ---- outliers (robust z > 3.5 on key quality metrics) ----
    qcols = ["brightness", "contrast_rms", "blur_laplacian_var", "saturation", "clip_dark_pct", "clip_bright_pct", "entropy"]
    for c in qcols:
        x = np.log1p(df[c]) if c in ("blur_laplacian_var", "clip_dark_pct", "clip_bright_pct") else df[c]
        mad = np.median(np.abs(x - np.median(x))) or 1e-9
        df[f"rz_{c}"] = 0.6745 * (x - np.median(x)) / mad
    df["outlier_flags"] = df.apply(lambda r: ";".join(f"{c}{'+' if r[f'rz_{c}'] > 0 else '-'}" for c in qcols
                                                      if abs(r[f"rz_{c}"]) > 3.5), axis=1)
    df.drop(columns=[c for c in df if c.startswith("rz_")]).to_csv(OUT / "br_image_index.csv", index=False)

    summary = {
        "authoritative_source": str(SRC.relative_to(ROOT)), "unique_images": n,
        "class_counts": df.label.value_counts().to_dict(),
        "v1_identical_bytes": int(df.identical_in_v1.sum()),
        "split_crosstab_v1_v2": {f"{k[0]}/{k[1]}": v for k, v in pd.crosstab([df.split_v1, df.label], df.split_v2).to_dict("index").items()},
        "series_by_label": pd.crosstab(df.series, df.label).to_dict(),
        "copy_prefix_by_label": {str(k): v for k, v in pd.crosstab(df.copy_prefix, df.label).to_dict("index").items()},
        "seq_no_range_by_label": df[df.series == "image-Mauro-Gobira"].groupby("label").seq_no.agg(["min", "max", "count"]).to_dict(),
        "missing_seq_numbers": {lab: sorted(set(range(1, int(g.seq_no.max()) + 1)) - set(g.seq_no.dropna().astype(int)))
                                for lab, g in df[df.series == "image-Mauro-Gobira"].groupby("label")},
        "dimensions": df.groupby(["width", "height"]).size().to_dict().__repr__(),
        "formats": df.format.value_counts().to_dict(), "modes": df["mode"].value_counts().to_dict(),
        "jpeg_quality_est": df.jpeg_quality_est.value_counts().to_dict(),
        "duplicates": dup,
        "related_candidates": {"total_pairs": len(rel), "by_source": rel.source.value_counts().to_dict(),
                               "cross_label": int(rel.cross_label.sum()),
                               "cross_split_v1": int(rel.cross_split_v1.sum()), "cross_split_v2": int(rel.cross_split_v2.sum())},
        "outlier_images": int((df.outlier_flags != "").sum()),
        "outlier_flag_counts": df.outlier_flags.str.split(";").explode().replace("", np.nan).dropna().value_counts().to_dict(),
    }
    (OUT / "br_prep_summary.json").write_text(json.dumps(summary, indent=2, default=str))
    print(json.dumps(summary, indent=2, default=str))
    print(conf.sort_values("auc_distance_from_0.5", ascending=False).round(3).to_string())


if __name__ == "__main__":
    main()
