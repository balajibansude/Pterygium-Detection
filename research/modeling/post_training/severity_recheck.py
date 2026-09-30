"""Re-check of the hospital grade experiment from the SAVED out-of-fold predictions (seed 11); no model is refit.

Recomputes, per model on the strict label set (recorded grades "1","2","3"):
accuracy, balanced accuracy, macro-F1, per-class recall, QWK, rank-MAE and confusion matrix, with 95% CIs from
2,000 patient (MRD) bootstrap resamples. It also verifies the majority-class accuracy.
Output: research/results/tabular_recheck_ci.csv (aggregate only)
Usage: .venv/bin/python research/modeling/post_training/severity_recheck.py
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ARTIFACTS, RESULTS  # noqa: E402
from metrics import multiclass_metrics  # noqa: E402

CLASSES = ["1", "2", "3"]
MODELS = ["majority_baseline", "stratified_random_baseline", "logistic_regression_multinomial",
          "ordinal_logistic_proportional_odds", "random_forest", "lightgbm", "svm_rbf"]
KEYS = ["accuracy", "balanced_accuracy", "macro_f1", "qwk", "mae_rank", "recall_1", "recall_2", "recall_3"]


def main(n_boot=2000):
    rows = []
    for m in MODELS:
        d = pd.read_parquet(ARTIFACTS / "tabular" / f"oof_strict_{m}.parquet")
        y, p, g = d.y.values, d.pred.values, d.MRD_No.values
        point = multiclass_metrics(y, p, None, CLASSES)
        rng = np.random.default_rng(0)
        ug = np.unique(g)
        members = {u: np.flatnonzero(g == u) for u in ug}
        boot = {k: [] for k in KEYS}
        for _ in range(n_boot):
            t = np.concatenate([members[u] for u in rng.choice(ug, len(ug), replace=True)])
            mm = multiclass_metrics(y[t], p[t], None, CLASSES)
            for k in KEYS:
                boot[k].append(mm[k])
        row = {"model": m, "n_eyes": len(y), "n_patients": len(ug), "confusion_rows_true_1_2_3": json.dumps(point["confusion"])}
        for k in KEYS:
            lo, hi = np.percentile(boot[k], [2.5, 97.5])
            row[k] = round(point[k], 4)
            row[f"{k}_ci95"] = f"[{lo:.3f}, {hi:.3f}]"
        rows.append(row)
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "tabular_recheck_ci.csv", index=False)
    maj = out.set_index("model").loc["majority_baseline"]
    counts = np.bincount(pd.read_parquet(ARTIFACTS / "tabular" / "oof_strict_majority_baseline.parquet").y, minlength=3)
    print("class counts", counts.tolist(), "majority accuracy =", counts.max() / counts.sum(), "| from OOF:", maj.accuracy)
    print(out.drop(columns=["n_eyes", "n_patients"]).to_string())


if __name__ == "__main__":
    main()
