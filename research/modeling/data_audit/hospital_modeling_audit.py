"""Modeling-oriented audit of the HVD hospital data (read-only with respect to Datasets/).

1. Loads the canonical raw CSV (never the type-corrupted .xlsx) and names its 95 columns with the
   CLEANED_PATIENT_DATA names (positional equality verified in MASTER §4.1).
2. Assigns every raw variable a modeling role (identifier / candidate feature / target candidate /
   post-treatment / leakage / administrative / unusable) and writes MODELING_DATA_DICTIONARY.md.
3. Runs value checks: duplicates, repeated measurements, impossible values, outliers, missingness.
4. Builds an eye-level PRE-OPERATIVE table (one row per record x eye with a recorded grade) with
   transparent, rule-based parsing only. Written to data/processed/hospital/ (git-ignored: contains MRD).

Parsing rules are spelling/format normalisation only. No clinical convention is applied where the audit
marks one as unconfirmed (CF/HM acuity, `--` placeholders, grade meaning, intermediate grades).

Usage: .venv/bin/python research/modeling/data_audit/hospital_modeling_audit.py
"""
import re
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import CLEANED_XLSX, HOSPITAL_CSV, PROCESSED, REPORTS, RESULTS, sha256_file, write_json  # noqa: E402

HEADER_ROWS = 5
OUT_DIR = PROCESSED / "hospital"


# ----------------------------------------------------------------------------------------------
# Loading
# ----------------------------------------------------------------------------------------------
def load_raw_records() -> pd.DataFrame:
    names = list(pd.read_excel(CLEANED_XLSX, nrows=1).columns[:95])
    raw = pd.read_csv(HOSPITAL_CSV, header=None, dtype=str, keep_default_na=False)
    assert raw.shape[1] == 95, raw.shape
    body = raw.iloc[HEADER_ROWS:].copy()
    body.columns = names
    body = body.apply(lambda s: s.str.strip())
    body["_raw_row"] = np.arange(HEADER_ROWS, HEADER_ROWS + len(body))
    return body


# ----------------------------------------------------------------------------------------------
# Parsers (format normalisation only)
# ----------------------------------------------------------------------------------------------
PLACEHOLDERS = {"-", "--", "---"}


def parse_snellen_logmar(v: str):
    """'6/x' or '3/60' -> logMAR = log10(den/num). Non-Snellen (CF/HM/...) -> NaN (convention unconfirmed)."""
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*/\s*(\d+(?:\.\d+)?)", v or "")
    if not m:
        return np.nan
    num, den = float(m.group(1)), float(m.group(2))
    return float(np.log10(den / num)) if num > 0 and den > 0 else np.nan


def va_category(v: str) -> str:
    if not v:
        return "missing"
    if re.fullmatch(r"\d+(\.\d+)?\s*/\s*\d+(\.\d+)?", v):
        return "snellen"
    low = v.lower()
    if low.startswith("cf"):
        return "CF"
    if low.startswith("hm"):
        return "HM"
    return "other"


def parse_near(v: str):
    """'N6'...'N36' -> the N number (ordinal print size). 'less than N36' -> NaN (flagged)."""
    m = re.fullmatch(r"[Nn]\s*(\d+)", v or "")
    return float(m.group(1)) if m else np.nan


def parse_number(v: str):
    if v is None or v == "" or v in PLACEHOLDERS:
        return np.nan
    try:
        return float(v)
    except ValueError:
        return np.nan


UNIT_TO_MONTHS = {  # explicit unit dictionary (spelling variants only)
    "d": 1 / 30.44, "day": 1 / 30.44, "days": 1 / 30.44, "dys": 1 / 30.44,
    "w": 1 / 4.345, "week": 1 / 4.345, "weeks": 1 / 4.345, "wk": 1 / 4.345, "wks": 1 / 4.345,
    "m": 1.0, "mth": 1.0, "mths": 1.0, "mnth": 1.0, "mnths": 1.0, "month": 1.0, "months": 1.0,
    "y": 12.0, "yr": 12.0, "yrs": 12.0, "year": 12.0, "years": 12.0,
}


