"""Image model evaluation: dev out-of-fold metrics (model selection) and ONE-TIME locked-test evaluation.

Order of operations (enforced):
  1. `--stage dev`  : dev OOF metrics for every model, thresholds (Youden J on dev OOF), and the predefined
                      selection result. Writes the frozen protocol record artifacts/image/PROTOCOL_FROZEN.json.
  3. `--stage test-sensitivity` : recomputes the pre-specified test subsets from the STORED test predictions
                      (used after a bug fix in the label-review join; no model is re-run, the lock is untouched).
  2. `--stage test` : requires the frozen protocol; evaluates every model once on the locked test set with the
                      dev-derived threshold; refuses to run twice (artifacts/image/TEST_EVALUATED.json).

Outputs:
  research/results/image_model_comparison.csv       one row per model x evaluation set (dev_oof / test)
  research/results/image_test_sensitivity.csv       test metrics excluding label-ambiguous / low-confidence-link images
  research/results/figures/calibration_*.svg, roc_*.svg
  artifacts/image/<model>/test_predictions.csv      per-image (git-ignored)
Usage: .venv/bin/python research/modeling/image_pipeline/evaluate.py --stage dev|test
"""
import argparse
import hashlib
import json
import pickle
import sys
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import torch  # noqa: E402
from sklearn.metrics import roc_curve  # noqa: E402

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ARTIFACTS, BR_REVIEW_DIR, CONFIGS, FIGURES, RESULTS, ROOT  # noqa: E402
from metrics import binary_metrics, calibration_curve_points, group_bootstrap_ci, youden_threshold  # noqa: E402
from baselines import BASELINES, features  # noqa: E402
from data import TensorImageDataset, eval_transform, load_config, load_manifest, preload  # noqa: E402
from models import build_model  # noqa: E402

PROTOCOL = ARTIFACTS / "image" / "PROTOCOL_FROZEN.json"
TEST_LOCK = ARTIFACTS / "image" / "TEST_EVALUATED.json"
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def all_models(cfg):
    return BASELINES + list(cfg["models"])


def label_review_ids(df):
    """image_ids of the 22 label-ambiguous images (high/medium label categories in the audit list).

    The audit CSV's own `image_id` column uses a different hash, so the join goes through the filename.
    """
    lr = pd.read_csv(BR_REVIEW_DIR / "label_review_list.csv")
    amb = lr[lr.category.isin(["pterygium_not_apparent", "possible_lesion_in_no_pterygium", "pterygium_uncertain"])]
    assert len(amb) == 22
    ids = set(df[df.path.map(lambda x: Path(x).name).isin(amb.filename)].image_id)
    assert len(ids) == 22, len(ids)
    return ids


def test_sensitivity(cfg, df, test, thresholds):
    """Pre-specified test subsets, computed from the stored one-time test predictions (no model is re-run)."""
    amb = label_review_ids(df)
    rows = []
    for name in all_models(cfg):
        pr = pd.read_csv(ARTIFACTS / "image" / name / "test_predictions.csv")
        assert (pr.image_id.values == test.image_id.values).all()
        y, p, thr = pr.label.values, pr.prob.values, thresholds[name]
        for tag, keep in (("excl_label_ambiguous", ~test.image_id.isin(amb).values),
                          ("excl_low_conf_link_to_dev", ~test.test_low_conf_link_to_dev.astype(bool).values)):
            rows.append({"model": name, "subset": tag, **binary_metrics(y[keep], p[keep], thr)})
    pd.DataFrame(rows).to_csv(RESULTS / "image_test_sensitivity.csv", index=False)
    return pd.DataFrame(rows)


def stage_test_sensitivity(cfg):
    assert TEST_LOCK.exists(), "the one-time test evaluation has not run"
    df = load_manifest(cfg)
    test = df[df.split == "test"].reset_index(drop=True)
    thr = json.loads(PROTOCOL.read_text())["thresholds_from_dev_oof"]
    print(test_sensitivity(cfg, df, test, thr)[["model", "subset", "n", "sensitivity_recall", "specificity", "f1", "roc_auc", "fn", "fp"]].round(3).to_string())


def metrics_row(model, evalset, y, p, groups, thr, n_boot=2000):
    m = binary_metrics(y, p, thr)
    m05 = binary_metrics(y, p, 0.5)
    ci = group_bootstrap_ci(y, p, groups, thr, n_boot=n_boot)
    row = {"model": model, "eval_set": evalset, **m}
    for k, (lo, hi) in ci.items():
        row[f"{k}_ci95"] = f"[{lo:.3f}, {hi:.3f}]"
    row.update({"sensitivity_at_0.5": m05["sensitivity_recall"], "specificity_at_0.5": m05["specificity"],
                "f1_at_0.5": m05["f1"]})
    return row


def plot_curves(preds: dict, tag: str):
    FIGURES.mkdir(parents=True, exist_ok=True)
    fig, ax = plt.subplots(1, 2, figsize=(11, 4.6))
    for name, (y, p) in preds.items():
        fpr, tpr, _ = roc_curve(y, p)
        ax[0].plot(fpr, tpr, lw=1.3, label=name)
        pts = calibration_curve_points(np.asarray(y), np.asarray(p))
        ax[1].plot([a for a, _, _ in pts], [b for _, b, _ in pts], marker="o", ms=3, lw=1.2, label=name)
    ax[0].plot([0, 1], [0, 1], ls=":", c="grey")
    ax[1].plot([0, 1], [0, 1], ls=":", c="grey")
    ax[0].set(xlabel="1 - specificity", ylabel="Sensitivity", title=f"ROC ({tag})")
    ax[1].set(xlabel="Mean predicted probability", ylabel="Observed fraction Pterygium", title=f"Calibration ({tag})")
    ax[1].legend(fontsize=7, loc="upper left")
    fig.tight_layout()
    fig.savefig(FIGURES / f"roc_calibration_{tag}.svg")
    plt.close(fig)


