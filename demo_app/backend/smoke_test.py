"""Functional smoke test for the research demo (demo_app/backend/server.py).

What it checks
  1. GET /api/info: the headline numbers match the saved result CSVs and the frozen threshold.
  2. POST /api/analyze for five unlabelled test images in "Eye Images for testing/": response
     structure, probability, classification, quality notes and Grad-CAM output.
  3. Error handling: empty body, non-image bytes, unknown path.

What it does NOT do
  - It computes no performance metric. The five images have no labels and are not used for
    any AUC, sensitivity or specificity.
  - A pass is NOT clinical validation. It shows the software runs and returns well-formed output.
  - It writes nothing to disk, and it changes no weights, datasets, results or protocol files.
    The server it starts also writes nothing.

Run from the project root:
    .venv/bin/python demo_app/backend/smoke_test.py
Exit code: 0 if every check passed, 1 otherwise.
"""
import base64
import json
import re
import socket
import subprocess
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

import pandas as pd

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent.parent
RESULTS = ROOT / "research" / "results"
FROZEN = ROOT / "artifacts" / "image" / "PROTOCOL_FROZEN.json"
IMAGE_DIR = ROOT / "Eye Images for testing"
SMOKE_IMAGES = ["digvijay-eye-1.jpeg", "digvijay-eye-2.jpeg", "digvijay-eye-3.jpeg",
                "normaleye1.jpeg", "normal-eye2.jpeg"]
ENSEMBLE_SIZE = 5
STARTUP_TIMEOUT_S = 300
REQUEST_TIMEOUT_S = 300
PNG_SIGNATURE = b"\x89PNG\r\n\x1a\n"

results = []        # (section, name, passed, detail)
image_rows = []     # one summary line per image


def check(section, name, ok, detail=""):
    results.append((section, name, bool(ok), detail))
    return bool(ok)


def free_port():
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def http(method, url, body=None, headers=None):
    req = urllib.request.Request(url, data=body, method=method, headers=headers or {})
    try:
        with urllib.request.urlopen(req, timeout=REQUEST_TIMEOUT_S) as r:
            return r.status, r.read()
    except urllib.error.HTTPError as e:
        return e.code, e.read()


def as_json(raw):
    try:
        return json.loads(raw)
    except (ValueError, TypeError):
        return None


def wait_ready(base, proc):
    deadline = time.time() + STARTUP_TIMEOUT_S
    while time.time() < deadline:
        if proc.poll() is not None:
            _, err = proc.communicate()
            raise RuntimeError(f"server exited during startup: {err.decode(errors='replace')[-800:]}")
        try:
            status, body = http("GET", f"{base}/api/info")
            if status == 200:
                return as_json(body)
        except (urllib.error.URLError, ConnectionError, OSError):
            pass
        time.sleep(2)
    raise RuntimeError(f"server not ready after {STARTUP_TIMEOUT_S} s")


# --- Section 1: /api/info against the saved result files -------------------------------------

def expected_from_files():
    comp = pd.read_csv(RESULTS / "image_final_comparison.csv")
    seed = pd.read_csv(RESULTS / "image_seed_stability.csv")
    frozen = json.loads(FROZEN.read_text())

    def pick(model, prefix):
        rows = comp[(comp.model == model) & comp.eval_set.str.startswith(prefix)]
        if len(rows) != 1:
            raise RuntimeError(f"expected 1 row for {model}/{prefix}, found {len(rows)}")
        return rows.iloc[0]

    seed_row = seed[(seed.model == "convnext_tiny") & (seed.seed == "mean_sd_over_3_seeds")]
    if len(seed_row) != 1:
        raise RuntimeError("seed-stability summary row not found")
    return {
        "convnext_tiny_dev_oof": pick("convnext_tiny", "dev"),
        "convnext_tiny_locked_test": pick("convnext_tiny", "locked"),
        "densenet121_locked_test": pick("densenet121", "locked"),
        "seed": seed_row.iloc[0],
        "threshold": frozen["thresholds_from_dev_oof"]["convnext_tiny"],
    }