def parse_duration_months(value: str, unit: str):
    value, unit = (value or "").strip().lower(), (unit or "").strip().lower()
    m = re.fullmatch(r"(\d+(?:\.\d+)?)\s*([a-z]*)", value)
    if not m:
        return np.nan  # includes ranges such as '8-10' (flagged in MASTER §4.2)
    unit = unit or m.group(2)
    return float(m.group(1)) * UNIT_TO_MONTHS[unit] if unit in UNIT_TO_MONTHS else np.nan


LENS_MAP = {  # spelling/case normalisation only; 'clear' and 'normal' are NOT merged (H20 unconfirmed)
    "clear": "clear", "normal": "normal",
    "early cataract changes": "early_cataract_changes", "early cataract change": "early_cataract_changes",
    "early catarct changes": "early_cataract_changes", "early catarct chagnes": "early_cataract_changes",
    "immature cataract": "immature_cataract", "immature catarct": "immature_cataract",
    "cortical cataract": "cortical_cataract", "cataract": "cataract",
    "cortical cataract, immature cataract": "cortical_and_immature_cataract",
}


def norm_lens(v: str):
    if not v:
        return np.nan
    key = re.sub(r"\s*,\s*", ", ", re.sub(r"\s+", " ", v.lower())).strip()
    return LENS_MAP.get(key, f"UNMAPPED:{key}")


SEX_MAP = {"female": "F", "feamle": "F", "femal": "F", "male": "M"}


