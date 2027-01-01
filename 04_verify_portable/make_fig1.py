#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""make_fig1.py —— 主线图 fig1：四任务 × 三臂成功率对比。

数据唯一来源：evidence/fig1_data.json（其数值逐格指回旧稿行号）。
本脚本不计算任何新读数：只做 x/50 的百分比显示换算，并在画图前机械核对
「每个值在旧稿指定行里确实出现」与「旧稿 sha256 未变」。

运行： /usr/bin/python3.10 make_fig1.py
输出： figures/fig1_main_result.png
"""
import hashlib
import json
import os
import sys
import warnings
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent          # .../round10/REWRITE_20261230
REPO = ROOT.parents[1]                                  # .../intactzero-full-20261225
DATA = ROOT / "evidence" / "fig1_data.json"
OUT = ROOT / "figures" / "fig1_main_result.png"

FORBIDDEN = tuple(["\u5b9d\u603b", "\u4e8e\u589e\u5b9d", "\u002fhome\u002f", "\u0033\u0030\u0039\u0030"])

# 候选 CJK 字体（显式路径，取第一个覆盖全部用字的）
FONT_CANDIDATES = [
    "/usr/share/fonts/opentype/noto/NotoSansCJK-Regular.ttc",
    "/usr/share/fonts/truetype/wqy/wqy-zenhei.ttc",
    "/usr/share/fonts/truetype/droid/DroidSansFallbackFull.ttf",
]

ARM_ORDER = ["intact", "bypass", "discard"]
TASK_ORDER = ["TwoRoom", "PushT", "Reacher", "Cube"]
COLORS = {"intact": "#2f5d8a", "bypass": "#d98b3c", "discard": "#7a8b99"}
EDGE = {"intact": "#1f3f5e", "bypass": "#a56323", "discard": "#57636e"}

TITLE = "图1　四任务三臂成功率对比（每臂 n=50）"
XLABEL = "任务"
YLABEL = "成功率（%）"
FOOT = ("读数来源：旧稿 §5.2（intact / bypass，eval seed 0）与 §5.14 臂 B（discard）。"
        "柱顶标 x/50；分母固定为 50。\n"
        "注：§5.2 中 TwoRoom 另有 eval seed 1、42 两行，PushT 另有 eval seed 42 一行，本图未重复展示。")


def die(msg):
    print("FAIL: " + msg, file=sys.stderr)
    sys.exit(2)


def load_and_check():
    if not DATA.exists():
        die("找不到数据件 %s" % DATA)
    d = json.loads(DATA.read_text(encoding="utf-8"))
    prov = d["provenance"]
    paper = REPO / prov["source_paper"]
    if not paper.exists():
        die("找不到旧稿 %s" % paper)
    raw = paper.read_bytes()
    sha = hashlib.sha256(raw).hexdigest()
    if sha != prov["source_sha256"]:
        die("旧稿 sha256 与登记件不符（旧稿被改动？）: %s" % sha)
    lines = raw.decode("utf-8").split("\n")

    vals = d["values"]
    seen = set()
    for v in vals:
        key = (v["task"], v["arm"])
        if key in seen:
            die("重复格 %s" % (key,))
        seen.add(key)
        if v["n"] != prov["n_per_arm"]:
            die("分母不符 %s" % (key,))
        if abs(v["rate_pct"] - 100.0 * v["success"] / v["n"]) > 1e-9:
            die("百分比与 x/n 不符 %s" % (key,))
        ln = v["paper_line"]
        cell = lines[ln - 1]
        if v["paper_cell"] not in cell:
            die("第 %d 行找不到该读数 %s" % (ln, v["paper_cell"]))
    missing = [(t, a) for t in TASK_ORDER for a in ARM_ORDER if (t, a) not in seen]
    if missing:
        die("数据件缺格: %s" % missing)
    if len(vals) != d["value_count"] or len(vals) != 12:
        die("数值个数应为 12，实为 %d" % len(vals))
    return d, lines, sha


def collect_strings(vals, arms):
    txt = [TITLE, XLABEL, YLABEL, FOOT]
    txt += [a["label"] for a in arms]
    txt += [t for t in TASK_ORDER]
    for v in vals:
        txt.append("%d/%d" % (v["success"], v["n"]))
    return txt


def pick_font(strings):
    from fontTools.ttLib import TTFont, TTCollection

    chars = set("".join(strings)) - set(" \n\t")
    need = sorted(chars)

    def covered(path):
        fonts = TTCollection(path).fonts if path.endswith(".ttc") else [TTFont(path)]
        cmap = set()
        for f in fonts:
            for t in f["cmap"].tables:
                cmap.update(t.cmap.keys())
        return [c for c in need if ord(c) not in cmap]

    for path in FONT_CANDIDATES:
        if not os.path.exists(path):
            continue
        miss = covered(path)
        if not miss:
            return path, need, []
    return None, need, sorted({c for p in FONT_CANDIDATES if os.path.exists(p) for c in covered(p)})


def main():
    d, lines, sha = load_and_check()
    vals = {(v["task"], v["arm"]): v for v in d["values"]}
    arms = d["arms"]

    strings = collect_strings(d["values"], arms)
    for s in strings:
        for bad in FORBIDDEN:
            if bad in s:
                die("图内文本命中禁写串 %r: %r" % (bad, s))

    font_path, need, miss = pick_font(strings)
    if font_path is None:
        die("没有覆盖全部用字的 CJK 字体，缺: %s" % "".join(miss))
    print("[font] %s" % font_path)

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib import font_manager as fm

    fm.fontManager.addfont(font_path)
    family = fm.FontProperties(fname=font_path).get_name()
    plt.rcParams["font.family"] = family
    plt.rcParams["font.sans-serif"] = [family]
    plt.rcParams["axes.unicode_minus"] = False
    plt.rcParams["figure.facecolor"] = "white"
    plt.rcParams["savefig.facecolor"] = "white"

    fig, ax = plt.subplots(figsize=(8.4, 4.9), dpi=220)
    ax.set_facecolor("white")

    width = 0.26
    xs = range(len(TASK_ORDER))
    for i, a in enumerate(ARM_ORDER):
        ys, labels = [], []
        for t in TASK_ORDER:
            v = vals[(t, a)]
            ys.append(v["rate_pct"])
            labels.append("%d/%d" % (v["success"], v["n"]))
        pos = [x + (i - 1) * width for x in xs]
        bars = ax.bar(pos, ys, width=width * 0.92, color=COLORS[a],
                      edgecolor=EDGE[a], linewidth=0.7, zorder=3,
                      label=next(x["label"] for x in arms if x["key"] == a))
        for b, y, lab in zip(bars, ys, labels):
            ax.text(b.get_x() + b.get_width() / 2, y + 1.6, lab,
                    ha="center", va="bottom", fontsize=7.4, color="#333333", zorder=4)

    ax.set_xticks(list(xs))
    ax.set_xticklabels(TASK_ORDER, fontsize=11)
    ax.set_ylim(0, 112)
    ax.set_yticks([0, 20, 40, 60, 80, 100])
    ax.set_ylabel(YLABEL, fontsize=11)
    ax.set_xlabel(XLABEL, fontsize=11)
    ax.set_title(TITLE, fontsize=12.5, pad=10)
    ax.grid(axis="y", color="#dddddd", linewidth=0.6, zorder=0)
    ax.set_axisbelow(True)
    for s in ("top", "right"):
        ax.spines[s].set_visible(False)
    for s in ("left", "bottom"):
        ax.spines[s].set_color("#888888")

    fig.legend(loc="lower center", bbox_to_anchor=(0.5, 0.095), ncol=3,
               frameon=False, fontsize=8.2, handlelength=1.5, handletextpad=0.55,
               columnspacing=1.3)
    fig.text(0.012, 0.014, FOOT, fontsize=7.0, color="#555555", va="bottom", ha="left")
    fig.subplots_adjust(left=0.085, right=0.985, top=0.90, bottom=0.31)

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with warnings.catch_warnings(record=True) as caught:
        warnings.simplefilter("always")
        fig.savefig(OUT, dpi=220, metadata={"Software": "make_fig1.py"})
    plt.close(fig)
    glyph_warn = [str(w.message) for w in caught
                  if "missing from font" in str(w.message).lower() or "glyph" in str(w.message).lower()]
    if glyph_warn:
        die("渲染时出现缺字告警: %s" % glyph_warn)

    # —— 渲染后自检：图片规格 ———
    from PIL import Image
    im = Image.open(OUT)
    im.load()
    w, h = im.size
    if w < 800 or h < 400:
        die("图片尺寸异常: %dx%d" % (w, h))
    if im.mode not in ("RGB", "RGBA"):
        die("图片色彩模式异常: %s" % im.mode)

    print("[check] data json: %d values, %d arms, %d tasks" % (len(d["values"]), len(arms), len(TASK_ORDER)))
    print("[check] old-paper sha256 = %s (matched)" % sha)
    for k in sorted(vals, key=lambda k: (TASK_ORDER.index(k[0]), ARM_ORDER.index(k[1]))):
        v = vals[k]
        print("[check] %-8s %-7s %2d/%-2d  line %d" % (v["task"], v["arm"], v["success"], v["n"], v["paper_line"]))
    print("[font] family = %s; glyph coverage: %d/%d chars" % (family, len(need), len(need)))
    print("[out] %s  %dx%d  bytes=%d  sha256=%s" % (
        OUT, w, h, OUT.stat().st_size, hashlib.sha256(OUT.read_bytes()).hexdigest()))


if __name__ == "__main__":
    main()
