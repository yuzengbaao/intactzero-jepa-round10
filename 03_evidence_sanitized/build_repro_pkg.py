#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""build_repro_pkg.py —— 从只读 round9 拷入三类承诺资产 + 两个单入口/验收件，
做标识字段匿名化，产出 REPRO_PKG/ 与 evidence/sidecar_anonymize_check.json。

纪律:
  - round9 只读（本脚本只 open(...) 读）。
  - sidecar 只改标识字段(字符串值/键)；数值/布尔/None/结构/数组长度一律不动。
  - 不改任何读数数字。
"""
from __future__ import annotations

import hashlib
import json
import os
import shutil
import sys
from pathlib import Path

R9 = Path("<HOME>/work/intactzero-full-20261225/round9")
R10 = Path("<WORK>/REWRITE_20261230")
PARENT = "<HOME>/work/intactzero-full-20261225"
R9ABS = PARENT + "/round9"
R10ABS = PARENT + "/round10/REWRITE_20261230"
PKG = R10 / "REPRO_PKG"
EVID = R10 / "evidence"

# 需 torch/sklearn/PIL/h5py 的脚本：不在「Python3.10+numpy/scipy」可跑范围，
# 以 .py.txt 原文随包（不删、不改数值），由 README/FAILURES 逐条列明。
EXCLUDED_SCRIPTS = {
    "P10/verify.py", "P9/verify.py", "U1/recompute_u1.py", "P5B/verify.py",
    "P5C/verify.py", "P7/verify.py", "V1/verify.py", "V2/verify.py",
}

MARKERS = ("<OWNER>", "<OWNER>", "<HOME>/", "<HOST>", "<DEVICE>",
           "<WINHOME>", "E:\\", "<WINUSER>")


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


# ----------------------------------------------------------------- selection
def collect() -> dict[str, list[Path]]:
    def walk(pred):
        hits = []
        for root, dirs, files in os.walk(R9):
            for f in files:
                p = Path(root) / f
                if os.path.islink(p):
                    continue            # 断链/符号链接不入包
                if pred(f):
                    hits.append(p)
        return sorted(hits)

    readings = walk(lambda f: f == "readings.json")
    verifs = walk(lambda f: f in ("verification.json", "verification_v1b.json")
                  or f.startswith("verification"))
    statuses = walk(lambda f: f == "run_status.json")
    evals = walk(lambda f: f == "evaluate.rc")
    agg = [R9 / x for x in ("READINGS_ROUND9.json", "VERIFY_ROUND9.json")
           if (R9 / x).exists() and not os.path.islink(R9 / x)]
    c1 = sorted(set(readings + verifs + statuses + evals + agg))
    c2 = walk(lambda f: f.endswith(".txt.json"))
    c3 = walk(lambda f: f.endswith(".py")
              and (f.startswith("verify") or f.startswith("recompute")))
    c4 = [R9 / "reproduce_all.sh", R9 / "README_REPRO.md"]
    c5 = [R9 / "PAPER_RULES/patches/verify_p0_4.py"]
    allf = sorted(set(c1 + c2 + c3 + c4 + c5))
    return {"C1_readings": c1, "C2_sidecars": c2, "C3_scripts": c3,
            "C4_entry": c4, "C5_verify_p0_4": c5, "ALL": allf}


# ----------------------------------------------------------------- anonymize
def anon_str(s: str) -> str:
    """只用于字符串/注释：把绝对路径改相对包根，抹掉主机指纹与人名。"""
    t = s
    t = t.replace(R10ABS + "/", "").replace(R9ABS + "/", "")
    t = t.replace(R10ABS, ".").replace(R9ABS, ".")
    t = t.replace(PARENT + "/", "upstream/").replace(PARENT, "upstream")
    t = t.replace("<WINHOME>", "<WINHOME>\\\\user")
    t = t.replace("<WINHOME>", "<WINHOME>\\user")
    t = t.replace("E:\\\\", "D:\\\\").replace("E:\\", "D:\\")
    t = t.replace("<DEVICE>", "WINBOX-A")
    t = t.replace("NVIDIA GeForce RTX <HOST>", "NVIDIA GeForce RTX GPU")
    t = t.replace("RTX <HOST>", "RTX GPU").replace("RTX<HOST>", "RTXGPU")
    t = t.replace("<HOST>_vram_free_mib", "gpu_vram_free_mib")
    t = t.replace("win<HOST>", "wingpu")
    t = t.replace("<HOST>-required", "gpu-required")
    t = t.replace("<OWNER>", "<redacted>").replace("<OWNER>", "<redacted>")
    t = t.replace("<HOME>/", "<HOME>/").replace("<HOME>", "~")
    t = t.replace("<HOME>/", "<HOME>/")
    t = t.replace("<HOST>", "GPU")
    t = t.replace("<WINUSER>", "user")
    return t


def transform_tree(obj):
    """递归：只改 str 值与 str 键；其余原样。返回 (新对象, diffs)。"""
    diffs: list[dict] = []

    def rec(o, path):
        if isinstance(o, dict):
            new = {}
            for k, v in o.items():
                nk = anon_str(k) if isinstance(k, str) else k
                if nk != k:
                    diffs.append({"path": path + "/<key>", "kind": "key",
                                  "old": k[:200], "new": nk[:200]})
                if nk in new:
                    raise RuntimeError("key collision at %s: %r" % (path, nk))
                new[nk] = rec(v, path + "/" + str(k))
            return new
        if isinstance(o, list):
            return [rec(v, "%s[%d]" % (path, i)) for i, v in enumerate(o)]
        if isinstance(o, str):
            nv = anon_str(o)
            if nv != o:
                diffs.append({"path": path, "kind": "str",
                              "old": o[:200], "new": nv[:200]})
            return nv
        return o

    return rec(obj, ""), diffs


def anonymize_json_text(text: str):
    """保持原排版：只把「被改动的字符串/键」的 JSON 转义形式做文本替换。"""
    obj = json.loads(text)
    new_obj, _ = transform_tree(obj)
    olds: list[tuple[str, str]] = []

    def walk2(a, b):
        if isinstance(a, dict):
            for (ka, va), (kb, vb) in zip(a.items(), b.items()):
                if ka != kb:
                    olds.append((ka, kb))
                walk2(va, vb)
        elif isinstance(a, list):
            for va, vb in zip(a, b):
                walk2(va, vb)
        elif isinstance(a, str) and a != b:
            olds.append((a, b))

    walk2(obj, new_obj)
    if not olds:
        return text, []
    new_text = text
    seen = set()
    for old, new in sorted(olds, key=lambda kv: -len(kv[0])):
        if old in seen:
            continue
        seen.add(old)
        o = json.dumps(old, ensure_ascii=False)
        n = json.dumps(new, ensure_ascii=False)
        new_text = new_text.replace(o, n)
    chk = json.loads(new_text)
    if chk != new_obj:
        raise RuntimeError("文本替换后与结构变换不一致（%d 处替换）" % len(olds))
    return new_text, olds


# ---- 非 JSON 文本（.py/.sh/.md） -------------------------------------------
def anonymize_textfile(text: str) -> str:
    return anon_str(text)


# ----------------------------------------------------------------- sidecar 校验
def tree_diff_audit(a, b, path=""):
    """返回 非标识差异列表；非标识差异 = 数值/布尔/None/长度/结构/非敏感字符串变化。"""
    bad = []
    if isinstance(a, bool) != isinstance(b, bool):
        bad.append({"path": path, "why": "bool/非bool 类型变化"})
        return bad
    if isinstance(a, dict):
        if not isinstance(b, dict):
            bad.append({"path": path, "why": "类型变化"})
            return bad
        if set(a) != set(b):
            # 允许「标识键重命名」：键经 anon_str 映射后必须与新版键集完全一致，
            # 且被改的键本身必须带敏感标记（= 标识键，不是任意重命名）。
            mapped = {k: anon_str(k) if isinstance(k, str) else k for k in a}
            unauthorized = [k for k, nk in mapped.items() if nk != k
                            and not any(m in k for m in MARKERS)]
            if unauthorized:
                bad.append({"path": path, "why": "非标识键被重命名: %r" % (unauthorized[:3],)})
                return bad
            if set(mapped.values()) != set(b):
                bad.append({"path": path, "why": "键集合变化 +%d/-%d" % (
                    len(set(b) - set(mapped.values())), len(set(mapped.values()) - set(b)))})
                return bad
            for k, nk in mapped.items():
                bad += tree_diff_audit(a[k], b[nk], path + "/" + str(k))
            return bad
        for k in a:
            bad += tree_diff_audit(a[k], b[k], path + "/" + str(k))
        return bad
    if isinstance(a, list):
        if not isinstance(b, list):
            bad.append({"path": path, "why": "类型变化"})
            return bad
        if len(a) != len(b):
            bad.append({"path": path, "why": "数组长度变化 %d→%d" % (len(a), len(b))})
            return bad
        for i, (x, y) in enumerate(zip(a, b)):
            bad += tree_diff_audit(x, y, "%s[%d]" % (path, i))
        return bad
    if isinstance(a, str):
        if not isinstance(b, str):
            bad.append({"path": path, "why": "str→非str"})
            return bad
        if a != b and not any(m in a for m in MARKERS):
            bad.append({"path": path, "why": "非标识字符串被改: %r → %r" % (a[:80], b[:80])})
        return bad
    if isinstance(a, (int, float)) or a is None:
        if a != b or type(a) is not type(b):
            bad.append({"path": path, "why": "数值/None 变化 %r → %r" % (a, b)})
        return bad
    if a != b:
        bad.append({"path": path, "why": "未知类型变化"})
    return bad


# ----------------------------------------------------------------- main
def main(argv):
    sel = collect()
    print("selection:", {k: len(v) for k, v in sel.items() if k != "ALL"},
          "ALL=%d" % len(sel["ALL"]))

    if PKG.exists():
        shutil.rmtree(PKG)
    PKG.mkdir(parents=True)

    sidecars = {p.relative_to(R9).as_posix() for p in sel["C2_sidecars"]}
    check = {"generated_at": "2026-12-30", "root_readonly": str(R9),
             "note": "sidecar 改写前后『除标识字段外逐字段相等』校验；数值/布尔/None/结构/数组长度必须完全一致",
             "files": [], "n_files": 0, "n_pass": 0, "n_fail": 0,
             "total_diffs": 0, "diff_kinds": {},
             "non_identifier_diffs": [],
             "excluded_scripts": sorted(EXCLUDED_SCRIPTS)}

    for src in sel["ALL"]:
        rel = src.relative_to(R9).as_posix()
        dst = PKG / rel
        raw = src.read_bytes()
        if rel.endswith(".json"):
            text = raw.decode("utf-8")
            new_text, diffs = anonymize_json_text(text)
            if rel in sidecars:
                a = json.loads(text)
                b = json.loads(new_text)
                bad = tree_diff_audit(a, b)
                entry = {"path": rel, "n_diffs": len(diffs),
                         "sha256_before": sha256_bytes(raw),
                         "sha256_after": sha256_bytes(new_text.encode("utf-8")),
                         "sample_diffs": diffs[:3], "ok": not bad}
                check["files"].append(entry)
                check["n_files"] += 1
                check["n_pass"] += int(entry["ok"])
                check["n_fail"] += int(not entry["ok"])
                check["total_diffs"] += len(diffs)
                for bit in bad[:5]:
                    check["non_identifier_diffs"].append({"file": rel, **bit})
            out = new_text
        else:
            out = anonymize_textfile(raw.decode("utf-8"))
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(out.encode("utf-8"))

        if rel in EXCLUDED_SCRIPTS:          # 原文不动，仅改扩展名 → .py.txt
            os.rename(dst, Path(str(dst) + ".txt"))

    missing = [p.relative_to(R9).as_posix() for p in sel["ALL"]
               if not ((PKG / p.relative_to(R9)).exists()
                       or (PKG / (p.relative_to(R9).as_posix() + ".txt")).exists())]
    check["missing_in_pkg"] = missing

    EVID.mkdir(parents=True, exist_ok=True)
    (EVID / "sidecar_anonymize_check.json").write_text(
        json.dumps(check, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")

    files = [p for p in PKG.rglob("*") if p.is_file()]
    print("pkg files=%d bytes=%d" % (len(files), sum(p.stat().st_size for p in files)))
    print("sidecar check: files=%d pass=%d fail=%d diffs=%d"
          % (check["n_files"], check["n_pass"], check["n_fail"], check["total_diffs"]))
    print("non_identifier_diffs=%d missing=%d" % (len(check["non_identifier_diffs"]), len(missing)))
    return 0 if (check["n_fail"] == 0 and not missing) else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