# ----------------------------------------------------------------------------------------------
# Variable roles (raw columns). Meanings are header-level only (see DATA_DICTIONARY.md).
# ----------------------------------------------------------------------------------------------
def role_table() -> list[dict]:
    R = []

    def add(pattern, vtype, meaning, feature, leakage, notes, role):
        R.append(dict(pattern=pattern, type=vtype, meaning=meaning, feature=feature, leakage=leakage,
                      notes=notes, role=role))

    add(r"MRD_No", "identifier", "Medical record number", "No", "Identifier", "Grouping key for CV only; never a feature; never in tracked outputs", "identifier")
    add(r"Age", "integer", "Age in years (visit [CONFIRM])", "Yes", "Low", "Range check 0–110", "candidate_feature")
    add(r"Sex", "categorical", "Sex", "Yes", "Low", "Spelling variants normalised to F/M", "candidate_feature")
    add(r"Area", "free text", "Place of residence", "No", "Quasi-identifier", "Not normalised (~100 values); re-identification risk", "identifier")
    add(r"(OD|OS|OU)_Complaint_Symptom", "free text", "Presenting complaint", "No (needs clinical coding)", "Low", "~30 spellings; some cells hold place names (misaligned entries)", "unusable")
    add(r"(OD|OS|OU)_Complaint_Duration(_Unit)?", "number + unit", "Complaint duration", "Yes (derived months)", "Low", "Parsed with explicit unit dictionary; ranges -> NaN", "candidate_feature")
    add(r"Past_Ocular_History_(Eye|Disease|Duration|Duration_Unit)", "free text", "Past ocular history", "No", "Low", "82–89% missing; free text", "unusable")
    add(r"Past_(Ocular|Medical)_History_(Past_Surgery|Surgery_Date)", "empty", "Past surgery", "No", "–", "100% empty", "unusable")
    add(r"Past_Medical_History_(Description|Duration|Duration_Unit)", "free text", "Systemic history", "No (needs coding)", "Low", "77–82% missing; 'Nil' vs missing ambiguous", "unusable")
    add(r"Preop_Pterygium_Recurrent", "Yes/No", "Recurrent pterygium [CONFIRM]", "No", "Low", "98% missing", "unusable")
    add(r"Preop_O[DS]_UCVA_Distance", "Snellen text", "Pre-op uncorrected distance VA", "Yes (logMAR + non-Snellen flag)", "Low", "CF/HM kept as flag, logMAR NaN (convention unconfirmed, H18)", "candidate_feature")
    add(r"Preop_O[DS]_BCVA_Distance", "Snellen text", "Pre-op best-corrected distance VA", "Yes (logMAR + non-Snellen flag)", "Low", "As above", "candidate_feature")
    add(r"Preop_O[DS]_BCVA_Near", "N-notation", "Pre-op near VA", "Yes (N number, ordinal)", "Low", "'less than N36' -> NaN + flag", "candidate_feature")
    add(r"Preop_O[DS]_Refraction_DSph", "numeric text", "Pre-op sphere (D)", "Yes", "Low", "`--` placeholder -> NaN + flag (meaning unconfirmed, H19)", "candidate_feature")
    add(r"Preop_O[DS]_Refraction_DCyl", "numeric text", "Pre-op cylinder (D)", "Yes", "Low", "Mostly negative; a few positive values (sign convention [CONFIRM]); `--` -> NaN + flag", "candidate_feature")
    add(r"Preop_O[DS]_Refraction_Axis", "numeric text", "Pre-op cylinder axis (deg)", "No", "Low", "Only meaningful with cylinder; periodic; excluded from primary features", "unusable")
    add(r"Preop_O[DS]_Lens_Status", "free text", "Crystalline lens status", "Yes (normalised categories)", "Low", "Spelling-only normalisation; clear vs normal kept separate (H20)", "candidate_feature")
    add(r"Preop_O[DS]_Pterygium_Type", "categorical", "Pterygium type", "No (primary)", "Moderate: same-exam lesion descriptor", ">94% Nasal; mixes location/activity; 'mp' undefined", "unusable")
    add(r"Preop_O[DS]_Pterygium_Grade", "ordinal text", "Pterygium grade (scale undocumented)", "No", "Target", "Values 1, 1-2, 2, 2-3, 3, 4; meaning [CLINICAL CONFIRMATION]", "target_candidate")
    add(r"Preop_O[DS]_Keratometry_(K1|K2|Axis)", "numeric", "Keratometry", "No", "Low", "86–98% missing", "unusable")
    add(r"Preop_Empty_Col_\d+", "empty", "Spacer", "No", "–", "100% empty", "unusable")
    add(r"Surgery_Date", "date text dd-mm-yyyy", "Date of pterygium surgery", "No", "Post-treatment / administrative", "Treatment received, not a pre-op feature", "post_treatment")
    add(r"Surgery_Type", "free text", "Procedure performed", "No", "Post-treatment", "Treatment received, not an indication (MASTER §7)", "post_treatment")
    add(r"Surgery_Empty_Col_54", "numeric", "Unlabelled", "No", "–", "Single value (92); meaning [CONFIRM]", "unusable")
    add(r"FollowUp[12]_Date", "date text", "Follow-up visit date", "No", "Post-treatment", "Post-operative", "post_treatment")
    add(r"FollowUp[12]_O[DS]_(UCVA_Distance|BCVA_Distance|BCVA_Near)", "Snellen/N", "Post-op visual acuity", "No (outcome only)", "LEAKAGE for pre-op targets", "Post-operative", "leakage")
    add(r"FollowUp[12]_O[DS]_Refraction_(DSph|DCyl|Axis)", "numeric", "Post-op refraction", "No", "LEAKAGE for pre-op targets", "Post-operative", "leakage")
    add(r"FollowUp[12]_Complications", "free text", "Post-op findings", "No (outcome only)", "LEAKAGE for pre-op targets", "'n', '??' undefined", "leakage")
    add(r"FollowUp[12]_Empty_Col_\d+|FollowUp2_Unnamed_94_Complication_Ref", "empty", "Spacer / unlabelled", "No", "–", "≈100% empty", "unusable")
    return R


def assign_roles(columns) -> pd.DataFrame:
    table = role_table()
    out = []
    for c in columns:
        match = [r for r in table if re.fullmatch(r["pattern"], c)]
        assert len(match) == 1, (c, [m["pattern"] for m in match])
        out.append({"variable": c, **{k: v for k, v in match[0].items() if k != "pattern"}})
    return pd.DataFrame(out)


# ----------------------------------------------------------------------------------------------
# Eye-level pre-operative table
# ----------------------------------------------------------------------------------------------
def complaint_months(rec: pd.Series, eye: str):
    own = parse_duration_months(rec[f"{eye}_Complaint_Duration"], rec[f"{eye}_Complaint_Duration_Unit"])
    if not np.isnan(own):
        return own, "eye"
    ou = parse_duration_months(rec["OU_Complaint_Duration"], rec["OU_Complaint_Duration_Unit"])
    return (ou, "OU") if not np.isnan(ou) else (np.nan, "none")


