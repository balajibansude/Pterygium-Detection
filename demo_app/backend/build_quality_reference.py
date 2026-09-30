"""Build quality_reference.json: percentiles of the audit quality metrics over the BR DEV images.

Only the dev split is used (never the locked test set). The output holds aggregate percentiles only:
no image IDs, filenames or labels.
Usage: .venv/bin/python demo_app/backend/build_quality_reference.py
"""
import json
import sys
from pathlib import Path

import numpy as np
from PIL import Image

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1] / "research" / "modeling" / "image_pipeline"))
from data import load_config, load_manifest  # noqa: E402

sys.path.insert(0, str(HERE))
from quality import audit_metrics  # noqa: E402


def main():
    df = load_manifest(load_config())
    dev = df[df.split == "dev"]
    rows = []
    for p in dev.path:
        with Image.open(p) as im:
            rows.append(audit_metrics(im.convert("RGB")))
    out = {"source": "BR-Pterygium dev split (n=%d); metric definitions from br_prep_analysis.py" % len(dev),
           "dev_percentiles": {k: {f"p{q:02d}": float(np.percentile([r[k] for r in rows], q)) for q in (1, 5, 50, 95, 99)}
                               for k in rows[0]}}
    (HERE / "quality_reference.json").write_text(json.dumps(out, indent=2))
    print(json.dumps(out, indent=2))


if __name__ == "__main__":
    main()
