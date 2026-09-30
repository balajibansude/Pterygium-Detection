"""Hospital tabular experiment: recorded pterygium grade from PRE-OPERATIVE clinical variables.

Target: grade_raw treated as ordered category names "1" < "2" < "3" (no clinical meaning assigned;
see TARGET_DEFINITION_REPORT.md). Label sets: strict (primary), sens_down, sens_up (sensitivity only).
Excluded features: MRD, eye/laterality, Area, surgery variables, all follow-up variables, pterygium type.

Protocol: StratifiedGroupKFold (5 folds, grouped by MRD) repeated 5x with different seeds.
All imputation, scaling and encoding sit inside the Pipeline and are fitted on training folds only.
Hyperparameters are fixed a priori (no tuning), so CV estimates are not optimistically selected.

Outputs (aggregate only; no per-eye rows):
  research/results/tabular_model_comparison.csv
  research/results/tabular_per_class_metrics.csv
  research/results/tabular_confusion_matrices.json
  research/results/tabular_permutation_importance.csv
Usage: .venv/bin/python research/modeling/tabular/run_tabular.py
"""
import json
import sys
import warnings
from pathlib import Path

import numpy as np
import pandas as pd
from lightgbm import LGBMClassifier
from sklearn.compose import ColumnTransformer
from sklearn.dummy import DummyClassifier
from sklearn.ensemble import RandomForestClassifier
from sklearn.impute import SimpleImputer
from sklearn.inspection import permutation_importance
from sklearn.linear_model import LogisticRegression
from sklearn.model_selection import StratifiedGroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder, StandardScaler
from sklearn.svm import SVC

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ARTIFACTS, PROCESSED, RESULTS  # noqa: E402
from metrics import multiclass_metrics  # noqa: E402
from ordinal import OrdinalLogisticRegression  # noqa: E402

warnings.filterwarnings("ignore", category=UserWarning)
SEEDS = [11, 22, 33, 44, 55]
CLASSES = ["1", "2", "3"]
NUMERIC = ["age", "ucva_logmar", "bcva_logmar", "near_n", "dsph", "dcyl", "complaint_months"]
FLAGS = ["ucva_non_snellen", "bcva_non_snellen", "near_below_n36", "refraction_placeholder"]
CATEGORICAL = ["sex", "lens_status"]
FEATURES = NUMERIC + FLAGS + CATEGORICAL
FORBIDDEN = {"MRD_No", "eye", "record_row", "grade_raw", "complaint_source", "exact_duplicate_row"}
LABEL_SETS = {
    "strict": {"1": "1", "2": "2", "3": "3"},
    "sens_down": {"1": "1", "1-2": "1", "2": "2", "2-3": "2", "3": "3"},
    "sens_up": {"1": "1", "1-2": "2", "2": "2", "2-3": "3", "3": "3"},
}
PRIMARY_METRIC = "macro_f1"


def preprocessor():
    return ColumnTransformer([
        ("num", Pipeline([("imp", SimpleImputer(strategy="median", add_indicator=True)), ("sc", StandardScaler())]), NUMERIC),
        ("flag", "passthrough", FLAGS),
        ("cat", Pipeline([("imp", SimpleImputer(strategy="constant", fill_value="missing")),
                          ("oh", OneHotEncoder(handle_unknown="infrequent_if_exist", min_frequency=5))]), CATEGORICAL),
    ])


def models(seed):
    return {
        "majority_baseline": DummyClassifier(strategy="most_frequent"),
        "stratified_random_baseline": DummyClassifier(strategy="stratified", random_state=seed),
        "logistic_regression_multinomial": LogisticRegression(C=1.0, class_weight="balanced", max_iter=5000),
        "ordinal_logistic_proportional_odds": OrdinalLogisticRegression(alpha=1.0, class_weight="balanced"),
        "random_forest": RandomForestClassifier(n_estimators=500, min_samples_leaf=3, max_features="sqrt",
                                                class_weight="balanced_subsample", random_state=seed, n_jobs=4),
        "lightgbm": LGBMClassifier(n_estimators=200, learning_rate=0.03, num_leaves=7, min_child_samples=10,
                                   subsample=0.8, subsample_freq=1, colsample_bytree=0.8, class_weight="balanced",
                                   random_state=seed, verbose=-1, n_jobs=4),
        "svm_rbf": SVC(C=1.0, kernel="rbf", class_weight="balanced", probability=True, random_state=seed),
    }


def load(label_set):
    eyes = pd.read_parquet(PROCESSED / "hospital" / "eyes_preop.parquet")
    eyes = eyes[~eyes.exact_duplicate_row]
    mapping = LABEL_SETS[label_set]
    d = eyes[eyes.grade_raw.isin(mapping)].copy()
    d["y"] = d.grade_raw.map(mapping).map({c: i for i, c in enumerate(CLASSES)})
    assert not (set(FEATURES) & FORBIDDEN)
    return d.reset_index(drop=True)


