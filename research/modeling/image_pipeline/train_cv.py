"""Person-grouped 5-fold cross-validation on the DEV split only (the locked test split is never loaded here).

For each model and fold: train with class-weighted cross-entropy, cosine LR with warmup, early stopping on
validation loss, and keep the best-validation-loss checkpoint. Out-of-fold (OOF) probabilities on dev are
the basis for model selection and threshold choice.

Outputs:
  artifacts/image/<model>/fold<k>.pt                  checkpoints (git-ignored)
  artifacts/image/<model>/oof.csv                     per-image OOF probabilities (git-ignored)
  research/results/image_training_history.csv         per-epoch curves, all models/folds (aggregate)
  research/results/image_cv_summary.csv               per-fold best epoch, runtime, GPU memory

Usage: .venv/bin/python research/modeling/image_pipeline/train_cv.py [--models resnet18 ...] [--folds 0 1 ...]
"""
import argparse
import math
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torch.nn as nn
from sklearn.metrics import roc_auc_score

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
sys.path.insert(0, str(Path(__file__).resolve().parent))
from common import ARTIFACTS, RESULTS, seed_everything  # noqa: E402
from data import TensorImageDataset, class_weights, eval_transform, load_config, load_manifest, preload, train_transform  # noqa: E402
from models import build_model  # noqa: E402

DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")


def lr_lambda(cfg):
    t = cfg["training"]
    warm, total = t["warmup_epochs"], t["max_epochs"]
    return lambda e: (e + 1) / warm if e < warm else 0.5 * (1 + math.cos(math.pi * (e - warm) / max(1, total - warm)))


@torch.no_grad()
def predict(model, loader, criterion=None):
    model.eval()
    probs, losses, n = [], 0.0, 0
    for x, y in loader:
        x, y = x.to(DEVICE), y.to(DEVICE)
        with torch.autocast(DEVICE.type, enabled=DEVICE.type == "cuda"):
            logits = model(x)
        logits = logits.float()
        if criterion is not None:
            losses += criterion(logits, y).item() * len(y)
            n += len(y)
        probs.append(torch.softmax(logits, 1)[:, 1].cpu())
    return torch.cat(probs).numpy(), (losses / n if n else float("nan"))


