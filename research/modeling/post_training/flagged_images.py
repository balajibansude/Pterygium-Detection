"""Per-image predictions for every audit-flagged BR image, from STORED predictions (no model is re-run).

Covers: the 35 label-review images (22 label-ambiguous), the 4 blur-flagged images, and images in multi-image
or mixed-label suspected-person groups. The join to the audit lists goes through the filename (the audit's own
image_id column uses a different hash). Labels are never changed; flagged images stay in the primary results.

Outputs (tracked, no filenames; `audit_ref` is the audit's short reference, e.g. P#12):
  research/results/flagged_image_predictions.csv   one row per flagged image
  research/results/flagged_image_summary.csv       error counts per flag / split / model
Usage: .venv/bin/python research/modeling/post_training/flagged_images.py convnext_tiny densenet121
"""
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ARTIFACTS, BR_REVIEW_DIR, PROCESSED, RESULTS, SPLITS  # noqa: E402

AMBIGUOUS = {"pterygium_not_apparent", "possible_lesion_in_no_pterygium", "pterygium_uncertain"}


def main(models):
    man = pd.read_csv(SPLITS / "br_split_primary.csv")
    idx = pd.read_parquet(PROCESSED / "br" / "image_index.parquet")[["image_id", "filename"]]
    lr = pd.read_csv(BR_REVIEW_DIR / "label_review_list.csv")[["image", "filename", "category", "review_priority"]]
    lr = lr.merge(idx, on="filename")
    assert len(lr) == 35 and lr.category.isin(AMBIGUOUS).sum() == 22
    qf = pd.read_csv(BR_REVIEW_DIR / "quality_flags.csv").merge(idx, on="filename")
    assert qf.flag_blur.sum() == 4
    thr = json.loads((ARTIFACTS / "image" / "PROTOCOL_FROZEN.json").read_text())["thresholds_from_dev_oof"]

    d = man[["image_id", "label", "group_id", "split", "cv_fold"]].copy()
    d = d.merge(lr[["image_id", "image", "category", "review_priority"]], on="image_id", how="left")
    d = d.merge(qf[["image_id", "short"]], on="image_id", how="left")
    rp = pd.read_csv(BR_REVIEW_DIR / "related_pairs_visual_review.csv")
    ref = pd.concat([rp[["image_a", "file_a"]].set_axis(["ref", "filename"], axis=1),
                     rp[["image_b", "file_b"]].set_axis(["ref", "filename"], axis=1)]).drop_duplicates("filename")
    ref = ref.merge(idx, on="filename").set_index("image_id").ref
    d["audit_ref"] = d.image.fillna(d.short).fillna(d.image_id.map(ref))
    d["label_review_flag"] = d.category.notna()
    d["label_ambiguous"] = d.category.isin(AMBIGUOUS)
    d["blur_flag"] = d.image_id.isin(qf[qf.flag_blur].image_id)
    gsize = d.group_id.map(d.group_id.value_counts())
    d["multi_image_group"] = gsize > 1
    d["mixed_label_group"] = d.group_id.map(d.groupby("group_id").label.nunique() > 1)
    for m in models:
        oof = pd.read_csv(ARTIFACTS / "image" / m / "oof.csv")[["image_id", "prob"]]
        test = pd.read_csv(ARTIFACTS / "image" / m / "test_predictions.csv")[["image_id", "prob"]]
        p = pd.concat([oof, test]).set_index("image_id").prob
        d[f"prob_{m}"] = d.image_id.map(p)
        d[f"pred_{m}"] = (d[f"prob_{m}"] >= thr[m]).astype(int)
        d[f"error_{m}"] = d[f"pred_{m}"] != d.label
    flagged = d[d.label_review_flag | d.blur_flag | d.mixed_label_group]
    cols = ["audit_ref", "image_id", "split", "label", "group_id", "category", "review_priority", "label_ambiguous",
            "blur_flag", "multi_image_group", "mixed_label_group"] + [c for m in models for c in (f"prob_{m}", f"pred_{m}", f"error_{m}")]
    flagged[cols].sort_values(["split", "category", "audit_ref"]).round(4).to_csv(RESULTS / "flagged_image_predictions.csv", index=False)

    rows = []
    strata = {"all_35_label_review": d.label_review_flag, "22_label_ambiguous": d.label_ambiguous,
              "13_label_review_not_ambiguous": d.label_review_flag & ~d.label_ambiguous, "4_blur": d.blur_flag,
              "multi_image_group": d.multi_image_group, "mixed_label_group": d.mixed_label_group,
              "not_flagged": ~(d.label_review_flag | d.blur_flag)}
    for split in ("dev", "test"):
        for name, mask in strata.items():
            sub = d[mask & (d.split == split)]
            for m in models:
                rows.append({"split": split, "stratum": name, "model": m, "n": len(sub),
                             "errors": int(sub[f"error_{m}"].sum()),
                             "error_rate": round(sub[f"error_{m}"].mean(), 3) if len(sub) else None,
                             "fn": int((sub[f"error_{m}"] & (sub.label == 1)).sum()),
                             "fp": int((sub[f"error_{m}"] & (sub.label == 0)).sum())})
    # per-category rows
        for cat, sub in d[d.label_review_flag & (d.split == split)].groupby("category"):
            for m in models:
                rows.append({"split": split, "stratum": f"category:{cat}", "model": m, "n": len(sub),
                             "errors": int(sub[f"error_{m}"].sum()), "error_rate": round(sub[f"error_{m}"].mean(), 3),
                             "fn": int((sub[f"error_{m}"] & (sub.label == 1)).sum()),
                             "fp": int((sub[f"error_{m}"] & (sub.label == 0)).sum())})
    s = pd.DataFrame(rows)
    s.to_csv(RESULTS / "flagged_image_summary.csv", index=False)
    print(s.to_string())
    print(flagged[flagged.split == "test"][cols].round(3).to_string())


if __name__ == "__main__":
    main(sys.argv[1:])
