#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""按实测清单剔除包内误入内容（保守口径）。

删除条件（四条同时满足才删，缺一即保留）：
  1) 不在 manifest.json 登记的 861 个盘点文件内；
  2) 53 个脚本在干净副本里 strace 实跑（evidence/pkg_opened_files.json）时，
     没有任何**定向**脚本成功 open/stat 过它 —— 排除三个全树遍历脚本
     （D3/verify_index.py、verify_round9.py、recompute_assets_index.py），
     它们枚举整棵树，不能作为「这是输入」的证据；
  3) 不在**计数断言目录**内（N3/fulltext、V2/frames、P7/raw、P7/remote_results、R3）——
     这些目录里的脚本对文件数/集合做了断言，删文件会改变判据读数；
  4) 不在**当前 rc≠0 脚本的顶层目录**内 —— 失败/超时脚本的 trace 不完整
     （它们没跑到后面），其目录下的文件无法证明「不是输入」。

清单落盘 evidence/pkg_cleanup_removed.json 后执行删除；删除后可由
evidence/pkg_cleanup_removed.json 的 removed_files 逐条核对。
"""
from __future__ import annotations
import json, os, collections
from pathlib import Path

R10 = Path("<WORK>/REWRITE_20261230")
PKG = R10 / "REPRO_PKG"
TRACE = R10 / "evidence/pkg_opened_files.json"
OUT = R10 / "evidence/pkg_cleanup_removed.json"

WALKERS = {"D3/verify_index.py", "verify_round9.py", "recompute_assets_index.py"}
PROTECT_DIRS = ["N3/fulltext", "V2/frames", "P7/raw", "P7/remote_results", "R3"]
OWN_FILES = {"manifest.json", "requirements.txt"}


def scan(root: Path):
    cur = {}
    for r, d, fn in os.walk(root):
        for f in fn:
            p = os.path.join(r, f)
            rel = os.path.relpath(p, root).replace(os.sep, "/")
            cur[rel] = os.path.getsize(p)
    return cur


def main() -> int:
    cur = scan(PKG)
    manifest = json.load(open(PKG / "manifest.json", encoding="utf-8"))
    listed = {f["path"] for f in manifest["files"]}
    extra = set(cur) - listed

    tr = json.load(open(TRACE, encoding="utf-8"))
    rc = {r["script"]: r["rc"] for r in tr["rows"]}
    fail_tops = {s.split("/")[0] for s, r in rc.items() if r != 0}

    opened = set()
    for row in tr["rows"]:
        if row["script"] in WALKERS:
            continue
        opened |= {p for p in row["opened"] if p in extra}

    cand = extra - opened - OWN_FILES

    kept = set()
    for p in cand:
        d = os.path.dirname(p)
        if any(d == pd or d.startswith(pd + "/") for pd in PROTECT_DIRS):
            kept.add(p)
        elif p.split("/")[0] in fail_tops:
            kept.add(p)
    doomed = cand - kept

    before_n, before_b = len(cur), sum(cur.values())
    by_top = collections.Counter()
    by_bytes = collections.Counter()
    for p in doomed:
        t = p.split("/")[0]
        by_top[t] += 1
        by_bytes[t] += cur[p]

    doc = {
        "generated_by": "evidence/pkg_cleanup.py",
        "criteria": [
            "不在 manifest.json 登记的 861 个盘点文件内",
            "53 脚本 strace 实跑时无任何定向脚本成功 open/stat（排除 3 个全树遍历脚本）",
            "不在计数断言目录内（N3/fulltext, V2/frames, P7/raw, P7/remote_results, R3）",
            "不在当前 rc!=0 脚本的顶层目录内（失败脚本 trace 不完整）",
        ],
        "walkers_excluded": sorted(WALKERS),
        "protect_dirs": PROTECT_DIRS,
        "failing_script_top_dirs": sorted(fail_tops),
        "before": {"files": before_n, "bytes": before_b},
        "n_extra_beyond_manifest": len(extra),
        "n_extra_opened_by_targeted_script": len(opened),
        "n_candidates": len(cand),
        "n_kept_conservative": len(kept),
        "n_removed": len(doomed),
        "removed_bytes": sum(cur[p] for p in doomed),
        "removed_by_top_dir": {t: {"files": by_top[t], "bytes": by_bytes[t]}
                               for t in sorted(by_top, key=lambda x: -by_bytes[x])},
        "removed_files": sorted(doomed),
        "kept_files": sorted(kept),
    }
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")

    for p in sorted(doomed):
        (PKG / p).unlink()
    for r, d, fn in os.walk(PKG, topdown=False):
        if not d and not fn and Path(r) != PKG:
            try:
                os.rmdir(r)
            except OSError:
                pass

    after = scan(PKG)
    print("BEFORE files=%d bytes=%d (%.1f MB)" % (before_n, before_b, before_b / 1e6))
    print("extra beyond manifest=%d | opened by targeted=%d | candidates=%d | kept=%d"
          % (len(extra), len(opened), len(cand), len(kept)))
    print("REMOVED files=%d bytes=%d (%.1f MB)"
          % (len(doomed), doc["removed_bytes"], doc["removed_bytes"] / 1e6))
    print("AFTER  files=%d bytes=%d (%.1f MB)"
          % (len(after), sum(after.values()), sum(after.values()) / 1e6))
    for t in sorted(by_top, key=lambda x: -by_bytes[x]):
        print("  - %-18s %5d files %8.2f MB" % (t, by_top[t], by_bytes[t] / 1e6))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
