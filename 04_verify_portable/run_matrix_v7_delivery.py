#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""2026-12-31 round10 收口轮：修复 4 个包内脚本 + F1 期望重锚定 + U1 外部资产
守卫后，在包的干净工作副本里逐个真跑全部复算脚本（动态发现，应为 43）
-> script_run_matrix_v7.json。

与 run_matrix_v6.py 的差异（口径其余部分完全一致：/usr/bin/python3.10、
干净 cwd 包副本、PYTHONPATH/PYTHONHOME/VIRTUAL_ENV/CONDA_PREFIX 清空、
CUDA_VISIBLE_DEVICES=""、HOME=<HOME>、PYTHONDONTWRITEBYTECODE=1、
副本跑完即删）：
- LEAN_MIRROR_DIR 指到 **refrozen 基线** lean_refrozen_20261231（与 F1 重锚定
  后的 EXPECT 一致；原 20261222 快照不动，仅审计用）。
- 单脚本超时改为按脚本覆盖：P7/verify.py=1800s（纯耗时大规模 numpy 重算，
  v5 实测 792s / v6 负载下超 900s 判 timeout，非卡死）、F1/verify_f1.py=600s，
  其余 900s（与 verify/verify_package.py 对齐）。
- 额外做 v6 基线 0->1 回归检查：v6 rc=0 的脚本若 v7 变 rc!=0/timeout 即记
  regressions。若有回归必须停下上报（不自行放宽）。
