#!/usr/bin/env python3
"""只读盘点 round9 中论文承诺的复现包资产。不写 round9。"""
import json, os, re, subprocess, hashlib

R9 = "<HOME>/work/intactzero-full-20261225/round9"
OUT = "<WORK>/REWRITE_20261230/evidence"

def rel(p): return os.path.relpath(p, R9)
def size(p): return os.path.getsize(p)

def walk_top(pred, maxdepth=None):
    hits = []
    for root, dirs, files in os.walk(R9):
        if maxdepth is not None:
            d = os.path.relpath(root, R9).count(os.sep)
            if d >= maxdepth:
                dirs[:] = []
        for f in files:
            p = os.path.join(root, f)
            if pred(p, f):
                hits.append(p)
    return sorted(hits)

def stat_set(paths):
    return {"count": len(paths), "bytes": sum(size(p) for p in paths)}

# ---------- C1 判别性读数 ----------
readings = walk_top(lambda p, f: f == "readings.json")
verifs = walk_top(lambda p, f: f in ("verification.json", "verification_v1b.json") or f.startswith("verification"))
verifs = sorted(set(verifs))
statuses = walk_top(lambda p, f: f == "run_status.json")
evals = walk_top(lambda p, f: f == "evaluate.rc")
agg = [os.path.join(R9, x) for x in ("READINGS_ROUND9.json", "VERIFY_ROUND9.json") if os.path.exists(os.path.join(R9, x))]
c1 = sorted(set(readings + verifs + statuses + evals + agg))

# ---------- C2 逐局 sidecar ----------
sidecars = walk_top(lambda p, f: f.endswith(".txt.json"))

# ---------- C3 独立复算脚本 ----------
scripts = walk_top(lambda p, f: f.endswith(".py") and (f.startswith("verify") or f.startswith("recompute")))
entry = [os.path.join(R9, "reproduce_all.sh"), os.path.join(R9, "README_REPRO.md")]
# verify_p0_4 脚本
vp04 = [os.path.join(R9, "PAPER_RULES/patches/verify_p0_4.py")]

cand = {
    "C1_readings_discriminative": c1,
    "C2_episode_sidecars_txt_json": sidecars,
    "C3_verify_recompute_scripts": scripts,
    "C4_single_entry": entry,
    "C5_verify_p0_4": vp04,
}

# ---------- 泄露词扫描 ----------
KEYWORDS = ["<OWNER>", "<OWNER>", "<HOME>/", "<HOST>"]
scan_files = sorted(set(sum(cand.values(), [])))

def scan(files):
    res = {k: {"files": [], "hits": 0} for k in KEYWORDS}
    bin_skipped = []
    for p in files:
        try:
            with open(p, "rb") as fh:
                raw = fh.read()
        except Exception as e:
            bin_skipped.append({"file": rel(p), "err": str(e)}); continue
        if b"\x00" in raw[:4096]:
            bin_skipped.append({"file": rel(p), "err": "binary"}); continue
        try:
            txt = raw.decode("utf-8", "replace")
        except Exception as e:
            bin_skipped.append({"file": rel(p), "err": str(e)}); continue
        lines = txt.splitlines()
        for k in KEYWORDS:
            if k in txt:
                ex = []
                n = 0
                for i, ln in enumerate(lines, 1):
                    if k in ln:
                        n += ln.count(k)
                        if len(ex) < 3:
                            ex.append({"line": i, "snippet": ln.strip()[:120]})
                res[k]["files"].append({"file": rel(p), "line_count": len(ex and [1] or []) if False else None,
                                        "hits": n, "examples": ex})
                res[k]["hits"] += n
    for k in KEYWORDS:
        res[k]["file_count"] = len(res[k]["files"])
    return res, bin_skipped

leak, skipped = scan(scan_files)
for k in leak:
    leak[k]["files"] = sorted(leak[k]["files"], key=lambda x: -x["hits"])[:50]

# ---------- verify_p0_4 实测 ----------
proc = subprocess.run(["/usr/bin/python3.10", os.path.join(R9, "PAPER_RULES/patches/verify_p0_4.py")],
                      cwd=R9, capture_output=True, text=True, timeout=600)
stdout = proc.stdout + proc.stderr
fails = [ln for ln in stdout.splitlines() if ln.startswith("FAIL")]

