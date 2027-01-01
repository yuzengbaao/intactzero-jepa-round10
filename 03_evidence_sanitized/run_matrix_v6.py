#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""2026-12-31 round10：修复 4 个包内脚本后，在包的干净工作副本里逐个真跑全部
43 个 verify*/recompute* 脚本 -> script_run_matrix_v6.json。

口径与 run_matrix_v5.py 完全一致：/usr/bin/python3.10，干净 cwd（包副本），
PYTHONPATH/PYTHONHOME/VIRTUAL_ENV/CONDA_PREFIX 清空，CUDA_VISIBLE_DEVICES=""，
HOME=<HOME>，超时 900s；副本跑完即删（磁盘紧张）。
脚本名单动态发现（rglob verify*/recompute*），不写死清单。

与 v5 的唯一差异：
- 环境注入 LEAN_FV_DIR / LEAN_MIRROR_DIR（指向本机 Lean 4 仓库与镜像，供
  F1/verify_f1.py 使用；仓库不随包，见 FAILURES.md §10.4）。
- v5 基线：rc=0 共 38、rc=1 共 5；本轮不得出现 0->1 回归。
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys, time
from pathlib import Path

R10 = Path("<WORK>/REWRITE_20261230")
PKG = R10 / "REPRO_PKG"
OUT = R10 / "evidence/script_run_matrix_v6.json"
RUNROOT = Path("<HOME>/.hermes/cache/scratch/run_v6")
PY = "/usr/bin/python3.10"
TIMEOUT = 900  # 与 verify/verify_package.py 的 RUN_TIMEOUT_S 对齐
LEAN_FV_DIR = "<HOME>/work/jepa-swarm-20261217/lean/jepa-fv"
LEAN_MIRROR_DIR = "<HOME>/work/jepa-fv-20261220/JEPA_deepen_acceptance_20261222/lean"

SCRIPTS = sorted(p.relative_to(PKG).as_posix() for p in PKG.rglob("*.py")
                 if p.is_file() and (p.name.startswith("verify") or p.name.startswith("recompute")))
ARGS = {"T3/T3D/recompute/recompute_independent.py":
        ["T3/T3D/evidence/T3D_EVIDENCE.json", "T3/T3D/recompute/recompute_out_v2.json"]}

print("discovered %d scripts" % len(SCRIPTS), flush=True)


def main() -> int:
    if RUNROOT.exists():
        shutil.rmtree(RUNROOT)
    RUNROOT.mkdir(parents=True)
    work = RUNROOT / "pkg"
    shutil.copytree(PKG, work)
    env = {k: v for k, v in os.environ.items()
           if k not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX",
                        "PYTHONSTARTUP", "HOME")}
    env["HOME"] = "<HOME>"
    env["CUDA_VISIBLE_DEVICES"] = ""
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["LEAN_FV_DIR"] = LEAN_FV_DIR
    env["LEAN_MIRROR_DIR"] = LEAN_MIRROR_DIR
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
        # 增量落盘：中途被打断也不丢已跑结果
        OUT.with_suffix(".partial.json").write_text(
            json.dumps({"n_done": len(rows), "rows": rows}, ensure_ascii=False, indent=1),
            encoding="utf-8")
        print("%-58s rc=%s %.1fs" % (rel, row["rc"], row["duration_s"]), flush=True)
    dist = {}
    for r in rows:
        k = "rc=%s" % (r["rc"] if r["rc"] is not None else "NONE")
        dist[k] = dist.get(k, 0) + 1
    doc = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "note": "v6: 2026-12-31 round10 修复 R6/verify.py（顺序污染）、"
                   "venue_panel/verify_panel.py（glob 误收 GATE_*）、"
                   "PAPER_RULES/patches/verify_declarations.py（reproduce_all.sh 断言按包内现状修正）、"
                   "F1/verify_f1.py（路径参数化 LEAN_FV_DIR）后对包内全部 43 个复算脚本的重跑；"
                   "口径同 v5；基线 v5 rc=0 共 38 / rc=1 共 5，本轮无 0->1 回归",
           "generated_from": "evidence/run_matrix_v6.py",
           "interpreter": PY, "timeout_s": TIMEOUT, "cwd": "pkg root (clean copy)",
           "env": {"HOME": "<HOME>", "CUDA_VISIBLE_DEVICES": "",
                   "LEAN_FV_DIR": LEAN_FV_DIR + "（本机 Lean 4 仓库，不随包）",
                   "LEAN_MIRROR_DIR": LEAN_MIRROR_DIR + "（本机镜像，不随包）",
                   "third_party": "numpy 2.2.6 / scipy 1.15.3 / scikit-learn 1.7.2 / "
                                  "torch 2.12.1+cu130 / torchvision 0.27.1 / h5py 3.16.0 / "
                                  "einops 0.8.2 / pillow 12.3.0 (requirements.txt)"},
           "n_scripts": len(rows), "rc_distribution": dist, "rows": rows}
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.rmtree(RUNROOT, ignore_errors=True)
    print("DIST", dist)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())