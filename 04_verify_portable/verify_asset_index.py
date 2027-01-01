#!/usr/bin/python3.10
import hashlib, re, sys
from pathlib import Path

import os
B = Path(os.environ.get("IZ_DELIVERY_ROOT", str(Path(__file__).resolve().parent.parent)))
bad = 0; n = 0
for sec in ["01_paper", "02_repro_pkg", "03_evidence", "04_verify", "05_cognition"]:
    d = B / sec
    for line in (d / "INDEX.md").read_text(encoding="utf-8").splitlines():
        if not line.startswith("| ") or not re.match(r"^\| \d+ \|", line):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        rel = cells[1].strip("`"); size = int(cells[2]); sha = cells[3].strip("`")
        p = d / rel
        n += 1
        if not p.is_file():
            print("MISSING", sec, rel); bad += 1; continue
        h = hashlib.sha256(p.read_bytes()).hexdigest()
        if h != sha or p.stat().st_size != size:
            print("MISMATCH", sec, rel, p.stat().st_size, size, h[:12], sha[:12]); bad += 1
print("checked=%d bad=%d" % (n, bad))
sys.exit(1 if bad else 0)
