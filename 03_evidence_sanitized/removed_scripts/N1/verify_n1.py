#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""verify_n1.py — 独立复算 N1 产物（rc=0 才可声称通过）。

检查：
  V1 覆盖率：PAPERS.jsonl 788 行；id 集合与 L1/LANDSCAPE_PAPERS.json 完全一致；无重复
  V2 固定字段：13 个卡面字段 + 副类标签 + benefit/依据 非空；枚举合法
  V3 分类可复算：用独立副本的冻结规则重算 classify(v)，逐条与 PAPERS.jsonl 比对，mismatch=0
  V4 关键结论：每条「」内文本（去尾省略号）在 arXiv summary/title 原文中可 grep
  V5 benefit 可复算：独立重算，逐条比对 mismatch=0
  V6 证据层级：全文级集合 == COMPARISON.meta.fulltext_read ∩ 788 id（12 篇），其余为摘要级
  V7 边：端点存在/无自环/类型合法/每条带「」依据句且依据句在 src∪dst 原文可 grep（引用边在 src 全文缓存）
  V8 产物：CLUSTERS.md、BENEFIT.md（Top20=20 行）、SAMPLE20_REVIEW.md（20 条）
"""
import json, os, re, sys
from collections import Counter

BASE = os.path.dirname(os.path.abspath(__file__))
L1 = os.path.join(os.path.dirname(BASE), "L1")
SCRATCH = "<HOME>/.hermes/cache/scratch"

CLASS_NAMES = {
    "A": "A 架构与训练目标", "B": "B 规划与控制", "C": "C 审计与诊断",
    "D": "D 形式化与理论", "E": "E 工程化实例", "F": "F 规模化与效率",
    "G": "G 表征与迁移", "H": "H 其他",
}
REQUIRED = ["id", "title", "arxiv", "date", "方向分类", "任务与环境", "是否开源", "是否闭环评测",
            "是否含消融或审计", "是否含形式化或理论证明", "一句话关键结论", "与本轮工作的关系",
            "证据层级", "副类标签", "benefit", "benefit_依据"]

# --- independent copies of frozen rules (must equal build_n1.py) ---
D_STRONG = re.compile(
    r"(we prove|we establish|impossibility|lean ?4|identifiability (condition|conditions|theorem|result|guarantee)|"
    r"identifiable up to|identifiability of|provabl|counterexample|"
    r"risk bound|theorem(?!s?(?: prov| provi))|lemma|we derive.{0,30}bound|"
    r"convergence guarantee|sharp.{0,20}bound|deterministic certificate)"
)
C_STRONG = re.compile(
    r"(poor proxy|mislead|do latent world models|really select|not enough|vacuous|\baudit\b|"
    r"case study|failure analysis|limits of|rethink|revisit|re-?examin|evalua(t|te) whether|"
    r"pitfall|shortcut)"
)
C_TITLE = re.compile(
    r"(\baudit|diagnos|poor proxy|mislead|not enough|limits of|benchmark|evaluat|rethink|revisit|"
    r"re-?examin|stall|vacuous|case study|pitfall|shortcut|falsifiab|what .* miss|"
    r"failure|when .* fail|do .* know|do .* really|does .* help|is .* enough|is .* needed|"
    r"why .* fail|not .* enough|what .* corrects|where .* fail|how .* fail|blind spot|"
    r"where does .* come from|predictor (vs|versus)|interpreting|probing|cracks in|robustness and)"
)
E_STRONG = re.compile(
    r"(we deploy|deployed (on|in|a)|deployment (on|in|of)|real[- ](world )?robot|physical robot|"
    r"robot platform|production system|in the wild|on-?device|on-?board|real vehicle|real car|"
    r"field test|field trial|hardware deployment|real hardware)"
)
F_TITLE = re.compile(
    r"(scaling|scalab|efficien|latency|throughput|distill|compress|prun|quantiz|accelerat|"
    r"real-time|lightweight|flops|parameter-efficient|cache|speedup)"
)
B_TITLE = re.compile(
    r"(planning|planner|\bplan\b|contr(ol|olled|oller)|mpc|model predictive|cem\b|trajectory|"
    r"policy|robot|manipulat|vla|vision-language-action|navigation|driving|locomotion|imitation|"
    r"reinforcement|world-action|grasp|quadruped|humanoid)"
)
A_TITLE = re.compile(
    r"(jepa|joint[- ]embedding|architecture|representation|predictor|encoder|objective|collapse|"
    r"sigreg|regulariz|pretrain|self-supervised|latent|world model|world-action)"
)
G_TITLE = re.compile(
    r"(transfer|generaliz|zero-shot|few-shot|domain adaptation|cross-domain|embedding|alignment|"
    r"invariance)"
)
D_TITLE_LAST = re.compile(
    r"(theorem|proof|prove|bound|guarantee|convergence|identifiab|geometry|geometric|theory|"
    r"theoretical|spectral|dynamical|dynamics|condition)"
)


def classify(v):
    t = v["title"].lower()
    s = v["summary"].lower()
    if D_STRONG.search(t + " " + s):
        return "D"
    if C_STRONG.search(t + " " + s) or C_TITLE.search(t):
        return "C"
    if E_STRONG.search(t + " " + s):
        return "E"
    if F_TITLE.search(t):
        return "F"
    if B_TITLE.search(t):
        return "B"
    if G_TITLE.search(t):
        return "G"
    if A_TITLE.search(t):
        return "A"
    if D_TITLE_LAST.search(t):
        return "D"
    return "H"


def asset_flags(s):
    urls = re.findall(r"https?://(?:github\.com|huggingface\.co|gitlab\.com)[^\s\)\]\}>,;]+", s)
    low = s.lower()
    code = bool(urls) or bool(re.search(
        r"(code (is|will be) (publicly )?available|we release (the |our )?code|"
        r"open[- ]sourced? (code|implementation)|source code|our code)", low))
    weights = bool(re.search(
        r"(we release|released|publicly available|open-source).{0,80}(weight|checkpoint)|"
        r"(weight|checkpoint)s?.{0,40}(are |is (now )?)?(publicly )?(available|released)", low))
    data = bool(re.search(
        r"(we release|released|publicly available).{0,80}(dataset|data)|"
        r"(dataset|data) (is|are|will be) (publicly )?(available|released)", low))
    return code, weights, data, urls


SOURCE_CUES = re.compile(r"(we show|we find|we prove|we demonstrate|we observe|we report|criterion|"
                         r"falsifiab|probe|test whether|decision rule|metric|benchmark|audit)", re.I)
CONTROL_CUES = re.compile(r"(control|baseline|paired|oracle|ablation|ablat|counterfactual|placebo|"
                          r"persistence|matched)", re.I)
PITFALL_CUES = re.compile(r"(fail|failure|mislead|poor proxy|collapse|pitfall|shortcut|stall|"
                          r"not enough|limitation|negative result|degrad)", re.I)


def benefit_of(v):
    s = v["summary"]
    code, weights, data, urls = asset_flags(s)
    if code or weights or data:
        return "可复现资产"
    if SOURCE_CUES.search(s):
        return "可证伪判据"
    if CONTROL_CUES.search(s):
        return "可借用对照设计"
    if PITFALL_CUES.search(s):
        return "可避坑"
    return "无"


def norm(s):
    return re.sub(r"\s+", " ", s).strip()


def main():
    problems = []
    pol = json.load(open(os.path.join(L1, "LANDSCAPE_PAPERS.json"), encoding="utf-8"))["papers"]
    allp_raw = json.load(open(os.path.join(SCRATCH, "arxiv_all.json"), encoding="utf-8"))
    allp = {k.split("v")[0]: v for k, v in allp_raw.items()}
    comp = json.load(open(os.path.join(L1, "COMPARISON.json"), encoding="utf-8"))
    ft_expected = set(x for x in comp["meta"]["fulltext_read"] if x in {p["id"] for p in pol})

    papers = [json.loads(l) for l in open(os.path.join(BASE, "PAPERS.jsonl"), encoding="utf-8") if l.strip()]
    edges = [json.loads(l) for l in open(os.path.join(BASE, "EDGES.jsonl"), encoding="utf-8") if l.strip()]

    in_ids = {p["id"] for p in pol}
    out_ids = {r["id"] for r in papers}
    print("V1 input=%d output=%d uniq_out=%d missing=%d extra=%d" % (
        len(pol), len(papers), len(out_ids), len(in_ids - out_ids), len(out_ids - in_ids)))
    if len(pol) != 788 or len(papers) != 788 or in_ids != out_ids or len(out_ids) != 788:
        problems.append("V1 coverage mismatch")

    # V2 fields
    bad_fields = 0
    bad_enum = 0
    for r in papers:
        for f in REQUIRED:
            if f not in r:
                bad_fields += 1
            elif f != "副类标签" and (r[f] is None or str(r[f]).strip() == ""):
                bad_fields += 1
        if r["方向分类"] not in CLASS_NAMES.values():
            bad_enum += 1
        if r["证据层级"] not in ("全文级", "摘要级"):
            bad_enum += 1
    print("V2 bad_fields=%d bad_enum=%d" % (bad_fields, bad_enum))
    if bad_fields or bad_enum:
        problems.append("V2 fields/enum invalid")

    # V3 classify recompute
    mism = []
    for r in papers:
        want = CLASS_NAMES[classify(allp[r["id"]])]
        if r["方向分类"] != want:
            mism.append((r["id"], r["方向分类"], want))
    cnt = Counter(r["方向分类"] for r in papers)
    print("V3 class_mismatch=%d dist=%s" % (len(mism), dict(cnt)))
    if mism:
        print("   first mismatches:", mism[:5])
        problems.append("V3 class recompute mismatch")

    # V4 key conclusion grep
    bad_kc = []
    for r in papers:
        kc = r["一句话关键结论"]
        if not (kc.startswith("「") and kc.endswith("」")):
            bad_kc.append((r["id"], "format"))
            continue
        inner = kc[1:-1]
        if inner.endswith("…"):
            inner = inner[:-1].rstrip()
        src = allp[r["id"]]["title"] + " " + allp[r["id"]]["summary"]
        if inner not in src:
            bad_kc.append((r["id"], inner[:80]))
    print("V4 key_conclusion_not_in_source=%d" % len(bad_kc))
    if bad_kc:
        print("   first:", bad_kc[:5])
        problems.append("V4 key conclusion not verbatim")

    # V5 benefit recompute
    bm = []
    for r in papers:
        want = benefit_of(allp[r["id"]])
        if r["benefit"] != want:
            bm.append((r["id"], r["benefit"], want))
    print("V5 benefit_mismatch=%d dist=%s" % (len(bm), dict(Counter(r["benefit"] for r in papers))))
    if bm:
        print("   first:", bm[:5])
        problems.append("V5 benefit recompute mismatch")

    # V6 evidence levels
    got_ft = set(r["id"] for r in papers if r["证据层级"] == "全文级")
    print("V6 fulltext_got=%d expected=%d equal=%s" % (len(got_ft), len(ft_expected), got_ft == ft_expected))
    if got_ft != ft_expected:
        problems.append("V6 evidence level mismatch")

    # V7 edges
    allowed_types = {"同族", "对立", "互补", "继承", "引用"}
    e_bad = []
    ft_cache = {}
    for e in edges:
        if e.get("type") not in allowed_types:
            e_bad.append((e.get("src"), "type"))
            continue
        if e.get("src") not in in_ids or e.get("dst") not in in_ids:
            e_bad.append((e.get("src"), "endpoint"))
            continue
        if e["src"] == e["dst"]:
            e_bad.append((e["src"], "self-loop"))
            continue
        ev = e.get("evidence", "")
        quotes = re.findall(r"「(.*?)」", ev)
        if not quotes:
            e_bad.append((e["src"], "no-quote"))
            continue
        pool = allp[e["src"]]["title"] + " " + allp[e["src"]]["summary"] + " " + \
            allp[e["dst"]]["title"] + " " + allp[e["dst"]]["summary"]
        if e["type"] == "引用":
            fp = os.path.join(SCRATCH, "txt_%s.txt" % e["src"])
            if not os.path.exists(fp):
                e_bad.append((e["src"], "no-fulltext"))
                continue
            if e["src"] not in ft_cache:
                ft_cache[e["src"]] = norm(open(fp, errors="ignore").read())
            pool = norm(pool) + " " + ft_cache[e["src"]]
        for q in quotes:
            qn = norm(q)
            qn = qn.replace("...", "") if "..." in qn else qn
            if qn not in norm(pool) and qn.replace("…", "") not in norm(pool):
                e_bad.append((e["src"], "quote-not-found:%s" % qn[:60]))
    ec = Counter(e["type"] for e in edges)
    print("V7 edges=%d by_type=%s bad=%d" % (len(edges), dict(ec), len(e_bad)))
    if e_bad:
        print("   first:", e_bad[:6])
        problems.append("V7 edge evidence invalid")

    # V8 artifacts
    for fn in ["CLUSTERS.md", "BENEFIT.md", "SAMPLE20_REVIEW.md", "N1_REPORT.md"]:
        if not os.path.exists(os.path.join(BASE, fn)):
            problems.append("V8 missing " + fn)
    if os.path.exists(os.path.join(BASE, "BENEFIT.md")):
        bt = open(os.path.join(BASE, "BENEFIT.md"), encoding="utf-8").read()
        top_rows = [l for l in bt.split("## 3 Top 20")[-1].split("## 4")[0].splitlines()
                    if l.startswith("| ") and "| # |" not in l and "|---" not in l]
        ids = []
        for l in top_rows:
            cells = [c.strip() for c in l.strip("|").split("|")]
            if len(cells) >= 2 and re.match(r"^\d{4}\.\d{4,5}$", cells[1]):
                ids.append(cells[1])
        print("V8 top20_rows=%d unique_ids=%d" % (len(ids), len(set(ids))))
        if len(ids) != 20 or len(set(ids)) != 20:
            problems.append("V8 top20 != 20 unique ids")
    smp = open(os.path.join(BASE, "SAMPLE20_REVIEW.md"), encoding="utf-8").read()
    samp_ids = re.findall(r"^## \d+\. (\d{4}\.\d{4,5})", smp, re.M)
    print("V8 sample20_entries=%d" % len(samp_ids))
    if len(samp_ids) != 20:
        problems.append("V8 sample20 != 20")
    if os.path.exists(os.path.join(BASE, "CLUSTERS.md")):
        ct = open(os.path.join(BASE, "CLUSTERS.md"), encoding="utf-8").read()
        if "决策表" not in ct or "复算口径" not in ct:
            problems.append("V8 CLUSTERS.md missing rules")

    if problems:
        print("FAIL:", problems)
        sys.exit(1)
    print("=== N1 VERIFY PASS (rc=0) ===")
    sys.exit(0)


if __name__ == "__main__":
    main()
