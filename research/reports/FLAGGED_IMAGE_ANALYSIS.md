# Flagged-Image Error Analysis (BR-Pterygium)

**Date:** 2026-09-30.

**Sources:**
- Script: `research/modeling/post_training/flagged_images.py`, run on stored predictions only.
- Data: `research/results/flagged_image_predictions.csv` (one row per flagged image, no filenames) and `flagged_image_summary.csv`.

**What was held fixed:**
- **No label was changed, and no image was removed from the primary results.**
- Every audit list is joined through the filename. The audit CSV's own `image_id` uses a different hash, and that mismatch was the cause of the earlier bug.
- Predictions are at each model's frozen dev threshold. Dev = held-out-fold OOF predictions; test = the one-time 5-fold-ensemble predictions.

## 1. Where the flagged images are

| Flag | Total | Dev | Test |
|---|---:|---:|---:|
| Label-review list (audit) | 35 | 27 | **8** |
| – of which label-ambiguous (not apparent / uncertain / possible limbal lesion) | 22 | 19 | **3** |
| Blur flag | 4 | 1 | **3** |
| Images in multi-image suspected-person groups | 108 | 86 | 22 |
| Images in mixed-label groups | 10 | 8 | **2** (1 pair) |

## 2. Error rates (errors / n)

| Stratum | ConvNeXt dev | DenseNet dev | ConvNeXt test | DenseNet test |
|---|---|---|---|---|
| Not flagged | 17/244 (7.0%) | 43/244 (17.6%) | 5/58 (8.6%) | 8/58 (13.8%) |
| All label-review | 6/27 (22%) | 11/27 (41%) | 1/8 | 1/8 |
| **Label-ambiguous** | **6/19 (32%)** | **9/19 (47%)** | 0/3 | 0/3 |
| – "Pterygium, lesion not apparent" | **3/6** (3 FN) | **5/6** (5 FN) | 0/1 | 0/1 |
| – "Possible limbal lesion in No Pterygium" | 2/8 (2 FP) | 3/8 | 0/2 | 0/2 |
| – "Pterygium, lesion uncertain" | 1/5 | 1/5 | – | – |
| Other finding / co-pathology / mild injection | 0/8 | 2/8 | 1/5 (N#17) | 1/5 (N#17) |
| Blur flag | 1/1 | 1/1 | **2/3** (N#17, N#56: both FP) | 1/3 |
| Multi-image group | 4/86 | 17/86 | 2/22 | 5/22 |
| Mixed-label group | 1/8 | 1/8 | 1/2 | 1/2 |

## 3. Locked test set — every flagged image

p = probability of Pterygium.

| Ref | Label | Flag | ConvNeXt p (pred) | DenseNet p (pred) | ConvNeXt error | DenseNet error |
|---|---|---|---|---|---|---|
| P#52 | Pterygium | ambiguous: lesion not apparent | 0.62 (P) | 0.63 (P) | – | – |
| N#73 | No Pterygium | ambiguous: possible limbal lesion | 0.17 (N) | 0.13 (N) | – | – |
| N#183 | No Pterygium | ambiguous: possible limbal lesion | 0.08 (N) | 0.25 (N) | – | – |
| N#17 | No Pterygium | other finding (arcus) + blur + multi-image group | 0.72 (P) | 0.52 (P) | **FP** | **FP** |
| N#138 | No Pterygium | other finding (haemorrhage/injection) + blur | 0.21 (N) | 0.22 (N) | – | – |
| N#79 | No Pterygium | other finding (lens opacity) | 0.04 (N) | 0.14 (N) | – | – |
| N#10 | No Pterygium | mild injection | 0.03 (N) | 0.11 (N) | – | – |
| N#126 | No Pterygium | mild injection | 0.09 (N) | 0.29 (N) | – | – |
| N#56 | No Pterygium | blur | 0.50 (P) | 0.29 (N) | **FP** | – |
| P#127 | Pterygium | mixed-label group g029 (with N#192) | 0.17 (N) | 0.39 (P) | **FN** | – |
| N#192 | No Pterygium | mixed-label group g029 (with P#127) | 0.18 (N) | 0.50 (P) | – | **FP** |

## 4. Findings

1. **Dev errors concentrate on images whose labels the audit already questioned.**
   - ConvNeXt's error rate is 32% on label-ambiguous images versus 7% on unflagged ones.
   - On the 6 "Pterygium, lesion not apparent" images, ConvNeXt predicts No Pterygium for 3 and DenseNet for 5.
   - This is **consistent with label noise or genuinely hard cases**. It does not show that the models are right: only an ophthalmologist review (checklist §2.1) can decide.
2. **Test set:**
   - Only 3 label-ambiguous images are in the test set, and both models got all 3 right, so excluding them barely moves the test metrics (`image_test_sensitivity.csv`).
   - Two of ConvNeXt's 3 test FPs are **blur-flagged** images (N#17, N#56), and N#17 also carries an "other finding" (arcus) flag.
3. **Mixed-label pair P#127 / N#192** (suspected same person, one eye labelled Pterygium):
   - ConvNeXt gives both eyes nearly the same low probability (0.17 / 0.18); DenseNet gives both ~0.4–0.5.
   - A single pair proves nothing. It is, however, consistent with **person-level appearance** influencing the output, and it is another reason to keep person groups intact across splits.
4. **Multi-image groups** do not show a higher error rate than singletons for ConvNeXt (dev 4.7% vs 10.3% for singletons).

## 5. Separately reported sensitivity analysis

From stored test predictions, excluding the 3 label-ambiguous test images (n = 64):
- ConvNeXt: sensitivity 0.852, specificity 0.919 (full test: 0.857 / 0.923).
- DenseNet: sensitivity 0.963, specificity 0.784 (full test: 0.964 / 0.795).

The primary results remain those on all 67 images.
