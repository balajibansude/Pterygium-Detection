"""Paired group-bootstrap comparison of two image models on STORED predictions (no model is re-run).

For dev OOF (n=271) and the locked test set (n=67): difference (A - B) in ROC-AUC, sensitivity, specificity,
F1 and Brier at each model's frozen dev-derived threshold, with 95% CIs from resampling suspected-person groups.
Output: research/results/image_paired_comparison.csv
Usage: .venv/bin/python research/modeling/post_training/paired_comparison.py convnext_tiny densenet121
"""
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ARTIFACTS, RESULTS  # noqa: E402
from metrics import binary_metrics  # noqa: E402

KEYS = ["roc_auc", "sensitivity_recall", "specificity", "f1", "balanced_accuracy", "brier"]


def main(a, b, n_boot=5000, seed=0):
    thr = json.loads((ARTIFACTS / "image" / "PROTOCOL_FROZEN.json").read_text())["thresholds_from_dev_oof"]
    rows = []
    for evalset, fn in (("dev_oof", "oof.csv"), ("test", "test_predictions.csv")):
        pa = pd.read_csv(ARTIFACTS / "image" / a / fn)
        pb = pd.read_csv(ARTIFACTS / "image" / b / fn).set_index("image_id").loc[pa.image_id].reset_index()
        y, g = pa.label.values, pa.group_id.values
        ma, mb = binary_metrics(y, pa.prob, thr[a]), binary_metrics(y, pb.prob, thr[b])
        rng = np.random.default_rng(seed)
        ug = np.unique(g)
        members = {u: np.flatnonzero(g == u) for u in ug}
        diffs = {k: [] for k in KEYS}
        for _ in range(n_boot):
            t = np.concatenate([members[u] for u in rng.choice(ug, len(ug), replace=True)])
            if len(np.unique(y[t])) < 2:
                continue
            xa, xb = binary_metrics(y[t], pa.prob.values[t], thr[a]), binary_metrics(y[t], pb.prob.values[t], thr[b])
            for k in KEYS:
                diffs[k].append(xa[k] - xb[k])
        for k in KEYS:
            lo, hi = np.percentile(diffs[k], [2.5, 97.5])
            rows.append({"eval_set": evalset, "metric": k, "model_a": a, "model_b": b, "a": ma[k], "b": mb[k],
                         "diff_a_minus_b": ma[k] - mb[k], "ci95_low": lo, "ci95_high": hi,
                         "ci_excludes_0": bool(lo > 0 or hi < 0)})
    out = pd.DataFrame(rows).round(4)
    out.to_csv(RESULTS / "image_paired_comparison.csv", index=False)
    print(out.to_string())


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
