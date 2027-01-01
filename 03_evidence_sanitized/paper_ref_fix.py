#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""补齐 PAPER 系列 verify 脚本要求的 './round9/<x>' 与 '<HOME>/llm-wiki-vault/<x>' 引用路径。"""
from __future__ import annotations
import json, os, re, shutil, sys
from pathlib import Path

R10 = Path("<WORK>/REWRITE_20261230")
PKG = R10 / "REPRO_PKG"
R9 = Path("<HOME>/work/intactzero-full-20261225/round9")
HOME = Path("<HOME>")
CHK = R10 / "evidence/inputs_anonymize_check.json"
sys.path.insert(0, str(R10 / "evidence"))
import build_inputs as B  # noqa: E402
import recheck_inputs_anon as RCK  # noqa: E402

PAPERS = ["PAPER/PAPER_JEPA_ROUND9_20261227.md", "PAPER/PAPER_JEPA_ROUND9_20261228.md",
          "PAPER_20261230/PAPER_JEPA_ROUND9_20261230.md"]


def add_file(src: Path, rel: str, records, seen):
    dp = PKG / rel
    if dp.exists() or rel in seen:
        return 0
    dp.parent.mkdir(parents=True, exist_ok=True)
    shutil.copy2(src, dp)
    raw = dp.read_bytes()
    rec = {"source": "~" + str(src)[len("<HOME>"):], "dest": rel,
           "bytes": dp.stat().st_size, "status": "paper_ref_added"}
    if b"\x00" in raw:
        rec["check"] = {"kind": "binary_not_applicable"}
    else:
        try:
            t = raw.decode("utf-8-sig")
            new = B.anon_text(t)
            if new != t:
                open(dp, "w", encoding="utf-8", newline="").write(new)
            if dp.suffix == ".json":
                ja, jb = json.loads(t), json.loads(new)
                rec["check"] = {"kind": "json", "numeric_bool_array_struct_equal": bool(B.numeq(ja, jb)),
                                "equals_transform_tree": RCK.transform_tree(ja) == jb}
            else:
                rec["check"] = {"kind": "text_tokens",
                                "mismatch_lines": [i for i, (x, y) in enumerate(
                                    zip(t.splitlines(), new.splitlines()), 1) if y != B.anon_text(x)][:10]}
        except Exception as e:  # noqa: BLE001
            rec["check"] = {"kind": "error", "error": str(e)}
    records.append(rec)
    seen.add(rel)
    return 1


def main():
    doc = json.load(open(CHK, encoding="utf-8"))
    records = doc["records"]
    seen = {r.get("dest") for r in records}
    toks = set()
    for p in PAPERS:
        t = open(PKG / p, encoding="utf-8").read()
        for tok in re.findall(r"`([^`\n]+)`", t):
            tok = tok.strip()
            if tok.startswith(".../") or tok.startswith("<HOME>/"):
                toks.add(tok)
        for tok in re.findall(r"<HOME>/[^\s`）)；;，、,]+", t):
            toks.add(tok.rstrip("。.；;"))
    n = 0
    for tok in sorted(toks):
        if any(ch in tok for ch in "<>*{}"):
            continue
        if tok.startswith(".../"):
            sub = tok[4:]
            # 候选1: ./round9/<sub>  候选2: ./<sub>（../round9 的兜底）
            for cand in (sub, sub[len("round9/"):] if sub.startswith("round9/") else None):
                if not cand:
                    continue
                src = R9 / cand
                if src.is_file():
                    n += add_file(src, "round9/" + cand, records, seen)
                    break
                # 若包根已有该文件，复制到 round9/
                rootf = PKG / cand
                if rootf.is_file():
                    dest = PKG / "round9" / cand
                    if not dest.exists():
                        dest.parent.mkdir(parents=True, exist_ok=True)
                        shutil.copy2(rootf, dest)
                        records.append({"source": "pkg:" + cand, "dest": "round9/" + cand,
                                        "bytes": dest.stat().st_size,
                                        "status": "paper_ref_mirrored_from_pkg"})
                        seen.add("round9/" + cand)
                        n += 1
                    break
        elif tok.startswith("<HOME>/"):
            src = HOME / tok[2:]
            if src.is_file():
                n += add_file(src, tok[2:], records, seen)
    doc["records"] = records
    CHK.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print("ADDED/MIRRORED", n)


if __name__ == "__main__":
    main()
