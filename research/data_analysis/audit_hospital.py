"""Read-only audit of the HVD hospital data: raw (CSV + XLSX) vs CLEANED_PATIENT_DATA vs EYE_LEVEL_MODEL_DATA.

Reconstructs what happened between files without fixing anything.
Usage: python research/data_analysis/audit_hospital.py
Outputs (aggregate only, no MRD numbers): research/data_analysis/outputs/hospital_*.csv / .json
"""
import json
import re
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "Datasets"
OUT = ROOT / "research" / "data_analysis" / "outputs"
OUT.mkdir(parents=True, exist_ok=True)
HEADER_ROWS = 5  # rows 0-4 of the raw sheet are a 5-level merged header

RAW_CSV = DATA / "Data-HVD 12.09.2025 - Sheet1.csv"
RAW_XLSX = DATA / "Data-HVD 12.09.2025 .xlsx"
CLEAN = DATA / "CLEANED_PATIENT_DATA.xlsx"
EYE = DATA / "EYE_LEVEL_MODEL_DATA.xlsx"


def norm(v):
    """Comparable text form of a cell (whitespace/case-insensitive, 2.0 == 2)."""
    if pd.isna(v):
        return None
    if isinstance(v, (pd.Timestamp, np.datetime64)):
        return f"<date {pd.Timestamp(v).date()}>"
    s = str(v).strip().lower()
    try:
        f = float(s)
        return str(int(f)) if f.is_integer() else str(f)
    except ValueError:
        return re.sub(r"\s+", " ", s)


