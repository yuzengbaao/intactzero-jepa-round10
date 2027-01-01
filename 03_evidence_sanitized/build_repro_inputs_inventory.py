#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""只读盘点：53 个复算脚本的输入需求 → round9 实际位置/字节数 → 敏感串 → 可跑性分类。

只读，不写 round9 / 不写 REPRO_PKG / 不打包。
输出: evidence/repro_inputs_inventory.json 与 .md
"""
import ast
import json
import os
import re
import sys
from pathlib import Path

WB = Path("<HOME>/work/intactzero-full-20261225")
R9 = WB / "round9"
R10 = WB / "round10/REWRITE_20261230"
PKG = R10 / "REPRO_PKG"
HOME = Path("<HOME>")
OUT_JSON = R10 / "evidence/repro_inputs_inventory.json"
OUT_MD = R10 / "evidence/repro_inputs_inventory.md"

EXT = (".json", ".jsonl", ".npz", ".npy", ".csv", ".txt", ".md", ".yaml", ".yml",
       ".pkl", ".pt", ".pth", ".parquet", ".tsv", ".gz", ".zip", ".html", ".srt",
       ".mp4", ".png", ".pdf", ".log", ".sh", ".py")

SCRIPTS = sorted([p for p in PKG.rglob("*") if p.is_file()
                  and (p.name.startswith("verify") or p.name.startswith("recompute"))])

r9_files = []
for root, dirs, files in os.walk(R9):
    dirs[:] = [d for d in dirs if d not in ("__pycache__", ".git")]
    for f in files:
        r9_files.append(os.path.join(root, f))


def rel_of(p: Path) -> str:
    return str(p.relative_to(PKG))


def looks_path(s: str) -> bool:
    if len(s) > 300 or "\n" in s or s.startswith("http"):
        return False
    if " " in s and "/" not in s:
        return False
    if "/" in s and not s.endswith("/"):
        return True
    if s.endswith(EXT) and " " not in s:
        return True
    return False


# ---------- 1. per-script AST literals + imports
def scan(script: Path):
    src = script.read_text(encoding="utf-8", errors="replace")
    tree = ast.parse(src)
    lits, imports = set(), set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Import):
            for a in node.names:
                imports.add(a.name.split(".")[0])
        elif isinstance(node, ast.ImportFrom):
            if node.module:
                imports.add(node.module.split(".")[0])
        elif isinstance(node, ast.Constant) and isinstance(node.value, str) and looks_path(node.value):
            lits.add(node.value)
    return src, sorted(imports), sorted(lits)


Q = r"(?:'([^'\n]{1,120})'|\"([^\"\n]{1,120})\")"
CHAIN_RE = re.compile(r"(?:[A-Za-z_][\w.]*\s*/\s*)?" + Q + r"(?:\s*/\s*" + Q + r")+")
EXT_RE = re.compile(r"\.(json|jsonl|npz|npy|csv|txt|md|pt|pth|h5|log|yaml|yml|png|pdf|srt|mp4)$")


def chain_cands(src: str):
    out = []
    for m in CHAIN_RE.finditer(src):
        segs = [g for g in m.groups() if g is not None]
        out.append("/".join(segs))
    return out


def valid_cand(s: str) -> bool:
    if not s or len(s) > 200:
        return False
    if not re.fullmatch(r"[A-Za-z0-9_.\-/~%]+", s):
        return False
    base = s.split("/")[-1]
    if not base or base.startswith("."):
        return False
    return bool(EXT_RE.search(base))


def suffix_hits(base, cand, limit=6):
    suf = "/" + cand
    return [p for p in r9_files if p.startswith(str(base)) and p.endswith(suf)][:limit]


def glob_any(pattern: str, base: Path, limit=20):
    pat = pattern.replace("%s", "*").replace("%d", "*")
    try:
        return sorted(str(p) for p in base.glob(pat))[:limit]
    except Exception:
        return []


def resolve(rel: str, cand: str) -> dict:
    case = rel.split("/")[0] if "/" in rel else ""
    casedir = R9 / case if case else R9
    out = {"path": None, "how": None, "alts": []}
    if cand.startswith("<HOME>/"):
        p = HOME / cand[2:]
        if p.exists():
            out.update(path=str(p), how="home")
        return out
    if re.match(r"^[A-Za-z]:[\\/]", cand):
        out["how"] = "windows_path"
        return out
    trials = [cand]
    if cand.startswith("/"):
        trials.append(cand.lstrip("/"))
    if cand.startswith("upstream/"):
        trials.append(cand[len("upstream/"):])
    if cand.startswith("../"):
        trials += [cand.replace("../", "", 1), cand.split("../")[-1]]
    for c in trials:
        for b, tag in [(casedir, "casedir"), (R9, "round9"), (R10, "round10"),
                       (WB, "workdir"), (PKG, "pkg")]:
            try:
                p = (b / c).resolve()
            except Exception:
                continue
            if p.exists():
                if out["path"] is None:
                    out.update(path=str(p), how=tag + "/exact")
                out["alts"].append(str(p))
    if out["path"]:
        return out
    for c in trials:
        for base, tag in [(casedir, "casedir"), (R9, "round9"), (WB, "workdir")]:
            hit = [p for p in r9_files if p.startswith(str(base)) and p.endswith("/" + c)][:6]
            if hit:
                out.update(path=hit[0], how=tag + "/suffix", alts=hit)
                return out
    for c in trials:
        if "%s" in c or "%d" in c:
            for base in (casedir, R9):
                h = glob_any(c, base)
                if h:
                    out.update(path=h[0], how="glob", alts=h)
                    return out
            # 正则后缀匹配（含 %s/%d 通配，且允许中间目录）
            pat = re.escape(c).replace("%s", "[^/]*").replace("%d", "[^/]*")
            rx = re.compile("/" + pat + "$")
            for base, tag in [(casedir, "casedir"), (R9, "round9")]:
                h = [p for p in r9_files if p.startswith(str(base)) and rx.search(p)][:20]
                if h:
                    out.update(path=sorted(h)[0], how=tag + "/template", alts=sorted(h))
                    return out
    return out


def out_var_literals(src: str):
    """X = Path("...") 且 X 名字像输出 → 记为 output"""
    res = set()
    tree = ast.parse(src)
    for node in ast.walk(tree):
        if isinstance(node, ast.Assign) and len(node.targets) == 1 and isinstance(node.targets[0], ast.Name):
            nm = node.targets[0].id.upper()
            if any(t in nm for t in ("OUT", "DEST", "RESULT")):
                for sub in ast.walk(node.value):
                    if isinstance(sub, ast.Constant) and isinstance(sub.value, str) and ("/" in sub.value or "." in sub.value):
                        res.add(sub.value.strip())
    return res


def output_literals(src: str):
    WRE = re.compile(r"write_text|write_bytes|json\.dump|\.savez|\.savetxt|csv\.writer|open\([^)]*['\"][wa]b?['\"]")
    lines = src.splitlines()
    outs = set()
    for i, l in enumerate(lines):
        if WRE.search(l):
            for j in range(max(0, i - 2), min(len(lines), i + 3)):
                for m in re.finditer(r"""['"]([^'"\n]{1,140})['"]""", lines[j]):
                    outs.add(m.group(1).strip())
    return outs


# 手工补充（脚本用非常量/argv/Windows 路径/跨根路径）
MANUAL = {
    "U1/recompute_u1.py": {
        "declared_inputs": [
            ("BUNDLE = <WINHOME>\\user\\E4_work\\J_multitask_bundle_epoch_1.pt",
             str(R9 / "E3/download/J_multitask_bundle_epoch_1.pt")),
            ("H5 = <WINHOME>\\user\\SADL_repro\\hf\\datasets\\tworoom.h5", None),
        ],
        "searched": ["<HOME> (maxdepth 6, 名字匹配 tworoom.h5)", "<HOME>/work (maxdepth 7, *.h5)"],
    },
    "T3/T3D/recompute/recompute_independent.py": {
        "declared_inputs": [
            ("argv[1] <evidence.json>", str(R9 / "T3/T3D/evidence/T3D_EVIDENCE.json")),
            ("PREREG_T3D.json (同目录约束)", str(R9 / "T3/T3D/PREREG_T3D.json")),
        ],
        "searched": [],
    },
    "D2/raw/verify_probe.py": {
        "declared_inputs": [
            ("C:\\wsl / <WINHOME>\\user\\SADL_goal_intervention / <WINHOME>\\user\\.cache / <WINHOME>\\user\\Miniconda3\\pkgs / <WINHOME>\\user\\AppData\\Local\\Temp / <WINHOME>\\user\\izework\\intact310 / <WINHOME>\\user\\SADL_repro\\hf / C:\\Program Files (VERIFY 列表)", None),
            ("<WINHOME>\\user\\Downloads\\myvu .apk, MYVU.apk (HASH_PAIRS)", None),
        ],
        "searched": ["本机为 Linux，无 C: 盘", "workdir 内不存在上述 Windows 目录"],
    },
}


MANUAL["VIZ/verify.py"] = {
    "declared_inputs": [
        ("VIZ P[prereg] upstream/round9/PREREGISTERED.json", "<HOME>/work/intactzero-full-20261225/round9/PREREGISTERED.json"),
        ("VIZ P[r1_report] upstream/round9/R1/REPORT.md", "<HOME>/work/intactzero-full-20261225/round9/R1/REPORT.md"),
        ("VIZ P[r1_recompute] upstream/round9/R1/recompute.json", "<HOME>/work/intactzero-full-20261225/round9/R1/recompute.json"),
        ("VIZ P[a2_result] upstream/round2/A2/RESULT.md", "<HOME>/work/intactzero-full-20261225/round2/A2/RESULT.md"),
        ("VIZ P[a2_audit] upstream/round2/A2/audit.json", "<HOME>/work/intactzero-full-20261225/round2/A2/audit.json"),
        ("VIZ P[pc1_report] upstream/round7/PC1/REPORT.md", "<HOME>/work/intactzero-full-20261225/round7/PC1/REPORT.md"),
        ("VIZ P[h3_verification] upstream/round7/H3/verification.json", "<HOME>/work/intactzero-full-20261225/round7/H3/verification.json"),
        ("VIZ P[panel] <HOME>/.hermes/state/panel_jepa_round9_route_a_J3_20261226_1949.md", "<HOME>/.hermes/state/panel_jepa_round9_route_a_J3_20261226_1949.md"),
        ("VIZ P[kanban] <HOME>/team_kanban/kanban/boards/team-jepa-20261226/kanban.db", "<HOME>/team_kanban/kanban/boards/team-jepa-20261226/kanban.db"),
        ("VIZ P[deviations] <HOME>/.hermes/state/deviations.jsonl", "<HOME>/.hermes/state/deviations.jsonl"),
        ("VIZ P[handoff] upstream/HANDOFF_20261226_round8_v2.md", "<HOME>/work/intactzero-full-20261225/HANDOFF_20261226_round8_v2.md"),
        ("VIZ P[r2_report] upstream/round9/R2/REPORT.md", "<HOME>/work/intactzero-full-20261225/round9/R2/REPORT.md"),
        ("VIZ P[r2_verification] upstream/round9/R2/verification.json", "<HOME>/work/intactzero-full-20261225/round9/R2/verification.json"),
        ("VIZ P[r4_report] upstream/round9/R4/REPORT.md", "<HOME>/work/intactzero-full-20261225/round9/R4/REPORT.md"),
        ("VIZ P[r4_verification] upstream/round9/R4/verification.json", "<HOME>/work/intactzero-full-20261225/round9/R4/verification.json"),
        ("VIZ P[r5_report] upstream/round9/R5/REPORT.md", "<HOME>/work/intactzero-full-20261225/round9/R5/REPORT.md"),
        ("VIZ P[r5_verification] upstream/round9/R5/verification.json", "<HOME>/work/intactzero-full-20261225/round9/R5/verification.json"),
        ("VIZ P[r6_report] upstream/round9/R6/REPORT.md", "<HOME>/work/intactzero-full-20261225/round9/R6/REPORT.md"),
        ("VIZ P[r6_verification] upstream/round9/R6/verification.json", "<HOME>/work/intactzero-full-20261225/round9/R6/verification.json"),
        ("VIZ P[r6_paired] upstream/round9/R6/paired_metrics.json", "<HOME>/work/intactzero-full-20261225/round9/R6/paired_metrics.json"),
        ("VIZ P[r7_report] upstream/round9/R7/REPORT.md", "<HOME>/work/intactzero-full-20261225/round9/R7/REPORT.md"),
        ("VIZ P[r7_verification] upstream/round9/R7/verification.json", "<HOME>/work/intactzero-full-20261225/round9/R7/verification.json"),
        ("VIZ P[r7_paired] upstream/round9/R7/paired_metrics.json", "<HOME>/work/intactzero-full-20261225/round9/R7/paired_metrics.json"),
        ("VIZ P[r8_report] upstream/round9/R8/REPORT.md", "<HOME>/work/intactzero-full-20261225/round9/R8/REPORT.md"),
        ("VIZ P[r8_verification] upstream/round9/R8/verification.json", "<HOME>/work/intactzero-full-20261225/round9/R8/verification.json"),
        ("VIZ P[r8_paired] upstream/round9/R8/paired_metrics.json", "<HOME>/work/intactzero-full-20261225/round9/R8/paired_metrics.json"),
        ("VIZ P[readings] upstream/round9/READINGS_ROUND9.json", "<HOME>/work/intactzero-full-20261225/round9/READINGS_ROUND9.json"),
        ("VIZ P[assets] upstream/round9/ASSETS_ROUND9.json", "<HOME>/work/intactzero-full-20261225/round9/ASSETS_ROUND9.json"),
        ("VIZ P[z3_report] upstream/round9/Z3_REPORT.md", "<HOME>/work/intactzero-full-20261225/round9/Z3_REPORT.md"),
        ("VIZ P[z3_verify] upstream/round9/VERIFY_ROUND9.json", "<HOME>/work/intactzero-full-20261225/round9/VERIFY_ROUND9.json"),
        ("VIZ P[z4_report] upstream/round9/Z4_REPORT.md", "<HOME>/work/intactzero-full-20261225/round9/Z4_REPORT.md"),
        ("VIZ P[z4_selfcheck] upstream/round9/Z4/selfcheck.log", "<HOME>/work/intactzero-full-20261225/round9/Z4/selfcheck.log"),
        ("VIZ P[z1_evidence] <HOME>/.hermes/state/jepa_round9_cognition_evidence_20261226.md", "<HOME>/.hermes/state/jepa_round9_cognition_evidence_20261226.md"),
        ("VIZ P[z1_recall] <HOME>/.hermes/state/jepa_round9_recall_results_20261226.json", "<HOME>/.hermes/state/jepa_round9_recall_results_20261226.json"),
        ("VIZ P[z2_evidence] <HOME>/.hermes/state/jepa_round9_pusht_cognition_evidence_20261226.md", "<HOME>/.hermes/state/jepa_round9_pusht_cognition_evidence_20261226.md"),
        ("VIZ P[z5_evidence] <HOME>/.hermes/state/jepa_round9_orchestration_methodology_evidence_20261227.md", "<HOME>/.hermes/state/jepa_round9_orchestration_methodology_evidence_20261227.md"),
    ],
    "searched": ["ROOT='upstream' → <HOME>/work/intactzero-full-20261225 下 round9/ round2/ round7/", "<HOME>/.hermes/state/*", "<HOME>/team_kanban/kanban/boards/team-jepa-20261226/kanban.db"],
    "drop_literals": ["round9/REPORT.md","round9/recompute.json","round2/RESULT.md","round2/audit.json","round7/REPORT.md","round7/verification.json","round9/verification.json","round9/paired_metrics.json","round9/selfcheck.log"],
}

# 可信的 basename/目录内后缀补全（已人工核对路径语义）
EXTRA_GLOBS = {
    "P11/verify.py": ["raw/%s/evaluation.txt.json", "raw/%s/v2_meta.json", "raw/%s/v2_raw.npz", "raw/%s/z_frames.npz"],
    "V2/verify.py": ["raw/%s/v2_raw.npz", "raw/%s/z_frames.npz"],
    "R9_3/verify.py": ["R9_0/probes/captures/reacher_intact_n10_s0_capture.json",
                       "R7/remote_results/R7_runs/paired_seed0_intact_n50/result_seed0/evaluation.txt.json",
                       "R7/remote_results/R7_runs/paired_seed0_bypass_n50/result_seed0/evaluation.txt.json"],
    "G2/verify.py": ["raw/checkpoints/seed3073/%s/weights_epoch_1.pt"],
}
MANUAL.setdefault("R9_3/verify.py", {})["drop_literals"] = ["R9_0/reacher_intact_n10_s0_capture.json","paired_seed0_intact_n50/evaluation.txt.json","paired_seed0_bypass_n50/evaluation.txt.json"]
NOISE = {"_evaluation.txt.json", "_a.png", "_b.png", "f.png", "_intact_n10_s0_capture.json"}

records = {}
for sc in SCRIPTS:
    rel = rel_of(sc)
    src, imports, lits = scan(sc)
    cands = []
    for s in chain_cands(src) + lits:
        s = s.strip()
        while s.startswith("./"):
            s = s[2:]
        if valid_cand(s) and s not in cands:
            cands.append(s)
    final = [c for c in cands if not any(c != o and o.endswith("/" + c) for o in cands)]
    outs = output_literals(src) | out_var_literals(src)
    inputs, missing, outputs = [], [], []
    for c in final:
        if c in outs:
            outputs.append(c)
            continue
        if rel in MANUAL and c in MANUAL[rel].get("drop_literals", []):
            continue
        r = resolve(rel, c)
        if r["path"]:
            p = Path(r["path"])
            inputs.append({"literal": c, "path": str(p),
                           "bytes": p.stat().st_size if p.is_file() else None,
                           "how": r["how"] + ("" if len(r["alts"]) <= 1 else f" ({len(r['alts'])} alts)")})
        elif c in NOISE:
            continue
        elif "%s" in c or "%d" in c:
            missing.append({"literal": c, "status": "未找到",
                            "searched": ["casedir.glob", "round9.glob", "round9 后缀匹配"]})
        else:
            missing.append({"literal": c, "status": "未找到",
                            "searched": ["casedir(round9/%s)" % (rel.split("/")[0] if "/" in rel else "-"),
                                         "round9 根", "round10/REWRITE_20261230", "workdir", "REPRO_PKG",
                                         "round9 后缀匹配", "workdir/round9 后缀匹配"]})
    # 额外 glob 展开（运行期按 task/subdir 枚举的真实文件）
    for pat in EXTRA_GLOBS.get(rel, []):
        case = rel.split("/")[0]
        base = R9 / case
        hits = glob_any(pat, base)
        if not hits and "%s" not in pat:
            hits = [h for h in r9_files if h.endswith("/" + pat)]
        for h in hits:
            if any(i["path"] == h for i in inputs):
                continue
            inputs.append({"literal": "glob:" + pat, "path": h,
                           "bytes": os.path.getsize(h) if os.path.isfile(h) else None,
                           "how": "glob-expand"})
    man = MANUAL.get(rel)
    if man:
        for lit, p in man.get("declared_inputs", []):
            if p and os.path.exists(p):
                inputs.append({"literal": lit, "path": p, "bytes": os.path.getsize(p), "how": "manual"})
            else:
                missing.append({"literal": lit, "status": "未找到", "searched": man.get("searched", [])})
    records[rel] = {
        "script": rel,
        "imports": imports,
        "extra_imports": [i for i in imports if i not in sys.stdlib_module_names
                          and i not in ("__future__", "numpy", "scipy")],
        "inputs": inputs,
        "missing_inputs": missing,
        "output_literals": sorted(outputs),
    }

# ---------- 2. global unique inputs, sizes, buckets, in_pkg
uniq = {}
for rel, rec in records.items():
    for it in rec["inputs"]:
        p = it["path"]
        e = uniq.setdefault(p, {"bytes": it["bytes"], "read_by": []})
        if rel not in e["read_by"]:
            e["read_by"].append(rel)

for p, e in uniq.items():
    e["in_pkg"] = p.startswith(str(PKG))
    e["in_round9"] = p.startswith(str(R9))

MB = 1024 * 1024
bucket = {"direct_lt50MiB_total_lt500MiB": [], "review_50_500MiB": [], "blocked_gt500MiB": []}
for p, e in uniq.items():
    b = e["bytes"] or 0
    if b < 50 * MB:
        bucket["direct_lt50MiB_total_lt500MiB"].append(p)
    elif b <= 500 * MB:
        bucket["review_50_500MiB"].append(p)
    else:
        bucket["blocked_gt500MiB"].append(p)

to_add = {p: e for p, e in uniq.items() if not e["in_pkg"]}
tot_all = sum(e["bytes"] or 0 for e in uniq.values())
tot_add = sum(e["bytes"] or 0 for e in to_add.values())

# ---------- 3. sensitive string scan
SENS = ["<OWNER>", "<OWNER>", "<HOME>/", "<HOST>", "<DEVICE>", "<WINHOME>"]
SENS_RX = {s: re.compile(re.escape(s)) for s in SENS}
SENS_RX["<HOST>"] = re.compile(r"(?<![0-9.])<HOST>(?![0-9.])")   # 排除浮点/长数字里的 <HOST> 子串
hits = {}
hits_raw = {}
for p in sorted(uniq):
    if not os.path.isfile(p):
        continue
    try:
        data = open(p, "rb").read()
    except Exception:
        continue
    txt = data.decode("utf-8", errors="ignore")
    h = {}
    for s in SENS:
        n = len(SENS_RX[s].findall(txt))
        if n:
            h[s] = n
    if h:
        hits[p] = h
    hraw = {s: txt.count(s) for s in SENS if s in txt}
    if hraw:
        hits_raw[p] = hraw

# ---------- 4. runnability classification
def classify(rec):
    extra = rec["extra_imports"]
    src = (PKG / rec["script"]).read_text(encoding="utf-8", errors="replace")
    hard_gpu = "torch" in rec["imports"] and "cuda" in src.lower() and \
               "torch.cuda.is_available()" not in src
    if hard_gpu:
        return "需GPU", "torch + 硬性 CUDA"
    if extra:
        return "需外部资产", "额外依赖: " + ",".join(extra)
    if rec["missing_inputs"]:
        return "需外部资产", "输入未在本机找到: %d 项" % len(rec["missing_inputs"])
    return "可跑", "仅 stdlib+numpy/scipy，输入均在本机可定位"


cls_count = {"可跑": 0, "需GPU": 0, "需外部资产": 0}
for rel, rec in records.items():
    c, why = classify(rec)
    rec["classification"] = c
    rec["classification_reason"] = why
    cls_count[c] += 1

summary = {
    "n_scripts": len(records),
    "n_inputs_unique": len(uniq),
    "input_bytes_total": tot_all,
    "input_mib_total": round(tot_all / MB, 2),
    "input_bytes_to_add": tot_add,
    "input_mib_to_add": round(tot_add / MB, 2),
    "n_inputs_to_add": len(to_add),
    "n_inputs_already_in_pkg": len(uniq) - len(to_add),
    "buckets": {
        "direct": {"n": len(bucket["direct_lt50MiB_total_lt500MiB"]),
                   "bytes": sum(uniq[p]["bytes"] or 0 for p in bucket["direct_lt50MiB_total_lt500MiB"])},
        "review": {"n": len(bucket["review_50_500MiB"]),
                   "bytes": sum(uniq[p]["bytes"] or 0 for p in bucket["review_50_500MiB"])},
        "blocked": {"n": len(bucket["blocked_gt500MiB"]),
                    "bytes": sum(uniq[p]["bytes"] or 0 for p in bucket["blocked_gt500MiB"])},
    },
    "sensitive_files": len(hits),
    "sensitive_files_substring_count": len(hits_raw),
    "sensitive_by_pattern": {k: sum(1 for v in hits.values() if k in v) for k in SENS},
    "classification": cls_count,
    "scripts_with_missing_inputs": {k: [m["literal"] for m in v["missing_inputs"]]
                                     for k, v in records.items() if v["missing_inputs"]},
}

doc = {
    "generated_by": "evidence/build_repro_inputs_inventory.py",
    "method": "只读静态解析: AST 常量/导入 + 源码路径链正则 + 逐路径在 round9/round10/workdir/REPRO_PKG 解析(精确→后缀→glob)",
    "roots_searched": [str(R9), str(R10), str(WB), str(PKG), str(HOME)],
    "summary": summary,
    "sensitive_strings": SENS,
    "sensitive_hits": hits,
    "sensitive_hits_substring": hits_raw,
    "scripts": records,
    "unique_inputs": {p: {"bytes": e["bytes"], "in_pkg": e["in_pkg"], "in_round9": e["in_round9"],
                          "read_by": e["read_by"]} for p, e in sorted(uniq.items())},
}
OUT_JSON.parent.mkdir(parents=True, exist_ok=True)
OUT_JSON.write_text(json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
print(json.dumps(summary, ensure_ascii=False, indent=1)[:3000])
print("wrote", OUT_JSON, OUT_JSON.stat().st_size)
