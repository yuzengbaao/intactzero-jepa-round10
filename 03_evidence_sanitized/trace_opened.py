#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""在当前包的干净副本里，用 strace 记录 53 个脚本各自实际 open/stat 的包内文件
与被枚举的目录，作为「哪些文件确属脚本输入」的实测依据（清理清单的来源）。

只读：包本体不动，副本建在 scratch。输出 evidence/pkg_opened_files.json。
"""
from __future__ import annotations
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

R10 = Path("<WORK>/REWRITE_20261230")
PKG = R10 / "REPRO_PKG"
OUT = R10 / "evidence/pkg_opened_files.json"
RUNROOT = Path("<HOME>/.hermes/cache/scratch/trace_v1")
PY = "/usr/bin/python3.10"
TIMEOUT = 900
TRACE = "openat,open,stat,newfstatat,statx,access,readlink,getdents64"

ARGS = {"T3/T3D/recompute/recompute_independent.py":
        ["T3/T3D/evidence/T3D_EVIDENCE.json", "T3/T3D/recompute/recompute_out_v2.json"]}

PATH_RE = re.compile(r'"((?:[^"\\]|\\.)*)"')


def unq(s: str) -> str:
    return s.replace('\\"', '"').replace("\\\\", "\\")


def parse(log: Path, work: Path):
    opened, missing, dirs = set(), set(), set()
    if not log.is_file():
        return opened, missing, dirs
    w = str(work)
    for line in log.read_text(errors="replace").splitlines():
        is_getdents = "getdents64(" in line
        failed = " = -1 " in line and "ENOENT" in line
        for m in PATH_RE.finditer(line):
            p = unq(m.group(1))
            if not p or p.startswith(("pipe:", "socket:", "anon_inode:", "/proc", "/sys",
                                      "/usr", "/lib", "/etc", "/dev", "/opt")):
                continue
            if p.startswith(w + "/"):
                rel = p[len(w) + 1:]
            elif p.startswith("/"):
                continue
            else:
                rel = os.path.normpath(p)
            if rel.startswith(".."):
                continue
            if is_getdents:
                dirs.add(rel)
            elif failed:
                missing.add(rel)
            else:
                opened.add(rel)
    return opened, missing, dirs


def main() -> int:
    v3 = json.load(open(R10 / "evidence/script_run_matrix_v3.json", encoding="utf-8"))
    scripts = [r["script"] for r in v3["rows"]]
    if RUNROOT.exists():
        shutil.rmtree(RUNROOT)
    RUNROOT.mkdir(parents=True)
    work = RUNROOT / "pkg"
    shutil.copytree(PKG, work)
    env = {k: v for k, v in os.environ.items()
           if k not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX", "PYTHONSTARTUP")}
    env["HOME"] = "<HOME>"
    env["CUDA_VISIBLE_DEVICES"] = ""
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"

    rows = []
    for rel in scripts:
        log = RUNROOT / ("trace_%03d.log" % len(rows))
        cmd = ["strace", "-f", "-s", "512", "-e", "trace=" + TRACE, "-o", str(log),
               PY, rel] + ARGS.get(rel, [])
        t0 = time.monotonic()
        rc, err = None, None
        try:
            cp = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True,
                                timeout=TIMEOUT, errors="replace")
            rc = cp.returncode
        except subprocess.TimeoutExpired:
            err = "timeout %ds" % TIMEOUT
        except Exception as e:  # noqa: BLE001
            err = "spawn: %s" % e
        opened, missing, dirs = parse(log, work)
        rows.append({"script": rel, "rc": rc, "error": err,
                     "duration_s": round(time.monotonic() - t0, 2),
                     "opened": sorted(opened), "missing": sorted(missing),
                     "dirs_listed": sorted(dirs)})
        print("%-55s rc=%s opened=%d missing=%d dirs=%d %.1fs"
              % (rel, rc, len(opened), len(missing), len(dirs), rows[-1]["duration_s"]), flush=True)
        try:
            log.unlink()
        except OSError:
            pass

    allo = sorted({p for r in rows for p in r["opened"]})
    allm = sorted({p for r in rows for p in r["missing"]})
    alld = sorted({p for r in rows for p in r["dirs_listed"]})
    doc = {"generated_by": "evidence/trace_opened.py",
           "method": "strace -f -e trace=%s，在包的干净副本里逐脚本实跑；"
                     "opened=成功 open/stat 的包内相对路径，missing=ENOENT 的路径，"
                     "dirs_listed=getdents64 枚举过的目录" % TRACE,
           "timeout_s": TIMEOUT, "n_scripts": len(rows),
           "union_opened": allo, "union_missing": allm, "union_dirs_listed": alld,
           "rows": rows}
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print("UNION opened=%d missing=%d dirs=%d" % (len(allo), len(allm), len(alld)))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
