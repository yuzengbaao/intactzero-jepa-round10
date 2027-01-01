#!/usr/bin/env python3.10
"""render_v2.py 产出的自检：页数 / 每页解码 / 中文 / 图片 / 末页参考文献。
只读取，不改 PDF / md。结果写 evidence/render_v2_check.txt
"""
import os, sys, re, json, subprocess

sys.path[:] = [p for p in sys.path if "python3.14" not in p]
# 可移植：默认取本目录的上一级（仓库根）；可用环境变量覆盖
BASE = os.environ.get("IZ_BASE", os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
PDF = os.environ.get("IZ_PDF", os.path.join(BASE, "01_paper", "PAPER_ROUND10_REWRITE_v2.pdf"))
MD = os.environ.get("IZ_MD", os.path.join(BASE, "01_paper", "PAPER_ROUND10_REWRITE_v2.md"))
OUT = os.environ.get("IZ_CHECK_OUT", os.path.join(BASE, "render_v2_check.txt"))

import pymupdf

CJK = re.compile(r"[\u3400-\u4dbf\u4e00-\u9fff]")
lines = []
def P(s=""):
    lines.append(s); print(s)

doc = pymupdf.open(PDF)
P("=== render_v2 自检报告 ===")
P("PDF: %s" % PDF)
P("bytes=%d  sha256=%s" % (os.path.getsize(PDF),
   subprocess.run(["sha256sum", PDF], capture_output=True, text=True).stdout.split()[0]))
P("md_bytes=%d" % os.path.getsize(MD))
P("pages=%d" % doc.page_count)

# 页面尺寸
sizes = sorted({(round(p.rect.width), round(p.rect.height)) for p in doc})
P("page_sizes_pt=%s  (A4=595x842)" % sizes)
a4_ok = all(abs(w - 595.3) < 3 and abs(h - 841.9) < 3 for w, h in sizes)
P("A4=%s" % ("PASS" if a4_ok else "FAIL"))

# 每页解码 + 中文字数
P("")
P("-- 每页解码 --")
tot_cjk = 0; bad_pages = []; empty_pages = []
for i, p in enumerate(doc, 1):
    t = p.get_text()
    n = len(t.strip()); cjk = len(CJK.findall(t)); tot_cjk += cjk
    if n == 0: empty_pages.append(i)
    if "\ufffd" in t: bad_pages.append(i)
    P("p%02d chars=%-5d cjk=%-4d %s" % (i, n, cjk, t.strip().replace("\n", " ")[:60]))
P("")
P("empty_pages=%s" % (empty_pages or "none"))
P("pages_with_U+FFFD=%s" % (bad_pages or "none"))
P("total_cjk_chars_in_pdf=%d" % tot_cjk)

# 中文：字体 + 与源稿 CJK 覆盖率（渲染丢字会体现在字体上）
P("")
P("-- 字体 --")
fonts = {}
for p in doc:
    for f in p.get_fonts(full=True):
        fonts.setdefault((f[2], f[3] or f[4]), 0)
        fonts[(f[2], f[3] or f[4])] += 1
for k, v in sorted(fonts.items()):
    P("  type=%s name=%s occurrences=%d" % (k[0], k[1], v))
# Chrome/Skia 把 Noto CJK 打成 Type3 子集（带 ToUnicode），round9 的 27 页 PDF 同形态。
# 故判据改为：存在 Type3/Type0 且每页 get_text 可解码 + 源稿 CJK 覆盖率为 100%。
cjk_font_present = any(k[0] in ("Type3", "Type0") for k in fonts)
P("cjk_font_type=%s  (Type3=Chrome/Skia 子集, round9 同)"
  % sorted({k[0] for k in fonts}))
P("cjk_font_present=%s" % cjk_font_present)

md = open(MD, encoding="utf-8").read()
md_cjk = set(CJK.findall(md))
pdf_text = "".join(p.get_text() for p in doc)
miss = sorted(c for c in md_cjk if c not in pdf_text)
P("md_cjk_unique=%d  missing_in_pdf=%d" % (len(md_cjk), len(miss)))
P("missing_sample=%s" % ("".join(miss[:40]) or "none"))

# 图片：xref 列表 + 是否真的画在页面上（有 bbox）
P("")
P("-- 图片 --")
img_total = 0; drawn = []
for i, p in enumerate(doc, 1):
    imgs = p.get_images(full=True)
    for im in imgs:
        xref = im[0]
        rects = p.get_image_rects(xref)
        bbox = [tuple(round(v, 1) for v in r) for r in rects]
        img_total += 1
        P("  p%02d xref=%d %dx%d smask=%s rects=%s" % (i, xref, im[2], im[3], im[1], bbox))
        if rects and all(r.width > 50 and r.height > 50 for r in rects):
            drawn.append((i, xref, bbox))
P("image_objects=%d  drawn_on_page=%d" % (img_total, len(drawn)))
P("figure_page=%s" % (drawn[0][0] if drawn else "none"))

# 末页参考文献
P("")
P("-- 末页参考文献 --")
last = doc[-1].get_text()
nums = [int(m) for m in re.findall(r"\[(\d+)\]", last)]
P("last_page_ref_nums=%s" % sorted(set(nums)))
P("has_[1]=%s has_[37]=%s" % ("[1]" in last, "[37]" in last))
tail = last.strip().splitlines()[-1][:200]
P("last_line_of_last_page=%s" % tail)
refs_in_md = len(re.findall(r"^\[\d+\]\s", md, flags=re.M))
P("refs_in_md_headings=%d" % refs_in_md)
allrefs = [n for n in range(1, refs_in_md + 1) if ("[%d]" % n) in pdf_text]
P("refs_present_anywhere_in_pdf=%d/%d" % (len(allrefs), refs_in_md))
md_tail = md.strip()[-30:].replace("\n", "")
P("md_last_30_chars=%r" % md_tail)
P("last_page_has_md_tail=%s" % (md_tail[-18:] in last.replace("\n", "")))

ok = (a4_ok and not empty_pages and not bad_pages and cjk_font_present
      and len(miss) == 0 and len(drawn) >= 1 and "[37]" in last
      and len(allrefs) == refs_in_md)
P("")
P("VERDICT=%s" % ("PASS" if ok else "FAIL"))
open(OUT, "w", encoding="utf-8").write("\n".join(lines) + "\n")
print("written:", OUT)
sys.exit(0 if ok else 3)
