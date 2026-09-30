"""Evaluation metrics shared by the image and tabular pipelines."""
import numpy as np
from sklearn.metrics import (accuracy_score, balanced_accuracy_score, brier_score_loss, cohen_kappa_score,
                             confusion_matrix, f1_score, mean_absolute_error, precision_recall_fscore_support,
                             precision_score, recall_score, average_precision_score, roc_auc_score, roc_curve)


def expected_calibration_error(y, p, n_bins=10):
    bins = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(p, bins[1:-1]), 0, n_bins - 1)
    ece = 0.0
    for b in range(n_bins):
        m = idx == b
        if m.any():
            ece += m.mean() * abs(y[m].mean() - p[m].mean())
    return float(ece)


def youden_threshold(y, p):
    fpr, tpr, thr = roc_curve(y, p)
    j = tpr - fpr
    return float(np.clip(thr[int(np.argmax(j))], 0.0, 1.0))


def binary_metrics(y, p, threshold=0.5) -> dict:
    y, p = np.asarray(y).astype(int), np.asarray(p, dtype=float)
    yhat = (p >= threshold).astype(int)
    tn, fp, fn, tp = confusion_matrix(y, yhat, labels=[0, 1]).ravel()
    both = len(np.unique(y)) == 2
    return {
        "n": int(len(y)), "threshold": float(threshold),
        "accuracy": accuracy_score(y, yhat),
        "balanced_accuracy": balanced_accuracy_score(y, yhat),
        "precision_ppv": precision_score(y, yhat, zero_division=0),
        "sensitivity_recall": recall_score(y, yhat, zero_division=0),
        "specificity": tn / (tn + fp) if (tn + fp) else np.nan,
        "npv": tn / (tn + fn) if (tn + fn) else np.nan,
        "f1": f1_score(y, yhat, zero_division=0),
        "roc_auc": roc_auc_score(y, p) if both else np.nan,
        "pr_auc": average_precision_score(y, p) if both else np.nan,
        "brier": brier_score_loss(y, p),
        "ece_10bin": expected_calibration_error(y, p),
        "tp": int(tp), "fp": int(fp), "tn": int(tn), "fn": int(fn),
    }


def group_bootstrap_ci(y, p, groups, threshold, n_boot=2000, seed=0,
                       keys=("sensitivity_recall", "specificity", "f1", "roc_auc", "pr_auc", "balanced_accuracy", "brier")):
    """95% percentile CIs, resampling whole groups (suspected persons / patients) with replacement."""
    y, p, groups = np.asarray(y), np.asarray(p), np.asarray(groups)
    rng = np.random.default_rng(seed)
    ug = np.unique(groups)
    members = {g: np.flatnonzero(groups == g) for g in ug}
    vals = {k: [] for k in keys}
    for _ in range(n_boot):
        take = np.concatenate([members[g] for g in rng.choice(ug, size=len(ug), replace=True)])
        if len(np.unique(y[take])) < 2:
            continue
        m = binary_metrics(y[take], p[take], threshold)
        for k in keys:
            vals[k].append(m[k])
    return {k: (float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))) for k, v in vals.items()}


def calibration_curve_points(y, p, n_bins=10):
    bins = np.linspace(0, 1, n_bins + 1)
    idx = np.clip(np.digitize(p, bins[1:-1]), 0, n_bins - 1)
    return [(float(p[idx == b].mean()), float(y[idx == b].mean()), int((idx == b).sum()))
            for b in range(n_bins) if (idx == b).any()]


def multiclass_metrics(y, yhat, proba=None, classes=None) -> dict:
    """y / yhat are integer codes of ordered classes 0..K-1."""
    y, yhat = np.asarray(y), np.asarray(yhat)
    classes = classes if classes is not None else sorted(np.unique(y))
    labels = list(range(len(classes)))
    p, r, f, s = precision_recall_fscore_support(y, yhat, labels=labels, zero_division=0)
    out = {
        "n": int(len(y)),
        "accuracy": accuracy_score(y, yhat),
        "balanced_accuracy": balanced_accuracy_score(y, yhat),
        "macro_f1": f1_score(y, yhat, average="macro", labels=labels, zero_division=0),
        "weighted_f1": f1_score(y, yhat, average="weighted", labels=labels, zero_division=0),
        "mae_rank": mean_absolute_error(y, yhat),
        "qwk": cohen_kappa_score(y, yhat, weights="quadratic", labels=labels),
        "confusion": confusion_matrix(y, yhat, labels=labels).tolist(),
    }
    for i, c in enumerate(classes):
        out[f"precision_{c}"], out[f"recall_{c}"], out[f"f1_{c}"], out[f"support_{c}"] = p[i], r[i], f[i], int(s[i])
    if proba is not None:
        proba = np.asarray(proba)
        onehot = np.eye(len(classes))[y]
        out["multiclass_brier"] = float(((proba - onehot) ** 2).sum(axis=1).mean())
        try:
            out["macro_ovr_auc"] = roc_auc_score(y, proba, multi_class="ovr", average="macro", labels=labels)
        except ValueError:
            out["macro_ovr_auc"] = np.nan
    return out
