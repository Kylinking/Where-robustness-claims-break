"""Per-model F1-optimal confidence threshold and box-level rates at that threshold.

Used for the appendix table that answers the calibration objection: at a common threshold
of 0.25, RT-DETR emits more boxes and gets a higher false-alarm rate. This script finds
each model's own best-F1 operating point on the clean test split and reports miss/FA there.
"""
import csv
import os
import subprocess
import sys

import numpy as np
from ultralytics import YOLO

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT_DIR = os.path.join(ROOT, "runs", "deg", "boxes_f1")
OUT_CSV = os.path.join(ROOT, "runs", "deg", "f1_threshold.csv")
YAML = os.path.join(ROOT, "datasets", "merged", "trashcan.yaml")

JOBS = [
    ("y8n_s0", "YOLOv8n"),
    ("y10n_s0", "YOLOv10n"),
    ("y11n_s0", "YOLOv11n"),
    ("y12n_vanilla", "YOLOv12n"),
    ("tc_s0", "YOLOv12n+FSE"),
    ("rtdetr_l_s0", "RT-DETR-l"),
]

os.makedirs(OUT_DIR, exist_ok=True)
rows = []
for run, label in JOBS:
    model_dir = os.path.join(ROOT, "runs", "baseline", run)
    weights = os.path.join(model_dir, "weights", "best.pt")
    if not os.path.exists(weights):
        print("missing", weights)
        continue
    m = YOLO(weights).val(data=YAML, split="test", device="mps", plots=False, verbose=False)
    px = np.asarray(m.box.px).ravel()
    f1 = np.asarray(m.box.f1_curve).ravel()
    i = int(np.argmax(f1))
    conf = float(px[i])
    out = os.path.join(OUT_DIR, run + "__clean.csv")
    subprocess.run([sys.executable, os.path.join(ROOT, "box_metrics.py"),
                    "--model", model_dir, "--data", YAML, "--split", "test",
                    "--conf", "{:.4f}".format(conf), "--out", out], check=True)
    tp = fp = fn = 0.0
    with open(out) as fh:
        for r in csv.DictReader(fh):
            tp += float(r["tp"])
            fp += float(r["fp"])
            fn += float(r["fn"])
    miss = fn / (tp + fn) if (tp + fn) else float("nan")
    far = fp / (tp + fp) if (tp + fp) else float("nan")
    row = [run, label, "{:.4f}".format(conf), "{:.4f}".format(float(f1[i])),
           "{:.4f}".format(miss), "{:.4f}".format(far)]
    rows.append(row)
    print(" ".join(row), flush=True)

with open(OUT_CSV, "w", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["run", "label", "conf", "best_f1", "miss", "false_alarm"])
    w.writerows(rows)
print("wrote", OUT_CSV)
