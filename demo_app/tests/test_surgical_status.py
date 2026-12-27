"""Tests for the status-only surgical outcome endpoint. Synthetic configs only. Run from the repository root:

    PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest demo_app/tests -p no:cacheprovider -q
"""
import ast
import copy
import re
import sys
from pathlib import Path

import pytest
import yaml

HERE = Path(__file__).resolve().parent
BACKEND = HERE.parent / "backend"
sys.path.insert(0, str(BACKEND))

import surgical_status as ss  # noqa: E402

REAL_CONFIG = ss.CONFIG


def _walk(obj):
    if isinstance(obj, dict):
        for k, v in obj.items():
            yield k
            yield from _walk(v)
    elif isinstance(obj, list):
        for v in obj:
            yield from _walk(v)
    else:
        yield obj


def _load_real():
    return yaml.safe_load(REAL_CONFIG.read_text(encoding="utf-8"))


def test_current_configuration_is_unavailable_with_both_endpoints_not_approved():
    s = ss.endpoint_status()
    assert s["status"] == "unavailable"
    assert s["predictions_enabled"] is False
    assert [e["id"] for e in s["endpoints"]] == ["surgical_success", "recurrence"]
    assert all(e["approved"] is False for e in s["endpoints"])


def test_reasons_explain_why_no_prediction_is_shown():
    reasons = " ".join(ss.endpoint_status()["reasons"])
    assert "no clinician-approved definition is recorded" in reasons
    assert "No outcome label table is present." in reasons           # data/ is git-ignored and absent
    assert "Uploaded photographs carry no patient identifier" in reasons
    assert "No valid trained surgical model artifact" in reasons     # the research check reports the missing manifest


def test_recorded_approval_still_does_not_enable_predictions(tmp_path):
    cfg = _load_real()
    for ep in cfg["endpoints"].values():
        ep["approved"] = True
        ep["approved_by"] = "TEST-ONLY"
    path = tmp_path / "config.yaml"
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    s = ss.endpoint_status(path)
    assert s["status"] == "unavailable" and s["predictions_enabled"] is False
    assert all(e["approved"] is True for e in s["endpoints"])
    assert any("does not enable predictions" in r for r in s["reasons"])


def test_unreadable_configuration_fails_closed(tmp_path):
    s = ss.endpoint_status(tmp_path / "missing.yaml")
    assert s["status"] == "unavailable" and s["predictions_enabled"] is False
    assert s["endpoints"] == []
    assert "could not be read" in s["reasons"][0]


def test_malformed_configuration_fails_closed(tmp_path):
    path = tmp_path / "bad.yaml"
    path.write_text("endpoints: [unclosed", encoding="utf-8")
    assert ss.endpoint_status(path)["predictions_enabled"] is False


def test_a_non_true_approval_value_is_not_treated_as_approved(tmp_path):
    cfg = _load_real()
    cfg["endpoints"]["recurrence"]["approved"] = "yes"       # a string is not an approval
    path = tmp_path / "config.yaml"
    path.write_text(yaml.safe_dump(cfg), encoding="utf-8")
    eps = {e["id"]: e["approved"] for e in ss.endpoint_status(path)["endpoints"]}
    assert eps == {"surgical_success": False, "recurrence": False}


def test_response_contains_no_numbers_and_no_probability_or_score_fields():
    s = ss.endpoint_status()
    for item in _walk(s):
        if isinstance(item, bool) or item is None:
            continue
        assert not isinstance(item, (int, float)), f"numeric value in status response: {item!r}"
    keys = [k for k in _walk(s) if isinstance(k, str) and k.isidentifier()]
    assert not [k for k in keys if re.search(r"prob|score|risk|predicted", k, re.I)]


def test_module_never_calls_predict_or_imports_the_predict_function():
    tree = ast.parse((BACKEND / "surgical_status.py").read_text(encoding="utf-8"))
    for node in ast.walk(tree):
        if isinstance(node, ast.Call):
            func = node.func
            name = func.id if isinstance(func, ast.Name) else getattr(func, "attr", None)
            assert name != "predict", "surgical_status must not call predict()"
        if isinstance(node, ast.ImportFrom) and node.module and node.module.endswith("predict"):
            assert [a.name for a in node.names] == ["check_artifact"], "only the artifact check may be imported"


def test_module_does_not_load_torch_or_weights():
    src = (BACKEND / "surgical_status.py").read_text(encoding="utf-8")
    assert "import torch" not in src and "torch.load" not in src and "load_state_dict" not in src


def test_status_is_unavailable_even_if_the_artifact_check_reports_ok(monkeypatch):
    monkeypatch.setattr(ss, "_artifact_reason", lambda: "")
    s = ss.endpoint_status()
    assert s["status"] == "unavailable" and s["predictions_enabled"] is False
