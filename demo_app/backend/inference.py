"""Frozen ConvNeXt-Tiny inference for the demo app, reusing the research pipeline code without changes.

Everything that affects the prediction is imported from research/modeling, not re-implemented:
  * preprocessing   data.preload (RGB -> bicubic 256x256 uint8) + data.eval_transform (Resize 224, [0,1], ImageNet norm)
  * architecture    models.build_model("convnext_tiny", "IMAGENET1K_V1") with the 2-class head
  * checkpoints     artifacts/image/convnext_tiny/fold0..4.pt (git-ignored; loaded read-only)
  * ensemble        mean of the 5 fold softmax P(Pterygium), fp32, as in evaluate.cnn_test_probs
  * threshold       thresholds_from_dev_oof["convnext_tiny"] from artifacts/image/PROTOCOL_FROZEN.json
  * Grad-CAM        gradcam.cam_for on models.gradcam_layer, averaged over the 5 folds, as in gradcam.ensemble_cams
Grad-CAM is computed on the SAME 256->224 tensor that produced the prediction.
"""
import hashlib
import io
import json
import sys
import threading
from pathlib import Path

import numpy as np
import torch

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "research" / "modeling"))
sys.path.insert(0, str(ROOT / "research" / "modeling" / "image_pipeline"))
from common import ARTIFACTS, CONFIGS  # noqa: E402
from data import eval_transform, load_config, preload  # noqa: E402
from gradcam import cam_for  # noqa: E402
from models import build_model, gradcam_layer  # noqa: E402

MODEL_NAME = "convnext_tiny"
PROTOCOL_PATH = ARTIFACTS / "image" / "PROTOCOL_FROZEN.json"
DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


class FrozenConvNeXt:
    def __init__(self):
        self.cfg = load_config()
        self.protocol = json.loads(PROTOCOL_PATH.read_text())
        cfg_sha = hashlib.sha256((CONFIGS / "image_train.yaml").read_bytes()).hexdigest()
        assert cfg_sha == self.protocol["config_sha256"], "image_train.yaml differs from the frozen protocol"
        assert self.protocol["selected_model"] == MODEL_NAME, "frozen protocol selected a different model"
        self.threshold = float(self.protocol["thresholds_from_dev_oof"][MODEL_NAME])
        self.weights = self.cfg["models"][MODEL_NAME]
        self.transform = eval_transform(self.cfg)
        self.n_folds = self.cfg["evaluation"]["cv_folds"]
        self.checkpoints = [ARTIFACTS / "image" / MODEL_NAME / f"fold{k}.pt" for k in range(self.n_folds)]
        missing = [str(p) for p in self.checkpoints if not p.exists()]
        if missing:
            raise FileNotFoundError(f"missing checkpoints: {missing}")
        self.checkpoint_sha256 = {p.name: hashlib.sha256(p.read_bytes()).hexdigest()[:16] for p in self.checkpoints}
        self.models = []
        for p in self.checkpoints:
            m = build_model(MODEL_NAME, self.weights).to(DEVICE)
            m.load_state_dict(torch.load(p, map_location=DEVICE, weights_only=True))
            m.eval()
            self.models.append(m)
        self.lock = threading.Lock()   # forward hooks in Grad-CAM are not re-entrant

    def preprocess(self, source) -> tuple[torch.Tensor, torch.Tensor]:
        """source: path or bytes. Returns (uint8 3x256x256 preload, float 1x3x224x224 model input)."""
        if isinstance(source, (bytes, bytearray)):
            source = io.BytesIO(source)
        u8 = preload([source], self.cfg["data"]["preload_size"])[0]
        return u8, self.transform(u8).unsqueeze(0)

    @torch.no_grad()
    def fold_probabilities(self, x: torch.Tensor) -> np.ndarray:
        x = x.to(DEVICE)
        return np.array([torch.softmax(m(x).float(), 1)[0, 1].item() for m in self.models])

    def gradcam(self, x: torch.Tensor) -> np.ndarray:
        cams = [cam_for(m, gradcam_layer(m, MODEL_NAME), x.to(DEVICE).clone().requires_grad_(True))[0]
                for m in self.models]
        return np.mean(cams, axis=0)

    def analyse(self, source, with_cam=True) -> dict:
        u8, x = self.preprocess(source)
        with self.lock:
            folds = self.fold_probabilities(x)
            cam = self.gradcam(x) if with_cam else None
        prob = float(folds.mean())
        return {"probability": prob, "fold_probabilities": folds.tolist(), "threshold": self.threshold,
                "predicted_label": int(prob >= self.threshold), "cam": cam,
                "model_input_224": self.transform_view(u8)}

    def transform_view(self, u8: torch.Tensor) -> np.ndarray:
        """The 224x224 RGB image the network sees (before normalisation), for display under the CAM."""
        resized = self.transform.transforms[0](u8)            # the same T.Resize((224, 224), antialias=True)
        return resized.permute(1, 2, 0).numpy()
