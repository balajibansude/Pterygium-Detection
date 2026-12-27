"""Research-demonstration server: one upload -> quality check -> frozen ConvNeXt-Tiny -> Grad-CAM -> report data.

Standard library only (http.server), so it runs in the research venv with no extra packages.
  GET  /                 frontend (demo_app/frontend/index.html; other files under /static/)
  GET  /api/info         model, protocol and headline research numbers
  GET  /api/surgical-status  approval state and reasons only; surgical predictions are disabled (no probabilities)
  POST /api/analyze      raw image bytes as the request body (no file name is sent)

Privacy: uploads are processed in memory only. Nothing is written to disk, and request logging is off.
The image ID is the first 12 hex characters of the upload's SHA-256, the same convention as the research manifests.
Research numbers shown by the UI are read from the verified result files at startup, never typed in by hand.

Run:  .venv/bin/python demo_app/backend/server.py [--port 8000]   (binds 127.0.0.1 only)
"""
import argparse
import base64
import hashlib
import io
import json
import mimetypes
import sys
import time
from datetime import datetime, timezone
from pathlib import Path

import matplotlib
import numpy as np
import pandas as pd
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from PIL import Image, UnidentifiedImageError

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import quality  # noqa: E402
import surgical_status  # noqa: E402  (status only: no model, no predict(), no patient input)
from inference import ROOT, FrozenConvNeXt, MODEL_NAME  # noqa: E402

FRONTEND = HERE.parent / "frontend"
RESULTS = ROOT / "research" / "results"
MAX_BYTES = 20 * 1024 * 1024
FORMATS = {"JPEG", "PNG", "WEBP", "BMP"}
BORDERLINE_MARGIN = 0.10        # display convention only: |p - threshold| < 0.10 is shown as "close to threshold"
CAM_ALPHA = 0.45                # same overlay opacity as the research Grad-CAM panels
DISPLAY_SIZE = 448

MODEL = FrozenConvNeXt()


def research_summary() -> dict:
    """Headline numbers from the tracked, verified result files."""
    comp = pd.read_csv(RESULTS / "image_final_comparison.csv")
    seed = pd.read_csv(RESULTS / "image_seed_stability.csv")
    tab = pd.read_csv(RESULTS / "tabular_model_comparison.csv")

    def row(model, prefix):
        r = comp[(comp.model == model) & comp.eval_set.str.startswith(prefix)].iloc[0]
        return {"roc_auc": r.roc_auc, "roc_auc_ci95": r.roc_auc_ci95, "sensitivity": r.sensitivity_recall,
                "sensitivity_ci95": r.sensitivity_recall_ci95, "specificity": r.specificity,
                "specificity_ci95": r.specificity_ci95, "n": int(r.tp + r.fn + r.tn + r.fp)}

    s = seed[(seed.model == MODEL_NAME) & (seed.seed == "mean_sd_over_3_seeds")].iloc[0]
    strict = tab[tab.label_set == "strict"].set_index("model")
    tab_rows = {m: {"macro_f1_mean": strict.loc[m, "macro_f1_mean"], "macro_f1_sd": strict.loc[m, "macro_f1_sd"],
                    "qwk_mean": strict.loc[m, "qwk_mean"], "accuracy_mean": strict.loc[m, "accuracy_mean"]}
                for m in ["majority_baseline", "ordinal_logistic_proportional_odds", "random_forest", "lightgbm"]}
    return {"convnext_tiny_dev_oof": row(MODEL_NAME, "dev"), "convnext_tiny_locked_test": row(MODEL_NAME, "locked"),
            "densenet121_locked_test": row("densenet121", "locked"),
            "seed_stability": {"auc_mean": s.dev_oof_auc_mean, "auc_sd": s.dev_oof_auc_std,
                               "auc_min": s.dev_oof_auc_min, "auc_max": s.dev_oof_auc_max, "n_seeds": 3},
            "tabular_strict": {"n_eyes": int(strict.iloc[0].n_eyes), "n_patients": int(strict.iloc[0].n_patients),
                               "models": tab_rows}}


