"""Pretrained CNN backbones with a 2-class head, plus the layer used for Grad-CAM."""
import torch.nn as nn
from torchvision import models


def build_model(name: str, weights: str, n_classes: int = 2) -> nn.Module:
    ctor = getattr(models, name)
    w = models.get_model_weights(name)[weights]
    m = ctor(weights=w)
    if name.startswith("resnet"):
        m.fc = nn.Linear(m.fc.in_features, n_classes)
    elif name.startswith("densenet"):
        m.classifier = nn.Linear(m.classifier.in_features, n_classes)
    elif name.startswith(("efficientnet", "mobilenet", "convnext")):
        m.classifier[-1] = nn.Linear(m.classifier[-1].in_features, n_classes)
    else:
        raise ValueError(name)
    return m


def gradcam_layer(model: nn.Module, name: str) -> nn.Module:
    """Last spatial feature block of each architecture."""
    if name.startswith("resnet"):
        return model.layer4
    if name.startswith("densenet"):
        return model.features  # denseblock4 -> norm5
    if name.startswith(("efficientnet", "mobilenet", "convnext")):
        return model.features[-1]
    raise ValueError(name)
