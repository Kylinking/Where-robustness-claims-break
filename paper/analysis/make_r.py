"""Compute the clean-mAP50 vs RR correlation reported in the Discussion."""

import csv
import glob
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[2]
DEG = ROOT / "runs" / "deg"

# The 16 checkpoints with a clean score and all 15 degraded conditions.
# Domain 1: 13 checkpoints, including three YOLOv12n+FSE seeds.
DOMAIN1 = [
    "y8n_s0", "y8n_s1", "y10n_s0", "y10n_seed1", "y11n_s0", "y11n_s1",
    "y12n_vanilla", "y12n_vanilla_s1", "y12n_vanilla_s2",
    "tc_s0", "tc_s0_seed1", "tc_s0_seed2", "rtdetr_l_s0",
]
# Domain 2: three seed-0 checkpoints.
DOMAIN2 = ["turbid_y8n", "turbid_y11n", "tb_s0"]


def load():
    data = {}
    for fn in glob.glob(str(DEG / "*.csv")):
        with open(fn) as fh:
            reader = csv.DictReader(fh)
            if not {"model", "condition", "map50"}.issubset(reader.fieldnames or []):
                continue
            for row in reader:
                data.setdefault(row["model"], {})[row["condition"]] = float(row["map50"])
    return data


def pearson(xs, ys):
    return float(np.corrcoef(xs, ys)[0, 1])


def main():
    data = load()
    rows = []
    for domain, models in (("Domain 1", DOMAIN1), ("Domain 2", DOMAIN2)):
        for m in models:
            d = data[m]
            if "clean" not in d or len([k for k in d if k != "clean"]) != 15:
                raise SystemExit(f"{m}: expected clean + 15 conditions, got {len(d)}")
            mpc = float(np.mean([v for k, v in d.items() if k != "clean"]))
            rows.append({"domain": domain, "checkpoint": m, "clean": f"{d['clean']:.4f}", "mpc": f"{mpc:.4f}", "rr": f"{mpc / d['clean']:.4f}",
                         "_clean": d["clean"], "_rr": mpc / d["clean"]})

    with open(DEG / "pearson_checkpoints.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["domain", "checkpoint", "clean", "mpc", "rr"], extrasaction="ignore")
        w.writeheader(); w.writerows(rows)

    summary = []
    for name, subset in (("D1", [r for r in rows if r["domain"] == "Domain 1"]),
                         ("D2", [r for r in rows if r["domain"] == "Domain 2"]),
                         ("pooled", rows)):
        clean = np.array([r["_clean"] for r in subset])
        rr = np.array([r["_rr"] for r in subset])
        summary.append({
            "sample": name, "n": len(subset), "r": f"{pearson(clean, rr):.4f}",
            "clean_min": f"{clean.min():.4f}", "clean_max": f"{clean.max():.4f}",
            "rr_min": f"{rr.min():.4f}", "rr_max": f"{rr.max():.4f}",
        })
    with open(DEG / "pearson_summary.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["sample", "n", "r", "clean_min", "clean_max", "rr_min", "rr_max"])
        w.writeheader(); w.writerows(summary)

    for r in summary:
        print(f"{r['sample']}: n={r['n']}, r={r['r']}")
    print(f"wrote {DEG / 'pearson_checkpoints.csv'} and pearson_summary.csv")


if __name__ == "__main__":
    main()