def stage_dev(cfg):
    rows, preds, thresholds = [], {}, {}
    for name in all_models(cfg):
        oof = pd.read_csv(ARTIFACTS / "image" / name / "oof.csv")
        thr = 0.5 if name == "majority_baseline" else youden_threshold(oof.label, oof.prob)
        thresholds[name] = thr
        rows.append(metrics_row(name, "dev_oof", oof.label.values, oof.prob.values, oof.group_id.values, thr))
        preds[name] = (oof.label.values, oof.prob.values)
    res = pd.DataFrame(rows)
    cand = res[~res.model.isin(BASELINES)].sort_values("roc_auc", ascending=False)
    selected = cand.iloc[0].model
    plot_curves({k: v for k, v in preds.items() if k != "majority_baseline"}, "dev_oof")
    cfg_bytes = (CONFIGS / "image_train.yaml").read_bytes()
    protocol = {"frozen_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                "config_sha256": hashlib.sha256(cfg_bytes).hexdigest(),
                "manifest_sha256": hashlib.sha256((ROOT / cfg["split_manifest"]).read_bytes()).hexdigest(),
                "thresholds_from_dev_oof": thresholds,
                "selection_rule": "highest dev OOF ROC-AUC among fine-tuned CNNs; test not consulted",
                "selected_model": selected}
    PROTOCOL.write_text(json.dumps(protocol, indent=2))
    res.to_csv(RESULTS / "image_model_comparison.csv", index=False)
    print(res[["model", "roc_auc", "pr_auc", "sensitivity_recall", "specificity", "f1", "brier", "threshold"]].round(3).to_string())
    print("selected (dev OOF AUC):", selected)


@torch.no_grad()
def cnn_test_probs(name, weights, cfg, images):
    loader = torch.utils.data.DataLoader(TensorImageDataset(images, np.zeros(len(images), int), eval_transform(cfg)), batch_size=32)
    probs = []
    for k in range(cfg["evaluation"]["cv_folds"]):
        m = build_model(name, weights).to(DEVICE)
        m.load_state_dict(torch.load(ARTIFACTS / "image" / name / f"fold{k}.pt", map_location=DEVICE, weights_only=True))
        m.eval()
        p = torch.cat([torch.softmax(m(x.to(DEVICE)).float(), 1)[:, 1].cpu() for x, _ in loader]).numpy()
        probs.append(p)
        del m
        torch.cuda.empty_cache()
    return np.mean(probs, axis=0)


def stage_test(cfg):
    assert PROTOCOL.exists(), "run --stage dev first (freezes protocol)"
    assert not TEST_LOCK.exists(), f"locked test set already evaluated: {TEST_LOCK.read_text()}"
    protocol = json.loads(PROTOCOL.read_text())
    assert protocol["config_sha256"] == hashlib.sha256((CONFIGS / "image_train.yaml").read_bytes()).hexdigest(), "config changed after freezing"
    df = load_manifest(cfg)
    test = df[df.split == "test"].reset_index(drop=True)
    images = preload(test.path.tolist(), cfg["data"]["preload_size"])
    y, g = test.label.values, test.group_id.values
    rows, preds = [], {}
    for name in all_models(cfg):
        if name in BASELINES:
            with open(ARTIFACTS / "image" / name / "final_dev_fit.pkl", "rb") as f:
                fit = pickle.load(f)
            p = np.full(len(test), fit["prevalence"]) if name == "majority_baseline" else fit.predict_proba(features(name, images, cfg))[:, 1]
        else:
            p = cnn_test_probs(name, cfg["models"][name], cfg, images)
        thr = protocol["thresholds_from_dev_oof"][name]
        pd.DataFrame({"image_id": test.image_id, "group_id": g, "label": y, "prob": p,
                      "pred": (p >= thr).astype(int)}).to_csv(ARTIFACTS / "image" / name / "test_predictions.csv", index=False)
        rows.append(metrics_row(name, "test", y, p, g, thr))
        preds[name] = (y, p)
    old = pd.read_csv(RESULTS / "image_model_comparison.csv")
    pd.concat([old[old.eval_set == "dev_oof"], pd.DataFrame(rows)]).to_csv(RESULTS / "image_model_comparison.csv", index=False)
    test_sensitivity(cfg, df, test, protocol["thresholds_from_dev_oof"])
    plot_curves({k: v for k, v in preds.items() if k != "majority_baseline"}, "locked_test")
    TEST_LOCK.write_text(json.dumps({"evaluated_utc": datetime.now(timezone.utc).isoformat(timespec="seconds"),
                                     "n_test": int(len(test)), "models": all_models(cfg)}, indent=2))
    print(pd.DataFrame(rows)[["model", "roc_auc", "sensitivity_recall", "specificity", "f1", "brier"]].round(3).to_string())


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--stage", choices=["dev", "test", "test-sensitivity"], required=True)
    cfg = load_config()
    {"dev": stage_dev, "test": stage_test, "test-sensitivity": stage_test_sensitivity}[ap.parse_args().stage](cfg)
