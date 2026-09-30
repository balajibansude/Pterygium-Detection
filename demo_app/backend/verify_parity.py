"""Parity check: the demo inference path must reproduce the STORED one-time test predictions.

This is a pipeline-equivalence check, not an evaluation. No metric is computed, nothing is selected or tuned,
and the test lock is not touched. It compares, per locked-test image:
  1. demo probability (file bytes -> preload(BytesIO) -> eval_transform -> 5-fold mean) vs stored test_predictions.csv
  2. the side of the frozen threshold (demo vs stored `pred`)
  3. bytes input vs path input (the upload path must match the research path exactly)
  4. demo Grad-CAM (256->224 input) vs the research Grad-CAM (images preloaded directly at 224): Pearson r
Prints aggregate numbers only.
Usage: .venv/bin/python demo_app/backend/verify_parity.py
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from inference import ARTIFACTS, FrozenConvNeXt, MODEL_NAME  # noqa: E402
from data import load_manifest  # noqa: E402


def main():
    model = FrozenConvNeXt()
    df = load_manifest(model.cfg)
    test = df[df.split == "test"].reset_index(drop=True)
    stored = pd.read_csv(ARTIFACTS / "image" / MODEL_NAME / "test_predictions.csv")
    assert (stored.image_id.values == test.image_id.values).all()
    stored_cams = np.load(ARTIFACTS / "image" / "gradcam" / f"{MODEL_NAME}_cams.npy").astype(np.float32)
    probs, preds, byte_path_diff, cam_r = [], [], [], []
    for i, path in enumerate(test.path):
        raw = Path(path).read_bytes()
        out = model.analyse(raw, with_cam=True)
        _, x_path = model.preprocess(path)
        _, x_bytes = model.preprocess(raw)
        byte_path_diff.append(float((x_path - x_bytes).abs().max()))
        probs.append(out["probability"])
        preds.append(out["predicted_label"])
        cam_r.append(float(np.corrcoef(out["cam"].ravel(), stored_cams[i].ravel())[0, 1]))
    d = np.abs(np.array(probs) - stored.prob.values)
    print(f"device: {next(model.models[0].parameters()).device}")
    print(f"threshold (frozen): {model.threshold}")
    print(f"n images: {len(test)}")
    print(f"max |prob demo - prob stored|: {d.max():.2e}; mean {d.mean():.2e}")
    print(f"threshold decisions identical: {int((np.array(preds) == stored.pred.values).sum())}/{len(test)}")
    print(f"max |input tensor bytes - path|: {max(byte_path_diff):.1e}")
    print(f"Grad-CAM demo(256->224) vs research(224) Pearson r: median {np.median(cam_r):.3f}, min {np.min(cam_r):.3f}")


if __name__ == "__main__":
    main()
