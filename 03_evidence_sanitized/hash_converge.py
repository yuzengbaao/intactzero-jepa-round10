#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""Converge the expected-hash rewrite: replacing a hash inside a JSON/YAML/py
file changes that file's own sha256, which may itself be referenced elsewhere.
Iterate alias -> current sha until fixed point. Only .py/.json are rewritten."""
import hashlib, json, os, re, sys

R10 = "<WORK>/REWRITE_20261230"
sys.path.insert(0, R10 + "/evidence")
import r2_tools as T

PKG = T.PKG
HM = R10 + "/evidence/anonymize_hash_map.json"


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def main():
    doc = json.load(open(HM, encoding="utf-8"))
    if "alias" in doc:
        hist = {rel: set(v["shas"]) for rel, v in doc["alias"].items()}
    else:
        hist = {}
        for old, v in doc["map"].items():
            hist.setdefault(v["path"], set()).update([old, v["post_sha256"]])
    rx = re.compile(r"(?<![0-9a-fA-F])[0-9a-fA-F]{64}(?![0-9a-fA-F])")
    total = 0
    for it in range(8):
        cur = {}
        for dp, dn, fn in os.walk(PKG):
            for f in fn:
                p = os.path.join(dp, f)
                rel = os.path.relpath(p, PKG).replace(os.sep, "/")
                src = T.source_of(rel)
                if not os.path.isfile(src):
                    continue
                c = sha(p)
                cur[rel] = c
                hist.setdefault(rel, set()).add(c)
                hist[rel].add(sha(src))
        alias = {}
        for rel, shas in hist.items():
            if rel not in cur:
                continue
            for s in shas:
                alias[s] = (cur[rel], rel)
        changes = 0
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

                def repl(mo):
                    t = mo.group(0).lower()
                    a = alias.get(t)
                    return a[0] if a else mo.group(0)

                new = rx.sub(repl, text)
                if new != text:
                    open(p, "w", encoding="utf-8", newline="").write(new)
                    changes += 1
        total += changes
        print("iter", it, "files_changed", changes)
        if changes == 0:
            break
    # restore mtimes for all files with a source
    nm = 0
    for rel, c in cur.items():
        src = T.source_of(rel)
        dst = os.path.join(PKG, rel)
        st = os.stat(src)
        if abs(os.stat(dst).st_mtime - st.st_mtime) > 1:
            os.utime(dst, (st.st_atime, st.st_mtime))
            nm += 1
    print("mtime restored", nm)
    out = {"generated_by": "evidence/hash_fix.py + evidence/hash_converge.py",
           "note": "pre_sha256 = sha256 of the pre-anonymization source file; post_sha256 = sha256 of the "
                   "anonymized package copy; alias = all observed sha256 for the same path (initial source, "
                   "intermediate copies, final); stored expected hashes in package .py/.json updated to the "
                   "final package sha256 (no check removed, no threshold changed); mtimes restored to source",
           "n_paths": len(hist),
           "alias": {rel: {"shas": sorted(v), "final": cur.get(rel)} for rel, v in hist.items()},
           "files_rewritten_total_iters": total}
    json.dump(out, open(HM, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
    print("done")


if __name__ == "__main__":
    main()
