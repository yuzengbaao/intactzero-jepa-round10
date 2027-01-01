#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""make_manifest.py —— 打 deterministic tar.gz（payload 不含 manifest.json）+ 生成 manifest.json。

用法: /usr/bin/python3.10 make_manifest.py
"""
from __future__ import annotations

import gzip
import hashlib
import io
import json
import os
import tarfile
from pathlib import Path

R10 = Path("<WORK>/REWRITE_20261230")
PKG = R10 / "REPRO_PKG"
TAR = R10 / "REPRO_PKG.tar.gz"
MTIME = 1767139200     # 固定 mtime（2026-12-31T00:00:00Z 附近，只为可复现）


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as fh:
        for chunk in iter(lambda: fh.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def payload() -> list[Path]:
    out = []
    for dirpath, dirnames, filenames in os.walk(PKG):
        dirnames.sort()
        for name in sorted(filenames):
            p = Path(dirpath) / name
            if p.name == "manifest.json" and p.parent == PKG:
                continue
            out.append(p)
    return out


def main() -> int:
    files = payload()
    # ---- tar.gz（gzip mtime=0，tar member mtime 固定 → 可复现）
    buf = io.BytesIO()
    with gzip.GzipFile(filename="", mode="wb", fileobj=buf, mtime=0, compresslevel=6) as gz:
        with tarfile.open(fileobj=gz, mode="w") as tf:
            for p in files:
                rel = p.relative_to(PKG).as_posix()
                ti = tf.gettarinfo(str(p), arcname="REPRO_PKG/" + rel)
                ti.uid = ti.gid = 0
                ti.uname = ti.gname = "root"
                ti.mtime = MTIME
                ti.mode = 0o644
                with open(p, "rb") as fh:
                    tf.addfile(ti, fh)
    TAR.write_bytes(buf.getvalue())
    tar_sha = sha256_file(TAR)

    # ---- manifest.json
    entries = []
    for p in files:
        rel = p.relative_to(PKG).as_posix()
        entries.append({"path": rel, "bytes": p.stat().st_size, "sha256": sha256_file(p)})
    entries.sort(key=lambda e: e["path"])
    manifest = {
        "schema": "repro-pkg-manifest-v1",
        "generated_at": "2026-12-31",
        "entry": "run_all.py",
        "python": "3.10",
        "deps": {"stdlib": True, "third_party": ["numpy", "scipy"]},
        "n_files": len(entries),
        "files": entries,
        "tar": {"path": "REPRO_PKG.tar.gz", "sha256": tar_sha, "bytes": TAR.stat().st_size,
                "payload_excludes": "manifest.json"},
    }
    (PKG / "manifest.json").write_text(json.dumps(manifest, ensure_ascii=False, indent=1) + "\n",
                                       encoding="utf-8")
    nbytes = sum(e["bytes"] for e in entries)
    print("files=%d payload_bytes=%d tar_bytes=%d tar_sha=%s"
          % (len(entries), nbytes, TAR.stat().st_size, tar_sha))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
