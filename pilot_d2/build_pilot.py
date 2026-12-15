#!/usr/bin/env python3
"""Pilot: map Turbid-floater images to local raw sources and audit near-duplicates."""

import csv
import hashlib
import re
from collections import Counter, defaultdict
from pathlib import Path

import numpy as np
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
LOCAL = ROOT / "datasets" / "local" / "turbid"
TURBID = LOCAL / "Turbid-floater" / "images"
OUT = ROOT / "pilot_d2"
OUT.mkdir(exist_ok=True)

EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def dhash(path):
    im = Image.open(path).convert("L").resize((9, 8), Image.Resampling.LANCZOS)
    a = np.asarray(im, dtype=np.uint8)
    bits = 0
    for y in range(8):
        for x in range(8):
            bits = (bits << 1) | int(a[y, x] > a[y, x + 1])
    return bits


def norm(name):
    s = name.lower()
    s = re.sub(r"\.(jpg|jpeg|png|bmp|webp)$", "", s)
    s = s.replace(" ", "_").replace("-", "_")
    s = re.sub(r"_+", "_", s).strip("_")
    return s


def source_variants(p):
    base = norm(p.name)
    out = {base}
    out.add(re.sub(r"\(\d+\)$", "", base))
    out.add(re.sub(r"_\d+$", "", base))
    ts = re.search(r"(20\d{12})", p.name)
    if ts:
        out.add(ts.group(1))
        out.add("微信图片_" + ts.group(1))
    m = re.match(r"图片(\d+)", p.name)
    if m:
        out.add("-" + m.group(1) + "-")
        out.add(m.group(1))
    return {v for v in out if v}


def d2_variants(p):
    s = p.name.split(".rf.")[0]
    s = norm(s)
    s = re.sub(r"_(jpg|jpeg|png|bmp|webp)$", "", s)
    s = re.sub(r"_+", "_", s).strip("_")
    out = {s}
    out.add(re.sub(r"(_\d+)+$", "", s))
    out.add(re.sub(r"^(imported_)?_+", "", s))
    ts = re.search(r"(20\d{12})", s)
    if ts:
        out.add(ts.group(1))
    m = re.match(r"_(\d+)_?", s)
    if m:
        out.add("图片" + m.group(1))
    return {v for v in out if v}


def family(p):
    rel = p.relative_to(LOCAL)
    return rel.parts[0]


