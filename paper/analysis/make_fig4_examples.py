"""Render Fig. 4: level-3 night and reflection examples from the underwater domain."""

import json
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from PIL import Image

PAPER = Path(__file__).resolve().parents[1]
SOURCES = PAPER / "figures" / "fig4_examples.json"
OUT = PAPER / "figures"

COLORS = {"yolo12n": "#00A6FF", "rtdetr": "#FF7A00"}


def draw_box(ax, box, color, linestyle="-"):
    ax.add_patch(
        Rectangle(
            (box[0], box[1]),
            box[2] - box[0],
            box[3] - box[1],
            fill=False,
            edgecolor=color,
            linewidth=1.5,
            linestyle=linestyle,
        )
    )


def main():
    records = json.loads(SOURCES.read_text())
    fig, axes = plt.subplots(2, 2, figsize=(6.6, 6.7), dpi=200)
    for ax, rec in zip(axes.ravel(), records):
        img = Image.open(PAPER / "figures" / "fig4_examples" / rec["image"])
        ax.imshow(img)
        for box in rec["gt"]:
            draw_box(ax, box, "#39FF14", linestyle=(0, (3, 2)))
        for key in ("yolo12n", "rtdetr"):
            for p in rec["preds"][key]:
                draw_box(ax, p["xyxy"], COLORS[key])
        ax.set_title(f"({rec['panel']}) {rec['title']}", loc="left", fontsize=8.5, pad=3)
        ax.set_xticks([])
        ax.set_yticks([])
        for spine in ax.spines.values():
            spine.set_visible(False)

    handles = [
        Line2D([0], [0], color="#39FF14", lw=1.5, ls=(0, (3, 2)), label="Ground truth"),
        Line2D([0], [0], color=COLORS["yolo12n"], lw=1.5, label="YOLOv12n"),
        Line2D([0], [0], color=COLORS["rtdetr"], lw=1.5, label="RT-DETR-l"),
    ]
    fig.legend(
        handles=handles,
        loc="lower center",
        ncol=3,
        frameon=False,
        fontsize=8.5,
        handlelength=2.0,
        columnspacing=1.6,
        bbox_to_anchor=(0.5, 0.005),
    )
    fig.subplots_adjust(left=0.01, right=0.99, top=0.95, bottom=0.07, wspace=0.03, hspace=0.16)
    for suffix in ("pdf", "png"):
        path = OUT / f"fig4_examples.{suffix}"
        fig.savefig(path, bbox_inches="tight", facecolor="white")
        print("wrote", path)
    plt.close(fig)


if __name__ == "__main__":
    main()
