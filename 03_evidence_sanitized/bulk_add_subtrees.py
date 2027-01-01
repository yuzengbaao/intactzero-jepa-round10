#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""把脚本实际依赖的 round9 子树（排除 cache/ 与 >50MiB 单文件）整棵补入包。

缘由：盘点静态解析遗漏了运行期动态拼接的路径；真跑暴露后逐文件补不收敛。
仍按同一匿名化口径，逐文件记录到 inputs_anonymize_check.json。
"""
from __future__ import annotations
import json, os, sys
from pathlib import Path

R10 = Path("<WORK>/REWRITE_20261230")
PKG = R10 / "REPRO_PKG"
R9 = Path("<HOME>/work/intactzero-full-20261225/round9")
CHK = R10 / "evidence/inputs_anonymize_check.json"
MAXB = 50 * 1024 * 1024
sys.path.insert(0, str(R10 / "evidence"))
import build_inputs as B  # noqa: E402
import recheck_inputs_anon as RCK  # noqa: E402

SUBTREES = ["E1", "E2", "G2", "M2", "N3", "P6", "P8", "P11", "R2", "R4", "R5", "R6",
            "R7", "R8", "R9_0", "R9_2", "R9_3", "S1_SEEDS", "V2"]


def anon_check(dp):
    raw = dp.read_bytes()
    if b"\x00" in raw or dp.suffix.lower() not in {
            ".json", ".jsonl", ".md", ".txt", ".log", ".yaml", ".yml", ".cfg", ".toml",
            ".py", ".sh", ".srt", ".csv", ".tsv", ".html"}:
        return "binary", None
    try:
        t = raw.decode("utf-8-sig")
    except UnicodeDecodeError:
        return "binary", None
    new = B.anon_text(t)
    if new != t:
        open(dp, "w", encoding="utf-8", newline="").write(new)
    if dp.suffix == ".json":
        try:
            ja, jb = json.loads(t), json.loads(new)
            ok = bool(B.numeq(ja, jb) and RCK.transform_tree(ja) == jb)
            return "text", {"kind": "json", "numeric_bool_array_struct_equal": bool(B.numeq(ja, jb)),
                            "equals_transform_tree": RCK.transform_tree(ja) == jb}
        except Exception as e:  # noqa: BLE001
            return "text", {"kind": "json", "error": str(e)}
    la, lb = t.splitlines(), new.splitlines()
    bad = [i for i, (x, y) in enumerate(zip(la, lb), 1) if y != B.anon_text(x)]
    return "text", {"kind": "text_tokens", "mismatch_lines": bad[:10],
                    "lines_before": len(la), "lines_after": len(lb)}


def main():
    doc = json.load(open(CHK, encoding="utf-8"))
    records = doc["records"]
    seen = {r.get("dest") for r in records}
    n_add = n_bytes = 0
    for top in SUBTREES:
        base = R9 / top
        for root, dirs, files in os.walk(base):
            dirs[:] = [d for d in dirs if d not in ("cache", ".git", "__pycache__")]
            for f in files:
                sp = Path(root) / f
                if sp.is_symlink() and not sp.exists():
                    continue
                rel = sp.relative_to(R9).as_posix()
                if rel in seen:
                    continue
                if sp.stat().st_size > MAXB:
                    records.append({"source": "~" + str(sp)[len("<HOME>"):], "dest": rel,
                                    "bytes": sp.stat().st_size,
                                    "status": "gap_skipped_gt50MiB"})
                    seen.add(rel)
                    continue
                dp = PKG / rel
                if dp.exists():
                    records.append({"source": "~" + str(sp)[len("<HOME>"):], "dest": rel,
                                    "bytes": dp.stat().st_size, "status": "kept_existing_pkg_file"})
                    seen.add(rel)
                    continue
                dp.parent.mkdir(parents=True, exist_ok=True)
                import shutil
                shutil.copy2(sp, dp)
                kind, chk = anon_check(dp)
                rec = {"source": "~" + str(sp)[len("<HOME>"):], "dest": rel,
                       "bytes": dp.stat().st_size, "status": "subtree_added",
                       "sensitive_before": B.scan(open(sp, encoding="utf-8", errors="ignore").read())
                       if kind == "text" else {}, "check": chk}
                if kind == "binary":
                    rec["status"] = "subtree_added_binary"
                    rec["check"] = {"kind": "binary_not_applicable"}
                records.append(rec)
                seen.add(rel)
                n_add += 1
                n_bytes += dp.stat().st_size
        print(top, "cum files", n_add, "MiB", round(n_bytes / 1048576, 1), flush=True)
    doc["records"] = records
    CHK.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ADDED", n_add, round(n_bytes / 1048576, 1))


if __name__ == "__main__":
    main()
