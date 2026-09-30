"""Reproducible, leakage-aware BR-Pterygium split manifests.

Grouping (strongest defensible evidence available; there are NO patient IDs):
  * suspected same-person pairs from the audit's visual review (`related_pairs_visual_review.csv`)
  * PRIMARY = connected components of high + moderate confidence pairs (BR-PREP §10: ~283 groups)
  * SENSITIVITY: the same locked test set is kept; test images that have a LOW-confidence suspected
    link to a dev image are flagged (`test_low_conf_link_to_dev`) so test metrics can be recomputed
    without them. (Re-splitting with all-suspected groups would change the test set itself.)
  * any exact or strict near-duplicate (image_modeling_audit) would also be merged (none found)
  Every other image is a singleton group. Groups are NOT confirmed by human reviewers yet
  (CLINICAL_AND_LABEL_VALIDATION_CHECKLIST §2.3); this is a documented limitation.

Split:
  * locked internal TEST = one fold of a 5-fold StratifiedGroupKFold (~20% of images), fixed seed
  * DEV = remaining images, assigned to 5 StratifiedGroupKFold CV folds (validation folds for model selection)
  * Roboflow splits are ignored.

Manifests contain only: image_id (sha256[:12]), label, group_id, split, cv_fold, source_dataset.
Filenames (which encode the label) are never written to manifests.

Usage: .venv/bin/python research/modeling/splits/make_br_splits.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import BR_REVIEW_DIR, PROCESSED, SPLITS, write_json  # noqa: E402

SEED_TEST = 20260929
SEED_CV = 20260930
N_TEST_FOLDS = 5
N_CV_FOLDS = 5
LEVELS = {"primary": {"high", "moderate"}}


def components(nodes, edges):
    parent = {n: n for n in nodes}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    for a, b in edges:
        parent[find(a)] = find(b)
    return {n: find(n) for n in nodes}


def make(level: str, idx: pd.DataFrame, pairs: pd.DataFrame, near_dups: pd.DataFrame) -> pd.DataFrame:
    fn2id = dict(zip(idx.filename, idx.image_id))
    sel = pairs[pairs.confidence.isin(LEVELS[level])]
    edges = [(fn2id[a], fn2id[b]) for a, b in zip(sel.file_a, sel.file_b)]
    edges += list(zip(near_dups.image_id_a, near_dups.image_id_b))
    root = components(idx.image_id.tolist(), edges)
    df = idx[["image_id", "label"]].copy()
    df["root"] = df.image_id.map(root)
    # deterministic group ids: order groups by their smallest image_id
    order = df.groupby("root").image_id.min().sort_values()
    df["group_id"] = df.root.map({r: f"g{i:03d}" for i, r in enumerate(order.index)})

    sgkf = StratifiedGroupKFold(n_splits=N_TEST_FOLDS, shuffle=True, random_state=SEED_TEST)
    _, test_idx = next(iter(sgkf.split(df, df.label, df.group_id)))
    df["split"] = "dev"
    df.loc[df.index[test_idx], "split"] = "test"
    df["cv_fold"] = -1
    dev = df[df.split == "dev"]
    cv = StratifiedGroupKFold(n_splits=N_CV_FOLDS, shuffle=True, random_state=SEED_CV)
    for k, (_, val) in enumerate(cv.split(dev, dev.label, dev.group_id)):
        df.loc[dev.index[val], "cv_fold"] = k
    df["source_dataset"] = "BR-Pterygium (Roboflow v2 export)"

    # leakage assertions
    g_split = df.groupby("group_id").split.nunique()
    assert (g_split == 1).all(), "group crosses dev/test"
    g_fold = df[df.split == "dev"].groupby("group_id").cv_fold.nunique()
    assert (g_fold == 1).all(), "group crosses CV folds"
    return df.drop(columns="root").sort_values(["split", "cv_fold", "image_id"]).reset_index(drop=True)


def describe(df: pd.DataFrame) -> dict:
    out = {"images": len(df), "groups": int(df.group_id.nunique()),
           "multi_image_groups": int((df.group_id.value_counts() > 1).sum()),
           "mixed_label_groups": int((df.groupby("group_id").label.nunique() > 1).sum())}
    for s, d in df.groupby("split"):
        out[s] = {"images": len(d), "groups": int(d.group_id.nunique()),
                  "pterygium": int(d.label.sum()), "no_pterygium": int((d.label == 0).sum())}
    out["cv_folds"] = {int(k): {"images": len(d), "pterygium": int(d.label.sum())}
                       for k, d in df[df.split == "dev"].groupby("cv_fold")}
    return out


def main():
    idx = pd.read_parquet(PROCESSED / "br" / "image_index.parquet")
    pairs = pd.read_csv(BR_REVIEW_DIR / "related_pairs_visual_review.csv")
    pairs = pairs[pairs.confidence != "not_related"]
    hp = pd.read_csv(PROCESSED / "br" / "hash_candidate_pairs.csv")
    near = hp[hp[["phash", "dhash"]].max(axis=1) <= 4] if len(hp) else hp
    summary = {"seed_test": SEED_TEST, "seed_cv": SEED_CV, "near_duplicate_edges": int(len(near))}
    SPLITS.mkdir(parents=True, exist_ok=True)
    for level in LEVELS:
        df = make(level, idx, pairs, near)
        df.to_csv(SPLITS / f"br_split_{level}.csv", index=False)
        summary[level] = describe(df)
    # sensitivity: low-confidence suspected links between the locked test set and dev
    fn2id = dict(zip(idx.filename, idx.image_id))
    split_of = dict(zip(df.image_id, df.split))
    low = pairs[pairs.confidence == "low"]
    flagged = set()
    for a, b in zip(low.file_a.map(fn2id), low.file_b.map(fn2id)):
        if split_of[a] != split_of[b]:
            flagged.add(a if split_of[a] == "test" else b)
    df["test_low_conf_link_to_dev"] = df.image_id.isin(flagged)
    df.to_csv(SPLITS / "br_split_primary.csv", index=False)
    summary["low_confidence_pairs"] = int(len(low))
    summary["test_images_with_low_conf_link_to_dev"] = sorted(flagged)
    write_json(SPLITS / "br_split_summary.json", summary)
    print(summary)


if __name__ == "__main__":
    main()
