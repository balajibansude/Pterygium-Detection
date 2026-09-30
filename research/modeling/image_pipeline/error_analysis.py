"""Error analysis of image models against the audit's review flags (no label is changed).

Error rates are stratified by: label-review category, blur flag, membership of a multi-image suspected-person
group, and membership of a mixed-label group. Uses dev OOF predictions (n=271, model-selection data) and the
locked-test predictions (n=67), each at the model's dev-derived threshold.
Output: research/results/image_error_analysis.csv (aggregate counts only)
Usage: .venv/bin/python research/modeling/image_pipeline/error_analysis.py --models densenet121 ...
"""
import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import ARTIFACTS, BR_REVIEW_DIR, RESULTS, ROOT  # noqa: E402

MANIFEST = ROOT / "research/modeling/splits/manifests/br_split_primary.csv"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="+", required=True)
    args = ap.parse_args()
    man = pd.read_csv(MANIFEST)
    idx = pd.read_parquet(ROOT / "data/processed/br/image_index.parquet")[["image_id", "filename"]]
    # the audit CSV's own image_id uses a different hash: join through the filename
    lr = pd.read_csv(BR_REVIEW_DIR / "label_review_list.csv")[["filename", "category"]].merge(idx, on="filename")[["image_id", "category"]]
    assert len(lr) == 35
    qf = pd.read_csv(BR_REVIEW_DIR / "quality_flags.csv")
    blur_ids = set(idx[idx.filename.isin(qf[qf.flag_blur].filename)].image_id)
    gsize = man.group_id.map(man.group_id.value_counts())
    mixed = man.group_id.map(man.groupby("group_id").label.nunique() > 1)
    info = man[["image_id"]].assign(multi_image_group=gsize > 1, mixed_label_group=mixed,
                                    blur_flag=man.image_id.isin(blur_ids))
    info = info.merge(lr, on="image_id", how="left").fillna({"category": "not_flagged"})
    thresholds = json.loads((ARTIFACTS / "image" / "PROTOCOL_FROZEN.json").read_text())["thresholds_from_dev_oof"]
    rows = []
    for name in args.models:
        for evalset, fn in (("dev_oof", "oof.csv"), ("test", "test_predictions.csv")):
            p = pd.read_csv(ARTIFACTS / "image" / name / fn).merge(info, on="image_id")
            p["pred"] = (p.prob >= thresholds[name]).astype(int)
            p["error"] = p.pred != p.label
            p["error_type"] = p.apply(lambda r: "FN" if r.error and r.label == 1 else ("FP" if r.error else "correct"), axis=1)
            for col in ["category", "multi_image_group", "mixed_label_group", "blur_flag"]:
                for val, d in p.groupby(col):
                    rows.append({"model": name, "eval_set": evalset, "stratum": col, "value": str(val), "n": len(d),
                                 "errors": int(d.error.sum()), "error_rate": round(d.error.mean(), 3),
                                 "fn": int((d.error_type == "FN").sum()), "fp": int((d.error_type == "FP").sum())})
    out = pd.DataFrame(rows)
    out.to_csv(RESULTS / "image_error_analysis.csv", index=False)
    print(out[out.stratum == "category"].to_string())


if __name__ == "__main__":
    main()
