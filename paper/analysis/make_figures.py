"""Generate Fig 1, 2, 4 from runs/deg CSVs. Vector PDF, paper-ready."""
import csv
import glob
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DEG = ROOT / "runs" / "deg"
BOX = DEG / "boxes"
OUT = ROOT / "paper" / "figures"
OUT.mkdir(parents=True, exist_ok=True)

plt.rcParams.update({
    "font.family": "serif",
    "mathtext.fontset": "stix",
    "font.size": 9,
    "axes.labelsize": 9,
    "axes.titlesize": 9,
    "legend.fontsize": 7.5,
    "xtick.labelsize": 8,
    "ytick.labelsize": 8,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "pdf.fonttype": 42,
})

CONDS = ["reflection", "dark", "rain", "turbid", "small"]
LABEL = {"reflection": "Reflection", "dark": "Night", "rain": "Rain/fog",
         "turbid": "Turbidity", "small": "Small object"}

MODELS = [
    ("y8n_s0", "YOLOv8n", "#1f77b4"),
    ("y10n_s0", "YOLOv10n", "#ff7f0e"),
    ("y11n_s0", "YOLOv11n", "#2ca02c"),
    ("y12n_vanilla", "YOLOv12n", "#d62728"),
    ("tc_s0", "YOLOv12n+FSE", "#9467bd"),
    ("rtdetr_l_s0", "RT-DETR-l", "#7f7f7f"),
]

# Second visual channel for each detector, so the six-line plots also work in
# grayscale and for colour-vision-deficient readers.
STYLE = {
    "y8n_s0": ("o", "-"),
    "y10n_s0": ("s", "--"),
    "y11n_s0": ("^", "-."),
    "y12n_vanilla": ("D", ":"),
    "tc_s0": ("v", (0, (4, 1, 1, 1))),
    "rtdetr_l_s0": ("P", (0, (6, 1))),
}

def load_matrices():
    m = {}
    for fn in glob.glob(str(DEG / "*.csv")):
        with open(fn) as fh:
            reader = csv.DictReader(fh)
            fields = reader.fieldnames or []
            if not {"model", "condition", "map50"}.issubset(fields):
                continue
            for r in reader:
                m.setdefault(r["model"], {})[r["condition"]] = float(r["map50"])
    return m