def build_eye_table(rec: pd.DataFrame) -> pd.DataFrame:
    rows = []
    for _, r in rec.iterrows():
        for eye in ("OD", "OS"):
            grade = r[f"Preop_{eye}_Pterygium_Grade"]
            if not grade:
                continue
            ucva, bcva, near = (r[f"Preop_{eye}_UCVA_Distance"], r[f"Preop_{eye}_BCVA_Distance"],
                                r[f"Preop_{eye}_BCVA_Near"])
            months, src = complaint_months(r, eye)
            rows.append({
                "MRD_No": r["MRD_No"], "record_row": r["_raw_row"], "eye": eye,
                "grade_raw": grade,
                "age": parse_number(r["Age"]),
                "sex": SEX_MAP.get(r["Sex"].lower(), np.nan) if r["Sex"] else np.nan,
                "ucva_logmar": parse_snellen_logmar(ucva),
                "ucva_non_snellen": float(va_category(ucva) in {"CF", "HM", "other"}),
                "bcva_logmar": parse_snellen_logmar(bcva),
                "bcva_non_snellen": float(va_category(bcva) in {"CF", "HM", "other"}),
                "near_n": parse_near(near),
                "near_below_n36": float("less than" in near.lower()),
                "dsph": parse_number(r[f"Preop_{eye}_Refraction_DSph"]),
                "dcyl": parse_number(r[f"Preop_{eye}_Refraction_DCyl"]),
                "refraction_placeholder": float(r[f"Preop_{eye}_Refraction_DSph"] in PLACEHOLDERS
                                                or r[f"Preop_{eye}_Refraction_DCyl"] in PLACEHOLDERS),
                "lens_status": norm_lens(r[f"Preop_{eye}_Lens_Status"]),
                "complaint_months": months, "complaint_source": src,
            })
    eyes = pd.DataFrame(rows)
    feat_cols = [c for c in eyes.columns if c not in ("record_row",)]
    eyes["exact_duplicate_row"] = eyes.duplicated(subset=feat_cols, keep="first")
    return eyes


# ----------------------------------------------------------------------------------------------
# Checks
# ----------------------------------------------------------------------------------------------
def value_checks(rec: pd.DataFrame, eyes: pd.DataFrame) -> dict:
    chk = {}
    age = rec["Age"].map(parse_number)
    chk["age"] = {"min": age.min(), "max": age.max(), "impossible(<0 or >110)": int(((age < 0) | (age > 110)).sum())}
    for eye in ("OD", "OS"):
        s = rec[f"Preop_{eye}_Refraction_DSph"].map(parse_number)
        c = rec[f"Preop_{eye}_Refraction_DCyl"].map(parse_number)
        a = rec[f"Preop_{eye}_Refraction_Axis"].map(parse_number)
        k = pd.concat([rec[f"Preop_{eye}_Keratometry_K1"].map(parse_number), rec[f"Preop_{eye}_Keratometry_K2"].map(parse_number)])
        chk[f"{eye}_refraction"] = {
            "dsph_range": [s.min(), s.max()], "dsph_|>|8D": int((s.abs() > 8).sum()),
            "dcyl_range": [c.min(), c.max()], "dcyl_positive": int((c > 0).sum()),
            "axis_outside_0_180": int(((a < 0) | (a > 180)).sum()),
            "k_outside_35_55": int(((k < 35) | (k > 55)).sum()),
        }
        for kind in ("UCVA_Distance", "BCVA_Distance"):
            chk[f"{eye}_{kind}_categories"] = rec[f"Preop_{eye}_{kind}"].map(va_category).value_counts().to_dict()
    sd = pd.to_datetime(rec["Surgery_Date"], format="%d-%m-%Y", errors="coerce")
    f1 = pd.to_datetime(rec["FollowUp1_Date"], format="%d-%m-%Y", errors="coerce")
    f2 = pd.to_datetime(rec["FollowUp2_Date"], format="%d-%m-%Y", errors="coerce")
    chk["dates"] = {
        "surgery_unparseable_nonempty": int((sd.isna() & (rec["Surgery_Date"] != "")).sum()),
        "surgery_year_range": [int(sd.dt.year.min()), int(sd.dt.year.max())],
        "fu1_before_surgery": int((f1 < sd).sum()), "fu2_before_fu1": int((f2 < f1).sum()),
    }
    chk["lens_unmapped"] = sorted({v for v in eyes["lens_status"].dropna() if str(v).startswith("UNMAPPED")})
    place_like = rec[[c for c in rec.columns if c.endswith("_Complaint_Symptom")]].stack()
    areas = set(rec["Area"].str.lower()) - {""}
    chk["complaint_cells_equal_to_an_Area_value"] = int(place_like.str.lower().isin(areas).sum())
    return chk


