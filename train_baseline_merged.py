"""Baseline training on the grouped, single-class merged datasets.

Every run keeps the same recipe so that differences come from the dataset
domain, not from training settings.

Usage:
    python train_baseline_merged.py --data datasets/merged/trashcan.yaml --name tc_s0
"""
import argparse
import os

from ultralytics import YOLO

parser = argparse.ArgumentParser()
parser.add_argument("--data", required=True, help="dataset yaml")
parser.add_argument("--name", required=True, help="run name under runs/baseline")
parser.add_argument("--epochs", type=int, default=150)
parser.add_argument("--batch", type=int, default=16)
parser.add_argument("--imgsz", type=int, default=640)
parser.add_argument("--seed", type=int, default=0)
parser.add_argument("--model", default="yolo12n.pt")
parser.add_argument("--test", action="store_true", help="evaluate on the test split after training")
args = parser.parse_args()

model = YOLO(args.model)
model.train(
    data=args.data,
    epochs=args.epochs,
    imgsz=args.imgsz,
    batch=args.batch,
    device="mps",
    workers=4,
    seed=args.seed,
    deterministic=True,
    name=args.name,
    project=os.path.join(os.path.dirname(os.path.abspath(__file__)), "runs", "baseline"),
    plots=False,
    verbose=False,
)

if args.test:
    model.val(data=args.data, split="test", device="mps")