def compare_info(info):
    exp = expected_from_files()
    research = info.get("research", {})

    def block(label, got, row):
        fields = {
            "roc_auc": row.roc_auc, "roc_auc_ci95": row.roc_auc_ci95,
            "sensitivity": row.sensitivity_recall, "sensitivity_ci95": row.sensitivity_recall_ci95,
            "specificity": row.specificity, "specificity_ci95": row.specificity_ci95,
            "n": int(row.tp + row.fn + row.tn + row.fp),
        }
        for key, want in fields.items():
            have = (got or {}).get(key)
            if isinstance(want, str):
                ok = have == want
            else:
                ok = have is not None and abs(float(have) - float(want)) <= 1e-9
            check("info-vs-csv", f"{label}.{key}", ok, f"endpoint={have!r} csv={want!r}")

    block("convnext_tiny_dev_oof", research.get("convnext_tiny_dev_oof"), exp["convnext_tiny_dev_oof"])
    block("convnext_tiny_locked_test", research.get("convnext_tiny_locked_test"), exp["convnext_tiny_locked_test"])
    block("densenet121_locked_test", research.get("densenet121_locked_test"), exp["densenet121_locked_test"])

    seed = research.get("seed_stability", {})
    s = exp["seed"]
    for key, want in {"auc_mean": s.dev_oof_auc_mean, "auc_sd": s.dev_oof_auc_std,
                      "auc_min": s.dev_oof_auc_min, "auc_max": s.dev_oof_auc_max}.items():
        have = seed.get(key)
        check("info-vs-csv", f"seed_stability.{key}",
              have is not None and abs(float(have) - float(want)) <= 1e-9,
              f"endpoint={have!r} csv={want!r}")
    check("info-vs-csv", "seed_stability.n_seeds", seed.get("n_seeds") == 3, seed.get("n_seeds"))

    thr = info.get("model", {}).get("threshold")
    check("info-vs-csv", "threshold equals frozen protocol value",
          thr is not None and abs(float(thr) - exp["threshold"]) <= 1e-9,
          f"endpoint={thr!r} frozen={exp['threshold']!r}")
    check("info-vs-csv", "model id is convnext_tiny",
          info.get("model", {}).get("id") == "convnext_tiny", info.get("model", {}).get("id"))


# --- Section 2: /api/analyze on the five unlabelled images -----------------------------------

def decode_png_uri(uri):
    prefix = "data:image/png;base64,"
    if not isinstance(uri, str) or not uri.startswith(prefix):
        return False
    try:
        return base64.b64decode(uri[len(prefix):], validate=True).startswith(PNG_SIGNATURE)
    except ValueError:
        return False


def analyse_image(base, path, threshold):
    name = path.name
    status, body = http("POST", f"{base}/api/analyze", path.read_bytes(),
                        {"Content-Type": "application/octet-stream"})
    data = as_json(body)
    if status != 200 or data is None:
        detail = (data or {}).get("detail", body[:200]) if isinstance(data, dict) else body[:200]
        check("analyze", f"{name}: HTTP 200", False, f"HTTP {status}: {detail}")
        image_rows.append((name, f"HTTP {status}", "-", "-", "-", "REQUEST FAILED"))
        return

    check("analyze", f"{name}: HTTP 200", True)
    check("analyze", f"{name}: image_id is 12 hex characters",
          bool(re.fullmatch(r"[0-9a-f]{12}", data.get("image_id", ""))), data.get("image_id"))

    q = data.get("quality") or {}
    checks = q.get("checks") or []
    qok = q.get("status") in {"pass", "warning", "fail"} and len(checks) > 0
    check("analyze", f"{name}: quality notes present", qok,
          f"status={q.get('status')}, n_checks={len(checks)}")
    stage_names = [s.get("name") for s in data.get("stages", [])]

    if q.get("status") == "fail":
        # The quality gate is designed behaviour: no prediction is returned for a failed image.
        check("analyze", f"{name}: quality gate returns no prediction", data.get("result") is None)
        image_rows.append((name, "HTTP 200", "fail", "-", "-", "NOT SCORED (quality gate)"))
        return

    res = data.get("result") or {}
    p = res.get("probability_pterygium")
    check("analyze", f"{name}: probability is in [0, 1]",
          isinstance(p, (int, float)) and 0.0 <= p <= 1.0, p)

    folds = res.get("fold_probabilities") or []
    check("analyze", f"{name}: {ENSEMBLE_SIZE} fold probabilities in [0, 1]",
          len(folds) == ENSEMBLE_SIZE and all(0.0 <= f <= 1.0 for f in folds), folds)
    if folds and isinstance(p, (int, float)):
        check("analyze", f"{name}: probability equals mean of fold probabilities",
              abs(sum(folds) / len(folds) - p) <= 1e-6, f"mean={sum(folds)/len(folds):.6f} p={p:.6f}")

    thr = res.get("threshold")
    check("analyze", f"{name}: threshold equals reported threshold",
          thr is not None and abs(float(thr) - threshold) <= 1e-9, thr)

    cls = res.get("predicted_class")
    expected_cls = "Pterygium" if isinstance(p, (int, float)) and p >= threshold else "No Pterygium"
    check("analyze", f"{name}: classification matches probability vs threshold",
          cls == expected_cls, f"class={cls} expected={expected_cls}")

    expl = data.get("explainability") or {}
    check("analyze", f"{name}: Grad-CAM overlay is a valid PNG data URI",
          decode_png_uri(expl.get("overlay_png")))
    check("analyze", f"{name}: model-input image is a valid PNG data URI",
          decode_png_uri(expl.get("model_input_png")))
    check("analyze", f"{name}: stages include detection and explainability",
          "Deep learning detection" in stage_names and "Explainability" in stage_names, stage_names)

    image_rows.append((name, "HTTP 200", q.get("status"), f"{p:.4f}" if isinstance(p, float) else p,
                       cls, "SCORED"))


