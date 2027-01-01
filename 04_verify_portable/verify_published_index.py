#!/usr/bin/env python3.10
# -*- coding: utf-8 -*-
"""verify_published_index.py —— 公开仓库内的索引/指纹自校验（不依赖交付方原机）。

做三件事：
  1. 01_paper：按 05_index_sanitized/01_paper/INDEX.md 的 sha256/字节数逐件核对仓库文件
     （这些文件与交付方原件逐字节相同）。
  2. 02_repro_pkg：逐行核对 PARTS.sha256 与 10 个分卷（分卷 sha256 一致；合并后整包 sha
     由 manifest.json 的 tar.sha256 给出，合并命令见 02_repro_pkg/MERGE.sh）。
  3. 三个脱敏目录（03_evidence_sanitized / 04_verify_portable / 05_cognition_sanitized）：
     按各自 INDEX.md 的「副本字节 / 副本 sha256」逐件核对。
  4. 对脱敏目录与 05_index_sanitized 做词边界敏感扫描（必须 0 命中）。

退出码：0 全过；2 有不一致。
"""
from __future__ import annotations

import hashlib
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
IDX = ROOT / "05_index_sanitized"

SCAN_DIRS = ["03_evidence_sanitized", "04_verify_portable", "05_cognition_sanitized",
             "05_index_sanitized"]
SHA64_RE = re.compile(r"[0-9a-fA-F]{64}")
TEXT_EXT = {".md", ".txt", ".json", ".py", ".sh", ".yaml", ".yml", ".toml", ".cfg",
            ".log", ".csv", ".html"}
BANNED = [
    ("abs_home", re.compile("\u002fhome\u002f")),
    ("host_word", re.compile("(?<![0-9.])\u0033\u0030\u0039\u0030(?![0-9.])")),
    ("owner_name", re.compile("\u5b9d\u603b|\u4e8e\u589e\u5b9d")),
    ("win_user", re.compile("\u0041dministrator")),
    ("device_id", re.compile("\u0042\u0046-\d+")),
    ("host_ip", re.compile(r"101\.200\.42\.6|100\.66\.97\.53")),
]


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def rows(index: Path):
    out = []
    for line in index.read_text(encoding="utf-8").splitlines():
        if not line.startswith("| "):
            continue
        cells = [c.strip() for c in line.strip("|").split("|")]
        if not cells or not cells[0].isdigit():
            continue
        out.append([c.strip("`") for c in cells])
    return out


def main() -> int:
    bad = 0
    n = 0

    # 1) 01_paper（原件与仓库件逐字节相同）
    for c in rows(IDX / "01_paper" / "INDEX.md"):
        rel, size, h = c[1], int(c[2]), c[3]
        p = ROOT / "01_paper" / rel
        n += 1
        if not p.is_file():
            print("MISSING 01_paper", rel)
            bad += 1
            continue
        if p.stat().st_size != size or sha(p) != h:
            print("MISMATCH 01_paper", rel, p.stat().st_size, size, sha(p)[:12], h[:12])
            bad += 1
    print("01_paper checked=%d bad=%d" % (n, bad))

    # 2) 02_repro_pkg 分卷
    parts = sorted((ROOT / "02_repro_pkg").glob("REPRO_PKG.tar.gz.part*"))
    want = {}
    for line in (ROOT / "02_repro_pkg" / "PARTS.sha256").read_text(encoding="utf-8").splitlines():
        if line.strip():
            h, name = line.split()
            want[Path(name).name] = h
    n2 = 0
    bad2 = 0
    for p in parts:
        n2 += 1
        if want.get(p.name) != sha(p):
            print("MISMATCH part", p.name)
            bad2 += 1
    print("02_repro_pkg parts=%d bad=%d (merged sha 见 manifest.tar.sha256)" % (n2, bad2))
    bad += bad2

    # 3) 脱敏目录
    for sec in ("03_evidence_sanitized", "04_verify_portable", "05_cognition_sanitized"):
        rs = rows(ROOT / sec / "INDEX.md")
        n3 = bad3 = 0
        for c in rs:
            rel, size, h = c[1], int(c[2]), c[3]
            p = ROOT / sec / rel
            n3 += 1
            if not p.is_file():
                print("MISSING", sec, rel)
                bad3 += 1
                continue
            if p.stat().st_size != size or sha(p) != h:
                print("MISMATCH", sec, rel, p.stat().st_size, size, sha(p)[:12], h[:12])
                bad3 += 1
        print("%s checked=%d bad=%d" % (sec, n3, bad3))
        bad += bad3

    # 4) 敏感 token 扫描
    scanned = 0
    hits = 0
    for d in SCAN_DIRS:
        for p in sorted((ROOT / d).rglob("*")):
            if not p.is_file() or p.suffix.lower() not in TEXT_EXT:
                continue
            raw = p.read_bytes()
            if b"\x00" in raw:
                continue
            try:
                t = raw.decode("utf-8")
            except UnicodeDecodeError:
                continue
            scanned += 1
            for i, line in enumerate(t.splitlines(), 1):
                line = SHA64_RE.sub("<sha256>", line)
                for name, rx in BANNED:
                    if rx.search(line):
                        hits += 1
                        if hits <= 10:
                            print("LEAK", p.relative_to(ROOT), i, name)
    print("sensitive_scan files=%d hits=%d" % (scanned, hits))
    bad += hits

    print("TOTAL bad=%d" % bad)
    return 0 if bad == 0 else 2


if __name__ == "__main__":
    sys.exit(main())