def main():
    body = load_raw_records()
    has_mrd = body["MRD_No"] != ""
    nonempty = body.drop(columns="_raw_row").ne("").any(axis=1)
    rec = body[has_mrd].copy()

    roles = assign_roles([c for c in body.columns if c != "_raw_row"])
    miss = (rec[roles.variable] == "").mean().mul(100).round(1)
    roles["missing_pct_records"] = roles.variable.map(miss)

    eyes = build_eye_table(rec)
    checks = value_checks(rec, eyes)

    mrd_counts = rec["MRD_No"].value_counts()
    key_counts = eyes.groupby(["MRD_No", "eye"]).size()
    summary = {
        "input_sha256": sha256_file(HOSPITAL_CSV),
        "raw_body_rows": int(len(body)), "nonempty_rows": int(nonempty.sum()),
        "records_with_mrd": int(len(rec)), "rows_without_mrd_nonempty": int((nonempty & ~has_mrd).sum()),
        "unique_mrd": int(rec["MRD_No"].nunique()), "mrd_repeated": int((mrd_counts > 1).sum()),
        "graded_eye_rows": int(len(eyes)), "unique_mrd_eye": int(len(key_counts)),
        "repeated_mrd_eye_keys": int((key_counts > 1).sum()),
        "rows_in_repeated_keys": int(key_counts[key_counts > 1].sum()),
        "exact_duplicate_eye_rows": int(eyes["exact_duplicate_row"].sum()),
        "patients_with_graded_eye": int(eyes["MRD_No"].nunique()),
        "eyes_by_laterality": eyes["eye"].value_counts().to_dict(),
        "grade_raw_counts": eyes["grade_raw"].value_counts().to_dict(),
        "records_with_surgery_date": int((rec["Surgery_Date"] != "").sum()),
        "records_with_surgery_type": int((rec["Surgery_Type"] != "").sum()),
        "records_stating_operated_eye": int(rec["Surgery_Type"].str.contains(r"\((?:od|os)\)", case=False).sum()),
        "role_counts": roles.role.value_counts().to_dict(),
        "eye_feature_missing_pct": eyes.drop(columns=["MRD_No", "record_row", "eye", "grade_raw", "exact_duplicate_row"])
                                       .isna().mean().mul(100).round(1).to_dict(),
        "complaint_source_counts": eyes["complaint_source"].value_counts().to_dict(),
        "lens_status_counts": eyes["lens_status"].value_counts(dropna=False).to_dict(),
        "checks": checks,
    }
    OUT_DIR.mkdir(parents=True, exist_ok=True)
    eyes.to_parquet(OUT_DIR / "eyes_preop.parquet", index=False)          # git-ignored (MRD)
    write_json(RESULTS / "hospital_modeling_audit_summary.json", summary)  # aggregates only
    roles.to_csv(RESULTS / "hospital_variable_roles.csv", index=False)
    write_dictionary(roles, eyes, summary)
    print({k: summary[k] for k in list(summary)[:17]})
    print("checks:", checks)


