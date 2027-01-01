#!/usr/bin/env python3.10
# -*- coding: utf-8 -*-
"""recompute_structure.py —— 稿件结构机械量复算 / 阈值校验

判据来源（冻结件，不得在脚本里改阈值）：
  <WORK>/REWRITE_20261230/PREREG_20261230.md §3

用法：
  /usr/bin/python3.10 recompute_structure.py --md <稿件路径> --json-out <输出json路径>
      [--old-draft <旧稿路径>]   # 默认 round9 旧稿，用于算「正文 ≤ 旧稿 60%」的参照

退出码：
  0 = 六项有阈值的机械量全部 pass
  2 = 任一 fail（打印 FAIL 明细并写入 JSON）
  3 = 参数/文件错误

口径（全部只做字符串计数，不做语义判断）：
  - 标题：忽略围栏代码块（``` 之内）内的以 # 开头的行
  - 结果章：标题含「结果」的二级节；统计其下三级子节直至下一个 h1/h2
  - 表格行：以 | 开头的行（全文，含代码块，与旧稿基线口径一致 = 222）
  - 图片：Markdown 形式 ![alt](path) 的匹配数
  - 摘要节字数：标题含「摘要」的二级节正文（不含标题行）的 CJK 字符数 U+4E00–U+9FFF
  - 正文字数：自文件开头至第一个标题含「参考文献」或「附录」的二级节之前的 CJK 字符数
  - 匿名化泄露：逐行匹配「<OWNER>」、"<HOME>/"、 "<HOST>"、"<OWNER>"；同时报出现次数与命中行号
"""
import argparse
import datetime
import hashlib
import json
import os
import re
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
OLD_DRAFT_DEFAULT = os.environ.get(
    "IZ_OLD_DRAFT",
    str(_HERE / "baseline" / "PAPER_JEPA_ROUND9_20261230.sanitized.md"),
)
CJK_RE = re.compile(r"[\u4e00-\u9fff]")
IMG_RE = re.compile(r"!\[[^\]]*\]\([^)]*\)")
HEADING_RE = re.compile(r"^(#{1,6})\s+(.*)$")

LEAK_PATTERNS = [
    ("baozong", re.compile("\u5b9d\u603b")),
    ("abs_path_home", re.compile("\u002fhome\u002f")),
    ("host_<HOST>", re.compile("\u0033\u0030\u0039\u0030")),
    ("author_realname", re.compile("\u4e8e\u589e\u5b9d")),
]

# PREREG §3 阈值（冻结；不在执行中修改）
THRESH_RESULTS_SUBSECTIONS = 8
THRESH_TABLE_ROWS = 120
THRESH_BODY_RATIO = 0.60
THRESH_IMAGES_MIN = 1
THRESH_ABSTRACT_CJK = 300
THRESH_LEAK_HITS = 0