# ---------- verify 脚本 n_checks 读数 ----------
nchecks = {}
for p in verifs + readings:
    try:
        j = json.load(open(p, "r", encoding="utf-8"))
    except Exception:
        continue
    if isinstance(j, dict):
        for key in ("n_checks", "checks", "n_total", "total_checks"):
            if isinstance(j.get(key), int) and key not in ("checks",):
                nchecks[rel(p)] = {"n_checks": j.get(key),
                                   "failed": j.get("failed", j.get("n_failed")),
                                   "verify_rc": j.get("verify_rc", j.get("rc"))}
                break

# ---------- 单入口步骤 ----------
sh = open(os.path.join(R9, "reproduce_all.sh"), encoding="utf-8").read()
sh_lines = sh.splitlines()
steps = []
i = 0
while i < len(sh_lines):
    ln = sh_lines[i]
    if ln.startswith("step "):
        blk_lines = [ln]
        while blk_lines[-1].rstrip().endswith("\\") and i + 1 < len(sh_lines):
            i += 1
            blk_lines.append(sh_lines[i])
        blk = " ".join(blk_lines)
        tag = "core"
        for t in ("<HOST>-required", "known-drift", "core"):
            if re.search(r"(?<![A-Za-z-])" + re.escape(t) + r"(?![A-Za-z-])", blk):
                tag = t
                break
        name = ln.split()[1]
        steps.append({"name": name, "line": i + 1, "tag": tag,
                      "has_<HOST>_dep": bool(re.search(r"uname|/mnt/c|Windows 路径|<HOST>", blk))})
    i += 1
step_names = [s["name"] for s in steps]

# ---------- 泄露词（精确，排除浮点数字噪声）----------
HOST_MARKERS = {
    "<DEVICE>": None, "<WINHOME>": None, "E:\\\\": None, "<WINUSER>": None,
}
def scan2(files):
    out = {}
    for k in list(KEYWORDS) + list(HOST_MARKERS):
        out[k] = {"file_count": 0, "hits": 0, "files": []}
    for p in files:
        try:
            raw = open(p, "rb").read()
        except Exception:
            continue
        if b"\x00" in raw[:4096]:
            continue
        txt = raw.decode("utf-8", "replace")
        lines = txt.splitlines()
        for k in list(KEYWORDS) + list(HOST_MARKERS):
            if k == "<HOST>":
                pat = re.compile(r"(?<![0-9.])<HOST>(?![0-9.])")
                hits = [i for i, l in enumerate(lines, 1) if pat.search(l)]
                n = sum(len(pat.findall(l)) for l in lines)
            else:
                hits = [i for i, l in enumerate(lines, 1) if k in l]
                n = txt.count(k)
            if hits:
                out[k]["file_count"] += 1
                out[k]["hits"] += n
                out[k]["files"].append({"file": rel(p), "hits": n, "line_count": len(hits),
                                         "examples": [{"line": i, "snippet": lines[i-1].strip()[:120]} for i in hits[:2]]})
    for k in out:
        out[k]["files"] = sorted(out[k]["files"], key=lambda x: -x["hits"])
    return out
leak_exact = scan2(scan_files)

# ---------- sidecar 目录分布 ----------
sc_dirs = {}
for p in sidecars:
    d = os.path.dirname(rel(p))
    sc_dirs.setdefault(d, {"count": 0, "bytes": 0})
    sc_dirs[d]["count"] += 1; sc_dirs[d]["bytes"] += size(p)

# ---------- 汇总 ----------
def cat_summary(paths):
    byname = {}
    for p in paths:
        b = os.path.basename(p)
        byname.setdefault(b, [0, 0])
        byname[b][0] += 1; byname[b][1] += size(p)
    return stat_set(paths), {k: {"count": v[0], "bytes": v[1]} for k, v in sorted(byname.items())}

summary = {}
for k, v in cand.items():
    st, bn = cat_summary(v)
    summary[k] = {"abs_paths_root": R9, "file_count": st["count"], "bytes": st["bytes"],
                  "by_name": bn, "sample": [rel(p) for p in v[:3]]}

