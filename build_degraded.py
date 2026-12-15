"""Build controlled degradation sets from the trashcan test split.

Every operator is photometric or resolution-only, so the original labels stay
valid. Parameters are written to a manifest for the paper's protocol section.

Usage: python build_degraded.py
"""
import hashlib
import json
import os
import shutil

import cv2
import numpy as np

import sys

ROOT = os.path.dirname(os.path.abspath(__file__))
SOURCE = sys.argv[1] if len(sys.argv) > 1 else "trashcan"
if SOURCE not in ("trashcan", "turbid"):
    raise SystemExit("usage: python build_degraded.py [trashcan|turbid]")
SRC_IMG = os.path.join(ROOT, "datasets", "merged", SOURCE, "images", "test")
SRC_LBL = os.path.join(ROOT, "datasets", "merged", SOURCE, "labels", "test")
OUT = os.path.join(ROOT, "datasets", "deg" if SOURCE == "trashcan" else "deg_turbid")

LEVELS = (1, 2, 3)


def seed_for(name, level):
    h = hashlib.sha256(f"{name}-{level}".encode()).hexdigest()
    return int(h[:8], 16)


def reflection(img, level, rng):
    # Sun glint on water: bright, elongated, partly transparent patches. Kept
    # below alpha 0.4 so the frame stays recognisable at the worst level.
    h, w = img.shape[:2]
    out = img.astype(np.float32)
    for _ in range(int(1 + level)):
        cx, cy = rng.integers(0, w), rng.integers(0, h)
        ax = int(w * (0.05 + 0.03 * level))
        ay = max(2, int(ax * 0.35))
        mask = np.zeros((h, w), np.float32)
        cv2.ellipse(mask, (int(cx), int(cy)), (ax, ay), int(rng.integers(-20, 20)), 0, 360, 1.0, -1)
        mask = cv2.GaussianBlur(mask, (0, 0), sigmaX=max(1.0, w * 0.008))
        alpha = 0.12 + 0.08 * level
        out = out * (1 - mask[..., None] * alpha) + 255.0 * mask[..., None] * alpha
    return np.clip(out, 0, 255).astype(np.uint8)


def dark(img, level, rng):
    # exponent above 1 darkens; below 1 would brighten, which is the wrong direction
    gamma = 1.0 + 0.9 * level
    lut = np.array([((i / 255.0) ** gamma) * 255 for i in range(256)], np.uint8)
    out = cv2.LUT(img, lut).astype(np.float32)
    noise = rng.normal(0, 4 * level, out.shape).astype(np.float32)
    out = np.clip(out + noise, 0, 255)
    out[..., 0] = np.clip(out[..., 0] * 1.05, 0, 255)
    return out.astype(np.uint8)


def rain(img, level, rng):
    h, w = img.shape[:2]
    fog = np.full_like(img, 210, dtype=np.float32)
    out = img.astype(np.float32) * (1 - 0.16 * level) + fog * (0.16 * level)
    for _ in range(int(120 * level)):
        x, y = rng.integers(0, w), rng.integers(0, h)
        length = int(rng.integers(8, 20))
        cv2.line(out, (int(x), int(y)), (int(x + length * 0.3), int(y + length)),
                 (235, 235, 235), thickness=1)
    return np.clip(out, 0, 255).astype(np.uint8)


def turbid(img, level, rng):
    h, w = img.shape[:2]
    tint = np.array([150, 175, 150], np.float32)
    alpha = 0.10 + 0.10 * level
    out = img.astype(np.float32) * (1 - alpha) + tint * alpha
    mean = out.mean()
    contrast = 1.0 - 0.12 * level
    out = (out - mean) * contrast + mean
    return np.clip(out, 0, 255).astype(np.uint8)


def small(img, level, rng):
    scale = {1: 0.65, 2: 0.52, 3: 0.40}[level]
    h, w = img.shape[:2]
    return cv2.resize(img, (max(32, int(w * scale)), max(32, int(h * scale))),
                      interpolation=cv2.INTER_AREA)


OPERATORS = {
    "reflection": (reflection, "specular highlight, alpha 0.12+0.08*level, 1+level ellipses"),
    "dark": (dark, "gamma 1+0.9*level, gaussian noise sigma 4*level"),
    "rain": (rain, "fog blend 0.16*level, 120*level rain streaks"),
    "turbid": (turbid, "tint blend 0.10+0.10*level, contrast 1-0.12*level"),
    "small": (small, "downscale 0.65/0.52/0.40"),
}

os.makedirs(OUT, exist_ok=True)
images = sorted(f for f in os.listdir(SRC_IMG) if f.lower().endswith((".jpg", ".jpeg", ".png")))
manifest = {"source": os.path.relpath(SRC_IMG, ROOT), "images": len(images), "conditions": {}}

for name, (fn, desc) in OPERATORS.items():
    manifest["conditions"][name] = {"operator": desc, "levels": {}}
    for level in LEVELS:
        tag = f"{name}_l{level}"
        img_dir = os.path.join(OUT, tag, "images")
        lbl_dir = os.path.join(OUT, tag, "labels")
        os.makedirs(img_dir, exist_ok=True)
        os.makedirs(lbl_dir, exist_ok=True)
        rng = np.random.default_rng(seed_for(name, level))
        for f in images:
            img = cv2.imread(os.path.join(SRC_IMG, f), cv2.IMREAD_COLOR)
            if img is None:
                continue
            cv2.imwrite(os.path.join(img_dir, f), fn(img, level, rng), [cv2.IMWRITE_JPEG_QUALITY, 95])
            lbl = os.path.join(SRC_LBL, os.path.splitext(f)[0] + ".txt")
            dst = os.path.join(lbl_dir, os.path.splitext(f)[0] + ".txt")
            if os.path.exists(lbl):
                shutil.copyfile(lbl, dst)
            else:
                open(dst, "w").close()
        with open(os.path.join(OUT, tag + ".yaml"), "w") as fh:
            fh.write(f"path: {os.path.join(OUT, tag)}\ntrain: images\nval: images\n"
                     "nc: 1\nnames: ['floater']\n")
        manifest["conditions"][name]["levels"][str(level)] = tag

with open(os.path.join(OUT, "manifest.json"), "w") as fh:
    json.dump(manifest, fh, indent=1, ensure_ascii=False)
print(json.dumps({"images": len(images), "sets": len(OPERATORS) * len(LEVELS)}, ensure_ascii=False))
