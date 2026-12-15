"""Image-level bootstrap confidence intervals for box counters.

Resamples images with replacement, so every interval answers one question:
how much would this number move if the test set had been a different sample
of scenes? With two files it runs a paired bootstrap on the same resampled
images and reports the interval of the difference.

Usage:
  python bootstrap_ci.py runs/deg/boxes/tc_s0__clean.csv
  python bootstrap_ci.py runs/deg/boxes/tc_s0__clean.csv runs/deg/boxes/tc_s0__dark_l3.csv
"""
import sys

import csv

import numpy as np

B = 2000
RNG = np.random.default_rng(20260729)


def load(path):
    with open(path) as fh:
        rows = list(csv.DictReader(fh))
    m = np.array([[float(r[k]) for k in ("n_gt", "tp", "fp", "fn")] for r in rows], dtype=np.float64)
    return m, path


def stats(m):
    tp, fp, fn = m[:, 1].sum(), m[:, 2].sum(), m[:, 3].sum()
    miss = fn / (tp + fn) if (tp + fn) else np.nan
    far = fp / (tp + fp) if (tp + fp) else np.nan
    f1 = 2 * tp / (2 * tp + fp + fn) if (2 * tp + fp + fn) else np.nan
    return miss, far, f1


def ci(samples, name):
    arr = np.array([s[i] for s in samples])
    lo, hi = np.percentile(arr, [2.5, 97.5])
    return f"  {name:<12} {np.nanmean(arr):.4f}  [{lo:.4f}, {hi:.4f}]"


if len(sys.argv) < 2:
    raise SystemExit(__doc__)

m1, p1 = load(sys.argv[1])
n = len(m1)
idx = RNG.integers(0, n, size=(B, n))
s1 = [stats(m1[i]) for i in idx]

print(f"{p1}  (n={n} images, B={B})")
print("  metric       mean    [95% CI]")
for i, nm in enumerate(["miss_rate", "false_alarm", "f1"]):
    print(ci(s1, nm))

if len(sys.argv) > 2:
    m2, p2 = load(sys.argv[2])
    if len(m2) != n:
        raise SystemExit("paired bootstrap needs the same image list")
    s2 = [stats(m2[i]) for i in idx]
    print(f"\npaired difference: {p1} minus {p2}")
    print("  metric       mean    [95% CI]")
    for i, nm in enumerate(["miss_rate", "false_alarm", "f1"]):
        d = np.array([a[i] - b[i] for a, b in zip(s1, s2)], dtype=np.float64)
        lo, hi = np.percentile(d, [2.5, 97.5])
        print(f"  {nm:<12} {np.nanmean(d):+.4f}  [{lo:+.4f}, {hi:+.4f}]")
