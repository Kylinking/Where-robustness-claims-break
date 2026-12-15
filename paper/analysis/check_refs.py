"""Fail fast on undefined references or citations before a compile wastes a bundle download."""
import re, glob, sys
from pathlib import Path

root = Path(__file__).resolve().parents[1]
text = (root / "main.tex").read_text()
for f in glob.glob(str(root / "sections" / "*.tex")) + glob.glob(str(root / "tables" / "*.tex")):
    text += Path(f).read_text()

labels = set(re.findall(r"\\label\{([^}]+)\}", text))
refs = set(re.findall(r"\\ref\{([^}]+)\}", text))
bib = set(re.findall(r"@\w+\{([^,]+),", (root / "refs.bib").read_text()))
cites = set()
for group in re.findall(r"\\cite[pt]?\{([^}]+)\}", text):
    cites.update(k.strip() for k in group.split(","))

bad = 0
for name, missing in (("refs", refs - labels), ("cites", cites - bib)):
    if missing:
        bad = 1
        print("UNDEFINED", name, sorted(missing))
for extra in (labels - refs,):
    if extra:
        print("note: labels never referenced:", sorted(extra))
sys.exit(bad)