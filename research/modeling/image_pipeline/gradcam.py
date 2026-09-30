"""Grad-CAM for the image models on the locked test set (run only after the one-time test evaluation).

For each requested model: Grad-CAM of the "Pterygium" logit at the last spatial feature block, averaged over the
5 fold checkpoints (the same ensemble that produced the test predictions). Produces:
  artifacts/image/gradcam/<model>_examples.png   original + heatmap for TP / TN / FP / FN examples
                                                  (git-ignored: contains patient eye images)
  research/results/gradcam_attention_summary.csv  aggregate attention statistics (tracked)

Attention statistic (a crude proxy, NOT a lesion localisation): the fraction of CAM mass inside the central
50% x 50% box of the image, where the eye is usually framed (BR-PREP §7). Uniform attention gives 0.25.
Usage: .venv/bin/python research/modeling/image_pipeline/gradcam.py --models densenet121 resnet50
"""
import argparse
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402
import torch.nn.functional as F  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ARTIFACTS, RESULTS  # noqa: E402
from data import eval_transform, load_config, load_manifest, preload  # noqa: E402
from models import build_model, gradcam_layer  # noqa: E402

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
N_EXAMPLES = 3


def cam_for(model, layer, x):
    acts, grads = {}, {}

    def fwd(m, i, o):
        # tensor hook instead of a module backward hook: DenseNet applies an in-place ReLU to this output
        acts["a"] = o
        o.register_hook(lambda g: grads.__setitem__("g", g))

    h1 = layer.register_forward_hook(fwd)
    model.zero_grad(set_to_none=True)
    logits = model(x)
    logits[:, 1].sum().backward()
    h1.remove()
    a, g = acts["a"].detach(), grads["g"].detach()
    cam = F.relu((g.mean(dim=(2, 3), keepdim=True) * a).sum(1, keepdim=True))
    cam = F.interpolate(cam, size=x.shape[-2:], mode="bilinear", align_corners=False)[:, 0]
    cam = cam / cam.flatten(1).max(1)[0].clamp_min(1e-8)[:, None, None]
    return cam.cpu().numpy()


def ensemble_cams(name, weights, cfg, images):
    tf = eval_transform(cfg)
    x_all = torch.stack([tf(im) for im in images])
    cams = np.zeros((len(images),) + tuple(x_all.shape[-2:]))
    for k in range(cfg["evaluation"]["cv_folds"]):
        m = build_model(name, weights).to(DEVICE)
        m.load_state_dict(torch.load(ARTIFACTS / "image" / name / f"fold{k}.pt", map_location=DEVICE, weights_only=True))
        m.eval()
        layer = gradcam_layer(m, name)
        for i in range(0, len(images), 8):
            cams[i:i + 8] += cam_for(m, layer, x_all[i:i + 8].to(DEVICE).requires_grad_(True))
        del m
        torch.cuda.empty_cache()
    return cams / cfg["evaluation"]["cv_folds"]


def central_mass(cam):
    h, w = cam.shape
    return float(cam[h // 4:3 * h // 4, w // 4:3 * w // 4].sum() / max(cam.sum(), 1e-8))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True)
    args = ap.parse_args()
    cfg = load_config()
    assert (ARTIFACTS / "image" / "TEST_EVALUATED.json").exists(), "run the one-time test evaluation first"
    df = load_manifest(cfg)
    test = df[df.split == "test"].reset_index(drop=True)
    images = preload(test.path.tolist(), cfg["data"]["input_size"])
    out = ARTIFACTS / "image" / "gradcam"
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for name in args.models:
        pred = pd.read_csv(ARTIFACTS / "image" / name / "test_predictions.csv")
        assert (pred.image_id.values == test.image_id.values).all()
        outcome = np.select([(pred.label == 1) & (pred.pred == 1), (pred.label == 0) & (pred.pred == 0),
                             (pred.label == 0) & (pred.pred == 1)], ["TP", "TN", "FP"], "FN")
        cams = ensemble_cams(name, cfg["models"][name], cfg, images)
        cm = np.array([central_mass(c) for c in cams])
        for o in ["TP", "TN", "FP", "FN"]:
            sel = outcome == o
            rows.append({"model": name, "outcome": o, "n": int(sel.sum()),
                         "central_box_cam_mass_mean": float(cm[sel].mean()) if sel.any() else np.nan,
                         "central_box_cam_mass_sd": float(cm[sel].std()) if sel.any() else np.nan})
        # representative examples: most confident per outcome (highest |prob - 0.5|)
        picks = []
        for o in ["TP", "TN", "FP", "FN"]:
            idx = np.flatnonzero(outcome == o)
            idx = idx[np.argsort(-np.abs(pred.prob.values[idx] - 0.5))][:N_EXAMPLES]
            picks += [(o, i) for i in idx]
        if picks:
            fig, axes = plt.subplots(len(picks), 2, figsize=(5, 2.5 * len(picks)))
            axes = np.atleast_2d(axes)
            for r, (o, i) in enumerate(picks):
                img = images[i].permute(1, 2, 0).numpy()
                axes[r, 0].imshow(img)
                axes[r, 1].imshow(img)
                axes[r, 1].imshow(cams[i], cmap="jet", alpha=0.45)
                axes[r, 0].set_title(f"{o}  id {test.image_id[i]}  p={pred.prob[i]:.2f}", fontsize=7)
                for a in axes[r]:
                    a.axis("off")
            fig.tight_layout()
            fig.savefig(out / f"{name}_examples.png", dpi=110)
            plt.close(fig)
        np.save(out / f"{name}_cams.npy", cams.astype(np.float16))
    pd.DataFrame(rows).round(4).to_csv(RESULTS / "gradcam_attention_summary.csv", index=False)
    print(pd.DataFrame(rows).round(3).to_string())


if __name__ == "__main__":
    main()
