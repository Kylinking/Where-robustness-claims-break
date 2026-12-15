#!/usr/bin/env python3
"""Validate and rebuild the group-wise split lists from data/groups.csv."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parent
GROUPS = ROOT / "data" / "groups.csv"
SPLITS = ROOT / "data" / "splits"
SETS = ["main", "s1", "s2", "s3"]
DOMAINS = ["trashcan", "turbid"]
SPLIT_NAMES = ["train", "val", "test"]


def read_groups():
    with open(GROUPS, newline="") as fh:
        rows = list(csv.DictReader(fh))
    return rows


def validate(rows):
    errors = []
    seen = set()
    for r in rows:
        key = (r["domain"], r["image"])
        if key in seen:
            errors.append(f"duplicate image: {key}")
        seen.add(key)
    for domain in DOMAINS:
        dom_rows = [r for r in rows if r["domain"] == domain]
        for set_name in SETS:
            col = "split_main" if set_name == "main" else f"split_{set_name}"
            if not any(r[col] for r in dom_rows):
                continue
            group_split = {}
            for r in dom_rows:
                sp = r[col]
                if sp not in SPLIT_NAMES:
                    errors.append(f"bad split {sp!r} for {r['image']}")
                    continue
                g = (r["domain"], r["group_id"])
                if g in group_split and group_split[g] != sp:
                    errors.append(f"group crosses {set_name}: {g} in {group_split[g]} and {sp}")
                group_split[g] = sp
    return errors


def write_lists(rows):
    SPLITS.mkdir(parents=True, exist_ok=True)
    written = []
    for domain in DOMAINS:
        dom_rows = [r for r in rows if r["domain"] == domain]
        for set_name in SETS:
            col = "split_main" if set_name == "main" else f"split_{set_name}"
            if not any(r[col] for r in dom_rows):
                continue
            for split in SPLIT_NAMES:
                names = sorted(r["image"] for r in dom_rows if r[col] == split)
                suffix = "" if set_name == "main" else f"_{set_name}"
                path = SPLITS / f"{domain}{suffix}_{split}.txt"
                path.write_text("\n".join(names) + ("\n" if names else ""))
                written.append((path, len(names)))
    return written


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--check", action="store_true", help="validate groups and split lists only, do not rewrite")
    args = ap.parse_args()
    rows = read_groups()
    errors = validate(rows)
    if errors:
        print(f"FAIL: {len(errors)} errors")
        for e in errors[:20]:
            print("  ", e)
        raise SystemExit(1)
    groups = {(r["domain"], r["group_id"]) for r in rows}
    per_domain = {d: len({g for dom, g in groups if dom == d}) for d in DOMAINS}
    print(f"groups: {sum(per_domain.values())} total ({per_domain['trashcan']} TrashCan + {per_domain['turbid']} Turbid-floater)")
    if not args.check:
        written = write_lists(rows)
        print(f"wrote {len(written)} split lists to {SPLITS}")
        for p, n in written:
            print(f"  {p.name}: {n}")
    else:
        print("split lists not rewritten (--check)")


if __name__ == "__main__":
    main()
