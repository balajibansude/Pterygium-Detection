"""Occlusion / background sanity test for already-trained image models (robustness check, NOT causal proof).

Uses the ORIGINAL saved fold checkpoints read-only. Raw images and stored predictions are never modified;
perturbed images exist only in memory. No threshold, model or split is changed: every prediction uses the
model's frozen dev-derived threshold from PROTOCOL_FROZEN.json.

Evaluation sets:
  test    : the 67 locked-test images, 5-fold-ensemble probabilities (as in the primary result). This is a derived
            robustness analysis; it does not replace, overwrite or re-select anything.
  dev_oof : the 271 dev images, each scored only by the fold model that did not train on it (larger n).

Perturbations (applied to the 224x224 input; fill = the image's own mean colour, to avoid black-edge artefacts):
  A central_crop_60        crop the central 60% x 60% box and resize it back to 224 (zoom on the eye region)
  B keep_central_box_60    mask everything outside the central 60% x 60% box
  C keep_eye_ellipse       mask everything outside a central ellipse (semi-axes 40% W x 25% H): crude eye-region proxy
  D mask_border_10         mask only a 10% border band (conservative central-region preservation)
  E mask_central_box_60    COMPLEMENT: hide the central 60% box, keep only the periphery (skin/lids/background)
  F mask_eye_ellipse       COMPLEMENT: hide the central ellipse only
No eye segmentation exists: the "eye region" is a geometric proxy based on the centred framing (BR-PREP §7).

Outputs:
  artifacts/image/occlusion/<model>_<set>.csv       per-image original/perturbed probabilities (git-ignored)
  artifacts/image/occlusion/perturbation_examples.png  visual check of the masks (git-ignored)
  research/results/occlusion_sanity.csv             aggregate metrics (tracked)
Usage: .venv/bin/python research/modeling/post_training/occlusion_sanity.py --models convnext_tiny densenet121
"""
import argparse
import json
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402
from torchvision.transforms import v2 as T  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "image_pipeline"))
from common import ARTIFACTS, RESULTS  # noqa: E402
from data import MEAN, STD, load_config, load_manifest, preload  # noqa: E402
from metrics import binary_metrics  # noqa: E402
from models import build_model  # noqa: E402

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
S = 224


def masks():
    yy, xx = torch.meshgrid(torch.arange(S), torch.arange(S), indexing="ij")
    c = (S - 1) / 2
    box60 = ((xx - c).abs() <= 0.3 * S) & ((yy - c).abs() <= 0.3 * S)
    ellipse = ((xx - c) / (0.40 * S)) ** 2 + ((yy - c) / (0.25 * S)) ** 2 <= 1
    border = ((xx - c).abs() <= 0.4 * S) & ((yy - c).abs() <= 0.4 * S)   # True = kept (central 80%)
    return {"keep_central_box_60": box60, "keep_eye_ellipse": ellipse, "mask_border_10": border,
            "mask_central_box_60": ~box60, "mask_eye_ellipse": ~ellipse}


KEEP = masks()
PERTURBATIONS = ["original", "central_crop_60", "keep_central_box_60", "keep_eye_ellipse", "mask_border_10",
                 "mask_central_box_60", "mask_eye_ellipse"]


def perturb(x: torch.Tensor, kind: str) -> torch.Tensor:
    """x: float tensor N x 3 x S x S in [0,1] (before normalisation)."""
    if kind == "original":
        return x
    if kind == "central_crop_60":
        a, b = int(0.2 * S), int(0.8 * S)
        return F.interpolate(x[:, :, a:b, a:b], size=(S, S), mode="bilinear", align_corners=False, antialias=True)
    keep = KEEP[kind].to(x.device)
    fill = x.mean(dim=(2, 3), keepdim=True)
    return torch.where(keep[None, None], x, fill.expand_as(x))


def normalise(x):
    m = torch.tensor(MEAN, device=x.device)[None, :, None, None]
    s = torch.tensor(STD, device=x.device)[None, :, None, None]
    return (x - m) / s


@torch.no_grad()
def probs(model, x):
    out = []
    for i in range(0, len(x), 16):
        out.append(torch.softmax(model(normalise(x[i:i + 16].to(DEVICE))).float(), 1)[:, 1].cpu())
    return torch.cat(out).numpy()