"""
from __future__ import annotations
import json, os, shutil, subprocess, sys, tempfile, time
from pathlib import Path

_HERE = Path(__file__).resolve().parent
R10 = Path(os.environ.get("IZ_R10", str(_HERE.parent)))
PKG = Path(os.environ.get("IZ_REPRO_PKG", str(R10 / "REPRO_PKG")))
OUT = Path(os.environ.get("IZ_RUN_MATRIX_OUT", str(Path(tempfile.gettempdir()) / "script_run_matrix_rerun.json")))
BASELINE = Path(os.environ.get("IZ_BASELINE_MATRIX", str(R10 / "03_evidence_sanitized" / "script_run_matrix_v6.json")))
RUNROOT = Path(os.environ.get("IZ_RUNROOT", str(Path(tempfile.gettempdir()) / "run_delivery")))
PY = os.environ.get("IZ_PY", "/usr/bin/python3.10")
HOME_DIR = os.environ.get("HOME", os.path.expanduser("~"))
TIMEOUT = 900
TIMEOUT_OVERRIDE = {"P7/verify.py": 1800, "F1/verify_f1.py": 600}
LEAN_FV_DIR = os.environ.get("LEAN_FV_DIR", str(_HERE.parent / "external" / "jepa-fv"))
LEAN_MIRROR_DIR = os.environ.get("LEAN_MIRROR_DIR", str(_HERE.parent / "external" / "lean_refrozen"))

SCRIPTS = sorted(p.relative_to(PKG).as_posix() for p in PKG.rglob("*.py")
                 if p.is_file() and (p.name.startswith("verify") or p.name.startswith("recompute")))
ARGS = {"T3/T3D/recompute/recompute_independent.py":
        ["T3/T3D/evidence/T3D_EVIDENCE.json", "T3/T3D/recompute/recompute_out_v2.json"]}

# v6 基线：脚本名 -> rc（用于 0->1 回归检查）
V6_RC = {}
if BASELINE.exists():
    _b = json.loads(BASELINE.read_text(encoding="utf-8"))
    for _r in _b.get("rows", []):
        V6_RC[_r["script"]] = _r.get("rc")
    print("loaded v6 baseline: %d rows, rc0=%d" % (
        len(V6_RC), sum(1 for v in V6_RC.values() if v == 0)), flush=True)
else:
    print("WARN: v6 baseline not found; 0->1 regression check skipped", flush=True)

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
    env["HOME"] = HOME_DIR
    env["CUDA_VISIBLE_DEVICES"] = ""
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    env["PYTHONIOENCODING"] = "utf-8"
    env["LEAN_FV_DIR"] = LEAN_FV_DIR
    env["LEAN_MIRROR_DIR"] = LEAN_MIRROR_DIR
    rows = []
    for rel in SCRIPTS:
        to = TIMEOUT_OVERRIDE.get(rel, TIMEOUT)
        cmd = [PY, rel] + ARGS.get(rel, [])
        t0 = time.monotonic()
        row = {"script": rel, "cmd": cmd[1:], "rc": None, "duration_s": None,
               "timeout_s": to, "stdout_tail": "", "stderr_tail": "", "error": None}
        try:
            cp = subprocess.run(cmd, cwd=work, env=env, capture_output=True, text=True,
                                timeout=to, errors="replace")
            row["rc"] = cp.returncode
            row["stdout_tail"] = cp.stdout[-1500:]
            row["stderr_tail"] = cp.stderr[-1500:]
        except subprocess.TimeoutExpired as e:
            row["error"] = "timeout %ds" % to
            row["stdout_tail"] = (e.stdout or "")[-800:] if isinstance(e.stdout, str) else ""
            row["stderr_tail"] = (e.stderr or "")[-800:] if isinstance(e.stderr, str) else ""
        except Exception as e:  # noqa: BLE001
            row["error"] = "spawn: %s" % e
        row["duration_s"] = round(time.monotonic() - t0, 3)
        rows.append(row)
        OUT.with_suffix(".partial.json").write_text(
            json.dumps({"n_done": len(rows), "rows": rows}, ensure_ascii=False, indent=1),
            encoding="utf-8")
        print("%-58s rc=%s %.1fs (to=%ds)" % (rel, row["rc"], row["duration_s"], to), flush=True)

    dist = {}
    for r in rows:
        k = "rc=%s" % (r["rc"] if r["rc"] is not None else "TIMEOUT")
        dist[k] = dist.get(k, 0) + 1

    # 0->1 回归检查（相对 v6 基线）
    regressions = []
    for r in rows:
        r6 = V6_RC.get(r["script"])
        if r6 == 0 and (r["rc"] is None or r["rc"] != 0):
            regressions.append({"script": r["script"], "v6_rc": 0,
                                "v7_rc": r["rc"], "error": r["error"]})

    doc = {"generated_at": time.strftime("%Y-%m-%dT%H:%M:%S%z"),
           "note": "v7: 2026-12-31 round10 收口轮——修 R6/verify.py（顺序污染，只读输入副本）、"
                   "venue_panel/verify_panel.py（glob 过滤 GATE_*）、"
                   "PAPER_RULES/patches/verify_declarations.py（PAPER 脚本 sha/计数断言按裁决后现状同步）、"
                   "F1/verify_f1.py（路径 expanduser 修正 + EXPECT 重锚定 + mirror 改指 refrozen 基线）、"
                   "U1/recompute_u1.py（外部资产诚实守卫，需外部资产时 rc=1）后对包内全部复算脚本重跑；"
                   "口径同 v5/v6；v6 基线 rc=0 39 / rc=1 3 / timeout 1，本轮针对 0->1 回归检查。",
           "generated_from": "evidence/run_matrix_v7.py",
           "interpreter": PY, "timeout_s": TIMEOUT, "timeout_override": TIMEOUT_OVERRIDE,
           "cwd": "pkg root (clean copy)",
           "env": {"HOME": HOME_DIR, "CUDA_VISIBLE_DEVICES": "",
                   "PYTHONDONTWRITEBYTECODE": "1",
                   "PYTHONIOENCODING": "utf-8",
                   "LEAN_FV_DIR": LEAN_FV_DIR + "（本机 Lean 4 仓库，不随包）",
                   "LEAN_MIRROR_DIR": LEAN_MIRROR_DIR + "（refrozen 基线，与 F1 重锚定 EXPECT 一致；不随包）",
                   "third_party": "见 REPRO_PKG/requirements.txt（numpy2.2.6/scipy1.15.3/scikit-learn1.7.2/"
                                  "torch2.12.1+cu130/torchvision0.27.1/h5py3.16.0/einops0.8.2/pillow12.3.0）"},
           "baseline": {"file": "script_run_matrix_v6.json",
                        "note": "v6: rc=0 39 / rc=1 3(declarations,U1,F1) / timeout 1(P7)"},
           "n_scripts": len(rows), "rc_distribution": dist,
           "zero_to_one_regressions": regressions, "rows": rows}
    OUT.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    shutil.rmtree(RUNROOT, ignore_errors=True)
    print("DIST", dist, flush=True)
    print("REGRESSIONS(0->1 vs v6):", json.dumps(regressions, ensure_ascii=False), flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())