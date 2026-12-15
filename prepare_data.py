#!/usr/bin/env python3
"""Assemble the merged datasets from downloaded source images and released labels/splits."""

import argparse
import os
import shutil
import zipfile
from pathlib import Path

ROOT = Path(__file__).resolve().parent
IMG_EXTS = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def index_images(raw: Path):
    index = {}
    for p in raw.rglob("*"):
        if p.is_file() and p.suffix.lower() in IMG_EXTS:
            index.setdefault(p.name, []).append(p)
    return index


def read_names(path: Path):
    return [x.strip() for x in path.read_text().splitlines() if x.strip()]


def place(src: Path, dst: Path, copy: bool):
    dst.parent.mkdir(parents=True, exist_ok=True)
    if dst.exists() or dst.is_symlink():
        dst.unlink()
    if copy:
        shutil.copy2(src, dst)
    else:
        os.symlink(src.resolve(), dst)


def write_yaml(dataset_dir: Path, yaml_path: Path):
    yaml_path.write_text(
        f"path: {dataset_dir.resolve()}\n"
        "train: images/train\n"
        "val: images/val\n"
        "test: images/test\n"
        "nc: 1\n"
        "names: ['floater']\n"
    )


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--trashcan-raw", required=True,
                    help="path to the downloaded Roboflow TrashCan v2 export (contains train/valid/test)")
    ap.add_argument("--turbid-raw", required=True,
                    help="path to the downloaded Turbid-floater folder (contains images/train,val)")
    ap.add_argument("--out", default=str(ROOT / "datasets"),
                    help="output datasets directory (default: ./datasets)")
    ap.add_argument("--copy", action="store_true",
                    help="copy images instead of symlinking them")
    ap.add_argument("--skip-alt", action="store_true",
                    help="skip the three alternative TrashCan splits")
    args = ap.parse_args()

    out = Path(args.out).resolve()
    out.mkdir(parents=True, exist_ok=True)
    print(f"[1/4] extracting released labels into {out}")
    with zipfile.ZipFile(ROOT / "data" / "labels.zip") as z:
        z.extractall(out)

    tc_raw = index_images(Path(args.trashcan_raw))
    tb_raw = index_images(Path(args.turbid_raw))
    for name, idx in (("TrashCan", tc_raw), ("Turbid-floater", tb_raw)):
        dups = [k for k, v in idx.items() if len(v) > 1]
        print(f"      {name}: {len(idx)} unique image names" + (f", {len(dups)} duplicated names" if dups else ""))

    print("[2/4] linking main splits")
    missing = []
    for dom, raw in (("trashcan", tc_raw), ("turbid", tb_raw)):
        for split in ("train", "val", "test"):
            names = read_names(ROOT / "data" / "splits" / f"{dom}_{split}.txt")
            for n in names:
                if n not in raw:
                    missing.append((dom, split, n))
                    continue
                place(raw[n][0], out / "merged" / dom / "images" / split / n, args.copy)
                lb = out / "merged" / dom / "labels" / split / (Path(n).stem + ".txt")
                if not lb.exists():
                    missing.append((dom, split, "label:" + n))
            print(f"      {dom}/{split}: {len(names)} images")

    if missing:
        print(f"ERROR: {len(missing)} images or labels were not found; first 10:")
        for x in missing[:10]:
            print("      ", x)
        raise SystemExit(1)

    write_yaml(out / "merged" / "trashcan", out / "merged" / "trashcan.yaml")
    write_yaml(out / "merged" / "turbid", out / "merged" / "turbid.yaml")

    if not args.skip_alt:
        print("[3/4] linking the three alternative TrashCan splits")
        labels = {p.name: p for p in (out / "merged" / "trashcan" / "labels").rglob("*.txt")}
        for i in (1, 2, 3):
            base = out / "var" / f"trashcan_s{i}"
            for split in ("train", "val", "test"):
                names = read_names(ROOT / "data" / "splits" / f"trashcan_s{i}_{split}.txt")
                for n in names:
                    if n not in tc_raw:
                        missing.append(("trashcan", f"s{i}_{split}", n))
                        continue
                    place(tc_raw[n][0], base / "images" / split / n, args.copy)
                    lab = labels.get(Path(n).stem + ".txt")
                    if lab is None:
                        missing.append(("trashcan", f"s{i}_{split}", "label:" + n))
                        continue
                    dst = base / "labels" / split / lab.name
                    dst.parent.mkdir(parents=True, exist_ok=True)
                    shutil.copyfile(lab, dst)
                print(f"      trashcan_s{i}/{split}: {len(names)} images")
            write_yaml(base, base / f"trashcan_s{i}.yaml")
        if missing:
            print(f"ERROR: {len(missing)} items were not found; first 10:")
            for x in missing[:10]:
                print("      ", x)
            raise SystemExit(1)

    print("[4/4] done")
    print(f"      datasets under {out}")
    print("      next: python build_degraded.py trashcan; python build_degraded.py turbid")


if __name__ == "__main__":
    main()
