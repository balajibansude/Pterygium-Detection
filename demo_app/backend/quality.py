"""Heuristic image-quality checks for the demo app.

These are NOT a validated gradeability model and cannot tell whether the photo shows an eye.
Each metric reproduces the dataset audit's definition (research/data_analysis/br_prep_analysis.py),
computed on a 640x640 RGB copy because every BR training image is 640x640. It is then compared with
the distribution over the DEV images (`quality_reference.json`, built by build_quality_reference.py).
The checks never change the image that is passed to the model.
"""
import json
from pathlib import Path

import numpy as np
from PIL import Image

REFERENCE_PATH = Path(__file__).with_name("quality_reference.json")
AUDIT_SIZE = 640
MIN_SIDE_ERROR = 64            # below this the image is rejected
EXIF_ORIENTATION = 0x0112


def laplacian_var(gray: np.ndarray) -> float:
    """Variance of the 4-neighbour Laplacian, reflect-101 border (= cv2.Laplacian ksize=1 used in the audit)."""
    p = np.pad(gray, 1, mode="reflect")
    lap = p[:-2, 1:-1] + p[2:, 1:-1] + p[1:-1, :-2] + p[1:-1, 2:] - 4 * p[1:-1, 1:-1]
    return float(lap.var())


def audit_metrics(rgb: Image.Image) -> dict:
    """Blur, brightness and contrast exactly as in the audit, on a 640x640 copy."""
    im = rgb if rgb.size == (AUDIT_SIZE, AUDIT_SIZE) else rgb.resize((AUDIT_SIZE, AUDIT_SIZE), Image.BICUBIC)
    gray = np.asarray(im.convert("L"), dtype=np.float64)
    return {"blur_laplacian_var": laplacian_var(gray), "brightness": float(gray.mean()),
            "contrast_rms": float(gray.std())}


def check(im: Image.Image, fmt: str | None) -> dict:
    """Return {'status': pass|warning|fail, 'checks': [...], 'metrics': {...}} for an opened PIL image."""
    checks = []

    def add(name, ok, detail, severity="warning"):
        checks.append({"name": name, "result": "pass" if ok else severity, "detail": detail})

    w, h = im.size
    add("Decodable image", True, f"{fmt or 'unknown'} format, {w}×{h} px, mode {im.mode}")
    if min(w, h) < MIN_SIDE_ERROR:
        add("Resolution", False, f"Shortest side {min(w, h)} px is below {MIN_SIDE_ERROR} px; image rejected.", "fail")
        return {"status": "fail", "checks": checks, "metrics": {}}
    add("Resolution", min(w, h) >= 224,
        f"Shortest side {min(w, h)} px" + ("" if min(w, h) >= 224 else " (< 224 px; it will be upsampled)"))
    aspect = w / h
    add("Aspect ratio", 0.75 <= aspect <= 1.34,
        f"{aspect:.2f}. Training images were square (stretch-resized), and this image is stretched the same way"
        + ("" if 0.75 <= aspect <= 1.34 else "; strong stretching may distort the eye"))
    orientation = im.getexif().get(EXIF_ORIENTATION, 1)
    add("Orientation", orientation == 1,
        "No EXIF rotation" if orientation == 1 else
        f"EXIF orientation tag = {orientation}. The model sees the stored pixel orientation (as in evaluation); "
        "re-save the photo upright if it looks rotated")
    add("Colour", im.mode not in ("L", "LA", "1", "I", "I;16", "F"),
        "Colour image" if im.mode not in ("L", "LA", "1", "I", "I;16", "F") else
        "Greyscale source; the model was trained on colour photographs")

    m = audit_metrics(im.convert("RGB"))
    ref = json.loads(REFERENCE_PATH.read_text())["dev_percentiles"]
    add("Sharpness", m["blur_laplacian_var"] >= ref["blur_laplacian_var"]["p01"],
        f"Laplacian variance {m['blur_laplacian_var']:.0f} (training-image 1st percentile "
        f"{ref['blur_laplacian_var']['p01']:.0f}; median {ref['blur_laplacian_var']['p50']:.0f})")
    lo, hi = ref["brightness"]["p01"], ref["brightness"]["p99"]
    add("Exposure", lo <= m["brightness"] <= hi,
        f"Mean brightness {m['brightness']:.0f} (training-image 1st–99th percentile {lo:.0f}–{hi:.0f})")
    add("Contrast", m["contrast_rms"] >= ref["contrast_rms"]["p01"],
        f"RMS contrast {m['contrast_rms']:.1f} (training-image 1st percentile {ref['contrast_rms']['p01']:.1f})")

    status = "fail" if any(c["result"] == "fail" for c in checks) else \
        "warning" if any(c["result"] == "warning" for c in checks) else "pass"
    return {"status": status, "checks": checks, "metrics": {k: round(v, 2) for k, v in m.items()}}
