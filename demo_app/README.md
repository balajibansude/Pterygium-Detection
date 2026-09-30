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

The architecture, the parity check, the limitations and the full run instructions are in `research/final/README.md` (§11–§13).
