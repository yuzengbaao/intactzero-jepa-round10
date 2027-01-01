#!/usr/bin/env python3.10
# -*- coding: utf-8 -*-
"""独立复算：逐条核对 ASSETS_INDEX.md 的路径/字节/sha256/mtime 与覆盖集。

不 import 生成器；只读索引与磁盘。rc=0 仅当：每条记录四项全中 + 覆盖集无缺无多。
用法: /usr/bin/python3.10 recompute_assets_index.py [--json OUT]
"""
import hashlib
import json
import os
import re
import sys
import time
from datetime import datetime

ROOT = "."
INDEX = os.path.join(ROOT, "ASSETS_INDEX.md")
SCOPED_DIRS = ["T3", "M2", "U1", "WRITEUP_20261228", "PAPER_RULES", "ORG", "PAPER"]
STRUCTURE = [
    "<HOME>/.hermes/skills/governance/pulsed-orchestration/SKILL.md",
    "<HOME>/.hermes/skills/governance/pulsed-orchestration/references/panel-and-pool-operations.md",
    "<HOME>/.hermes/skills/governance/pulsed-orchestration/references/vault-write-gates.md",
    "<HOME>/.hermes/scripts/orchestration_gate.py",
    "<HOME>/.hermes/templates/HANDOFF_TEMPLATE.md",
    "<HOME>/.hermes/scripts/orchestration_dog.py",
]
EXTRA = [
    os.path.join(ROOT, "HANDOFF_20261228_round9_v2.md"),
    os.path.join(ROOT, "ASSETS_ROUND9.json"),
]


def sha256_file(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def parse_index(path):
    rows = []
    with open(path, encoding="utf-8") as f:
        for i, line in enumerate(f, 1):
            if not line.startswith("| `/"):
                continue
            parts = [p.strip() for p in line.strip().strip("|").split("|")]
            if len(parts) != 9:
                raise SystemExit("bad row column count at line %d: %d" % (i, len(parts)))
            p = parts[0].strip("`")
            rows.append({"line": i, "path": p, "size": int(parts[1]),
                         "sha": parts[2].strip("`"), "ts": parts[3]})
    return rows


def parse_cutoff(path):
    txt = open(path, encoding="utf-8").read()
    m = re.search(r"快照截止时刻：(\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}\+0800)", txt)
    if not m:
        return None
    return datetime.strptime(m.group(1), "%Y-%m-%dT%H:%M:%S%z").timestamp()


def scope_files(cutoff=None):
    out = set()
    newer = 0
    for d in SCOPED_DIRS:
        base = os.path.join(ROOT, d)
        for dp, dn, fn in os.walk(base):
            for name in fn:
                if name.startswith(".") or name.startswith(".hermes-tmp"):
                    continue
                fp = os.path.join(dp, name)
                if os.path.islink(fp) or not os.path.isfile(fp):
                    continue
                if cutoff is not None and os.stat(fp).st_mtime > cutoff:
                    newer += 1
                    continue
                out.add(os.path.realpath(fp))
    for p in STRUCTURE + EXTRA:
        if os.path.isfile(p):
            out.add(os.path.realpath(p))
    return out, newer


def main():
    rows = parse_index(INDEX)
    bad = []
    path_ok = size_ok = sha_ok = time_ok = 0
    idx_paths = set()
    for r in rows:
        p = r["path"]
        idx_paths.add(os.path.realpath(p))
        if not os.path.isfile(p):
            bad.append("MISSING %s (line %d)" % (p, r["line"]))
            continue
        path_ok += 1
        st = os.stat(p)
        if st.st_size != r["size"]:
            bad.append("SIZE %s idx=%d disk=%d" % (p, r["size"], st.st_size))
        else:
            size_ok += 1
        d = sha256_file(p)
        if d != r["sha"]:
            bad.append("SHA %s idx=%s disk=%s" % (p, r["sha"], d))
        else:
            sha_ok += 1
        try:
            dt = datetime.strptime(r["ts"], "%Y-%m-%dT%H:%M:%S%z")
            if int(dt.timestamp()) != int(st.st_mtime):
                bad.append("MTIME %s idx=%s disk=%s" % (p, r["ts"], int(st.st_mtime)))
            else:
                time_ok += 1
        except Exception as e:
            bad.append("MTIME-PARSE %s %s (%s)" % (p, r["ts"], e))

    cutoff = parse_cutoff(INDEX)
    disk, newer = scope_files(cutoff)
    missing = sorted(disk - idx_paths)
    extra = sorted(idx_paths - disk)
    for m in missing:
        bad.append("COVERAGE-MISSING %s" % m)
    for e in extra:
        bad.append("COVERAGE-EXTRA %s" % e)

    res = {
        "index": INDEX,
        "entries": len(rows),
        "path_ok": path_ok, "size_ok": size_ok, "sha_ok": sha_ok, "time_ok": time_ok,
        "scope_files": len(disk),
        "snapshot_cutoff": cutoff,
        "newer_files_after_cutoff": newer,
        "coverage_missing": len(missing), "coverage_extra": len(extra),
        "bad": bad, "rc": 0 if not bad else 1,
    }
    print("ASSETS_INDEX 复算: entries=%d path=%d size=%d sha=%d mtime=%d | scope=%d missing=%d extra=%d | snapshot_newer_skipped=%d | bad=%d"
          % (len(rows), path_ok, size_ok, sha_ok, time_ok, len(disk), len(missing), len(extra), newer, len(bad)))
    for b in bad[:50]:
        print("  " + b)
    if len(bad) > 50:
        print("  ... (%d more)" % (len(bad) - 50))
    if "--json" in sys.argv:
        out = sys.argv[sys.argv.index("--json") + 1]
        with open(out, "w", encoding="utf-8") as f:
            json.dump(res, f, ensure_ascii=False, indent=1)
        print("json:", out)
    return res["rc"]


if __name__ == "__main__":
    sys.exit(main())