def write_dictionary(roles: pd.DataFrame, eyes: pd.DataFrame, s: dict):
    lines = [
        "# Modeling Data Dictionary — HVD Hospital Dataset",
        "",
        "**Generated by** `research/modeling/data_audit/hospital_modeling_audit.py` from the canonical raw CSV",
        f"(SHA-256 `{s['input_sha256'][:16]}…`). Do not edit by hand; re-run the script.",
        "",
        "- Meanings are header-level only; anything beyond that is marked [CONFIRM] (see `DATA_DICTIONARY.md`).",
        f"- Missing % = empty cells over the {s['records_with_mrd']} raw records with an MRD.",
        "- **Role** values: `identifier`, `candidate_feature`, `target_candidate`, `post_treatment`, `leakage` "
        "(post-operative, must never predict a pre-operative target), `administrative`, `unusable`.",
        "- **Rule:** no post-operative or follow-up variable is used to predict a pre-operative target.",
        "",
        "## 1. Raw variables",
        "",
        "| Variable | Type | Meaning | Missing % | Feature Candidate? | Leakage Risk | Role | Notes |",
        "|---|---|---|---:|---|---|---|---|",
    ]
    for _, r in roles.iterrows():
        lines.append(f"| `{r.variable}` | {r.type} | {r.meaning} | {r.missing_pct_records} | {r.feature} | {r.leakage} | {r.role} | {r.notes} |")
    miss = s["eye_feature_missing_pct"]
    derived = [
        ("age", "float", "Age (years)", "Parsed number"),
        ("sex", "F/M", "Sex", "Spelling normalised"),
        ("ucva_logmar", "float", "Pre-op UCVA, logMAR = log10(denominator/numerator)", "Snellen only; CF/HM -> NaN"),
        ("ucva_non_snellen", "0/1", "UCVA recorded as CF/HM/other (not Snellen)", "Flag; no logMAR value assigned"),
        ("bcva_logmar", "float", "Pre-op BCVA, logMAR", "As UCVA"),
        ("bcva_non_snellen", "0/1", "BCVA recorded as CF/HM/other", "Flag"),
        ("near_n", "float (ordinal)", "Near VA N number (N6…N36)", "Ordinal print size, not an interval scale"),
        ("near_below_n36", "0/1", "Near VA recorded as 'less than N36'", "Flag"),
        ("dsph", "float", "Pre-op sphere (D)", "`--` -> NaN"),
        ("dcyl", "float", "Pre-op cylinder (D)", "`--` -> NaN; sign convention [CONFIRM]"),
        ("refraction_placeholder", "0/1", "Sphere or cylinder recorded as a dash placeholder", "Flag (meaning unconfirmed)"),
        ("lens_status", "categorical", "Lens status (spelling-normalised)", "clear and normal kept separate"),
        ("complaint_months", "float", "Complaint duration in months (eye-specific, else OU)", "Explicit unit map"),
    ]
    lines += [
        "",
        f"## 2. Derived eye-level pre-operative features ({s['graded_eye_rows']} graded eye rows)",
        "",
        "Built only from pre-operative columns. Target = `grade_raw` (the recorded text, unmodified).",
        "",
        "| Variable | Type | Meaning | Missing % (eye rows) | Feature Candidate? | Leakage Risk | Notes |",
        "|---|---|---|---:|---|---|---|",
    ]
    for name, t, meaning, notes in derived:
        lines.append(f"| `{name}` | {t} | {meaning} | {miss.get(name, 0)} | Yes | Low | {notes} |")
    lines += [
        f"| `grade_raw` | text | Recorded pterygium grade for that eye | 0 | No — target | Target | {s['grade_raw_counts']} |",
        "| `MRD_No` | identifier | Record number | 0 | No | Identifier | CV grouping key only |",
        "| `eye` | OD/OS | Laterality | 0 | No (excluded) | Low | Excluded to avoid an eye-identifier feature |",
        "",
        "## 3. Excluded from all pre-operative models",
        "",
        "- **Identifiers:** `MRD_No`, `Area`.",
        "- **Post-treatment:** `Surgery_Date`, `Surgery_Type` (treatment received).",
        "- **Leakage:** all `FollowUp1_*` / `FollowUp2_*` variables.",
        "- **Same-exam lesion descriptor:** `Preop_*_Pterygium_Type`. Excluded from the primary feature set: "
        ">94% Nasal, and the vocabulary is undefined.",
        "- **Too sparse / free text:** keratometry, recurrence, history, complaint symptom text, cylinder axis, empty columns.",
        "",
        "## 4. Value checks",
        "",
        "```",
        *[f"{k}: {v}" for k, v in s["checks"].items()],
        "```",
    ]
    (REPORTS / "MODELING_DATA_DICTIONARY.md").write_text("\n".join(lines) + "\n")


if __name__ == "__main__":
    main()