def fig1(m):
    fig, axes = plt.subplots(2, 3, figsize=(7.2, 4.2))
    axes = axes.ravel()
    for ax, cond in zip(axes, CONDS):
        xs = [0, 1, 2, 3]
        for key, name, col in MODELS:
            d = m.get(key)
            if not d or "clean" not in d:
                continue
            ys = [d["clean"]] + [d.get("%s_l%d" % (cond, l)) for l in (1, 2, 3)]
            if any(v is None for v in ys):
                continue
            mk, ls = STYLE[key]
            ax.plot(xs, ys, marker=mk, linestyle=ls, color=col, ms=3.2, lw=1.2, label=name)
        ax.set_title(LABEL[cond])
        ax.set_xticks(xs)
        ax.set_xticklabels(["clean", "L1", "L2", "L3"])
        ax.set_ylim(0.05, 0.52)
        ax.grid(alpha=0.25, lw=0.5)
    axes[0].set_ylabel("mAP50")
    axes[3].set_ylabel("mAP50")
    handles, labels = axes[0].get_legend_handles_labels()
    axes[5].axis("off")
    axes[5].legend(handles, labels, loc="center", frameon=False)
    fig.tight_layout()
    p = OUT / "fig1_conditions.pdf"
    fig.savefig(p, bbox_inches="tight")
    fig.savefig(OUT / "fig1_conditions.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("wrote", p)

def box_stats(prefix):
    out = {}
    for p in glob.glob(str(BOX / (prefix + "__*.csv"))):
        cond = Path(p).stem.split("__", 1)[1]
        s = {"tp": 0.0, "fp": 0.0, "fn": 0.0}
        with open(p) as f:
            for r in csv.DictReader(f):
                for k in s:
                    s[k] += float(r[k])
        miss = s["fn"] / (s["tp"] + s["fn"]) if (s["tp"] + s["fn"]) else np.nan
        fa = s["fp"] / (s["tp"] + s["fp"]) if (s["tp"] + s["fp"]) else np.nan
        out[cond] = (miss, fa)
    return out


def fig2():
    fig, ax = plt.subplots(figsize=(4.8, 4.3))
    for key, name, col in MODELS:
        b = box_stats(key)
        if "clean" not in b:
            continue
        mk, ls = STYLE[key]
        cx, cy = b["clean"]
        ax.plot(cx, cy, marker=mk, linestyle="none", mfc="white", mec=col, ms=7, mew=1.4, zorder=5)
        for cond in CONDS:
            k = cond + "_l3"
            if k not in b:
                continue
            x, y = b[k]
            ax.annotate("", xy=(x, y), xytext=(cx, cy),
                        arrowprops=dict(arrowstyle="->", color=col, lw=0.9, alpha=0.75, linestyle=ls))
            ax.plot(x, y, marker=mk, linestyle="none", color=col, ms=4.5, zorder=6)
    ax.set_xlabel("miss rate  FN/(TP+FN)")
    ax.set_ylabel("false-alarm rate  FP/(TP+FP)")
    ax.grid(alpha=0.25, lw=0.5)
    ax.set_xlim(0.35, 0.95)
    ax.set_ylim(0.3, 0.85)
    note = "hollow = clean, filled = level 3"
    ax.text(0.02, 0.98, note, transform=ax.transAxes, va="top", fontsize=7.5,
            bbox=dict(fc="white", ec="none", alpha=0.8))
    handles = [plt.Line2D([0], [0], color=col, marker=STYLE[key][0], linestyle=STYLE[key][1], ms=4, lw=1.0, label=name)
               for key, name, col in MODELS]
    fig.legend(handles=handles, loc="upper center", bbox_to_anchor=(0.5, 0.0),
               ncol=3, frameon=False, fontsize=6.5, handlelength=1.2,
               columnspacing=0.8, handletextpad=0.3)
    fig.tight_layout()
    p = OUT / "fig2_prspace.pdf"
    fig.savefig(p, bbox_inches="tight")
    fig.savefig(OUT / "fig2_prspace.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("wrote", p)

def fig4(m):
    pairs = [("y8n_s0", "turbid_y8n", "YOLOv8n"),
             ("y11n_s0", "turbid_y11n", "YOLOv11n"),
             ("y12n_vanilla", "tb_s0", "YOLOv12n")]
    fig, axes = plt.subplots(1, 3, figsize=(9.0, 2.9), sharey=True)
    x = np.arange(len(CONDS))
    w = 0.36
    for ax, (a, b, name) in zip(axes, pairs):
        ca = m[a]["clean"]
        cb = m[b]["clean"]
        da = [ca - m[a][c + "_l3"] for c in CONDS]
        db = [cb - m[b][c + "_l3"] for c in CONDS]
        ax.bar(x - w / 2, da, w, label="Domain 1 (underwater ROV)", color="#4c72b0")
        ax.bar(x + w / 2, db, w, label="Domain 2 (turbid surface)", color="#dd8452")
        ax.set_xticks(x)
        ax.set_xticklabels([LABEL[c] for c in CONDS], rotation=20, ha="right")
        ax.set_title(name)
        ax.axhline(0, color="k", lw=0.6)
        ax.grid(axis="y", alpha=0.25, lw=0.5)
    axes[0].set_ylabel("absolute mAP50 drop (clean minus L3)")
    handles, labels = axes[0].get_legend_handles_labels()
    fig.legend(handles, labels, loc="upper center", bbox_to_anchor=(0.5, -0.20),
               ncol=2, frameon=False)
    fig.tight_layout()
    p = OUT / "fig4_crossdomain.pdf"
    fig.savefig(p, bbox_inches="tight")
    fig.savefig(OUT / "fig4_crossdomain.png", dpi=160, bbox_inches="tight")
    plt.close(fig)
    print("wrote", p)


if __name__ == "__main__":
    M = load_matrices()
    fig1(M)
    fig2()
    fig4(M)
