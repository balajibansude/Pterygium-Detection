"""Status-only information about the surgical outcome endpoints, for the research demo.

This module never loads a surgical model, never calls predict(), accepts no patient input, and never returns a
probability, score or prediction. Its only outputs are the approval state of each endpoint and the reasons why no
prediction is available. There is no code path that returns "available", so the demo stays fail-closed even if
the configuration is later edited.
"""
import sys
from pathlib import Path

import yaml

ROOT = Path(__file__).resolve().parents[2]
CONFIG = ROOT / "research" / "surgical_outcome" / "config.yaml"
ENDPOINTS = (
    ("surgical_success", "Surgical success (candidate definition; name not approved)"),
    ("recurrence", "Postoperative recurrence (candidate definition)"),
)
DISCLAIMER = ("Research demonstration only. Surgical success and postoperative recurrence predictions are disabled. "
              "Neither endpoint has been approved by clinicians, and no validated surgical outcome data exist. "
              "Nothing on this page is a prediction or a probability.")


def _read_config(path: Path):
    try:
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    except (OSError, yaml.YAMLError):
        return None


def _artifact_reason() -> str:
    """The research package's own artifact check. It reads a manifest; it never loads weights or predicts."""
    try:
        if str(ROOT) not in sys.path:
            sys.path.insert(0, str(ROOT))
        from research.surgical_outcome.predict import check_artifact
        ok, reason, _ = check_artifact()
        return "" if ok else f"No valid trained surgical model artifact: {reason}."
    except Exception:
        return "The surgical model artifact could not be checked; predictions stay disabled."


def endpoint_status(config_path: Path = CONFIG) -> dict:
    config = _read_config(config_path)
    if config is None:
        return {
            "status": "unavailable", "predictions_enabled": False, "endpoints": [],
            "reasons": ["The surgical outcome configuration could not be read; predictions stay disabled."],
            "disclaimer": DISCLAIMER,
        }

    endpoints_cfg = config.get("endpoints") or {}
    endpoints, reasons = [], []
    for key, label in ENDPOINTS:
        ep = endpoints_cfg.get(key) or {}
        approved = ep.get("approved") is True
        endpoints.append({"id": key, "label": label, "approved": approved})
        if approved:
            reasons.append(f"{label}: an approval is recorded in the configuration, but this demonstration does "
                           "not enable predictions.")
        else:
            reasons.append(f"{label}: no clinician-approved definition is recorded.")

    data = config.get("data") or {}
    label_file = data.get("label_file")
    if not label_file or not (ROOT / label_file).exists():
        reasons.append("No outcome label table is present.")
    else:
        reasons.append("An outcome label table is present, but this demonstration does not validate it, "
                       "so predictions stay disabled.")
    reasons.append("Uploaded photographs carry no patient identifier, so they cannot be linked to pre-operative "
                   "records or to surgical outcomes.")
    artifact = _artifact_reason()
    if artifact:
        reasons.append(artifact)

    return {"status": "unavailable", "predictions_enabled": False, "endpoints": endpoints,
            "reasons": reasons, "disclaimer": DISCLAIMER}