def check_error_handling(base):
    status, _ = http("POST", f"{base}/api/analyze", b"", {"Content-Type": "application/octet-stream"})
    check("errors", "empty body returns 400", status == 400, f"HTTP {status}")
    status, _ = http("POST", f"{base}/api/analyze", b"this is not an image",
                     {"Content-Type": "application/octet-stream"})
    check("errors", "non-image bytes return 415", status == 415, f"HTTP {status}")
    status, _ = http("GET", f"{base}/api/does-not-exist")
    check("errors", "unknown API path returns 404", status == 404, f"HTTP {status}")


def check_surgical_status(base):
    """Status-only endpoint: must stay unavailable with no probabilities, scores or numbers."""
    status, raw = http("GET", f"{base}/api/surgical-status")
    body = as_json(raw)
    check("surgical", "GET /api/surgical-status returns HTTP 200 JSON", status == 200 and isinstance(body, dict),
          f"HTTP {status}")
    if not isinstance(body, dict):
        return
    check("surgical", "status is unavailable", body.get("status") == "unavailable")
    check("surgical", "predictions_enabled is false", body.get("predictions_enabled") is False)
    eps = body.get("endpoints", [])
    check("surgical", "both endpoints listed and NOT approved",
          [e.get("id") for e in eps] == ["surgical_success", "recurrence"] and all(e.get("approved") is False for e in eps))
    check("surgical", "reasons are given", isinstance(body.get("reasons"), list) and len(body["reasons"]) >= 3)
    numbers = []
    keys = []

    def walk(o):
        if isinstance(o, dict):
            for k, v in o.items():
                keys.append(k)
                walk(v)
        elif isinstance(o, list):
            for v in o:
                walk(v)
        elif isinstance(o, (int, float)) and not isinstance(o, bool):
            numbers.append(o)

    walk(body)
    check("surgical", "response contains no numeric values (no probabilities or scores)", not numbers,
          f"{len(numbers)} numeric value(s)")
    check("surgical", "response has no probability, score or risk fields",
          not [k for k in keys if any(w in str(k).lower() for w in ("prob", "score", "risk"))])


# --- Main -------------------------------------------------------------------------------------

def main():
    port = free_port()
    base = f"http://127.0.0.1:{port}"
    proc = subprocess.Popen([sys.executable, str(HERE / "server.py"), "--port", str(port)],
                            cwd=str(ROOT), stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        info = wait_ready(base, proc)
        check("info", "GET /api/info returns JSON", isinstance(info, dict))
        compare_info(info)

        threshold = info["model"]["threshold"]
        for fname in SMOKE_IMAGES:
            path = IMAGE_DIR / fname
            if not path.is_file():
                check("analyze", f"{fname}: file present", False, str(path))
                image_rows.append((fname, "-", "-", "-", "-", "MISSING FILE"))
                continue
            analyse_image(base, path, threshold)
        check_error_handling(base)
        check_surgical_status(base)
    except Exception as e:  # report, do not hide
        check("runner", "smoke test completed without runner error", False, f"{type(e).__name__}: {e}")
    finally:
        proc.terminate()
        try:
            proc.wait(timeout=15)
        except subprocess.TimeoutExpired:
            proc.kill()

    print("=== Demo smoke test (functional only; not clinical validation) ===")
    print(f"Server: {base} (started locally, stopped at exit)")
    print("\nImage results (unlabelled; not used for any performance metric):")
    print(f"  {'image':<22}{'HTTP':<10}{'quality':<10}{'P(Pterygium)':<14}{'class':<16}outcome")
    for name, http_s, q, p, cls, outcome in image_rows:
        print(f"  {name:<22}{http_s:<10}{str(q):<10}{str(p):<14}{str(cls):<16}{outcome}")

    print("\nChecks:")
    failed = [r for r in results if not r[2]]
    for section, name, ok, detail in results:
        suffix = f"  -> {detail}" if (not ok and detail != "") else ""
        print(f"  [{'PASS' if ok else 'FAIL'}] {section:<13} {name}{suffix}")

    scored = sum(1 for r in image_rows if r[5] == "SCORED")
    gated = sum(1 for r in image_rows if r[5].startswith("NOT SCORED"))
    print(f"\nSummary: {len(results) - len(failed)}/{len(results)} checks passed; "
          f"{scored} image(s) scored, {gated} gated by quality check, "
          f"{len(image_rows) - scored - gated} failed or missing.")
    if failed:
        print("RESULT: FAILED")
        return 1
    print("RESULT: PASSED (software check only; this is not clinical validation)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
