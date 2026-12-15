"""Recompute TEST-split mAP for the four group-wise splits.

Why: runs/deg/matrix.csv stores 0.865/0.810/0.855 for the three alternative
splits (tc_s1_split..s3). Those are not test-split numbers -- they sit above the
training-time validation peak of the same runs (0.630/0.514/0.658), which a test
split cannot exceed by 0.2. The split-variance paragraph of the paper needs the
test values, recorded in one auditable file.

Idempotent: rows already in the output CSV are skipped, so an interrupted run can
be restarted without duplicating work.

Requires the fse_gate patch to be RESTORED: all four checkpoints are
YOLOv12n trained with the gate active. With the patch disabled they fail to load.
"""
import csv
import os
import sys

from ultralytics import YOLO

ROOT = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ROOT, "runs", "deg", "splits_test.csv")

JOBS = [
    ("tc_s0", "runs/baseline/tc_s0", "datasets/merged/trashcan.yaml", "split0"),
    ("tc_s1_split", "runs/baseline/tc_s1_split", "datasets/var/trashcan_s1/trashcan_s1.yaml", "split1"),
    ("tc_s2_split", "runs/baseline/tc_s2_split", "datasets/var/trashcan_s2/trashcan_s2.yaml", "split2"),
    ("tc_s3_split", "runs/baseline/tc_s3_split", "datasets/var/trashcan_s3/trashcan_s3.yaml", "split3"),
]

# Numbers previously quoted in the audit, kept only to print a side-by-side check.
AUDIT_REFERENCE = {"split0": 0.445, "split1": 0.574, "split2": 0.527, "split3": 0.373}

HEADER = ["run", "split", "data", "images", "map50", "map50_95", "precision", "recall"]


def load_done():
    done = {}
    if not os.path.exists(OUT):
        return done
    with open(OUT, newline="") as fh:
        for row in csv.DictReader(fh):
            done[row["run"]] = row
    return done



def count_test_images(yaml_rel):
    """Count test images without the yaml package: dataset yaml is flat key: value."""
    spec = {}
    with open(os.path.join(ROOT, yaml_rel)) as fh:
        for line in fh:
            if ':' in line:
                k, v = line.split(':', 1)
                spec[k.strip()] = v.strip()
    base = spec.get('path') or os.path.dirname(os.path.join(ROOT, yaml_rel))
    test = spec.get('test', 'images/test')
    path = os.path.join(base, test)
    exts = ('.jpg', '.jpeg', '.png', '.bmp', '.webp')
    return sum(1 for x in os.listdir(path) if x.lower().endswith(exts))

def main():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    done = load_done()
    new_file = not os.path.exists(OUT)
    with open(OUT, "a", newline="") as fh:
        writer = csv.writer(fh)
        if new_file:
            writer.writerow(HEADER)
        for run, run_dir, yaml_rel, split_tag in JOBS:
            if run in done:
                print("skip (already done):", run, flush=True)
                continue
            weights = os.path.join(ROOT, run_dir, "weights", "best.pt")
            if not os.path.exists(weights):
                print("MISSING WEIGHTS:", weights, flush=True)
                continue
            model = YOLO(weights)
            m = model.val(
                data=os.path.join(ROOT, yaml_rel),
                split="test",
                device="mps",
                plots=False,
                verbose=False,
            )
            row = [run, split_tag, yaml_rel, count_test_images(yaml_rel),
                   "{:.4f}".format(float(m.box.map50)),
                   "{:.4f}".format(float(m.box.map)),
                   "{:.4f}".format(float(m.box.p.mean())),
                   "{:.4f}".format(float(m.box.r.mean()))]
            writer.writerow(row)
            fh.flush()
            print(" ".join(str(x) for x in row), flush=True)

    rows = load_done()
    if not rows:
        print("no rows written")
        return 1
    print()
    print("run            split    test mAP50   audit value   delta")
    for run, _, _, tag in JOBS:
        if run not in rows:
            continue
        got = float(rows[run]["map50"])
        ref = AUDIT_REFERENCE.get(tag)
        delta = "-" if ref is None else "{:+.3f}".format(got - ref)
        print("{:<14s} {:<8s} {:>10.3f}   {:>11}   {:>6s}".format(run, tag, got, ref, delta))
    return 0


if __name__ == "__main__":
    sys.exit(main())