INFO = {
    "model": {"name": "ConvNeXt-Tiny", "id": MODEL_NAME, "init": f"torchvision {MODEL.weights} (ImageNet)",
              "ensemble": f"mean P(Pterygium) of {MODEL.n_folds} fold checkpoints",
              "threshold": MODEL.threshold, "threshold_rule": "Youden J on development out-of-fold predictions",
              "protocol_frozen_utc": MODEL.protocol["frozen_utc"], "selection_rule": MODEL.protocol["selection_rule"],
              "checkpoint_sha256_prefix": MODEL.checkpoint_sha256},
    "preprocessing": ["Decode and convert to RGB", "Resize to 256×256 (bicubic)", "Resize to 224×224 (antialiased)",
                      "Scale to [0, 1] and apply ImageNet normalisation (mean 0.485/0.456/0.406, std 0.229/0.224/0.225)"],
    "research": research_summary(),
    "limits": {"max_upload_mb": MAX_BYTES // (1024 * 1024), "formats": sorted(FORMATS)},
}


def png_data_uri(rgb: np.ndarray) -> str:
    im = Image.fromarray(rgb).resize((DISPLAY_SIZE, DISPLAY_SIZE), Image.BICUBIC)
    buf = io.BytesIO()
    im.save(buf, format="PNG")
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode()


def overlay(img224: np.ndarray, cam: np.ndarray) -> np.ndarray:
    heat = matplotlib.colormaps["jet"](np.clip(cam, 0, 1))[..., :3]
    blend = (1 - CAM_ALPHA) * img224 / 255.0 + CAM_ALPHA * heat
    return (blend.clip(0, 1) * 255).astype(np.uint8)


class HTTPError(Exception):
    def __init__(self, status: int, detail: str):
        super().__init__(detail)
        self.status, self.detail = status, detail


def analyze(raw: bytes) -> dict:
    analysed_at = datetime.now(timezone.utc).isoformat(timespec="seconds")
    if len(raw) > MAX_BYTES:
        raise HTTPError(413, f"File larger than {MAX_BYTES // (1024 * 1024)} MB.")
    if not raw:
        raise HTTPError(400, "Empty file.")
    image_id = hashlib.sha256(raw).hexdigest()[:12]
    stages = []

    t = time.perf_counter()
    try:
        with Image.open(io.BytesIO(raw)) as im:
            im.load()
            fmt = im.format
            if fmt not in FORMATS:
                raise HTTPError(415, f"Unsupported format {fmt}. Supported: {', '.join(sorted(FORMATS))}.")
            q = quality.check(im, fmt)
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError) as e:
        raise HTTPError(415, f"The file could not be decoded as an image ({type(e).__name__}).")
    stages.append({"name": "Image quality", "status": q["status"], "ms": round((time.perf_counter() - t) * 1000)})
    base = {"image_id": image_id, "analysed_at_utc": analysed_at, "quality": q, "model": INFO["model"]}
    if q["status"] == "fail":
        return {**base, "stages": stages, "result": None}

    t = time.perf_counter()
    u8, x = MODEL.preprocess(raw)
    stages.append({"name": "Preprocessing", "status": "done", "ms": round((time.perf_counter() - t) * 1000)})

    t = time.perf_counter()
    with MODEL.lock:
        folds = MODEL.fold_probabilities(x)
    prob = float(folds.mean())
    stages.append({"name": "Deep learning detection", "status": "done", "ms": round((time.perf_counter() - t) * 1000)})

    t = time.perf_counter()
    with MODEL.lock:
        cam = MODEL.gradcam(x)
    img224 = MODEL.transform_view(u8)
    stages.append({"name": "Explainability", "status": "done", "ms": round((time.perf_counter() - t) * 1000)})

    positive = prob >= MODEL.threshold
    return {**base, "stages": stages,
            "result": {"predicted_class": "Pterygium" if positive else "No Pterygium",
                       "headline": "Pterygium Detected" if positive else "No Pterygium Detected",
                       "probability_pterygium": prob, "threshold": MODEL.threshold,
                       "margin_from_threshold": prob - MODEL.threshold,
                       "close_to_threshold": abs(prob - MODEL.threshold) < BORDERLINE_MARGIN,
                       "fold_probabilities": folds.tolist()},
            "explainability": {"method": "Grad-CAM (Pterygium logit, last feature stage, mean of 5 fold models)",
                               "model_input_png": png_data_uri(img224),
                               "overlay_png": png_data_uri(overlay(img224, cam))}}


class Handler(BaseHTTPRequestHandler):
    server_version = "PterygiumDemo"

    def log_message(self, *args):          # no request logging
        pass

    def send_json(self, status: int, obj: dict):
        body = json.dumps(obj).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_GET(self):
        path = self.path.split("?", 1)[0]
        if path == "/api/info":
            return self.send_json(200, INFO)
        if path == "/api/surgical-status":
            return self.send_json(200, surgical_status.endpoint_status())
        rel = "index.html" if path == "/" else path.removeprefix("/static/") if path.startswith("/static/") else None
        target = (FRONTEND / rel).resolve() if rel else None
        if target is None or FRONTEND.resolve() not in target.parents or not target.is_file():
            return self.send_json(404, {"detail": "Not found"})
        body = target.read_bytes()
        self.send_response(200)
        self.send_header("Content-Type", mimetypes.guess_type(target.name)[0] or "application/octet-stream")
        self.send_header("Content-Length", str(len(body)))
        self.send_header("Cache-Control", "no-store")
        self.end_headers()
        self.wfile.write(body)

    def do_POST(self):
        if self.path != "/api/analyze":
            return self.send_json(404, {"detail": "Not found"})
        length = int(self.headers.get("Content-Length") or 0)
        if length > MAX_BYTES:
            return self.send_json(413, {"detail": f"File larger than {MAX_BYTES // (1024 * 1024)} MB."})
        try:
            self.send_json(200, analyze(self.rfile.read(length)))
        except HTTPError as e:
            self.send_json(e.status, {"detail": e.detail})
        except Exception as e:                # report, never echo image content
            self.send_json(500, {"detail": f"Analysis failed ({type(e).__name__})."})


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--port", type=int, default=8000)
    port = ap.parse_args().port
    print(f"Serving the research demo on http://127.0.0.1:{port}  (Ctrl+C to stop)", flush=True)
    ThreadingHTTPServer(("127.0.0.1", port), Handler).serve_forever()
