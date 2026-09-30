"""Grad-CAM review from the SAVED heatmaps (artifacts/image/gradcam/<model>_cams.npy); no model is re-run.

1. Region statistics per outcome (TP/TN/FP/FN) for each model: fraction of CAM mass in
   - the central eye-ellipse proxy (semi-axes 40% W x 25% H; same geometry as the occlusion test)
   - the central 60% box
   - the outer 10% border band (image edges)
   Uniform attention gives: ellipse 0.314, box 0.36, border 0.36.
2. Review panels (git-ignored, contain patient images): every FP and FN, plus up to 6 TP and 6 TN.
Output: research/results/gradcam_region_summary.csv
Usage: .venv/bin/python research/modeling/post_training/gradcam_review.py convnext_tiny densenet121
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "image_pipeline"))
from common import ARTIFACTS, RESULTS  # noqa: E402
from data import load_config, load_manifest, preload  # noqa: E402

S = 224
yy, xx = np.mgrid[0:S, 0:S]
C = (S - 1) / 2
ELLIPSE = ((xx - C) / (0.40 * S)) ** 2 + ((yy - C) / (0.25 * S)) ** 2 <= 1
BOX = (np.abs(xx - C) <= 0.3 * S) & (np.abs(yy - C) <= 0.3 * S)
BORDER = ~((np.abs(xx - C) <= 0.4 * S) & (np.abs(yy - C) <= 0.4 * S))


def main(models):
    cfg = load_config()
    test = load_manifest(cfg).query("split == 'test'").reset_index(drop=True)
    images = preload(test.path.tolist(), S)
    rows = []
    for m in models:
        cams = np.load(ARTIFACTS / "image" / "gradcam" / f"{m}_cams.npy").astype(np.float32)
        pred = pd.read_csv(ARTIFACTS / "image" / m / "test_predictions.csv")
        assert (pred.image_id.values == test.image_id.values).all()
        out = np.select([(pred.label == 1) & (pred.pred == 1), (pred.label == 0) & (pred.pred == 0),
                         (pred.label == 0) & (pred.pred == 1)], ["TP", "TN", "FP"], "FN")
        tot = cams.reshape(len(cams), -1).sum(1) + 1e-8
        frac = {k: (cams * msk).reshape(len(cams), -1).sum(1) / tot for k, msk in
                (("ellipse", ELLIPSE), ("box60", BOX), ("border10", BORDER))}
        for o in ["TP", "TN", "FP", "FN"]:
            sel = out == o
            rows.append({"model": m, "outcome": o, "n": int(sel.sum()),
                         **{f"{k}_mass_mean": float(v[sel].mean()) if sel.any() else np.nan for k, v in frac.items()},
                         "cam_peak_in_ellipse_frac": float(np.mean([ELLIPSE.ravel()[c.argmax()] for c in cams[sel]])) if sel.any() else np.nan})
        rng = np.random.default_rng(0)
        pick = []
        for o, k in (("FP", 99), ("FN", 99), ("TP", 6), ("TN", 6)):
            ids = np.flatnonzero(out == o)
            pick += [(o, i) for i in (ids if len(ids) <= k else rng.choice(ids, k, replace=False))]
        fig, ax = plt.subplots(len(pick), 2, figsize=(5, 2.4 * len(pick)))
        for r, (o, i) in enumerate(pick):
            img = images[i].permute(1, 2, 0).numpy()
            ax[r, 0].imshow(img)
            ax[r, 1].imshow(img)
            ax[r, 1].imshow(cams[i], cmap="jet", alpha=0.45)
            ax[r, 1].contour(ELLIPSE, levels=[0.5], colors="white", linewidths=0.6)
            ax[r, 0].set_title(f"{m} {o} {test.image_id[i]} p={pred.prob[i]:.2f}", fontsize=7)
            for a in ax[r]:
                a.axis("off")
        fig.tight_layout()
        fig.savefig(ARTIFACTS / "image" / "gradcam" / f"{m}_review_panel.png", dpi=90)
        plt.close(fig)
    res = pd.DataFrame(rows).round(3)
    res.to_csv(RESULTS / "gradcam_region_summary.csv", index=False)
    print(res.to_string())


if __name__ == "__main__":
    main(sys.argv[1:])
