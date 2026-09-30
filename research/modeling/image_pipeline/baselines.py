"""Non-deep / frozen-feature image baselines on the same grouped CV folds as the CNNs.

  majority_baseline         : always predicts the dev prevalence (probability) -> AUC 0.5
  handcrafted_color_texture : colour histograms, redness (Lab a*), brightness/contrast, sharpness + logistic regression
  frozen_resnet18_linear    : ImageNet ResNet18 penultimate features (no fine-tuning) + logistic regression

Only DEV images are used here. The dev-fitted final models are saved for the one-time test evaluation.
Usage: .venv/bin/python research/modeling/image_pipeline/baselines.py
"""
import pickle
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ARTIFACTS, seed_everything  # noqa: E402
from data import eval_transform, load_config, load_manifest, preload  # noqa: E402
from models import build_model  # noqa: E402

BASELINES = ["majority_baseline", "handcrafted_color_texture", "frozen_resnet18_linear"]


def handcrafted_features(images: torch.Tensor) -> np.ndarray:
    feats = []
    for img in images:
        rgb = img.permute(1, 2, 0).numpy()
        pil = Image.fromarray(rgb)
        hsv = np.asarray(pil.convert("HSV"), dtype=float)
        lab = np.asarray(pil.convert("LAB"), dtype=float)
        grey = np.asarray(pil.convert("L"), dtype=float)
        h = np.histogram(hsv[..., 0], bins=16, range=(0, 256), density=True)[0]
        s = np.histogram(hsv[..., 1], bins=8, range=(0, 256), density=True)[0]
        v = np.histogram(hsv[..., 2], bins=8, range=(0, 256), density=True)[0]
        lap = grey[1:-1, 1:-1] * -4 + grey[:-2, 1:-1] + grey[2:, 1:-1] + grey[1:-1, :-2] + grey[1:-1, 2:]
        stats = [grey.mean(), grey.std(), lab[..., 1].mean(), lab[..., 1].std(), lab[..., 2].mean(),
                 np.log1p(lap.var()), *rgb.reshape(-1, 3).mean(0), *rgb.reshape(-1, 3).std(0)]
        feats.append(np.concatenate([h, s, v, stats]))
    return np.asarray(feats)


@torch.no_grad()
def frozen_features(images: torch.Tensor, cfg) -> np.ndarray:
    dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    m = build_model("resnet18", "IMAGENET1K_V1")
    m.fc = torch.nn.Identity()
    m = m.to(dev).eval()
    tf, out = eval_transform(cfg), []
    for i in range(0, len(images), 32):
        out.append(m(torch.stack([tf(x) for x in images[i:i + 32]]).to(dev)).cpu())
    return torch.cat(out).numpy()


def features(kind, images, cfg):
    return handcrafted_features(images) if kind == "handcrafted_color_texture" else frozen_features(images, cfg)


def make_clf():
    return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000))


def main():
    cfg = load_config()
    seed_everything(cfg["seed"])
    df = load_manifest(cfg)
    dev = df[df.split == "dev"].reset_index(drop=True)
    images = preload(dev.path.tolist(), cfg["data"]["preload_size"])
    y = dev.label.values
    for kind in BASELINES:
        out = ARTIFACTS / "image" / kind
        out.mkdir(parents=True, exist_ok=True)
        prob = np.zeros(len(dev))
        X = None if kind == "majority_baseline" else features(kind, images, cfg)
        for k in range(cfg["evaluation"]["cv_folds"]):
            tr, va = dev.cv_fold != k, dev.cv_fold == k
            if X is None:
                prob[va] = y[tr].mean()
            else:
                prob[va] = make_clf().fit(X[tr], y[tr]).predict_proba(X[va])[:, 1]
        pd.DataFrame({"image_id": dev.image_id, "group_id": dev.group_id, "label": y, "fold": dev.cv_fold,
                      "prob": prob}).to_csv(out / "oof.csv", index=False)
        final = {"prevalence": float(y.mean())} if X is None else make_clf().fit(X, y)
        with open(out / "final_dev_fit.pkl", "wb") as f:
            pickle.dump(final, f)
        auc = roc_auc_score(y, prob) if X is not None else 0.5
        print(f"{kind}: OOF AUC {auc:.3f}")


if __name__ == "__main__":
    main()
