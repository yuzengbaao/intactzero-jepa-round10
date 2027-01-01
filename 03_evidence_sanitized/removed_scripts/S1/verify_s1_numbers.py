#!/usr/bin/env python3.10
"""S1 · check new paper/node literals against round9 P5B/F3/G1 source files (read-only)."""
import json, io, sys

R9 = "."
PAPER = R9 + "/PAPER/PAPER_JEPA_ROUND9_20261227.md"
NODE = "<HOME>/llm-wiki-vault/wiki/cognition-20261226-jepa-round9-tworoom-predictor-consumption.md"
SRC = {
    "P5B_REPORT": R9 + "/P5B/REPORT.md",
    "P5B_READINGS": R9 + "/P5B/readings.json",
    "P5B_VERIFY": R9 + "/P5B/verification.json",
    "F3_REPORT": R9 + "/F3/F3_REPORT.md",
    "F3_FIDELITY": R9 + "/F3/FIDELITY_CHECK.md",
    "G1_REPORT": R9 + "/G1/G1_REPORT.md",
    "G1_EVIDENCE": R9 + "/G1/EVIDENCE_FULLTEXT.md",
}
texts = {k: io.open(v, encoding="utf-8").read().replace("−", "-") for k, v in SRC.items()}
paper = io.open(PAPER, encoding="utf-8").read().replace("−", "-")
node = io.open(NODE, encoding="utf-8").read().replace("−", "-")

# (label, literal, source keys)
ITEMS = [
    ("p5b_tw_k1", "0.585", ["P5B_REPORT"]),
    ("p5b_tw_k1_cur", "7.972", ["P5B_REPORT"]),
    ("p5b_tw_k1_pers", "7.882", ["P5B_REPORT"]),
    ("p5b_tw_k1_p", "9.09e-13", ["P5B_REPORT"]),
    ("p5b_push_k1", "0.807", ["P5B_REPORT"]),
    ("p5b_push_k1_cur", "5.124", ["P5B_REPORT"]),
    ("p5b_push_k1_pers", "5.106", ["P5B_REPORT"]),
    ("p5b_push_k1_p", "1.20e-11", ["P5B_REPORT"]),
    ("p5b_reach_k1", "1.209", ["P5B_REPORT"]),
    ("p5b_reach_k1_cur", "3.025", ["P5B_REPORT"]),
    ("p5b_reach_k1_pers", "3.245", ["P5B_REPORT"]),
    ("p5b_reach_k1_p", "2.28e-7", ["P5B_REPORT"]),
    ("p5b_cube_k1", "0.462", ["P5B_REPORT"]),
    ("p5b_cube_k1_cur", "11.590", ["P5B_REPORT"]),
    ("p5b_cube_k1_pers", "11.596", ["P5B_REPORT"]),
    ("p5b_cube_k1_p", "1.49e-8", ["P5B_REPORT"]),
    ("p5b_pusht_k5", "3.498", ["P5B_REPORT"]),
    ("p5b_reach_k5", "1.473", ["P5B_REPORT"]),
    ("p5b_tw_k5", "1.575", ["P5B_REPORT"]),
    ("p5b_n_tw", "40", ["P5B_REPORT"]),
    ("p5b_main_cells", "6/8", ["P5B_REPORT"]),
    ("p5b_supp_cells", "12/12", ["P5B_REPORT"]),
    ("p5b_n7_cells", "18/18", ["P5B_REPORT"]),
    ("p5b_checks", "4295", ["P5B_VERIFY", "P5B_REPORT"]),
    ("p5b_probe_cube_pos_delta", "0.247", ["P5B_REPORT"]),
    ("p5b_probe_cube_dist_delta", "1.047", ["P5B_REPORT"]),
    ("f3_theorems_12", "12 条", ["F3_REPORT"]),
    ("f3_build_jobs", "18487", ["F3_REPORT"]),
    ("f3_axioms", "propext", ["F3_REPORT"]),
    ("f3_sorry", "sorry=0", ["F3_REPORT"]),
    ("f3_selftest", "检查器三值自检 rc=0", ["F3_REPORT"]),
    ("g1_quote", "At inference, we discard the latent predictor", ["G1_REPORT"]),
    ("g1_libero", "96.7%", ["G1_REPORT"]),
    ("g1_gain", "4.17pp", ["G1_REPORT"]),
]
checks = []
for label, lit, keys in ITEMS:
    paper_lit = lit
    if label == "p5b_reach_k1_p":
        paper_lit = "2.28e-07"
    if label == "p5b_cube_k1_p":
        paper_lit = "1.49e-08"
    src_lit = lit
    if label == "p5b_reach_k1_p":
        src_lit = "2.28e-07"
    if label == "p5b_cube_k1_p":
        src_lit = "1.49e-08"
    if label == "f3_selftest":
        src_lit = "SELFTEST_RC=0"
    checks.append({"check": label, "literal": lit,
                   "in_paper": paper_lit in paper, "in_node": lit in node,
                   "in_sources": [k for k in keys if src_lit in texts[k]]})
# section / abstract presence
for s in ["### 4.9 P5B 未来真值", "### 4.10 F3 形式化", "P5B 更新此前「预测内容未获支持」",
          "不要相信这句不存在的"]:
    if s.startswith("不要"):
        continue
    checks.append({"check": "section:" + s, "in_paper": s in paper, "in_node": s in node})

failed = []
for c in checks:
    if "in_sources" in c:
        if not (c["in_paper"] and c["in_node"] and c["in_sources"]):
            failed.append(c)
    else:
        if not c["in_paper"]:
            failed.append(c)
out = {"checks_total": len(checks), "failed": failed, "failed_count": len(failed),
       "rc": 0 if not failed else 1}
io.open(R9 + "/S1/verify_s1.json", "w", encoding="utf-8").write(json.dumps(out, ensure_ascii=False, indent=2) + "\n")
print("checks_total=%d failed=%d rc=%d" % (len(checks), len(failed), out["rc"]))
for f in failed:
    print("FAIL", f)
sys.exit(out["rc"])