def run_fold(name, weights, cfg, images, df, fold, out_dir):
    t = cfg["training"]
    seed_everything(cfg["seed"] + fold)
    tr, va = df[df.cv_fold != fold], df[df.cv_fold == fold]
    g = torch.Generator().manual_seed(cfg["seed"] + fold)
    train_loader = torch.utils.data.DataLoader(
        TensorImageDataset(images[tr.index.values], tr.label.values, train_transform(cfg)),
        batch_size=t["batch_size"], shuffle=True, generator=g, num_workers=0, drop_last=False)
    eval_train = torch.utils.data.DataLoader(
        TensorImageDataset(images[tr.index.values], tr.label.values, eval_transform(cfg)), batch_size=32)
    val_loader = torch.utils.data.DataLoader(
        TensorImageDataset(images[va.index.values], va.label.values, eval_transform(cfg)), batch_size=32)

    model = build_model(name, weights).to(DEVICE)
    criterion = nn.CrossEntropyLoss(weight=class_weights(tr.label.values).to(DEVICE))
    opt = torch.optim.AdamW(model.parameters(), lr=t["lr"], weight_decay=t["weight_decay"])
    sched = torch.optim.lr_scheduler.LambdaLR(opt, lr_lambda(cfg))
    scaler = torch.amp.GradScaler(enabled=DEVICE.type == "cuda" and t["amp"])
    if DEVICE.type == "cuda":
        torch.cuda.reset_peak_memory_stats()

    best, best_epoch, bad, history, t0 = float("inf"), -1, 0, [], time.time()
    ckpt = out_dir / f"fold{fold}.pt"
    for epoch in range(t["max_epochs"]):
        model.train()
        run_loss, seen = 0.0, 0
        for x, y in train_loader:
            x, y = x.to(DEVICE), y.to(DEVICE)
            opt.zero_grad(set_to_none=True)
            with torch.autocast(DEVICE.type, enabled=DEVICE.type == "cuda" and t["amp"]):
                loss = criterion(model(x).float(), y)
            scaler.scale(loss).backward()
            scaler.step(opt)
            scaler.update()
            run_loss += loss.item() * len(y)
            seen += len(y)
        lr = opt.param_groups[0]["lr"]
        sched.step()
        p_tr, tr_loss_eval = predict(model, eval_train, criterion)
        p_va, va_loss = predict(model, val_loader, criterion)
        rec = {"model": name, "fold": fold, "epoch": epoch + 1, "lr": lr,
               "train_loss": run_loss / seen, "train_loss_eval_mode": tr_loss_eval, "val_loss": va_loss,
               "train_auc": roc_auc_score(tr.label, p_tr), "val_auc": roc_auc_score(va.label, p_va),
               "train_acc": float(((p_tr >= 0.5) == tr.label.values).mean()),
               "val_acc": float(((p_va >= 0.5) == va.label.values).mean()),
               "elapsed_s": time.time() - t0}
        history.append(rec)
        if va_loss < best - 1e-4:
            best, best_epoch, bad = va_loss, epoch + 1, 0
            torch.save(model.state_dict(), ckpt)
        else:
            bad += 1
        print(f"  {name} f{fold} ep{epoch + 1:02d} tr {rec['train_loss']:.3f} va {va_loss:.3f} "
              f"vaAUC {rec['val_auc']:.3f} lr {lr:.1e}", flush=True)
        if bad >= t["early_stopping_patience"]:
            break

    model.load_state_dict(torch.load(ckpt, map_location=DEVICE, weights_only=True))
    p_best, _ = predict(model, val_loader)
    oof = pd.DataFrame({"image_id": va.image_id.values, "group_id": va.group_id.values, "label": va.label.values,
                        "fold": fold, "prob": p_best})
    summary = {"model": name, "fold": fold, "best_epoch": best_epoch, "best_val_loss": best,
               "epochs_run": len(history), "runtime_s": time.time() - t0,
               "peak_gpu_mem_mb": torch.cuda.max_memory_allocated() / 2**20 if DEVICE.type == "cuda" else np.nan,
               "n_train": len(tr), "n_val": len(va)}
    del model, opt
    torch.cuda.empty_cache()
    return history, oof, summary


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", nargs="*")
    ap.add_argument("--folds", nargs="*", type=int)
    ap.add_argument("--seed", type=int, help="override the config seed (stability runs only)")
    args = ap.parse_args()
    cfg = load_config()
    stability = args.seed is not None
    if stability:
        cfg["seed"] = args.seed   # the ONLY protocol change; outputs go to a separate tree, never the primary run's
    df = load_manifest(cfg)
    dev = df[df.split == "dev"].reset_index(drop=True)          # locked test images are never loaded
    assert (dev.split == "dev").all() and dev.cv_fold.between(0, 4).all()
    images = preload(dev.path.tolist(), cfg["data"]["preload_size"])
    models = args.models or list(cfg["models"])
    folds = args.folds if args.folds is not None else list(range(cfg["evaluation"]["cv_folds"]))

    if stability:
        root = ARTIFACTS / "image_seed_stability" / f"seed{args.seed}"
        hist_path, summ_path = root / "training_history.csv", root / "cv_summary.csv"
    else:
        root = ARTIFACTS / "image"
        hist_path, summ_path = RESULTS / "image_training_history.csv", RESULTS / "image_cv_summary.csv"
    for name in models:
        out_dir = root / name
        out_dir.mkdir(parents=True, exist_ok=True)
        H, O, S = [], [], []
        for k in folds:
            h, o, s = run_fold(name, cfg["models"][name], cfg, images, dev, k, out_dir)
            H += h
            O.append(o)
            S.append(s)
        oof = pd.concat(O)
        if set(folds) == set(range(cfg["evaluation"]["cv_folds"])):
            oof.to_csv(out_dir / "oof.csv", index=False)
        for path, new in ((hist_path, pd.DataFrame(H)), (summ_path, pd.DataFrame(S))):
            old = pd.read_csv(path) if path.exists() else pd.DataFrame()
            if len(old):
                old = old[~((old.model == name) & old.fold.isin(folds))]
            pd.concat([old, new]).to_csv(path, index=False)
        print(f"== {name}: OOF AUC {roc_auc_score(oof.label, oof.prob):.3f}", flush=True)


if __name__ == "__main__":
    main()
