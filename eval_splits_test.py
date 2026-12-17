"""Recompute TEST-split mAP for the four group-wise splits.

Why: an earlier split-validation matrix (matrix.csv, removed from the release)
stored 0.865/0.810/0.855 for the three alternative splits (tc_s1_split..s3).
Those are not test-split numbers -- they sit above the training-time validation
peak of the same runs (0.630/0.514/0.658), which a test split cannot exceed by
0.2. The split-variance paragraph of the paper needs the test values, recorded
in runs/deg/splits_test.csv.

Idempotent: rows already in the output CSV are skipped, so an interrupted run can
be restarted without duplicating work.

Requires the fse_gate patch to be RESTORED: all four checkpoints are
YOLOv12n trained with the gate active. With the patch disabled they fail to load.
"""
import csv
import os
import sys

from ultralytics import YOLO