def main():
    split = {}
    for sp in ["train", "val", "test"]:
        for line in open(ROOT / "data" / "splits" / f"turbid_{sp}.txt"):
            n = Path(line.strip()).name
            if n: split[n] = sp
    d2 = sorted(TURBID.rglob("*.jpg"))
    src = []
    for d in sorted(LOCAL.iterdir()):
        if not d.is_dir() or d.name.startswith("Turbid-floater"):
            continue
        for p in d.rglob("*"):
            if p.suffix.lower() in EXT:
                src.append(p)
    print("D2", len(d2), "source files", len(src))
    md5 = defaultdict(list)
    for p in src:
        md5[hashlib.md5(p.read_bytes()).hexdigest()].append(p)
    idx = defaultdict(list)
    for p in src:
        for v in source_variants(p):
            idx[v].append(p)
    # source dHashes are computed lazily for disambiguation
    shash = {}
    def sd(p):
        if p not in shash:
            shash[p] = dhash(p)
        return shash[p]
    dh2 = {p: dhash(p) for p in d2}
    rows = []
    fam_counts = Counter()
    seq_groups = defaultdict(set)
    for p in d2:
        n = p.name
        md = hashlib.md5(p.read_bytes()).hexdigest()
        cands = md5.get(md, [])
        method = "md5" if cands else ""
        if not cands:
            pool = []
            for v in d2_variants(p):
                pool.extend(idx.get(v, []))
            # unique, stable order
            pool = list(dict.fromkeys(pool))
            if pool:
                cands = pool
                method = "name"
        if cands:
            best = min(cands, key=lambda q: int((dh2[p] ^ sd(q)).bit_count()))
            fam = family(best)
            if method == "name" and len(cands) > 1:
                method = "name+dhash"
            rel = str(best.relative_to(LOCAL))
            if fam == "from_ji":
                gtype = "sequence"
                grp = "ji:" + best.parent.name
            elif fam == "from_kunming":
                gtype = "sequence"
                ts = re.search(r"(20\d{12})", best.name)
                grp = "km:" + (ts.group(1) if ts else best.stem)
            elif fam in {"from_baidu", "from_google", "from_bilibili"}:
                gtype = "web"
                grp = fam + ":" + norm(best.name)
            else:
                gtype = "public_dataset"
                grp = "unknown"
            seq_groups[grp].add(n)
        else:
            fam, rel, gtype, grp, method = "unmapped", "", "unmapped", "unknown", "none"
        fam_counts[fam] += 1
        rows.append({
            "image": n, "current_split": split.get(n, ""), "source_family": fam,
            "source_path": rel, "match_method": method, "group_type": gtype,
            "candidate_group": grp,
        })

    with open(OUT / "source_mapping.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["image", "current_split", "source_family", "source_path", "match_method", "group_type", "candidate_group"])
        w.writeheader(); w.writerows(rows)

    # dHash clusters at thresholds 0, 2, 3
    names = [p.name for p in d2]
    hs = np.array([dh2[p] for p in d2], dtype=np.uint64)
    n = len(hs)
    parent = list(range(n))
    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]; x = parent[x]
        return x
    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb: parent[rb] = ra
    for i in range(n):
        for j in np.nonzero(np.bitwise_count(hs[i] ^ hs[i + 1:]) == 0)[0]:
            union(i, i + 1 + int(j))
    comp0 = defaultdict(list)
    for i in range(n): comp0[find(i)].append(i)
    cid0, size0, cross0 = {}, {}, {}
    for c, (root, v) in enumerate(sorted(comp0.items(), key=lambda kv: -len(kv[1]))):
        sps = {split.get(names[i], "") for i in v}
        for i in v:
            cid0[names[i]] = c
            size0[names[i]] = len(v)
            cross0[names[i]] = len(sps) > 1
    # threshold 2 and 3 separately
    def clusters(th):
        parent[:] = range(n)
        for i in range(n):
            for j in np.nonzero(np.bitwise_count(hs[i] ^ hs[i + 1:]) <= th)[0]:
                union(i, i + 1 + int(j))
        comp = defaultdict(list)
        for i in range(n): comp[find(i)].append(i)
        cid, sz, cr = {}, {}, {}
        for c, (root, v) in enumerate(sorted(comp.items(), key=lambda kv: -len(kv[1]))):
            sps = {split.get(names[i], "") for i in v}
            for i in v:
                cid[names[i]] = c; sz[names[i]] = len(v); cr[names[i]] = len(sps) > 1
        return cid, sz, cr
    cid2, size2, cross2 = clusters(2)
    cid3, size3, cross3 = clusters(3)
    with open(OUT / "near_duplicate_clusters.csv", "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["image", "current_split", "cluster_d0", "size_d0", "cross_d0", "cluster_d2", "size_d2", "cross_d2", "cluster_d3", "size_d3", "cross_d3"])
        w.writeheader()
        for p in d2:
            n = p.name
            w.writerow({"image": n, "current_split": split.get(n, ""), "cluster_d0": cid0[n], "size_d0": size0[n], "cross_d0": cross0[n], "cluster_d2": cid2[n], "size_d2": size2[n], "cross_d2": cross2[n], "cluster_d3": cid3[n], "size_d3": size3[n], "cross_d3": cross3[n]})

    # summary
    matched = sum(1 for r in rows if r["source_family"] != "unmapped")
    gtype = Counter(r["group_type"] for r in rows)
    seq = Counter(r["source_family"] for r in rows if r["group_type"] == "sequence")
    def cross_clusters(cross, cid):
        by = defaultdict(list)
        for nm, flag in cross.items():
            if flag: by[cid[nm]].append(nm)
        return by
    cross0c = cross_clusters(cross0, cid0)
    cross2c = cross_clusters(cross2, cid2)
    cross3c = cross_clusters(cross3, cid3)
    print("matched", matched, "/", len(rows), "md5", sum(1 for r in rows if r["match_method"]=="md5"))
    print("families", fam_counts.most_common())
    print("group types", dict(gtype), "sequence families", dict(seq))
    print("clusters d0", len({cid0[n] for n in names}), "cross", len(cross0c), "d2 cross", len(cross2c), "d3 cross", len(cross3c))
    with open(OUT / "summary.txt", "w") as fh:
        fh.write(f"D2 images: {len(rows)}\n")
        fh.write(f"matched source: {matched} ({matched/len(rows):.1%}); exact md5: {sum(1 for r in rows if r['match_method']=='md5')}\n")
        fh.write(f"families: {dict(fam_counts)}\n")
        fh.write(f"group types: {dict(gtype)}\n")
        fh.write(f"sequence families: {dict(seq)}\n")
        fh.write(f"dHash-0 clusters: {len({cid0[n] for n in names})}, cross-split clusters: {len(cross0c)}\n")
        fh.write(f"dHash<=2 clusters: {len({cid2[n] for n in names})}, cross-split clusters: {len(cross2c)}\n")
        fh.write(f"dHash<=3 clusters: {len({cid3[n] for n in names})}, cross-split clusters: {len(cross3c)}\n")
        for label, by in [("d0", cross0c), ("d2", cross2c)]:
            fh.write(f"\n{label} cross-split examples:\n")
            for c, v in list(by.items())[:10]:
                fh.write("  " + ", ".join(f"{split.get(x)}:{x}" for x in v) + "\n")
    print("wrote", OUT)


if __name__ == "__main__":
    main()