def patient_bootstrap(y, pred, groups, n_boot=2000, seed=0):
    """95% CI resampling patients (MRD) with replacement, on one seed's pooled OOF predictions."""
    rng = np.random.default_rng(seed)
    ug = np.unique(groups)
    members = {u: np.flatnonzero(groups == u) for u in ug}
    vals = {"macro_f1": [], "qwk": [], "balanced_accuracy": []}
    for _ in range(n_boot):
        take = np.concatenate([members[u] for u in rng.choice(ug, len(ug), replace=True)])
        m = multiclass_metrics(y[take], pred[take], None, CLASSES)
        for k in vals:
            vals[k].append(m[k])
    return {k: (np.percentile(v, 2.5), np.percentile(v, 97.5)) for k, v in vals.items()}


def run(label_set, rows, per_class, confusions, importance):
    d = load(label_set)
    X, y, g = d[FEATURES], d.y.values, d.MRD_No.values
    for name in models(0):
        per_seed = []
        for seed in SEEDS:
            oof_pred, oof_proba = np.full(len(y), -1), np.zeros((len(y), len(CLASSES)))
            cv = StratifiedGroupKFold(n_splits=5, shuffle=True, random_state=seed)
            for fold, (tr, va) in enumerate(cv.split(X, y, g)):
                assert not set(g[tr]) & set(g[va]), "MRD leaks across folds"
                pipe = Pipeline([("prep", preprocessor()), ("clf", models(seed)[name])]).fit(X.iloc[tr], y[tr])
                oof_proba[va] = pipe.predict_proba(X.iloc[va])
                oof_pred[va] = pipe.predict(X.iloc[va])
                if label_set == "strict" and seed == SEEDS[0] and name not in ("majority_baseline", "stratified_random_baseline"):
                    pi = permutation_importance(pipe, X.iloc[va], y[va], scoring="f1_macro", n_repeats=20, random_state=fold)
                    for f, m in zip(FEATURES, pi.importances_mean):
                        importance.append({"model": name, "fold": fold, "feature": f, "macro_f1_drop": m})
            m = multiclass_metrics(y, oof_pred, oof_proba, CLASSES)
            per_seed.append(m)
            if seed == SEEDS[0]:
                confusions[f"{label_set}/{name}"] = m["confusion"]
                ci = patient_bootstrap(y, oof_pred, g)
                out = ARTIFACTS / "tabular"
                out.mkdir(parents=True, exist_ok=True)
                pd.DataFrame({"MRD_No": g, "y": y, "pred": oof_pred, **{f"p_{c}": oof_proba[:, i] for i, c in enumerate(CLASSES)}}
                             ).to_parquet(out / f"oof_{label_set}_{name}.parquet", index=False)  # git-ignored (MRD)
        df = pd.DataFrame(per_seed).drop(columns="confusion")
        row = {"label_set": label_set, "model": name, "n_eyes": len(y), "n_patients": int(d.MRD_No.nunique()),
               "class_counts": json.dumps({c: int((y == i).sum()) for i, c in enumerate(CLASSES)}),
               "cv": "5-fold StratifiedGroupKFold by MRD x 5 seeds"}
        for k in ["accuracy", "balanced_accuracy", "macro_f1", "weighted_f1", "qwk", "mae_rank", "macro_ovr_auc", "multiclass_brier"]:
            row[f"{k}_mean"], row[f"{k}_sd"] = df[k].mean(), df[k].std()
        for k, (lo, hi) in ci.items():
            row[f"{k}_ci95_seed{SEEDS[0]}"] = f"[{lo:.3f}, {hi:.3f}]"
        rows.append(row)
        for c in CLASSES:
            per_class.append({"label_set": label_set, "model": name, "class": c,
                              "precision_mean": df[f"precision_{c}"].mean(), "recall_mean": df[f"recall_{c}"].mean(),
                              "f1_mean": df[f"f1_{c}"].mean(), "support": int(df[f"support_{c}"].iloc[0])})
        print(f"{label_set:9s} {name:36s} macroF1 {row['macro_f1_mean']:.3f}±{row['macro_f1_sd']:.3f} "
              f"QWK {row['qwk_mean']:.3f} balAcc {row['balanced_accuracy_mean']:.3f}", flush=True)


def main():
    rows, per_class, confusions, importance = [], [], {}, []
    for ls in LABEL_SETS:
        run(ls, rows, per_class, confusions, importance)
    pd.DataFrame(rows).round(4).to_csv(RESULTS / "tabular_model_comparison.csv", index=False)
    pd.DataFrame(per_class).round(4).to_csv(RESULTS / "tabular_per_class_metrics.csv", index=False)
    (RESULTS / "tabular_confusion_matrices.json").write_text(json.dumps(
        {"rows=true, cols=predicted, order": CLASSES, **confusions}, indent=1))
    imp = pd.DataFrame(importance).groupby(["model", "feature"]).macro_f1_drop.agg(["mean", "std"]).reset_index()
    imp.round(4).to_csv(RESULTS / "tabular_permutation_importance.csv", index=False)


if __name__ == "__main__":
    main()
