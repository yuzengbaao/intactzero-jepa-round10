#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""Build pre/post-anonymization sha256 map (round9 source -> package copy) and
rewrite stored expected hashes in package .py/.json to the package file's actual
sha256. Hash checks are kept intact (only the expected value is updated to the
sha256 of the anonymized copy of the very same file)."""
import hashlib, json, os, re, sys

R10 = "<WORK>/REWRITE_20261230"
sys.path.insert(0, R10 + "/evidence")
import r2_tools as T

PKG = T.PKG


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def build_map():
    m = {}
    amb = {}
    for dp, dn, fn in os.walk(PKG):
        for f in fn:
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, PKG).replace(os.sep, "/")
            src = T.source_of(rel)
            if not os.path.isfile(src):
                continue
            try:
                old = sha(src)
                new = sha(p)
            except OSError:
                continue
            if old == new:
                continue
            if old in m and m[old]["path"] != rel:
                amb.setdefault(old, [m[old]["path"], rel])
            m[old] = {"path": rel, "new": new}
    return m, amb


def main(apply=True):
    m, amb = build_map()
    print("map", len(m), "ambiguous", len(amb))
    for k in list(m):
        if k in amb:
            print("AMBIG", k[:12], amb[k])
    rx = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{64}(?![0-9a-fA-F])")

    def _repl(mo):
        tok = mo.group(0)
        v = m.get(tok.lower())
        return v["new"] if v else tok

    repl = []
    for dp, dn, fn in os.walk(PKG):
        for f in fn:
            if not f.endswith((".py", ".json")):
                continue
            p = os.path.join(dp, f)
            rel = os.path.relpath(p, PKG).replace(os.sep, "/")
            if rel == "manifest.json":
                continue
            try:
                text = open(p, encoding="utf-8").read()
            except (UnicodeDecodeError, OSError):
                continue
            hits = []
            for mo in rx.finditer(text):
                if mo.group(0).lower() in m:
                    hits.append(mo.group(0).lower())
            if not hits:
                continue
            new_text = rx.sub(_repl, text)
            if new_text != text:
                if apply:
                    open(p, "w", encoding="utf-8", newline="").write(new_text)
                    src = T.source_of(rel)
                    if os.path.isfile(src):
                        st = os.stat(src)
                        os.utime(p, (st.st_atime, st.st_mtime))
                repl.append({"file": rel, "n_replaced": len(hits),
                             "old": sorted(set(hits))[:6]})
    doc = {
        "generated_by": "evidence/hash_fix.py",
        "note": "old = sha256 of the pre-anonymization source file (round9/upstream/home tree); "
                "new = sha256 of the anonymized copy in the package; stored expected hashes in "
                "package .py/.json were updated to the actual package sha256 (no check removed); "
                "mtime of rewritten files restored to the source file's mtime",
        "n_map_entries": len(m),
        "map": {k: {"path": v["path"], "pre_sha256": k, "post_sha256": v["new"]}
                for k, v in m.items()},
        "ambiguous": amb,
        "files_rewritten": repl,
    }
    out = R10 + "/evidence/anonymize_hash_map.json"
    json.dump(doc, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("rewritten files", len(repl), "hits", sum(x["n_replaced"] for x in repl))


if __name__ == "__main__":
    main(apply="--dry" not in sys.argv)
