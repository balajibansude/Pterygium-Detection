"""BR-Pterygium source-confounding audit (read-only DATASET AUDIT, not a model evaluation).

Question: do the Pterygium and No Pterygium images differ systematically in low-level
acquisition / processing properties that could act as a non-lesion shortcut?

Rules honoured:
- Reads image files and existing metadata only; writes only under research/paper/working_notes/.
- No model is trained, no label/split/prediction is touched; filenames are used only to
  locate files (and for a descriptive provenance cross-tab), never as features.
- All 338 images (dev + locked test) are measured because this is a property-of-the-dataset
  audit; results are also reported for the dev split alone. Nothing here evaluates a model.
- Interpretation thresholds were fixed in this file BEFORE the first run (see CLIFF_BANDS).

Run:  .venv/bin/python research/paper/working_notes/scripts/br_source_confounding_audit.py
"""
from __future__ import annotations

import hashlib
import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from matplotlib.colors import rgb_to_hsv
from PIL import Image, JpegImagePlugin
from scipy import ndimage
from scipy.stats import mannwhitneyu

ROOT = Path(__file__).resolve().parents[4]
DATA = ROOT / "Datasets" / "BR-Pterygium Dataset.v2i.folder"
INDEX = ROOT / "research/data_analysis/outputs/br/br_image_index.csv"
MANIFEST = ROOT / "research/modeling/splits/manifests/br_split_primary.csv"
OUT = ROOT / "research/paper/working_notes/br_confounding"
SEED, N_BOOT = 20261003, 2000
# Conventional |Cliff's delta| bands (Romano et al. 2006), fixed before running.
CLIFF_BANDS = [(0.147, "negligible"), (0.33, "small"), (0.474, "medium"), (1.01, "large")]

FEATURE_GROUPS = {
    "file/encoding": ["bytes", "bits_per_pixel", "jpeg_qtable_id", "jpeg_subsampling", "progressive",
                      "has_exif", "has_icc", "blockiness_h", "blockiness_v"],
    "geometry/resampling": ["hf_power_frac_025", "hf_power_frac_040", "cutoff99_x", "cutoff99_y",
                            "log_cutoff_ratio_xy", "log_hf_aniso_xy"],
    "brightness/exposure": ["L_mean", "L_std", "L_p01", "L_p99", "clip_dark_pct", "clip_bright_pct"],
    "colour (global)": ["R_mean", "G_mean", "B_mean", "R_over_G", "B_over_G", "sat_mean", "a_mean", "b_mean"],
    "sharpness/noise": ["lap_var", "tenengrad", "noise_sigma"],
    "border/framing (lesion-distant)": ["border_L", "border_sat", "border_a", "border_b", "border_std",
                                       "corner_vignette", "edge_flat_rows", "sclera_frac",
                                       "sclera_cx", "sclera_cy"],
}


def srgb_to_lab(rgb: np.ndarray) -> np.ndarray:
    c = rgb / 255.0
    c = np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)
    m = np.array([[0.4124, 0.3576, 0.1805], [0.2126, 0.7152, 0.0722], [0.0193, 0.1192, 0.9505]])
    xyz = c @ m.T / np.array([0.95047, 1.0, 1.08883])
    f = np.where(xyz > 0.008856, np.cbrt(xyz), 7.787 * xyz + 16 / 116)
    return np.stack([116 * f[..., 1] - 16, 500 * (f[..., 0] - f[..., 1]), 200 * (f[..., 1] - f[..., 2])], -1)


def blockiness(g: np.ndarray, axis: int) -> float:
    """Mean |diff| across 8-px block boundaries / mean |diff| elsewhere (1 = no blocking)."""
    d = np.abs(np.diff(g, axis=axis))
    idx = np.arange(d.shape[axis])
    on = (idx % 8) == 7
    return float(np.take(d, idx[on], axis).mean() / max(np.take(d, idx[~on], axis).mean(), 1e-6))


