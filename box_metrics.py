"""Box-level detection counters at a fixed confidence threshold.

Writes one row per image (n_gt, n_pred, tp, fp, fn) so that the bootstrap
script can resample images. Aggregates printed as miss rate and false-alarm
rate, both box-level, which is what the paper reports instead of relying on
mAP's precision/recall as proxies.

Usage:
  python box_metrics.py --model runs/baseline/tc_s0 --data datasets/deg/dark_l3.yaml       --split val --conf 0.25 --out runs/deg/boxes/tc_s0__dark_l3.csv
"""
import argparse
import csv
import os

import numpy as np
from ultralytics import YOLO


def iou_matrix(a, b):
    if len(a) == 0 or len(b) == 0:
        return np.zeros((len(a), len(b)), dtype=np.float32)
    x1 = np.maximum(a[:, None, 0], b[None, :, 0])
    y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2])
    y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    area_a = np.clip(a[:, 2] - a[:, 0], 0, None) * np.clip(a[:, 3] - a[:, 1], 0, None)
    area_b = np.clip(b[:, 2] - b[:, 0], 0, None) * np.clip(b[:, 3] - b[:, 1], 0, None)
    union = area_a[:, None] + area_b[None, :] - inter
    return np.where(union > 0, inter / union, 0.0)


def load_gt(label_path, w, h):
    boxes = []
    if not os.path.exists(label_path):
        return np.zeros((0, 4), np.float32)
    with open(label_path) as fh:
        for line in fh:
            parts = line.split()
            if len(parts) < 5:
                continue
            _, cx, cy, bw, bh = parts[:5]
            cx, cy, bw, bh = map(float, (cx, cy, bw, bh))
            boxes.append([(cx - bw / 2) * w, (cy - bh / 2) * h, (cx + bw / 2) * w, (cy + bh / 2) * h])
    return np.array(boxes, np.float32).reshape(-1, 4)


parser = argparse.ArgumentParser()
parser.add_argument("--model", required=True)
parser.add_argument("--data", required=True)
parser.add_argument("--split", default="val")
parser.add_argument("--conf", type=float, default=0.25)
parser.add_argument("--iou", type=float, default=0.5)
parser.add_argument("--out", required=True)
parser.add_argument("--limit", type=int, default=0)
args = parser.parse_args()

weights = os.path.join(args.model, "weights", "best.pt")
model = YOLO(weights)

# resolve the split directory from the yaml
root = None
split_rel = None
with open(args.data) as fh:
    for line in fh:
        key, _, value = line.partition(":")
        key = key.strip()
        if key == "path":
            root = value.strip()
        elif key == args.split:
            split_rel = value.strip()
if root is None:
    raise SystemExit("yaml has no path")
if split_rel is None:
    raise SystemExit(f"yaml has no {args.split} entry")
img_dir = split_rel if os.path.isabs(split_rel) else os.path.join(root, split_rel)
# labels sit next to images: .../images/<split> -> .../labels/<split>
if os.sep + "images" in img_dir:
    lbl_dir = img_dir.replace(os.sep + "images", os.sep + "labels", 1)
else:
    lbl_dir = os.path.join(os.path.dirname(img_dir), "labels")
images = sorted(f for f in os.listdir(img_dir) if f.lower().endswith((".jpg", ".jpeg", ".png")))
if args.limit:
    images = images[: args.limit]

os.makedirs(os.path.dirname(args.out), exist_ok=True)
rows = []
for name in images:
    path = os.path.join(img_dir, name)
    result = model.predict(path, conf=args.conf, iou=args.iou, device="mps", verbose=False)[0]
    h, w = result.orig_shape
    gt = load_gt(os.path.join(lbl_dir, os.path.splitext(name)[0] + ".txt"), w, h)
    pred = result.boxes.xyxy.cpu().numpy() if result.boxes is not None and len(result.boxes) else np.zeros((0, 4), np.float32)
    confs = result.boxes.conf.cpu().numpy() if result.boxes is not None and len(result.boxes) else np.zeros((0,), np.float32)
    order = np.argsort(-confs)
    pred = pred[order]
    ious = iou_matrix(pred, gt)
    used = np.zeros(len(gt), bool)
    tp = 0
    for i in range(len(pred)):
        if ious.shape[1] == 0:
            break
        j = int(np.argmax(np.where(used, -1.0, ious[i])))
        if ious[i, j] >= args.iou and not used[j]:
            used[j] = True
            tp += 1
    fp = len(pred) - tp
    fn = int((~used).sum())
    rows.append([name, len(gt), len(pred), tp, fp, fn])

with open(args.out, "w", newline="") as fh:
    writer = csv.writer(fh)
    writer.writerow(["image", "n_gt", "n_pred", "tp", "fp", "fn"])
    writer.writerows(rows)

tp = sum(r[3] for r in rows)
fp = sum(r[4] for r in rows)
fn = sum(r[5] for r in rows)
miss = fn / (tp + fn) if (tp + fn) else float("nan")
far = fp / (tp + fp) if (tp + fp) else float("nan")
print(f"{os.path.basename(args.model)} {os.path.basename(args.data)} images={len(rows)} tp={tp} fp={fp} fn={fn} miss={miss:.4f} false_alarm={far:.4f}")
