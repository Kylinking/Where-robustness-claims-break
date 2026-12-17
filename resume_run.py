"""Resume an interrupted run from its last checkpoint.

Usage: python resume_run.py runs/baseline/turbid_y11n
"""
import sys

from ultralytics import YOLO

run_dir = sys.argv[1]
model = YOLO(f"{run_dir}/weights/last.pt")
model.train(resume=True)
