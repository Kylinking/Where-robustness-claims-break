"""Fig 3: variance components (split, seed, architecture) as standard deviations."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from pathlib import Path

OUT = Path(__file__).resolve().parents[2] / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({"font.family": "serif", "mathtext.fontset": "stix",
                     "font.size": 9, "axes.spines.top": False,
                     "axes.spines.right": False, "pdf.fonttype": 42})

labels = [
    "split (4 group-wise)",
    "seed: RT-DETR-l (2)",
    "seed: YOLOv11n (2)",
    "seed: YOLOv10n (2)",
    "seed: YOLOv12n (3)",
    "seed: YOLOv12n+FSE (3)",
    "seed: YOLOv8n (2)",
    "between-architecture (6 means)",
]
values = [0.0772, 0.0185, 0.0206, 0.0159, 0.0145, 0.0039, 0.0044, 0.0072]
colors = ["#c44e52", "#4c72b0", "#4c72b0", "#4c72b0", "#4c72b0", "#4c72b0", "#4c72b0", "#8172b2"]

fig, ax = plt.subplots(figsize=(4.8, 3.0))
y = range(len(labels))
ax.barh(list(y), values, color=colors, height=0.6)
ax.set_yticks(list(y))
ax.set_yticklabels(labels)
ax.invert_yaxis()
ax.set_xlabel("standard deviation of clean mAP50")
ax.set_xlim(0, 0.088)
for i, v in enumerate(values):
    ax.text(v + 0.001, i, "%.3f" % v, va="center", fontsize=8)
fig.tight_layout()
fig.savefig(OUT / "fig3_variance.pdf", bbox_inches="tight")
fig.savefig(OUT / "fig3_variance.png", dpi=160, bbox_inches="tight")
print("wrote", OUT / "fig3_variance.pdf")