def spectral(g: np.ndarray) -> dict:
    h, w = g.shape
    win = np.outer(np.hanning(h), np.hanning(w))
    P = np.abs(np.fft.fftshift(np.fft.fft2((g - g.mean()) * win))) ** 2
    fy, fx = np.meshgrid(np.fft.fftshift(np.fft.fftfreq(h)), np.fft.fftshift(np.fft.fftfreq(w)), indexing="ij")
    r = np.hypot(fx, fy)
    tot = P.sum()
    out = {"hf_power_frac_025": P[r > 0.25].sum() / tot, "hf_power_frac_040": P[r > 0.40].sum() / tot}
    # Marginal spectra -> frequency containing 99% of power along each axis. A stretch from a
    # non-square original changes the two cut-offs differently (resampling signature).
    for name, marg, f in (("x", P.sum(0), fx[0]), ("y", P.sum(1), fy[:, 0])):
        pos = f >= 0
        cum = np.cumsum(marg[pos]) / marg[pos].sum()
        out[f"cutoff99_{name}"] = float(f[pos][np.searchsorted(cum, 0.99)])
    out["log_cutoff_ratio_xy"] = float(np.log(out["cutoff99_x"] / out["cutoff99_y"]))
    hx = P[(np.abs(fx) > 0.30) & (np.abs(fy) < 0.05)].sum()
    hy = P[(np.abs(fy) > 0.30) & (np.abs(fx) < 0.05)].sum()
    out["log_hf_aniso_xy"] = float(np.log(hx / hy))
    return out


def noise_sigma(g: np.ndarray) -> float:
    """Immerkaer (1996) fast noise-sigma estimate."""
    k = np.array([[1, -2, 1], [-2, 4, -2], [1, -2, 1]], float)
    conv = ndimage.convolve(g, k)[1:-1, 1:-1]
    h, w = g.shape
    return float(np.sqrt(np.pi / 2) * np.abs(conv).sum() / (6 * (w - 2) * (h - 2)))


