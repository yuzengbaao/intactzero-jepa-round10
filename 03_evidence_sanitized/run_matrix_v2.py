#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""在包的工作副本里逐个真跑 53 个 verify*/recompute* 脚本，写 evidence/script_run_matrix_v2.json。

- 不改 REPRO_PKG 本体（复制到 scratch 再跑）。
- 解释器 /usr/bin/python3.10；CUDA_VISIBLE_DEVICES=""；超时 600s。
- rc/耗时/stdout+stderr 尾部如实记录，不修饰。
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys, time
from pathlib import Path

R10 = Path("<WORK>/REWRITE_20261230")
PKG = R10 / "REPRO_PKG"
OUT = R10 / "evidence/script_run_matrix_v2.json"
RUNROOT = Path("<HOME>/.hermes/cache/scratch/run_v2")
PY = "/usr/bin/python3.10"
TIMEOUT = 600

SCRIPTS = sorted(p.relative_to(PKG).as_posix() for p in PKG.rglob("*.py")
                 if p.is_file() and (p.name.startswith("verify") or p.name.startswith("recompute")))

ARGS = {"T3/T3D/recompute/recompute_independent.py":
        ["T3/T3D/evidence/T3D_EVIDENCE.json", "T3/T3D/recompute_out_v2.json"]}

def main():
    if RUNROOT.exists():
        shutil.rmtree(RUNROOT)
    RUNROOT.mkdir(parents=True)
    work = RUNROOT / "pkg"
    shutil.copytree(PKG, work)
    env = {k: v for k, v in os.environ.items()
           if k not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX",
                        "PYTHONSTARTUP", "HOME")}
    env["HOME"] = "/nonexistent-home"          # 确保不借本机 home 里的资产
    env["CUDA_VISIBLE_DEVICES"] = ""
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    rows = []
    for rel in SCRIPTS:
        cmd = [PY, rel] + ARGS.get(rel, [])
        t0 = time.monotonic()
        row = {"script": rel, "cmd": cmd[1:], "rc": None, "duration_s": None,
               "stdout_tail": "", "stderr_tail": "", "error": None}
        try:
            cp = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True,
                                timeout=TIMEOUT, errors="replace")
            row["rc"] = cp.returncode
            row["stdout_tail"] = cp.stdout[-1500:]
            row["stderr_tail"] = cp.stderr[-1500:]
        except subprocess.TimeoutExpired as e:
            row["error"] = "timeout %ds" % TIMEOUT
            row["stdout_tail"] = (e.stdout or "")[-800:] if isinstance(e.stdout, str) else ""
            row["stderr_tail"] = (e.stderr or "")[-800:] if isinstance(e.stderr, str) else ""
        except Exception as e:  # noqa: BLE001
            row["error"] = "spawn: %s" % e
        row["duration_s"] = round(time.monotonic() - t0, 3)
        rows.append(row)
        print("%-60s rc=%s %.1fs" % (rel, row["rc"], row["duration_s"]), flush=True)
    dist = {}
    for r in rows:
        k = "rc=%s" % (r["rc"] if r["rc"] is not None else "NONE")
        dist[k] = dist.get(k, 0) + 1
    doc = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "interpreter": PY, "timeout_s": TIMEOUT, "cwd": "pkg root",
           "env": {"HOME": "/nonexistent-home", "CUDA_VISIBLE_DEVICES": ""},
           "n_scripts": len(rows), "rc_distribution": dist, "rows": rows}
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print("DIST", dist)
    for r in rows:
        if r["rc"] != 0:
            print("NONZERO", r["script"], repr((r["stderr_tail"] or r["stdout_tail"])[-200:]))

if __name__ == "__main__":
    main()
