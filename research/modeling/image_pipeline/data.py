"""Image loading, preprocessing and augmentation for BR-Pterygium.

Raw images are read, converted to RGB and resized once into memory. They are never modified on disk.
Images are addressed by image_id; the label-encoding filename never leaves this module.
"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import yaml
from PIL import Image
from torchvision.transforms import v2 as T

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import CONFIGS, PROCESSED, ROOT  # noqa: E402

MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)


def load_config(name="image_train.yaml") -> dict:
    return yaml.safe_load((CONFIGS / name).read_text())


def load_manifest(cfg) -> pd.DataFrame:
    man = pd.read_csv(ROOT / cfg["split_manifest"])
    idx = pd.read_parquet(PROCESSED / "br" / "image_index.parquet")[["image_id", "path", "label", "decodable"]]
    df = man.merge(idx, on="image_id", suffixes=("", "_index"))
    assert len(df) == len(man), "manifest/index mismatch"
    assert (df.label == df.label_index).all(), "label mismatch between manifest and raw folders"
    assert df.decodable.all(), "corrupted image in manifest"
    return df.drop(columns=["label_index", "decodable"])


def preload(paths, size) -> torch.Tensor:
    """uint8 tensor N x 3 x size x size (RGB)."""
    out = torch.empty((len(paths), 3, size, size), dtype=torch.uint8)
    for i, p in enumerate(paths):
        with Image.open(p) as im:
            im = im.convert("RGB").resize((size, size), Image.BICUBIC)
            out[i] = torch.from_numpy(np.asarray(im).copy()).permute(2, 0, 1)
    return out


def train_transform(cfg):
    a, s = cfg["augmentation"], cfg["data"]["input_size"]
    return T.Compose([
        T.RandomResizedCrop(s, scale=tuple(a["random_resized_crop"]["scale"]),
                            ratio=tuple(a["random_resized_crop"]["ratio"]), antialias=True),
        T.RandomHorizontalFlip(a["horizontal_flip"]),
        T.RandomAffine(degrees=a["rotation_degrees"], translate=(a["translate_fraction"],) * 2),
        T.ColorJitter(brightness=a["brightness"], contrast=a["contrast"], saturation=a["saturation"], hue=a["hue"]),
        T.ToDtype(torch.float32, scale=True),
        T.Normalize(MEAN, STD),
    ])


def eval_transform(cfg):
    s = cfg["data"]["input_size"]
    return T.Compose([T.Resize((s, s), antialias=True), T.ToDtype(torch.float32, scale=True), T.Normalize(MEAN, STD)])


class TensorImageDataset(torch.utils.data.Dataset):
    def __init__(self, images: torch.Tensor, labels, transform):
        self.images, self.labels, self.transform = images, torch.as_tensor(np.asarray(labels), dtype=torch.long), transform

    def __len__(self):
        return len(self.labels)

    def __getitem__(self, i):
        return self.transform(self.images[i]), self.labels[i]


def class_weights(labels) -> torch.Tensor:
    counts = np.bincount(np.asarray(labels), minlength=2).astype(float)
    return torch.tensor(counts.sum() / (2 * counts), dtype=torch.float32)
