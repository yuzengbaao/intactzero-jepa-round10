#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""Round-2 input supplementation (bulk): copy missing files of the 42 failing
scripts' task dirs from round9 into the package, anonymizing text with the
round-1 rule; skip large datasets/weights/archives/caches."""
import json, os, sys
sys.path.insert(0, "<HOME>/.hermes/cache/scratch")
import r2_tools as T

TASKS = ["D2", "E1", "E2", "G2", "N3", "P11", "P6", "P8", "P5B", "P5C", "P7",
         "PAPER", "PAPER_20261230", "PAPER_RULES", "R4", "R6", "R9_2", "R9_3",
         "R9_4", "R9_5", "S1", "S1_SEEDS", "V2", "VIZ", "ORG", "P9", "P10"]
SKIP_EXT = {".h5", ".pt", ".zip", ".tgz", ".pdf", ".mp4"}


def keep(t, rel):
    if os.path.splitext(rel)[1].lower() in SKIP_EXT:
        return False
    if "/cache/" in rel:
        return False
    if t == "S1_SEEDS" and rel.startswith("samples/"):
        return False
    if t == "P6" and rel.startswith("raw/"):
        return False
    if t == "P8" and rel.endswith(".tar.gz"):
        return False
    return True


def main():
    recs = []
    for t in TASKS:
        r9 = os.path.join(T.R9, t)
        if not os.path.isdir(r9):
            print("no_r9", t)
            continue
        for dp, dn, fn in os.walk(r9):
            for f in sorted(fn):
                p = os.path.join(dp, f)
                rel = os.path.relpath(p, r9).replace(os.sep, "/")
                if not keep(t, rel):
                    continue
                if os.path.islink(p) and not os.path.exists(p):
                    continue
                dest = t + "/" + rel
                if os.path.exists(os.path.join(T.PKG, dest)):
                    continue
                try:
                    st, old, new = T.add_rel(dest, recs)
                except FileNotFoundError:
                    continue
                if st not in ("copied_anonymized", "copied_text", "copied_binary"):
                    print("SKIP", st, dest)
    out = T.R10 + "/evidence/input_supplements_round2.json"
    json.dump({"generated_by": "evidence/batch_add.py",
               "note": "round-2 supplement of inputs for the 42 failing scripts; "
                       "text anonymized with the round-1 rule",
               "n_files": len(recs), "records": recs},
              open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("added", len(recs), "bytes", sum(r["bytes"] for r in recs))


if __name__ == "__main__":
    main()
