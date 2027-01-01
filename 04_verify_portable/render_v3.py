#!/usr/bin/env python3.10
"""把 round10 重写稿 v3 渲染成 PDF（markdown → HTML → Chrome headless）。

复用 round9/PAPER_20261230/render_pdf.py 的渲染形态，只换路径 / 标题 / 图片样式。
不改动 md 原件。HTML 与 md 同目录，便于 figures/ 相对路径解析。
"""
import os, subprocess, sys, hashlib

# 本机 PYTHONPATH 被注入了一个 python3.14 的 venv，其中的 markdown 3.11.4
# 在 py3.10 下 re.compile 报 "multiple repeat"；剔掉该路径，用 <HOME>/.local 的 markdown 3.10.3。
sys.path[:] = [p for p in sys.path if "python3.14" not in p]
_USR = os.environ.get("IZ_SITE_PACKAGES", os.path.expanduser("~") + "/.local/lib/python3.10/site-packages")
if _USR not in sys.path:
    sys.path.insert(0, _USR)

BASE = "<WORK>/REWRITE_20261230"
MD = os.path.join(BASE, "PAPER_ROUND10_REWRITE_v3.md")
OUT_HTML = os.path.join(BASE, "PAPER_ROUND10_REWRITE_v3.html")
OUT_PDF = os.path.join(BASE, "PAPER_ROUND10_REWRITE_v3.pdf")

CSS = """
@page { size: A4; margin: 18mm 16mm 18mm 16mm; }
body { font-family: "Noto Serif CJK SC", "Noto Sans CJK SC", serif;
       font-size: 10.5pt; line-height: 1.62; color: #111; }
h1 { font-size: 17pt; margin: 0 0 4mm 0; }
h2 { font-size: 13pt; margin: 7mm 0 2.5mm 0; border-bottom: 0.6pt solid #999;
     padding-bottom: 1.2mm; page-break-after: avoid; }
h3 { font-size: 11.2pt; margin: 4.5mm 0 1.8mm 0; page-break-after: avoid; }
h4 { font-size: 10.5pt; margin: 3mm 0 1.2mm 0; }
p { margin: 0 0 2.2mm 0; text-align: justify; }
ul, ol { margin: 0 0 2.2mm 0; padding-left: 6mm; }
li { margin-bottom: 1mm; }
code { font-family: "DejaVu Sans Mono", monospace; font-size: 9pt;
       background: #f4f4f4; padding: 0.3mm 0.8mm; border-radius: 1mm; }
pre { background: #f6f6f6; border: 0.5pt solid #ddd; border-radius: 1.5mm;
      padding: 2.5mm; overflow-x: auto; page-break-inside: avoid; }
pre code { background: none; padding: 0; font-size: 8.6pt; }
table { border-collapse: collapse; width: 100%; margin: 2.5mm 0 4mm 0;
        font-size: 8.8pt; page-break-inside: avoid; }
th, td { border: 0.5pt solid #999; padding: 1.2mm 1.6mm; vertical-align: top;
         word-break: break-word; }
th { background: #eee; font-weight: bold; }
blockquote { border-left: 2.4pt solid #bbb; margin: 2.5mm 0; padding: 0.5mm 0 0.5mm 3mm;
             color: #444; }
hr { border: none; border-top: 0.5pt solid #ccc; margin: 5mm 0; }
a { color: #1a4f8a; text-decoration: none; }
img { display: block; max-width: 100%; height: auto; margin: 3mm auto;
      page-break-inside: avoid; }
"""

def main():
    import markdown
    md = open(MD, encoding="utf-8").read()
    html_body = markdown.markdown(
        md, extensions=["tables", "fenced_code", "toc", "sane_lists"]
    )
    html = ("<!DOCTYPE html><html lang=\"zh-CN\"><head><meta charset=\"utf-8\">"
            "<title>JEPA 潜在空间预测与决策 重写稿 v3（2027-01-01）</title>"
            "<style>%s</style></head><body>%s</body></html>" % (CSS, html_body))
    open(OUT_HTML, "w", encoding="utf-8").write(html)
    print("HTML written: %s (%d bytes)" % (OUT_HTML, os.path.getsize(OUT_HTML)))

    cmd = ["google-chrome", "--headless=new", "--no-sandbox", "--disable-gpu",
           "--disable-dev-shm-usage", "--no-pdf-header-footer",
           "--print-to-pdf=" + OUT_PDF, "file://" + OUT_HTML]
    r = subprocess.run(cmd, capture_output=True, text=True, timeout=300)
    if r.returncode != 0:
        print("CHROME rc=%d" % r.returncode)
        print(r.stderr[-1500:])
        sys.exit(1)
    if not os.path.exists(OUT_PDF) or os.path.getsize(OUT_PDF) == 0:
        print("PDF 未生成或为空")
        sys.exit(1)
    sha = hashlib.sha256(open(OUT_PDF, "rb").read()).hexdigest()
    print("PDF written: %s" % OUT_PDF)
    print("bytes=%d" % os.path.getsize(OUT_PDF))
    print("sha256=%s" % sha)

if __name__ == "__main__":
    main()
