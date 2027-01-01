#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""回滚整棵子树批量补入 + paper 镜像补入（保留 406 盘点输入与逐文件缺口补齐）。"""
import json, os, sys
from pathlib import Path

R10 = Path("<WORK>/REWRITE_20261230")
PKG = R10 / "REPRO_PKG"
CHK = R10 / "evidence/inputs_anonymize_check.json"
DROP = ("subtree_added", "subtree_added_binary", "paper_ref_added",
        "paper_ref_mirrored_from_pkg")

d = json.load(open(CHK, encoding="utf-8"))
keep, dropped = [], 0
for r in d["records"]:
    if r.get("status") in DROP:
        p = PKG / r["dest"]
        if p.exists():
            p.unlink()
        dropped += 1
    else:
        keep.append(r)
d["records"] = keep
CHK.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
# prune empty dirs
for root, dirs, files in os.walk(PKG, topdown=False):
    if not dirs and not files and Path(root) != PKG:
        try:
            os.rmdir(root)
        except OSError:
            pass
print("dropped", dropped, "kept records", len(keep))