def load_fold(name, weights, k):
    m = build_model(name, weights).to(DEVICE)
    m.load_state_dict(torch.load(ARTIFACTS / "image" / name / f"fold{k}.pt", map_location=DEVICE, weights_only=True))
    return m.eval()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True)
    args = ap.parse_args()
    cfg = load_config()
    thr = json.loads((ARTIFACTS / "image" / "PROTOCOL_FROZEN.json").read_text())["thresholds_from_dev_oof"]
    df = load_manifest(cfg)
    out_dir = ARTIFACTS / "image" / "occlusion"
    out_dir.mkdir(parents=True, exist_ok=True)
    sets = {s: df[df.split == s].reset_index(drop=True) for s in ("test", "dev")}
    # exactly the evaluation preprocessing (preload at 256, antialiased resize to 224, scale to [0,1]),
    # so the unperturbed condition reproduces the stored predictions
    to_input = T.Compose([T.Resize((S, S), antialias=True), T.ToDtype(torch.float32, scale=True)])
    imgs = {s: torch.stack([to_input(im) for im in preload(d.path.tolist(), cfg["data"]["preload_size"])])
            for s, d in sets.items()}
    rows = []
    for name in args.models:
        folds = [load_fold(name, cfg["models"][name], k) for k in range(cfg["evaluation"]["cv_folds"])]
        for s, d in sets.items():
            P = {}
            for kind in PERTURBATIONS:
                x = perturb(imgs[s], kind)
                if s == "test":   # 5-fold ensemble, as in the primary test result
                    P[kind] = np.mean([probs(m, x) for m in folds], axis=0)
                else:             # each dev image scored by its held-out fold model only
                    p = np.zeros(len(d))
                    for k, m in enumerate(folds):
                        sel = (d.cv_fold == k).values
                        p[sel] = probs(m, x[sel])
                    P[kind] = p
            per = pd.DataFrame({"image_id": d.image_id, "label": d.label, **{f"p_{k}": v for k, v in P.items()}})
            per.to_csv(out_dir / f"{name}_{s}.csv", index=False)
            if s == "test":
                ref = pd.read_csv(ARTIFACTS / "image" / name / "test_predictions.csv")
                assert np.allclose(ref.prob.values, P["original"], atol=1e-4), "original test probs do not reproduce"
            else:
                ref = pd.read_csv(ARTIFACTS / "image" / name / "oof.csv").set_index("image_id").loc[d.image_id]
                dmax = float(np.abs(ref.prob.values - P["original"]).max())
                print(f"{name} dev: max |stored OOF - fp32 recompute| = {dmax:.5f}; threshold-side agreement = "
                      f"{((ref.prob.values >= thr[name]) == (P['original'] >= thr[name])).mean():.4f}")
                # stored OOF probs were produced under fp16 autocast inside train_cv.py; this script (like the
                # test evaluation) runs fp32, so tiny differences are expected. Deltas are always vs the fp32 original.
                assert dmax < 0.02, "original OOF probs do not reproduce"
            y, t = d.label.values, thr[name]
            base = P["original"] >= t
            for kind in PERTURBATIONS:
                p = P[kind]
                m = binary_metrics(y, p, t)
                dp = p - P["original"]
                flip = (p >= t) != base
                rows.append({"model": name, "eval_set": "test" if s == "test" else "dev_oof", "perturbation": kind,
                             "n": len(y), "roc_auc": m["roc_auc"], "sensitivity": m["sensitivity_recall"],
                             "specificity": m["specificity"], "mean_prob_pterygium": p[y == 1].mean(),
                             "mean_prob_no_pterygium": p[y == 0].mean(),
                             "mean_delta_prob_pterygium": dp[y == 1].mean(), "mean_delta_prob_no_pterygium": dp[y == 0].mean(),
                             "mean_abs_delta_prob": np.abs(dp).mean(), "flip_rate": flip.mean(),
                             "flip_rate_pterygium": flip[y == 1].mean(), "flip_rate_no_pterygium": flip[y == 0].mean(),
                             "flips_to_positive": int((flip & ~base).sum()), "flips_to_negative": int((flip & base).sum())})
        del folds
        torch.cuda.empty_cache()
    res = pd.DataFrame(rows).round(4)
    res.to_csv(RESULTS / "occlusion_sanity.csv", index=False)
    # visual check of the masks on 2 test images (derived artefact, git-ignored)
    x = imgs["test"][:2]
    fig, ax = plt.subplots(2, len(PERTURBATIONS), figsize=(2 * len(PERTURBATIONS), 4.2))
    for j, kind in enumerate(PERTURBATIONS):
        px = perturb(x, kind)
        for i in range(2):
            ax[i, j].imshow(px[i].permute(1, 2, 0).numpy())
            ax[i, j].axis("off")
        ax[0, j].set_title(kind, fontsize=6)
    fig.tight_layout()
    fig.savefig(out_dir / "perturbation_examples.png", dpi=100)
    plt.close(fig)
    print(res[["model", "eval_set", "perturbation", "roc_auc", "sensitivity", "specificity", "mean_abs_delta_prob", "flip_rate"]].to_string())


if __name__ == "__main__":
    main()
