"""Evaluate a trained checkpoint on val and test, plus an image-level presence score.

Box metrics answered by ultralytics; the presence score ignores box geometry and
asks only "does this frame contain debris", which stays comparable when the two
datasets define a box differently.

Usage:
    python eval_merged.py --run runs/baseline/tc_s0 --data datasets/merged/trashcan.yaml
"""
import argparse
import glob
import json
import os
from datetime import datetime

from ultralytics import YOLO

parser = argparse.ArgumentParser()
parser.add_argument("--run", required=True)
parser.add_argument("--data", required=True)
parser.add_argument("--conf", type=float, default=0.25)
args = parser.parse_args()

weights = os.path.join(args.run, "weights", "best.pt")
if not os.path.exists(weights):
    raise SystemExit(f"no checkpoint at {weights}")

model = YOLO(weights)

report = {"run": args.run, "weights": weights, "when": datetime.now().isoformat(timespec="seconds")}

for split in ("val", "test"):
    m = model.val(data=args.data, split=split, device="mps", plots=False, verbose=False)
    report[split] = {
        "images": int(m.seen) if hasattr(m, "seen") else None,
        "precision": float(m.box.p.mean()),
        "recall": float(m.box.r.mean()),
        "map50": float(m.box.map50),
        "map50_95": float(m.box.map),
    }

# image-level presence on the test split
import re

with open(args.data) as _f:
    _text = _f.read()
_match = re.search(r"^path:\s*(.+)$", _text, re.M)
root = _match.group(1).strip() if _match else os.path.dirname(os.path.abspath(args.data))
test_imgs = sorted(glob.glob(os.path.join(root, "images", "test", "*")))
tp = fp = fn = tn = 0
for img in test_imgs:
    label = os.path.join(root, "labels", "test", os.path.splitext(os.path.basename(img))[0] + ".txt")
    has_gt = os.path.exists(label) and os.path.getsize(label) > 0
    pred = model.predict(img, conf=args.conf, device="mps", verbose=False)
    has_pred = len(pred[0].boxes) > 0
    if has_gt and has_pred:
        tp += 1
    elif has_gt and not has_pred:
        fn += 1
    elif not has_gt and has_pred:
        fp += 1
    else:
        tn += 1

prec = tp / (tp + fp) if (tp + fp) else None
rec = tp / (tp + fn) if (tp + fn) else None
report["presence"] = {
    "conf": args.conf, "tp": tp, "fp": fp, "fn": fn, "tn": tn,
    "precision": prec, "recall": rec,
    "accuracy": (tp + tn) / max(1, tp + tn + fp + fn),
}

line = json.dumps(report, ensure_ascii=False)
os.makedirs("runs/baseline", exist_ok=True)
with open("runs/baseline/metrics.jsonl", "a") as f:
    f.write(line + "\n")
print(line)