def sha256_bytes(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


def count_cjk(s: str) -> int:
    return len(CJK_RE.findall(s))


def parse_structure(text: str):
    """返回标题列表 [(line_idx0, level, title)]，忽略围栏代码块内的行。"""
    lines = text.splitlines()
    headings = []
    in_fence = False
    for i, line in enumerate(lines):
        stripped = line.lstrip()
        if stripped.startswith("```"):
            in_fence = not in_fence
            continue
        if in_fence:
            continue
        m = HEADING_RE.match(line)
        if m:
            headings.append((i, len(m.group(1)), m.group(2).strip()))
    return lines, headings


def section_bounds(lines, headings, pred):
    """找第一个满足 pred(title) 的 h2，返回 (heading_line_idx, end_idx_exclusive)。"""
    h2s = [h for h in headings if h[1] == 2]
    for idx, (li, lvl, title) in enumerate(h2s):
        if pred(title):
            if idx + 1 < len(h2s):
                end = h2s[idx + 1][0]
            else:
                end = len(lines)
            return li, end
    return None, None


def measure(md_path: Path, old_body_cjk: int):
    raw = md_path.read_bytes()
    text = raw.decode("utf-8")
    lines, headings = parse_structure(text)

    h2 = [h for h in headings if h[1] == 2]
    h3 = [h for h in headings if h[1] == 3]

    # 结果章三级子节
    res_start, res_end = section_bounds(lines, headings, lambda t: "结果" in t)
    if res_start is None:
        results_subsections = 0
        results_section_found = False
    else:
        results_subsections = sum(
            1 for (li, lvl, _t) in h3 if res_start < li < res_end
        )
        results_section_found = True

    # 表格行（以 | 开头）
    table_rows = sum(1 for ln in lines if ln.startswith("|"))

    # 图片
    images = len(IMG_RE.findall(text))

    # 摘要节 CJK
    abs_start, abs_end = section_bounds(lines, headings, lambda t: "摘要" in t)
    if abs_start is None:
        abstract_cjk = 0
        abstract_section_found = False
    else:
        abstract_cjk = count_cjk("\n".join(lines[abs_start + 1 : abs_end]))
        abstract_section_found = True

    # 正文 CJK（截止到第一个「参考文献」或「附录」二级节）
    cutoff = len(lines)
    for (li, lvl, title) in h2:
        if "参考文献" in title or "附录" in title:
            cutoff = li
            break
    body_cjk = count_cjk("\n".join(lines[:cutoff]))

    # 匿名化泄露
    leaks = []
    hit_lines = []
    for i, ln in enumerate(lines, start=1):
        line_hit = False
        for name, rx in LEAK_PATTERNS:
            for m in rx.finditer(ln):
                leaks.append(
                    {"line": i, "pattern": name, "match": m.group(0)}
                )
                line_hit = True
        if line_hit:
            hit_lines.append(i)
    leak_hits = len(leaks)

    body_cjk_limit = int(old_body_cjk * THRESH_BODY_RATIO)

    metrics = {
        "h2_count": {
            "value": len(h2),
            "threshold": None,
            "pass": None,
            "note": "PREREG 未设阈值，仅记录",
        },
        "h3_count": {
            "value": len(h3),
            "threshold": None,
            "pass": None,
            "note": "PREREG 未设阈值，仅记录",
        },
        "results_subsections": {
            "value": results_subsections,
            "threshold": {"op": "<=", "value": THRESH_RESULTS_SUBSECTIONS},
            "pass": results_subsections <= THRESH_RESULTS_SUBSECTIONS,
            "note": "标题含「结果」的二级节下的三级子节数（节存在=%s）"
            % results_section_found,
        },
        "table_rows": {
            "value": table_rows,
            "threshold": {"op": "<=", "value": THRESH_TABLE_ROWS},
            "pass": table_rows <= THRESH_TABLE_ROWS,
            "note": "以 | 开头的行（全文）",
        },
        "body_cjk": {
            "value": body_cjk,
            "threshold": {
                "op": "<=",
                "value": body_cjk_limit,
                "formula": "floor(旧稿正文CJK × 0.60)",
                "baseline_body_cjk": old_body_cjk,
                "ratio": THRESH_BODY_RATIO,
            },
            "pass": body_cjk <= body_cjk_limit,
            "note": "排除参考文献与附录两节",
        },
        "images": {
            "value": images,
            "threshold": {"op": ">=", "value": THRESH_IMAGES_MIN},
            "pass": images >= THRESH_IMAGES_MIN,
            "note": "Markdown ![alt](path) 形式",
        },
        "abstract_cjk": {
            "value": abstract_cjk,
            "threshold": {"op": "<=", "value": THRESH_ABSTRACT_CJK},
            "pass": abstract_cjk <= THRESH_ABSTRACT_CJK,
            "note": "标题含「摘要」的二级节正文 CJK（节存在=%s）"
            % abstract_section_found,
        },
        "leak_hits": {
            "value": leak_hits,
            "threshold": {"op": "==", "value": THRESH_LEAK_HITS},
            "pass": leak_hits == THRESH_LEAK_HITS,
            "note": "匹配 <OWNER> / <HOME>/ / <HOST> / <OWNER>",
        },
    }

    checks = {}
    for k, v in metrics.items():
        if v["pass"] is None:
            checks[k] = "INFO"
        else:
            checks[k] = "PASS" if v["pass"] else "FAIL"

    return {
        "input": {
            "md_path": str(md_path.resolve()),
            "md_bytes": len(raw),
            "md_lines": len(lines),
            "md_sha256": sha256_bytes(raw),
        },
        "metrics": metrics,
        "leaks": {
            "hits": leak_hits,
            "hit_line_count": len(hit_lines),
            "hit_lines": hit_lines,
            "details": leaks[:500],
            "details_truncated": len(leaks) > 500,
        },
        "checks": checks,
        "failed": [k for k, v in checks.items() if v == "FAIL"],
        "overall_pass": not any(v == "FAIL" for v in checks.values()),
        "exit_code": 0 if not any(v == "FAIL" for v in checks.values()) else 2,
    }


def main():
    ap = argparse.ArgumentParser(description="稿件结构机械量复算（PREREG 20261230 §3）")
    ap.add_argument("--md", required=True, help="待测稿件 markdown 路径")
    ap.add_argument("--json-out", required=True, help="输出 JSON 路径")
    ap.add_argument(
        "--old-draft",
        default=OLD_DRAFT_DEFAULT,
        help="旧稿路径（算正文 60% 参照；默认 round9 旧稿）",
    )
    args = ap.parse_args()

    md = Path(args.md)
    old = Path(args.old_draft)
    if not md.is_file():
        print("ERROR: 稿件不存在: %s" % md, file=sys.stderr)
        return 3
    if not old.is_file():
        print("ERROR: 旧稿参照不存在: %s" % old, file=sys.stderr)
        return 3

    old_text = old.read_text(encoding="utf-8")
    old_lines, old_headings = parse_structure(old_text)
    old_cutoff = len(old_lines)
    for (li, lvl, title) in [h for h in old_headings if h[1] == 2]:
        if "参考文献" in title or "附录" in title:
            old_cutoff = li
            break
    old_body_cjk = count_cjk("\n".join(old_lines[:old_cutoff]))

    res = measure(md, old_body_cjk)
    res["baseline"] = {
        "md_path": str(old.resolve()),
        "body_cjk": old_body_cjk,
        "body_cjk_60pct_floor": int(old_body_cjk * THRESH_BODY_RATIO),
    }
    res["prereg"] = {
        "file": os.environ.get("IZ_PREREG", str(Path(__file__).resolve().parent / "baseline" / "PREREG_20261230.sanitized.md")),
        "thresholds": {
            "results_subsections": "<= 8",
            "table_rows": "<= 120",
            "body_cjk": "<= floor(旧稿正文CJK x 0.60)",
            "images": ">= 1",
            "abstract_cjk": "<= 300",
            "leak_hits": "== 0",
            "h2_count": "no threshold",
            "h3_count": "no threshold",
        },
    }
    res["generated_at"] = datetime.datetime.now().astimezone().isoformat()
    res["script"] = {
        "path": str(Path(__file__).resolve()),
        "sha256": sha256_bytes(Path(__file__).read_bytes()),
    }

    out = Path(args.json_out)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(
        json.dumps(res, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )

    print("md: %s" % res["input"]["md_path"])
    print("baseline body_cjk=%d -> limit=%d" % (old_body_cjk, res["baseline"]["body_cjk_60pct_floor"]))
    for k, v in res["metrics"].items():
        th = v["threshold"]
        ths = "" if th is None else " (thr %s %s)" % (th["op"], th["value"])
        print("  %-22s value=%-8s %-4s%s" % (k, v["value"], res["checks"][k], ths))
    if res["failed"]:
        print("FAIL 明细:")
        for k in res["failed"]:
            v = res["metrics"][k]
            print("  - %s: value=%s threshold=%s" % (k, v["value"], v["threshold"]))
        if res["leaks"]["hits"]:
            print("  leak hit_lines(first 20): %s" % res["leaks"]["hit_lines"][:20])
    print("overall_pass=%s exit_code=%d" % (res["overall_pass"], res["exit_code"]))
    return res["exit_code"]


if __name__ == "__main__":
    sys.exit(main())
