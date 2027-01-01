#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""补齐真跑时暴露的运行时输入缺口（盘点静态解析未覆盖的动态路径）。

- 源只读：round9/** 或 <HOME>/**。
- 只补实际存在且单文件 < 50 MiB 的文件/目录；>50MiB 或不存在 → 记录为缺口，不伪造。
- 新文件按 build_inputs.anon_text 同一口径匿名化。
- 追加记录到 evidence/inputs_anonymize_check.json（runtime_gap_added）。
"""
from __future__ import annotations
import json, os, re, shutil, subprocess, sys, time
from pathlib import Path

R10 = Path("<WORK>/REWRITE_20261230")
PKG = R10 / "REPRO_PKG"
CHK = R10 / "evidence/inputs_anonymize_check.json"
RUNROOT = Path("<HOME>/.hermes/cache/scratch/run_v2")
WORK = RUNROOT / "pkg"
R9 = Path("<HOME>/work/intactzero-full-20261225/round9")
HOME = Path("<HOME>")
PY = "/usr/bin/python3.10"
MAXB = 50 * 1024 * 1024
sys.path.insert(0, str(R10 / "evidence"))
import build_inputs as B  # noqa: E402
import recheck_inputs_anon as RCK  # noqa: E402

SKIP_MARKERS = ("C:", "arxiv_all.json", "Downloads", "网盘还原", "MYVU.apk",
                "jepa-swarm", "jepa-fv", "formal-math")


def src_of(pkgpath: str):
    if pkgpath.startswith(str(WORK) + "/"):
        rel = pkgpath[len(str(WORK)) + 1:]
        return R9 / rel, rel
    if pkgpath.startswith("<HOME>/"):
        rel = pkgpath[2:]
        return HOME / rel, "<HOME>/" + rel
    if pkgpath.startswith("/"):
        # 绝对路径，但匿名化后不应出现 /home；若是 /home 则按 home 映射
        if pkgpath.startswith("<HOME>/"):
            rel = pkgpath[len("<HOME>/"):]
            return HOME / rel, "<HOME>/" + rel
        return None, None
    return R9 / pkgpath, pkgpath


def anon_file(dp: Path):
    raw = dp.read_bytes()
    if b"\x00" in raw:
        return "binary"
    if dp.suffix.lower() not in {".json", ".jsonl", ".md", ".txt", ".log", ".yaml", ".yml",
                                 ".cfg", ".toml", ".py", ".sh", ".srt", ".csv", ".tsv", ".html"}:
        return "binary"
    try:
        t = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return "binary"
    return t


def add_one(src: Path, rel: str, records):
    dp = PKG / rel
    if dp.exists():
        if not any(r.get("dest") == rel for r in records):
            rec = {"source": str(src).replace("<HOME>", "~"), "dest": rel,
                   "bytes": dp.stat().st_size, "status": "runtime_gap_added",
                   "sensitive_before": {}, "sensitive_after": {}}
            t = anon_file(dp)
            if t != "binary":
                rec["sensitive_before"] = B.scan(t)
                rec["sensitive_after"] = rec["sensitive_before"]
                if dp.suffix == ".json":
                    try:
                        jb = json.loads(t)
                        rec["check"] = {"kind": "json", "note": "已在包内，见 recheck"}
                    except Exception:  # noqa: BLE001
                        pass
            else:
                rec["check"] = {"kind": "binary_not_applicable"}
            records.append(rec)
        return "exists"
    if src.is_dir():
        n = 0
        for root, dirs, files in os.walk(src):
            for f in files:
                sp = Path(root) / f
                if sp.is_symlink() and not sp.exists():
                    continue
                if sp.stat().st_size > MAXB:
                    continue
                r2 = rel.rstrip("/") + "/" + sp.relative_to(src).as_posix()
                if add_one(sp, r2, records) == "added":
                    n += 1
        return "dir:%d" % n
    if src.stat().st_size > MAXB:
        records.append({"dest": rel, "source": str(src), "status": "gap_skipped_gt50MiB",
                        "bytes": src.stat().st_size})
        return "skip_big"
    dp.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dp)
    # anonymize
    t = anon_file(dp)
    rec = {"source": str(src).replace("<HOME>", "~"), "dest": rel,
           "bytes": dp.stat().st_size, "status": "runtime_gap_added",
           "sensitive_before": {}, "sensitive_after": {}}
    if t == "binary":
        rec["status"] = "runtime_gap_added_binary"
        rec["check"] = {"kind": "binary_not_applicable"}
        rec["anonymize_passed"] = None
    else:
        new = B.anon_text(t)
        rec["sensitive_before"] = B.scan(t)
        if new != t:
            open(dp, "w", encoding="utf-8", newline="").write(new)
            rec["sensitive_after"] = B.scan(new)
        else:
            rec["sensitive_after"] = rec["sensitive_before"]
        # check via recheck logic (single file)
        if dp.suffix == ".json":
            try:
                ja, jb = json.loads(t), json.loads(new)
                ok = bool(B.numeq(ja, jb) and RCK.transform_tree(ja) == jb)
                rec["check"] = {"kind": "json", "numeric_bool_array_struct_equal": bool(B.numeq(ja, jb)),
                                "equals_transform_tree": RCK.transform_tree(ja) == jb}
                rec["anonymize_passed"] = ok
            except Exception as e:  # noqa: BLE001
                rec["check"] = {"kind": "json", "error": str(e)}
                rec["anonymize_passed"] = False
        else:
            la, lb = t.splitlines(), new.splitlines()
            bad = [i for i, (x, y) in enumerate(zip(la, lb), 1) if y != B.anon_text(x)]
            rec["check"] = {"kind": "text_tokens", "lines_before": len(la), "lines_after": len(lb),
                            "mismatch_lines": bad[:20]}
            rec["anonymize_passed"] = len(la) == len(lb) and not bad
    records.append(rec)
    return "added"


def run_one(rel, args=None):
    env = {k: v for k, v in os.environ.items()
           if k not in ("PYTHONPATH", "PYTHONHOME", "VIRTUAL_ENV", "CONDA_PREFIX",
                        "PYTHONSTARTUP", "HOME")}
    env["HOME"] = "/nonexistent-home"
    env["CUDA_VISIBLE_DEVICES"] = ""
    env["PYTHONDONTWRITEBYTECODE"] = "1"
    cp = subprocess.run([PY, rel] + (args or []), cwd=WORK, env=env,
                        capture_output=True, text=True, timeout=600, errors="replace")
    return cp


def main():
    doc = json.load(open(CHK, encoding="utf-8"))
    records = doc["records"]
    # 以 PKG 当前状态重建工作副本（避免旧工作副本残留误导）
    if WORK.exists():
        shutil.rmtree(WORK)
    shutil.copytree(PKG, WORK)
    SCRIPTS = sorted(p.relative_to(PKG).as_posix() for p in PKG.rglob("*.py")
                     if p.is_file() and (p.name.startswith("verify") or p.name.startswith("recompute")))
    args = {"T3/T3D/recompute/recompute_independent.py":
            ["T3/T3D/evidence/T3D_EVIDENCE.json", "T3/T3D/recompute_out_v2.json"]}
    added = []
    for round_no in range(8):
        print("=== round", round_no, flush=True)
        progressed = 0
        for rel in SCRIPTS:
            cp = run_one(rel, args.get(rel))
            if cp.returncode == 0:
                continue
            err = cp.stderr or ""
            paths = re.findall(r"No such file or directory: '([^']+)'", err)
            for p in paths:
                if any(m in p for m in SKIP_MARKERS):
                    continue
                src, drel = src_of(p)
                if src is None or not src.exists():
                    continue
                if (PKG / drel).exists() and drel not in [r["dest"] for r in records if r["status"].startswith("runtime_gap")]:
                    continue
                # skip already-added in this run (dest in work too)
                r = add_one(src, drel, records)
                if r in ("added",) or r.startswith("dir:") and not r == "dir:0":
                    # sync to work
                    if src.is_dir():
                        for root, dirs, files in os.walk(PKG / drel):
                            for f in files:
                                q = Path(root) / f
                                w = WORK / q.relative_to(PKG)
                                w.parent.mkdir(parents=True, exist_ok=True)
                                if not w.exists():
                                    shutil.copy2(q, w)
                    else:
                        w = WORK / drel
                        w.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(PKG / drel, w)
                    print("  add", drel, "<-", str(src).replace("<HOME>", "~"), r, flush=True)
                    progressed += 1
                    added.append(drel)
        if not progressed:
            break
    doc["records"] = records
    doc["runtime_gap_added"] = sorted(set(added))
    CHK.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print("TOTAL ADDED", len(set(added)))
    for a in sorted(set(added)):
        print(" ", a)


if __name__ == "__main__":
    main()
