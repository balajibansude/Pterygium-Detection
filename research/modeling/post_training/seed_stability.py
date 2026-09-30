"""Summarise the 3-seed dev CV stability runs (train_cv.py --seed ...). Dev only; the locked test set is not used.

Same protocol as the primary run except the seed: the same split, preprocessing, augmentation, recipe, and the
Youden-J threshold on that run's own pooled dev OOF predictions.
Seed 20261001 equals the primary config seed, so those runs are also a re-training reproducibility check
against the original stored OOF predictions.

Outputs:
  research/results/image_seed_stability.csv          per model x seed, plus mean/SD rows
  research/results/image_seed_paired_auc.csv         per seed: ConvNeXt-Tiny minus each model, group-bootstrap CI
Usage: .venv/bin/python research/modeling/post_training/seed_stability.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.metrics import f1_score, roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ARTIFACTS, RESULTS  # noqa: E402
from metrics import binary_metrics, youden_threshold  # noqa: E402

SEEDS = [20261001, 20261002, 20261003]
MODELS = ["convnext_tiny", "densenet121", "resnet50", "efficientnet_b0"]
ROOT = ARTIFACTS / "image_seed_stability"


def load(seed, model):
    return pd.read_csv(ROOT / f"seed{seed}" / model / "oof.csv").sort_values("image_id").reset_index(drop=True)


def main(n_boot=2000):
    rows = []
    for m in MODELS:
        for s in SEEDS:
            o = load(s, m)
            t = youden_threshold(o.label, o.prob)
            b = binary_metrics(o.label, o.prob, t)
            rows.append({"model": m, "seed": s, "n": len(o), "threshold_youden_dev": t, "dev_oof_auc": b["roc_auc"],
                         "dev_oof_pr_auc": b["pr_auc"],
                         "macro_f1": f1_score(o.label, (o.prob >= t).astype(int), average="macro"),
                         "sensitivity": b["sensitivity_recall"], "specificity": b["specificity"],
                         "balanced_accuracy": b["balanced_accuracy"], "brier": b["brier"]})
    df = pd.DataFrame(rows)
    metrics = ["dev_oof_auc", "dev_oof_pr_auc", "macro_f1", "sensitivity", "specificity", "balanced_accuracy", "brier"]
    agg = df.groupby("model")[metrics].agg(["mean", "std", "min", "max"])
    agg.columns = [f"{a}_{b}" for a, b in agg.columns]
    summary = agg.reset_index().assign(seed="mean_sd_over_3_seeds")
    out = pd.concat([df, summary], ignore_index=True).round(4)
    out.to_csv(RESULTS / "image_seed_stability.csv", index=False)

    # reproducibility: seed 20261001 re-run vs the original primary OOF
    repro = []
    for m in MODELS:
        new = load(SEEDS[0], m)
        old = pd.read_csv(ARTIFACTS / "image" / m / "oof.csv").set_index("image_id").loc[new.image_id].reset_index()
        repro.append({"model": m, "original_auc": roc_auc_score(old.label, old.prob), "rerun_auc": roc_auc_score(new.label, new.prob),
                      "max_abs_prob_diff": float(np.abs(old.prob - new.prob).max()),
                      "mean_abs_prob_diff": float(np.abs(old.prob - new.prob).mean())})
    repro = pd.DataFrame(repro).round(5)

    # paired ConvNeXt - other AUC difference per seed (resampling suspected-person groups)
    pair = []
    for s in SEEDS:
        a = load(s, "convnext_tiny")
        g, y = a.group_id.values, a.label.values
        ug = np.unique(g)
        mem = {u: np.flatnonzero(g == u) for u in ug}
        for m in MODELS[1:]:
            b = load(s, m)
            assert (b.image_id == a.image_id).all()
            rng = np.random.default_rng(s)
            d = []
            for _ in range(n_boot):
                t = np.concatenate([mem[u] for u in rng.choice(ug, len(ug), replace=True)])
                if len(np.unique(y[t])) == 2:
                    d.append(roc_auc_score(y[t], a.prob.values[t]) - roc_auc_score(y[t], b.prob.values[t]))
            lo, hi = np.percentile(d, [2.5, 97.5])
            pair.append({"seed": s, "comparison": f"convnext_tiny - {m}",
                         "auc_diff": roc_auc_score(y, a.prob) - roc_auc_score(y, b.prob), "ci95_low": lo, "ci95_high": hi,
                         "ci_excludes_0": bool(lo > 0 or hi < 0)})
    pair = pd.DataFrame(pair).round(4)
    pair.to_csv(RESULTS / "image_seed_paired_auc.csv", index=False)
    repro.to_csv(RESULTS / "image_seed_rerun_reproducibility.csv", index=False)
    print(df.round(3).to_string())
    print(summary[["model"] + [c for c in summary.columns if c.endswith(("_mean", "_std"))]].round(3).to_string())
    print(repro.to_string())
    print(pair.to_string())
    print("best dev AUC per seed:", df.loc[df.groupby("seed").dev_oof_auc.idxmax(), ["seed", "model"]].values.tolist())


if __name__ == "__main__":
    main()
