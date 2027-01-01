#!/usr/bin/env python3.10
# -*- coding: utf-8 -*-
"""merge_parts.py —— 装配五份 part 为整稿（只做装配/编号/插图/引用重排）

输入（只读）：sections/part1_front.md … part5_back.md
输出：PAPER_ROUND10_REWRITE.md

  1. 表格编号全文连续：表1–表11（§4 五张 + 附录A 一张补题注=表4–表9，附录B 两张=表10/表11）
  2. 主线图插在 §4.1 之前，相对路径引用
  3. 参考文献按全文首现顺序重排编号并同步改正文引用编号
  4. 不改任何 part 的实质内容/数字/边界句
"""
import re
from pathlib import Path

ROOT = Path("<WORK>/REWRITE_20261230")
SEC = ROOT / "sections"
OUT = ROOT / "PAPER_ROUND10_REWRITE.md"

# 旧编号 → 新编号（按全文首现顺序；见 evidence/merge_report.md）
REMAP = {
    1: 1, 34: 2, 2: 3, 3: 4, 4: 5, 5: 6, 6: 7, 7: 8, 8: 9,
    9: 10, 10: 11, 11: 12, 12: 13, 13: 14, 15: 15, 14: 16,
    16: 17, 17: 18, 18: 19, 19: 20, 20: 21, 21: 22, 22: 23,
    31: 24, 32: 25, 33: 26, 35: 27, 36: 28, 37: 29,
    23: 30, 24: 31, 25: 32, 26: 33, 27: 34, 28: 35, 29: 36, 30: 37,
}

CITE_RE = re.compile(r"\[(\d{1,2})\]")


def read(p, abs_path):
    t = (SEC / p).read_text(encoding="utf-8")
    assert abs_path not in t, "forbidden absolute path in %s" % p
    return t.rstrip("\n")


def remap_cites(text):
    def sub(m):
        n = int(m.group(1))
        if n in REMAP:
            return "[%d]" % REMAP[n]
        raise AssertionError("unmapped citation [%d]" % n)
    return CITE_RE.sub(sub, text)


part1 = read("part1_front.md", "<HOME>/")
part2 = read("part2_method.md", "<HOME>/")
part3 = read("part3_results_a.md", "<HOME>/")
part4 = read("part4_results_b.md", "<HOME>/")
part5 = read("part5_back.md", "<HOME>/")

# --- 1) 正文引用编号重排（part1 是唯一带 [n] 引用的一节）---
part1 = remap_cites(part1)
# 表 1 题注分隔符统一为全角空格（与表2/表3 同体例）
part1 = part1.replace("**表 1｜本轮读数与文献读数的对照**",
                      "**表1　本轮读数与文献读数的对照**")

# --- 2) 主线图插到 §4.1 之前（part3 无 §4 二级标题，装配时补上）---
FIG = (
    "## 4 结果\n\n"
    "**图1　四任务同种子配对闭环成功率：三臂对照（intact / bypass / 丢弃预测器）**\n\n"
    "![图1 四任务×三臂成功率](figures/fig1_main_result.png)\n\n"
)

# --- 3) 给 §4 与附录的表补题注（按出现顺序 = 表4…表11）---
CAP = {
    4: "**表4　四任务同种子配对闭环消融（intact vs bypass，n=50）**",
    5: "**表5　Reacher 对照臂与线性 surrogate（n=50）**",
    6: "**表6　动作头消费口径 `P_1..P_4` 的三组检验**",
    7: "**表7　推理期用 vs 丢弃预测器：两臂逐局配对闭环（n=50/臂）**",
    8: "**表8　M2 同 solve 反事实替换：四任务翻转率、ΔQ、剂量与分支**",
    9: "**表9　形式化检查项与读数**",
    10: "**表10　官方 checkpoint 池只读盘点**",
    11: "**表11　两端复现环境（2026-12-28 实测记录）**",
}


def add_captions(text, first_idx, expect):
    """按出现顺序给该节内的表块补题注；返回 (新文本, 下一个可用编号)。"""
    lines = text.split("\n")
    starts = []
    block_start = None
    for i, ln in enumerate(lines):
        if ln.startswith("|"):
            if block_start is None:
                block_start = i
        else:
            if block_start is not None:
                starts.append(block_start)
                block_start = None
    assert len(starts) == expect, "expected %d tables, got %d" % (expect, len(starts))
    for k, bs in reversed(list(enumerate(starts))):
        lines[bs:bs] = [CAP[first_idx + k], ""]
    return "\n".join(lines), first_idx + expect


part3 = part3.replace("### 4.1 主结果", FIG + "### 4.1 主结果", 1)
part3, nxt = add_captions(part3, 4, 3)
part4, nxt = add_captions(part4, nxt, 2)
part5, nxt = add_captions(part5, nxt, 3)
assert nxt == 12, "table numbering ends at %d" % nxt

# --- 4) 参考文献：按 REMAP 重建 1..37 编号列表 ---
head, refs_sec = part5.split("## 参考文献", 1)
pre, rest = refs_sec.split("\n[1] ", 1)
body, tail = ("[1] " + rest).split("\n**说明**", 1)
entries = {}
for m in re.finditer(r"^\[(\d+)\]\s+(.*)$", body, flags=re.M):
    entries[int(m.group(1))] = m.group(2).strip()
assert len(entries) == 37, "refs=%d" % len(entries)
new_order = sorted(entries, key=lambda n: REMAP[n])
# pre 只含条数说明「编号 [1]–[37]」，是条数不是引用，不重排
tail = remap_cites(tail)
refs_lines = ["## 参考文献" + pre.rstrip("\n"), ""]
for new_n, old_n in enumerate(new_order, start=1):
    assert REMAP[old_n] == new_n
    refs_lines.append("[%d] %s" % (new_n, entries[old_n]))
    refs_lines.append("")
refs_block = "\n".join(refs_lines).rstrip("\n") + "\n\n**说明**" + tail

doc = "\n\n".join([part1, part2, part3, part4, head.rstrip("\n")]) + "\n\n" + refs_block + "\n"
OUT.write_text(doc, encoding="utf-8")

print("wrote", OUT, len(doc.encode()), "bytes")
print("lines:", doc.count("\n"))
print("table rows:", sum(1 for l in doc.split("\n") if l.startswith("|")))
print("images:", len(re.findall(r"!\[[^\]]*\]\([^)]*\)", doc)))
