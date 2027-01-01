#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""生成 evidence/failure_taxonomy.json —— 把 v4 实跑矩阵里**每一个** rc≠0 的脚本
逐个归入六类之一，不留「其他」。

六类（判据固定，不改）：
  1 ①缺输入        脚本要读的输入文件不在包内、且按政策不随包
  2 ②哈希不匹配    期望 sha256 与包内文件实际 sha256 不等
  3 ③硬编码绝对路径 脚本内写死包外绝对路径（<HOME>/… 或 C:\\…），指向不随包的资产
  4 ④依赖版本      第三方库缺失或版本不满足脚本要求
  5 ⑤需 GPU/需外部大资产 需 GPU、或需 GB 级外部资产（数据集/仓库/整棵 round9 树）
  6 ⑥脚本自身缺陷  输入齐、依赖齐、路径相对，但脚本逻辑/断言与现状矛盾

分类依据逐条写进 root_cause；证据行取 v4 运行时 stdout/stderr 原文。
"""
from __future__ import annotations
import json, collections
from pathlib import Path

R10 = Path("<WORK>/REWRITE_20261230")
CLS = {"1": "①缺输入", "2": "②哈希不匹配", "3": "③硬编码绝对路径",
       "4": "④依赖版本", "5": "⑤需 GPU/需外部大资产", "6": "⑥脚本自身缺陷"}

# script -> (class, root_cause, fixable, fix_action)
MAP = {
 "F1/verify_f1.py": (
   "3", "脚本 os.listdir 写死包外绝对路径 '<HOME>/work/jepa-swarm-20261217/lean/jepa-fv/JepaFv'；"
        "该 Lean 4 仓库 7.9 GiB 且需 lake，按政策不随包，路径改相对包根也无文件可指",
   False, "不修（不得凭空造目录、不改判据）；记 FAILURES"),
 "N1/verify_n1.py": (
   "1", "需 '<HOME>/.hermes/cache/scratch/arxiv_all.json'，本机各处均不存在（非包内输入）",
   False, "不修；记 FAILURES"),
 "ORG/recompute_orch_acceptance.py": (
   "1", "需 <HOME>/.hermes 系统件（pulsed-orchestration/SKILL.md、gate、template、ledger），"
        "按政策不随包；v3 时代包内曾有字面 <HOME>/ 目录（本方系统件误入），已清零，故 rc 0→1",
   False, "不修（政策不随包）；记 FAILURES 并说明 rc 变化根因"),
 "PAPER/verify_paper.py": (
   "1", "断言 source_path_exists 指向 ./round9/… 与 <HOME>/llm-wiki-vault 认知节点，均不随包",
   False, "不修；记 FAILURES"),
 "PAPER/verify_paper_20261228.py": (
   "1", "断言 source_path_exists 指向 ./round9/… 与 <HOME>/llm-wiki-vault 节点，均不随包",
   False, "不修；记 FAILURES"),
 "PAPER_20261230/venue_panel/verify_panel.py": (
   "6", "脚本 glob 把 GATE_CLASSIFICATION_20261230.md 当厂商答卷（题号行数 0、vendor=GATE），"
        "致 C1/C2 两项失败；输入齐、依赖齐，属脚本自身 glob 缺陷",
   False, "不修（改脚本 glob 等于改判据）；记 FAILURES"),
 "PAPER_20261230/verify_paper_new_draft_derived.py": (
   "1", "断言 source_path_exists 指向 ./round9/… 与 <HOME>/llm-wiki-vault 节点，均不随包",
   False, "不修；记 FAILURES"),
 "PAPER_RULES/patches/verify_declarations.py": (
   "6", "声明断言「reproduce_all.sh 未落盘/未提供」，但包内确实随包了 reproduce_all.sh，"
        "存在性断言与现状矛盾（其余 97 项 PASS，含 2 处脚本 sha 已按包内实际值更新）",
   False, "不修（要么改声明要么删脚本，二者都改判据）；记 FAILURES"),
 "PAPER_RULES/patches/verify_p0_4.py": (
   "1", "需 P0-4_repro.md / round9_code.tar.gz / round9_code.sha256 三件打包产物，"
        "在 round9 内亦不存在（已 find 确认）；另有 README 引用源路径前缀不在包内",
   False, "不修；记 FAILURES"),
 "R6/verify.py": (
   "6", "断言 r5_summary['action_metric']['l2_mean'] == 5.576754154445569；"
        "R5/verify.py 先跑会覆写 R5/paired_metrics.json，statistics.mean 重算值与冻结值差 1 ULP，"
        "全等断言失败（单独跑 R6 则 rc=0）",
   False, "不修（不得改读数数值、不得放宽断言）；记 FAILURES"),
 "S1/verify_s1_numbers.py": (
   "1", "需 '<HOME>/llm-wiki-vault/wiki/cognition-20261226-jepa-round9-tworoom-predictor-consumption.md'，"
        "认知节点按政策不随包",
   False, "不修；记 FAILURES"),
 "U1/recompute_u1.py": (
   "4", "import hdf5plugin 失败（本机未装）；且 H5 = <WINHOME>\\user\\SADL_repro\\hf\\datasets\\tworoom.h5 "
        "为 242 GiB 数据集、需 GPU，requirements.txt 未列 hdf5plugin",
   False, "不修（补 hdf5plugin 仍缺 242 GiB H5 与 GPU，改不动）；记 FAILURES"),
 "VIZ/verify.py": (
   "1", "断言 absolute existing path: z1_evidence/z1_recall/z2_evidence/z5_evidence/index/data，"
        "这些是 upstream/round9 资产路径，不随包",
   False, "不修；记 FAILURES"),
 "WRITEUP_20261228/recompute_writeup.py": (
   "2", "PAPER-VERIFY 项期望 403/0，实读 PAPER/verify_paper.json 为 369/20；"
        "该 json 由上游 PAPER/verify_paper.py 产出，上游因缺 round9/vault 输入而未全过，"
        "级联到本脚本（其余 92/93 PASS，含 PAPER-SHA-MD/PDF 未变）",
   False, "不修（上游缺输入，非本脚本哈希常量错）；记 FAILURES"),
 "recompute_assets_index.py": (
   "5", "需 round9 全资产树（6.2 GiB）与 <HOME>/.hermes 系统件做覆盖对账，COVERAGE-MISSING 53+ 条",
   False, "不修；记 FAILURES"),
 "verify_round9.py": (
   "5", "需 round9 全资产树（6.2 GiB）、ASSETS_ROUND9 全量清单与 prev 快照，"
        "old path status mismatch 多条",
   False, "不修；记 FAILURES"),
}


def key_line(r):
    for s in (r.get("stderr_tail") or "", r.get("stdout_tail") or ""):
        for ln in s.splitlines():
            ln = ln.strip()
            if ln and any(k in ln for k in ("Error", "FAIL", "Assert", "assert")):
                if ln.startswith("Traceback"):
                    continue
                return ln[:300]
    return ""


def main() -> int:
    v4 = json.load(open(R10 / "evidence/script_run_matrix_v4.json", encoding="utf-8"))
    v3 = {r["script"]: r["rc"] for r in
          json.load(open(R10 / "evidence/script_run_matrix_v3.json", encoding="utf-8"))["rows"]}
    fails = [r for r in v4["rows"] if r["rc"] != 0]
    missing = [r["script"] for r in fails if r["script"] not in MAP]
    if missing:
        raise SystemExit("未归因（不得留「其他」）: %s" % missing)
    rows = []
    for r in fails:
        s = r["script"]
        c, root, fixable, action = MAP[s]
        rows.append({"script": s, "class": c, "class_name": CLS[c],
                     "v4_rc": r["rc"], "v3_rc": v3.get(s),
                     "v4_key_error_line": key_line(r),
                     "root_cause": root, "fixable": fixable, "fix_action": action})
    dist = collections.Counter(x["class"] for x in rows)
    doc = {
        "generated_by": "evidence/make_taxonomy.py",
        "source_matrix": "evidence/script_run_matrix_v4.json",
        "note": "v4 实跑矩阵里每一个 rc≠0 的脚本逐个归入且仅归入六类之一，无「其他」；"
                "错误行取 v4 运行时 stdout/stderr 原文（截断 300 字）。",
        "n_scripts": len(rows),
        "n_v4_total": v4["n_scripts"],
        "v4_rc_distribution": v4["rc_distribution"],
        "class_distribution": {CLS[k]: dist.get(k, 0) for k in "123456"},
        "n_fixable": sum(1 for x in rows if x["fixable"]),
        "rows": rows,
    }
    (R10 / "evidence/failure_taxonomy.json").write_text(
        json.dumps(doc, ensure_ascii=False, indent=1), encoding="utf-8")
    print("n_fail", len(rows), "of", v4["n_scripts"])
    for k in "123456":
        print("  %s %s" % (CLS[k], dist.get(k, 0)))
    print("fixable", doc["n_fixable"])
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
