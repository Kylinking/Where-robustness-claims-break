"""Evaluate checkpoints on the clean and degraded test sets.

Writes one CSV row per (checkpoint, condition set). Inference only, so no
training seed is involved; the spread across the four clean-split checkpoints
is reported separately.

Usage: python deg_eval.py --models runs/baseline/tc_s0 ... --out runs/deg/matrix.csv
"""
import argparse
import csv
import os
import re

from ultralytics import YOLO

ROOT = os.path.dirname(os.path.abspath(__file__))

parser = argparse.ArgumentParser()
parser.add_argument("--models", nargs="+", required=True)
parser.add_argument("--out", required=True)
parser.add_argument("--conditions", nargs="*", default=None)
parser.add_argument("--bench", default=os.path.join(ROOT, "datasets", "deg"))
parser.add_argument("--clean-yaml", default=os.path.join(ROOT, "datasets", "merged", "trashcan.yaml"))
args = parser.parse_args()

DEG = args.bench
CLEAN_YAML = args.clean_yaml

sets = [("clean", CLEAN_YAML, "test")]
manifest_path = os.path.join(DEG, "manifest.json")
if os.path.exists(manifest_path):
    import json
    with open(manifest_path) as fh:
        manifest = json.load(fh)
    for cond, info in manifest["conditions"].items():
        for level, tag in info["levels"].items():
            sets.append((f"{cond}_l{level}", os.path.join(DEG, tag + ".yaml"), "val"))

if args.conditions:
    sets = [s for s in sets if any(c in s[0] for c in args.conditions)]

os.makedirs(os.path.dirname(args.out), exist_ok=True)
new_file = not os.path.exists(args.out)
with open(args.out, "a", newline="") as fh:
    writer = csv.writer(fh)
    if new_file:
        writer.writerow(["model", "condition", "map50", "map50_95", "precision", "recall"])
    for model_dir in args.models:
        weights = os.path.join(ROOT, model_dir, "weights", "best.pt")
        if not os.path.exists(weights):
            print("missing", weights)
            continue
        model = YOLO(weights)
        for name, yaml_path, split in sets:
            m = model.val(data=yaml_path, split=split, device="mps", plots=False, verbose=False)
            row = [os.path.basename(model_dir.rstrip("/")), name,
                   f"{float(m.box.map50):.4f}", f"{float(m.box.map):.4f}",
                   f"{float(m.box.p.mean()):.4f}", f"{float(m.box.r.mean()):.4f}"]
            writer.writerow(row)
            fh.flush()
            print(" ".join(row), flush=True)
print("done")
