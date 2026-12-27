# Pterygium detection research demo

This is a single-page research demonstration of the frozen ConvNeXt-Tiny image model. **It is not a medical device.**

```bash
.venv/bin/python demo_app/backend/server.py   # then open http://127.0.0.1:8000
```

**What the demo shows:**
- a quality check;
- the AI screening result (probability, and the classification at the frozen threshold 0.37327594);
- a Grad-CAM attention map;
- a printable report.

**What it does not do:** it gives no severity, surgery or treatment output, and it has no combined image + clinical model.

**Privacy:** uploads stay in memory and are never written to disk.

**Surgical outcome status (status only).** The page shows a card and a report row stating that surgical success and postoperative recurrence predictions are **disabled** and **NOT APPROVED**, with the reasons. `GET /api/surgical-status` returns the approval state and reasons only. It never loads a surgical model, never calls `predict()`, accepts no patient input, and returns no probability, score or number. Its code is in `backend/surgical_status.py`; it reads `research/surgical_outcome/config.yaml` and uses the research package's artifact check.

**Keyboard access.** The upload area is a plain container with no role and no tab stop. The Choose image button is the keyboard control: Tab reaches it, and Enter and Space open the file picker. Remove is a separate button shown after a photo is loaded. Drag-and-drop and mouse clicks are unchanged.

**Tests.**

```bash
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python -m pytest demo_app/tests -p no:cacheprovider -q   # status endpoint
node --test demo_app/tests/locked_stats.test.js                                             # missed-positive text
node demo_app/tests/browser/upload_browser_test.js                                          # headless Chromium: keyboard, picker, Remove, drag-and-drop (starts its own server)
PYTHONDONTWRITEBYTECODE=1 .venv/bin/python demo_app/backend/smoke_test.py                  # full server check (loads the detector)
```

Browser testing: `demo_app/tests/browser/upload_browser_test.js` drives headless Chromium through the DevTools Protocol with real key and mouse events. It checks Tab order and focus indicators, that Enter, Space and mouse each open the file picker exactly once, that Remove works independently, drag-and-drop, a real analysis after upload, and that the page logs no errors. It does not test other browsers or screen readers.

The architecture, the parity check, the limitations and the full run instructions are in `research/final/README.md` (§11–§13).
