#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""重算 inputs_anonymize_check.json 的逐文件相等性校验（不重拷、不改文件）。

判据：
  JSON : 解析(utf-8-sig) 后结构逐字段相等（键/数组长度/数值/布尔/None 全等），
         且 新对象 == transform_tree(旧对象)（只允许标识串/键改名）。
  文本 : 逐行、逐空白 token 比较；每个 token 要么完全相同，要么等于 anon_text(旧 token)；
         纯数值 token 必须在原位完全相等。
  二进制: not_applicable（单独列出）。
"""
from __future__ import annotations
import json, re, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import build_inputs as B  # noqa: E402

R10 = Path("<WORK>/REWRITE_20261230")
PKG = R10 / "REPRO_PKG"
CHK = R10 / "evidence/inputs_anonymize_check.json"
NUM_RE = re.compile(r"^-?\d+(?:\.\d+)?(?:[eE][-+]?\d+)?$")


def transform_tree(obj):
    if isinstance(obj, dict):
        return {(B.anon_text(k) if isinstance(k, str) else k): transform_tree(v)
                for k, v in obj.items()}
    if isinstance(obj, list):
        return [transform_tree(v) for v in obj]
    if isinstance(obj, str):
        return B.anon_text(obj)
    return obj


def main():
    d = json.load(open(CHK, encoding="utf-8"))
    stats = {"json_checked": 0, "json_passed": 0, "text_checked": 0, "text_passed": 0,
             "binary_not_applicable": 0, "kept_existing": 0, "skipped_broken": 0}
    for r in d["records"]:
        if r["status"] in ("kept_existing_pkg_file", "skipped_broken_symlink", "no_dest_mapping"):
            stats["kept_existing" if r["status"] == "kept_existing_pkg_file" else "skipped_broken"] += 1
            continue
        src = "<HOME>" + r["source"][1:] if r["source"].startswith("~") else r["source"]
        dp = PKG / r["dest"]
        if r["status"].startswith("copied_binary"):
            stats["binary_not_applicable"] += 1
            r["check"] = {"kind": "binary_not_applicable",
                          "note": "二进制权重/数组/图像/数据库，不做文本匿名化",
                          "sha256": B.sha_file(dp)}
            r["anonymize_passed"] = None
            continue
        raw_src = open(src, "rb").read()
        raw_dst = open(dp, "rb").read()
        try:
            a = raw_src.decode("utf-8-sig")
            b = raw_dst.decode("utf-8-sig")
        except UnicodeDecodeError:
            stats["binary_not_applicable"] += 1
            r["check"] = {"kind": "non_utf8_not_applicable"}
            r["anonymize_passed"] = None
            continue
        if dp.suffix == ".json":
            stats["json_checked"] += 1
            try:
                ja, jb = json.loads(a), json.loads(b)
                struct_ok = B.numeq(ja, jb)
                exact_ok = transform_tree(ja) == jb
                r["check"] = {"kind": "json", "parse_ok": True,
                              "numeric_bool_array_struct_equal": bool(struct_ok),
                              "equals_transform_tree": bool(exact_ok)}
                r["anonymize_passed"] = bool(struct_ok and exact_ok)
            except Exception as e:  # noqa: BLE001
                r["check"] = {"kind": "json", "parse_ok": False, "error": str(e)}
                r["anonymize_passed"] = False
            stats["json_passed"] += 1 if r["anonymize_passed"] else 0
        else:
            stats["text_checked"] += 1
            la, lb = a.splitlines(), b.splitlines()
            bad = []
            numeric_bad = []
            for i, (x, y) in enumerate(zip(la, lb), 1):
                if y != B.anon_text(x):
                    bad.append(i)
                    continue
                # 纯数值 token 多重集必须一致（主机名 <HOST> 除外）
                nx = sorted(t for t in re.findall(r"\S+", x)
                            if NUM_RE.match(t) and t != "<HOST>")
                ny = sorted(t for t in re.findall(r"\S+", y)
                            if NUM_RE.match(t) and t != "<HOST>")
                if nx != ny:
                    numeric_bad.append(i)
            ok = (len(la) == len(lb)) and not bad and not numeric_bad
            r["check"] = {"kind": "text_tokens", "lines_before": len(la), "lines_after": len(lb),
                          "token_or_transform_equal": ok, "mismatch_lines": bad[:20],
                          "numeric_token_changed_lines": numeric_bad[:20]}
            r["anonymize_passed"] = bool(ok)
            stats["text_passed"] += 1 if ok else 0

    d["stats_v2"] = stats
    d["criteria"] = ("只改标识字段（/home 路径、主机名<HOST>、BF设备名、<WINUSER>用户名、<OWNER>）；"
                     "JSON 结构/数值/布尔/数组逐字段相等；文本逐行逐 token 仅允许 anon_text 变换；"
                     "纯数值 token 原位不变；二进制不适用")
    CHK.write_text(json.dumps(d, ensure_ascii=False, indent=1), encoding="utf-8")
    print(json.dumps(stats, ensure_ascii=False, indent=1))
    failed = [(r["dest"], r["check"]) for r in d["records"] if r.get("anonymize_passed") is False]
    print("failed:", len(failed), failed[:5])


if __name__ == "__main__":
    main()