# 打包预估：C1+C2+C3+C4 (+ verify_p0_4 脚本) 压缩前
pkg_files = sorted(set(sum(cand.values(), [])))
pkg_bytes = sum(size(p) for p in pkg_files)
# 压缩后体积估计（逐文件 zlib/level6，同 gzip 口径；不生成 tar）
import gzip as _gzip
pkg_gz = 0
for p in pkg_files:
    try:
        pkg_gz += len(_gzip.compress(open(p, "rb").read(), 6))
    except Exception:
        pkg_gz += size(p)

# 全 round9 体积
total_r9 = 0
for r, _, fs in os.walk(R9):
    for f in fs:
        p = os.path.join(r, f)
        try:
            total_r9 += os.path.getsize(p)
        except OSError:
            pass

# 断链检查
broken = []
for r, ds, fs in os.walk(R9):
    for f in fs + ds:
        p = os.path.join(r, f)
        if os.path.islink(p) and not os.path.exists(p):
            broken.append(rel(p))

out = {
    "generated_at": "2026-12-30",
    "root": R9,
    "readonly": True,
    "categories": summary,
    "missing_or_absent": {
        "note": "论文自认与 verify_p0_4 报缺的打包产物（本轮只读盘点，未生成不影响计划）",
        "items": [
            {"path": "round9/PAPER_RULES/patches/P0-4_repro.md", "exists": os.path.exists(os.path.join(R9, "PAPER_RULES/patches/P0-4_repro.md"))},
            {"path": "round9/round9_code.tar.gz", "exists": os.path.exists(os.path.join(R9, "round9_code.tar.gz"))},
            {"path": "round9/round9_code.sha256", "exists": os.path.exists(os.path.join(R9, "round9_code.sha256"))},
        ],
        "searched": ["round9/ 顶层 ls", "round9/PAPER_RULES/patches/ ls", "find round9 -name 'round9_code*'"],
    },
    "run_summary_recorded": {"path": os.path.join(R9, "PAPER_RULES/patches/P0-4_run/summary.tsv"),
                             "lines": open(os.path.join(R9, "PAPER_RULES/patches/P0-4_run/summary.tsv"), encoding="utf-8").read().strip().splitlines(),
                             "note": "2026-12-30 21:14 已跑 reproduce_all.sh --smoke 的记录（smoke 仅 R1/R2）"},
    "leak_by_category": {k: {kw: sum(1 for f in leak_exact[kw]["files"] if any(f["file"] == rel(p) for p in v))
                            for kw in ("<OWNER>", "<OWNER>", "<HOME>/", "<HOST>", "<DEVICE>", "<WINHOME>", "E:\\\\", "<WINUSER>")}
                        for k, v in cand.items()},
    "package_files": len(pkg_files),
    "package_bytes_uncompressed": pkg_bytes,
    "package_bytes_gzip_estimate": pkg_gz,
    "round9_total_bytes": total_r9,
    "round9_broken_symlinks": broken[:50],
    "leak_scan": {k: {"file_count": leak[k]["file_count"], "hits": leak[k]["hits"],
                      "top_files": leak[k]["files"]} for k in KEYWORDS},
    "leak_scan_exact": leak_exact,
    "leak_scan_files": len(scan_files),
    "leak_scan_skipped": skipped,
    "sidecar_dirs": {k: v for k, v in sorted(sc_dirs.items())},
    "verify_p0_4": {"rc": proc.returncode, "failed": len(fails), "failed_items": fails,
                    "stdout": stdout.strip().splitlines()},
    "n_checks_readings": nchecks,
    "single_entry": {"script": os.path.join(R9, "reproduce_all.sh"), "readme": os.path.join(R9, "README_REPRO.md"),
                     "step_count": len(steps), "steps": steps,
                     "smoke_steps": step_names[:2]},
}

os.makedirs(OUT, exist_ok=True)
with open(os.path.join(OUT, "repro_inventory.json"), "w", encoding="utf-8") as f:
    json.dump(out, f, ensure_ascii=False, indent=1)
print(json.dumps({k: {"count": v["file_count"], "bytes": v["bytes"]} for k, v in summary.items()},
                 ensure_ascii=False, indent=1))
print("pkg_files", len(pkg_files), "pkg_bytes", pkg_bytes, "r9_total", total_r9)
print("steps", len(steps), [s["name"] for s in steps])
print("leak", {k: (leak[k]["file_count"], leak[k]["hits"]) for k in KEYWORDS})
print("vp04 rc", proc.returncode, "fails", len(fails))