def main():
    res = {}
    csv = pd.read_csv(RAW_CSV, header=None, dtype=str, keep_default_na=False).replace("", np.nan)
    xl = pd.read_excel(RAW_XLSX, header=None)
    clean = pd.read_excel(CLEAN)
    eye = pd.read_excel(EYE)

    body = csv.iloc[HEADER_ROWS:]
    has_mrd = body[0].notna()
    nonempty = body.notna().sum(axis=1) > 0
    orphans = body[~has_mrd & nonempty]
    orphan_nn = orphans.notna().sum(axis=1)
    res["raw"] = {
        "sheet_rows": len(csv), "header_rows": HEADER_ROWS, "rows_with_mrd": int(has_mrd.sum()),
        "empty_rows": int((~nonempty).sum()), "rows_without_mrd_but_with_data": len(orphans),
        "orphan_rows_<=6_values (continuation lines)": int((orphan_nn <= 6).sum()),
        "orphan_rows_>=8_values (substantial record, no MRD)": int((orphan_nn >= 8).sum()),
        "orphan_rows_with_grade_values": int(orphans[[43, 45]].notna().any(axis=1).sum()),
        "orphan_rows_with_surgery_date": int(orphans[52].notna().sum()),
        "unique_mrd": int(body.loc[has_mrd, 0].nunique()),
    }
    # CSV vs XLSX: does the xlsx hold Excel-parsed dates where the CSV has text?
    xb = xl.iloc[HEADER_ROWS:]
    date_cells = xb.map(lambda v: isinstance(v, (pd.Timestamp,)) or hasattr(v, "year"))
    per_col = date_cells.sum()
    res["xlsx_date_typed_cells_by_raw_col"] = {int(k): int(v) for k, v in per_col[per_col > 0].items()}
    samples = {}
    for c in per_col[per_col > 0].index:
        pairs = [(str(csv.iat[r, c]), str(xl.iat[r, c])) for r in range(HEADER_ROWS, len(xl)) if date_cells.iat[r - HEADER_ROWS, c]]
        samples[int(c)] = sorted({f"{a} -> {b[:10]}" for a, b in pairs})[:6]
    res["xlsx_vs_csv_date_examples"] = samples

    # Raw MRD rows vs cleaned (first 95 cleaned columns map positionally to raw columns 0-94).
    raw_rows = body[has_mrd].reset_index(drop=True)
    assert len(raw_rows) == len(clean)
    assert (raw_rows[0].astype(float).astype(int).values == clean.MRD_No.values).all()
    col_rows = []
    for i, cname in enumerate(clean.columns[:95]):
        r = raw_rows[i].map(norm)
        c = clean[cname].map(norm)
        both = r.notna() & c.notna()
        col_rows.append({
            "raw_col": i, "clean_col": cname,
            "raw_nonnull": int(r.notna().sum()), "clean_nonnull": int(c.notna().sum()),
            "equal": int((both & (r == c)).sum()), "changed": int((both & (r != c)).sum()),
            "raw_value_now_null": int((r.notna() & c.isna()).sum()),
            "null_now_filled": int((r.isna() & c.notna()).sum()),
            "change_examples": "; ".join(sorted({f"{a} -> {b}" for a, b in zip(r[both & (r != c)], c[both & (r != c)])})[:5]),
        })
    cols = pd.DataFrame(col_rows)
    cols.to_csv(OUT / "hospital_raw_vs_clean_columns.csv", index=False)
    res["raw_vs_clean"] = {
        "raw_rows_mrd": len(raw_rows), "clean_rows": len(clean),
        "clean_cols": clean.shape[1], "positional_cols": 95, "added_cols": clean.shape[1] - 95,
        "added_col_names": clean.columns[95:].tolist(),
        "cells_equal": int(cols.equal.sum()), "cells_changed": int(cols.changed.sum()),
        "cells_raw_value_now_null": int(cols.raw_value_now_null.sum()),
        "cells_null_now_filled": int(cols.null_now_filled.sum()),
        "columns_with_changes": cols.loc[(cols.changed + cols.raw_value_now_null + cols.null_now_filled) > 0,
                                         ["clean_col", "changed", "raw_value_now_null", "null_now_filled", "change_examples"]].to_dict("records"),
    }

    # Patient structure (cleaned).
    dup = clean[clean.MRD_No.duplicated(keep=False)]
    same = dup.groupby("MRD_No").apply(lambda g: int(g.drop(columns=[]).astype(str).nunique().gt(1).sum()), include_groups=False)
    res["clean_patients"] = {
        "records": len(clean), "unique_mrd": int(clean.MRD_No.nunique()),
        "duplicated_mrd": int(clean.MRD_No.duplicated().sum()),
        "differing_columns_per_duplicated_mrd": sorted(same.tolist()),
        "records_with_OD_grade": int(clean.Preop_OD_Pterygium_Grade.notna().sum()),
        "records_with_OS_grade": int(clean.Preop_OS_Pterygium_Grade.notna().sum()),
        "records_with_both_grades": int((clean.Preop_OD_Pterygium_Grade.notna() & clean.Preop_OS_Pterygium_Grade.notna()).sum()),
        "records_with_no_grade": int((clean.Preop_OD_Pterygium_Grade.isna() & clean.Preop_OS_Pterygium_Grade.isna()).sum()),
        "records_no_grade_but_type": int(((clean.Preop_OD_Pterygium_Grade.isna() & clean.Preop_OD_Pterygium_Type.notna()) |
                                          (clean.Preop_OS_Pterygium_Grade.isna() & clean.Preop_OS_Pterygium_Type.notna())).sum()),
        "records_with_surgery_date": int(clean.Surgery_Date.notna().sum()),
        "records_with_surgery_type": int(clean.Surgery_Type.notna().sum()),
        "records_with_neither_surgery_field": int((clean.Surgery_Date.isna() & clean.Surgery_Type.isna()).sum()),
        "surgery_type_values": clean.Surgery_Type.map(norm).value_counts().to_dict(),
        "surgery_date_formats": clean.Surgery_Date.astype(str).str.replace(r"\d", "9", regex=True).value_counts().to_dict(),
        "surgery_date_day_le_12_ambiguous": int(clean.Surgery_Date.astype(str).str.match(r"^(0[1-9]|1[0-2])-(0[1-9]|1[0-2])-\d{4}$").sum()),
        "recurrent": clean.Preop_Pterygium_Recurrent.value_counts(dropna=False).to_dict(),
        "sex": clean.Sex.value_counts().to_dict(),
        "age": clean.drop_duplicates("MRD_No").Age.describe().round(1).to_dict(),
    }
    for eye_side in ("OD", "OS"):
        res["clean_patients"][f"{eye_side}_type"] = clean[f"Preop_{eye_side}_Pterygium_Type"].value_counts(dropna=False).to_dict()
        res["clean_patients"][f"{eye_side}_grade_raw"] = clean[f"Preop_{eye_side}_Pterygium_Grade"].astype(str).value_counts().to_dict()
        res["clean_patients"][f"{eye_side}_grade_clean_equals_raw"] = bool(
            (clean[f"Preop_{eye_side}_Pterygium_Grade"].astype(str) == clean[f"{eye_side}_Pterygium_Grade_Clean"].astype(str)).all())
    for fu in ("FollowUp1_Complications", "FollowUp2_Complications"):
        res["clean_patients"][fu] = clean[fu].map(norm).value_counts(dropna=False).head(30).to_dict()

    # Eye-level derivation check.
    key_dups = eye.duplicated(["MRD_No", "Eye"], keep=False)
    res["eye_level"] = {
        "rows": len(eye), "unique_mrd": int(eye.MRD_No.nunique()), "eye_counts": eye.Eye.value_counts().to_dict(),
        "rows_with_duplicate_MRD_Eye": int(key_dups.sum()), "unique_MRD_Eye": int((~eye.duplicated(["MRD_No", "Eye"])).sum()),
        "fully_identical_rows": int(eye.duplicated().sum()),
        "eyes_per_patient": eye.groupby("MRD_No").size().value_counts().to_dict(),
        "patients_both_eyes (unique eyes)": int((eye.drop_duplicates(["MRD_No", "Eye"]).groupby("MRD_No").size() == 2).sum()),
        "expected_rows_if_one_per_graded_eye": res["clean_patients"]["records_with_OD_grade"] + res["clean_patients"]["records_with_OS_grade"],
        "grade_raw_to_target": pd.crosstab(eye.Pterygium_Grade_Raw.astype(str), eye.Pterygium_Grade_Target).to_dict(),
        "target_to_binary": pd.crosstab(eye.Pterygium_Grade_Target, eye.Pterygium_Severity_Binary_Target).to_dict(),
        "missing_pct": (eye.isna().mean() * 100).round(1).to_dict(),
    }
    clean_missing = (clean.isna().mean() * 100).round(1)
    clean_missing.to_csv(OUT / "hospital_clean_missing_pct.csv", header=["missing_pct"])

    (OUT / "hospital_audit.json").write_text(json.dumps(res, indent=2, default=str))
    print(json.dumps(res, indent=2, default=str))


if __name__ == "__main__":
    main()