def measure(path: Path) -> dict:
    raw = path.read_bytes()
    with Image.open(path) as im:
        q = getattr(im, "quantization", None) or {}
        qid = hashlib.sha1(json.dumps({k: list(v) for k, v in q.items()}).encode()).hexdigest()[:8]
        sub = JpegImagePlugin.get_sampling(im) if im.format == "JPEG" else -1
        info = dict(im.info)
        has_exif = bool(info.get("exif")) or len(im.getexif()) > 0
        rgb = np.asarray(im.convert("RGB"), dtype=np.float64)
    h, w, _ = rgb.shape
    g = rgb @ np.array([0.299, 0.587, 0.114])
    lab = srgb_to_lab(rgb)
    hsv = rgb_to_hsv(rgb / 255.0)
    gx, gy = ndimage.sobel(g, 1), ndimage.sobel(g, 0)
    b = max(1, int(round(0.10 * min(h, w))))
    border = np.zeros((h, w), bool)
    border[:b], border[-b:], border[:, :b], border[:, -b:] = True, True, True, True
    cs = 64
    corners = np.concatenate([g[:cs, :cs].ravel(), g[:cs, -cs:].ravel(), g[-cs:, :cs].ravel(), g[-cs:, -cs:].ravel()])
    centre = g[h // 4: 3 * h // 4, w // 4: 3 * w // 4]
    row_std = g.std(1)
    flat = row_std < 3.0
    edge_flat = int(np.argmin(flat) if not flat.all() else h) + int(np.argmin(flat[::-1]) if not flat.all() else h)
    sclera = (lab[..., 0] > 70) & (hsv[..., 1] < 0.25)
    ys, xs = np.nonzero(sclera)
    d = {
        "bytes": len(raw), "bits_per_pixel": 8 * len(raw) / (h * w), "width": w, "height": h,
        "jpeg_qtable_id": qid, "jpeg_subsampling": sub, "progressive": int(bool(info.get("progressive"))),
        "has_exif": int(has_exif), "has_icc": int(bool(info.get("icc_profile"))),
        "blockiness_h": blockiness(g, 1), "blockiness_v": blockiness(g, 0),
        "L_mean": lab[..., 0].mean(), "L_std": lab[..., 0].std(),
        "L_p01": np.percentile(lab[..., 0], 1), "L_p99": np.percentile(lab[..., 0], 99),
        "clip_dark_pct": 100 * (g <= 5).mean(), "clip_bright_pct": 100 * (g >= 250).mean(),
        "R_mean": rgb[..., 0].mean(), "G_mean": rgb[..., 1].mean(), "B_mean": rgb[..., 2].mean(),
        "R_over_G": rgb[..., 0].mean() / rgb[..., 1].mean(), "B_over_G": rgb[..., 2].mean() / rgb[..., 1].mean(),
        "sat_mean": hsv[..., 1].mean(), "a_mean": lab[..., 1].mean(), "b_mean": lab[..., 2].mean(),
        "lap_var": ndimage.laplace(g).var(), "tenengrad": np.mean(gx ** 2 + gy ** 2), "noise_sigma": noise_sigma(g),
        "border_L": lab[..., 0][border].mean(), "border_sat": hsv[..., 1][border].mean(),
        "border_a": lab[..., 1][border].mean(), "border_b": lab[..., 2][border].mean(), "border_std": g[border].std(),
        "corner_vignette": corners.mean() / max(centre.mean(), 1e-6), "edge_flat_rows": edge_flat,
        "sclera_frac": sclera.mean(),
        "sclera_cx": xs.mean() / w if len(xs) else np.nan, "sclera_cy": ys.mean() / h if len(ys) else np.nan,
    }
    d.update(spectral(g))
    return d


def cliff_band(dl: float) -> str:
    return next(lbl for t, lbl in CLIFF_BANDS if abs(dl) < t)


def auc(x: np.ndarray, y: np.ndarray) -> float:
    xp, xn = x[y == 1], x[y == 0]
    if len(xp) == 0 or len(xn) == 0:
        return np.nan
    return mannwhitneyu(xp, xn).statistic / (len(xp) * len(xn))


def bh(p: np.ndarray) -> np.ndarray:
    p = np.asarray(p, float)
    ok = ~np.isnan(p)
    q = np.full_like(p, np.nan)
    ps = p[ok]
    o = np.argsort(ps)
    r = ps[o] * len(ps) / np.arange(1, len(ps) + 1)
    r = np.minimum.accumulate(r[::-1])[::-1]
    tmp = np.empty_like(ps)
    tmp[o] = np.minimum(r, 1)
    q[ok] = tmp
    return q


def stats_table(df: pd.DataFrame, feats: list[str], rng: np.random.Generator) -> pd.DataFrame:
    y = df["y"].to_numpy()
    groups = df["group_id"].to_numpy()
    ug = np.unique(groups)
    members = {gid: np.flatnonzero(groups == gid) for gid in ug}
    boots = [np.concatenate([members[gid] for gid in rng.choice(ug, len(ug), replace=True)]) for _ in range(N_BOOT)]
    rows = []
    for f in feats:
        x = df[f].to_numpy(float)
        if np.nanstd(x) == 0:
            rows.append({"feature": f, "constant_across_dataset": True})
            continue
        m = ~np.isnan(x)
        a = auc(x[m], y[m])
        ba = [auc(x[i][m[i]], y[i][m[i]]) for i in boots]
        lo, hi = np.nanpercentile(ba, [2.5, 97.5])
        p = mannwhitneyu(x[m & (y == 1)], x[m & (y == 0)]).pvalue
        xp, xn = x[m & (y == 1)], x[m & (y == 0)]
        sp = np.sqrt(((len(xp) - 1) * xp.var(ddof=1) + (len(xn) - 1) * xn.var(ddof=1)) / (len(xp) + len(xn) - 2))
        rows.append({
            "feature": f, "constant_across_dataset": False,
            "median_no": np.median(xn), "median_pt": np.median(xp),
            "auc_pt_vs_no": a, "auc_ci_lo": lo, "auc_ci_hi": hi,
            "cliffs_delta": 2 * a - 1, "cliffs_ci_lo": 2 * lo - 1, "cliffs_ci_hi": 2 * hi - 1,
            "smd": (xp.mean() - xn.mean()) / sp if sp > 0 else np.nan, "mw_p": p,
        })
    t = pd.DataFrame(rows)
    if "mw_p" in t:
        t["bh_q"] = bh(t["mw_p"].to_numpy())
        t["magnitude"] = [cliff_band(d) if pd.notna(d) else "" for d in t.get("cliffs_delta", np.nan)]
    return t


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    idx = pd.read_csv(INDEX, usecols=["sha256", "filename", "label", "split_v2", "series", "copy_prefix"])
    idx["image_id"] = idx.pop("sha256").str[:12]  # the split manifest keys images by sha256[:12]
    man = pd.read_csv(MANIFEST, usecols=["image_id", "label", "group_id", "split"])
    df = idx.merge(man, on="image_id", suffixes=("_folder", ""))
    assert len(df) == 338 and (df["label"] == (df["label_folder"] == "Pterygium").astype(int)).all()
    df["y"] = df["label"]
    feats = []
    for r in df.itertuples():
        feats.append(measure(DATA / r.split_v2 / r.label_folder / r.filename))
    F = pd.DataFrame(feats)
    df = pd.concat([df.reset_index(drop=True), F], axis=1)

    # Descriptive provenance cross-tab (filename-derived; NOT a model input).
    prov = pd.crosstab(df["series"], df["label_folder"]).to_dict()
    cat_feats = ["width", "height", "jpeg_qtable_id", "jpeg_subsampling", "progressive", "has_exif", "has_icc"]
    categorical = {c: pd.crosstab(df[c], df["label_folder"]).to_dict() for c in cat_feats}

    num_feats = [f for grp in FEATURE_GROUPS.values() for f in grp if f not in cat_feats]
    rng = np.random.default_rng(SEED)
    full = stats_table(df, num_feats, rng)
    dev = stats_table(df[df["split"] == "dev"].reset_index(drop=True), num_feats, np.random.default_rng(SEED + 1))
    grp_of = {f: g for g, fs in FEATURE_GROUPS.items() for f in fs}
    for t in (full, dev):
        t.insert(1, "feature_group", t["feature"].map(grp_of))

    keep = ["image_id", "group_id", "split", "y"] + [c for c in F.columns]
    df[keep].to_csv(OUT / "per_image_low_level_features.csv", index=False)  # image_id only; no filenames
    full.round(5).to_csv(OUT / "class_difference_full_338.csv", index=False)
    dev.round(5).to_csv(OUT / "class_difference_dev_271.csv", index=False)
    summary = {
        "n_images": len(df), "n_groups": int(df["group_id"].nunique()), "n_boot": N_BOOT, "seed": SEED,
        "provenance_series_by_label": prov, "categorical_by_label": categorical,
        "copy_prefix_by_label": pd.crosstab(df["copy_prefix"], df["label_folder"]).to_dict(),
    }
    (OUT / "audit_summary.json").write_text(json.dumps(summary, indent=1, default=str))

    # Forest plot of Cliff's delta (full dataset), aggregate statistics only — no images.
    t = full.dropna(subset=["cliffs_delta"]).sort_values("cliffs_delta")
    fig, ax = plt.subplots(figsize=(7, 0.28 * len(t) + 1.2))
    yy = np.arange(len(t))
    for x0 in (-0.147, 0.147):
        ax.axvline(x0, color="0.75", ls=":", lw=1)
    for x0 in (-0.33, 0.33):
        ax.axvline(x0, color="0.6", ls="--", lw=1)
    ax.axvline(0, color="0.3", lw=1)
    ax.errorbar(t["cliffs_delta"], yy, xerr=[t["cliffs_delta"] - t["cliffs_ci_lo"], t["cliffs_ci_hi"] - t["cliffs_delta"]],
                fmt="o", ms=4, color="#2b6cb0", ecolor="#90b4e0", capsize=2)
    ax.set_yticks(yy, [f"{f}  [{g.split(' ')[0]}]" for f, g in zip(t["feature"], t["feature_group"])], fontsize=7)
    ax.set_xlabel("Cliff's delta, Pterygium vs No Pterygium (95% group-bootstrap CI)")
    ax.set_title("BR-Pterygium low-level property audit (dataset audit, n=338)", fontsize=9)
    ax.set_xlim(-0.6, 0.6)
    fig.tight_layout()
    fig.savefig(OUT / "cliffs_delta_forest_full.png", dpi=150)
    plt.close(fig)

    top = t.reindex(t["cliffs_delta"].abs().sort_values(ascending=False).index).head(8)["feature"]
    fig, axes = plt.subplots(2, 4, figsize=(12, 5))
    for ax, f in zip(axes.ravel(), top):
        for lab_, col, name in ((0, "#718096", "No Pterygium"), (1, "#c05621", "Pterygium")):
            ax.hist(df.loc[df["y"] == lab_, f], bins=30, alpha=0.55, density=True, color=col, label=name)
        ax.set_title(f, fontsize=8)
        ax.tick_params(labelsize=7)
    axes[0, 0].legend(fontsize=7)
    fig.suptitle("Largest-|delta| features: class distributions (dataset audit, n=338)", fontsize=9)
    fig.tight_layout()
    fig.savefig(OUT / "top_feature_distributions.png", dpi=150)
    plt.close(fig)
    print(json.dumps({k: summary[k] for k in ("n_images", "n_groups")}))


if __name__ == "__main__":
    main()
