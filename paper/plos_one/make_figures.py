#!/usr/bin/env python3
"""Render PLOS figure TIFFs from the paper's PDF figures (macOS: uses qlmanage + Pillow)."""

import shutil
import subprocess
from pathlib import Path

from PIL import Image

PAPER = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "figures"
FIGS = [
    ("fig1_conditions.pdf", "Fig1.tif"),
    ("fig2_prspace.pdf", "Fig2.tif"),
    ("fig3_variance.pdf", "Fig3.tif"),
    ("fig4_crossdomain.pdf", "Fig4.tif"),
    ("fig5_examples.pdf", "Fig5.tif"),
]


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    tmp = Path("/tmp/plos_fig_render")
    shutil.rmtree(tmp, ignore_errors=True)
    tmp.mkdir()
    for src, dst in FIGS:
        subprocess.run(
            ["qlmanage", "-t", "-s", "2250", "-o", str(tmp), str(PAPER / "figures" / src)],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        im = Image.open(tmp / (src + ".png")).convert("RGB")
        if im.width > 2250:
            im = im.resize((2250, round(im.height * 2250 / im.width)), Image.LANCZOS)
        im.save(OUT / dst, format="TIFF", compression="tiff_lzw", dpi=(300, 300))
        print(dst, im.size)


if __name__ == "__main__":
    main()
