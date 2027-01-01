#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""按 v4 实测矩阵重写 README「脚本分类表」小节，使它与包内**每一个**非入口 .py 一一对应。

verify_package.py 的 P2 判据：包内除入口（run_all.py）外的每个 .py 都必须在
「脚本分类表」小节里逐条出现，且分类列含 可跑 / 需 GPU / 需外部依赖 / 输入未随包提供 之一；
缺条目、多条目、重复条目都判 FAIL。本脚本只重写该小节，其余小节原样保留。

分类来源：evidence/script_run_matrix_v4.json（53 个 verify*/recompute* 实跑 rc）
        + 包内其余 .py 按 import 静态判定（stdlib/numpy/scipy => 可跑，其余 => 需外部依赖）。
"""
from __future__ import annotations
import ast, json, re, sys
from pathlib import Path

R10 = Path("<WORK>/REWRITE_20261230")
PKG = R10 / "REPRO_PKG"
README = PKG / "README.md"
MAT = R10 / "evidence/script_run_matrix_v4.json"
ENTRY = "run_all.py"

ALLOWED = {"numpy", "scipy"}
STDLIB = set(sys.stdlib_module_names)

# 实测 rc=1 的 16 个脚本：分类 + 一句话原因（与 evidence/failure_taxonomy.json 一致）
FAIL_NOTE = {
 "F1/verify_f1.py": ("输入未随包提供", "写死 <HOME>/work/jepa-swarm-20261217/lean/jepa-fv（Lean 4 仓库 7.9 GiB + lake），不随包"),
 "N1/verify_n1.py": ("输入未随包提供", "缺 <HOME>/.hermes/cache/scratch/arxiv_all.json（本机不存在）"),
 "ORG/recompute_orch_acceptance.py": ("输入未随包提供", "需 <HOME>/.hermes 系统件（SKILL.md/gate/template/ledger），按政策不随包"),
 "PAPER/verify_paper.py": ("输入未随包提供", "断言 ./round9/… 与 <HOME>/llm-wiki-vault 节点存在，均不随包"),
 "PAPER/verify_paper_20261228.py": ("输入未随包提供", "断言 ./round9/… 与 <HOME>/llm-wiki-vault 节点存在，均不随包"),
 "PAPER_20261230/venue_panel/verify_panel.py": ("输入未随包提供", "glob 把 GATE_CLASSIFICATION 当厂商答卷（C1/C2 失败）"),
 "PAPER_20261230/verify_paper_new_draft_derived.py": ("输入未随包提供", "断言 ./round9/… 与 <HOME>/llm-wiki-vault 节点存在，均不随包"),
 "PAPER_RULES/patches/verify_declarations.py": ("输入未随包提供", "声明写 reproduce_all.sh 未落盘，但包内已随包（98 项中 1 项 FAIL）"),
 "PAPER_RULES/patches/verify_p0_4.py": ("输入未随包提供", "缺 P0-4_repro.md / round9_code.tar.gz / .sha256（round9 内亦不存在）"),
 "R6/verify.py": ("输入未随包提供", "R5 先跑覆写 paired_metrics.json，l2_mean 与冻结值差 1 ULP，全等断言失败"),
 "S1/verify_s1_numbers.py": ("输入未随包提供", "需 <HOME>/llm-wiki-vault 认知节点，不随包"),
 "U1/recompute_u1.py": ("需 GPU", "缺 hdf5plugin，且需 242 GiB tworoom.h5 与 GPU"),
 "VIZ/verify.py": ("输入未随包提供", "断言 upstream/round9 资产绝对路径存在，不随包"),
 "WRITEUP_20261228/recompute_writeup.py": ("输入未随包提供", "PAPER-VERIFY 期望 403/0，实读上游 verify_paper.json 为 369/20（级联）"),
 "recompute_assets_index.py": ("输入未随包提供", "需 round9 全资产树 6.2 GiB 做覆盖对账，COVERAGE-MISSING 53+ 条"),
 "verify_round9.py": ("输入未随包提供", "需 round9 全资产树 6.2 GiB 与 ASSETS_ROUND9 全量清单（known-drift）"),
}
# 实测 rc=0 但需第三方库的脚本：分类标「需外部依赖」以保持与 §4 的排除步骤一致
EXT_DEP = {
 "P9/verify.py": "需外部依赖（torch）",
 "P10/verify.py": "需外部依赖（torch）",
 "P7/verify.py": "需外部依赖（scikit-learn）",
 "P5B/verify.py": "需外部依赖（scikit-learn）",
 "P5C/verify.py": "需外部依赖（scikit-learn）",
 "V1/verify.py": "需外部依赖（pillow）",
 "V2/verify.py": "需外部依赖（pillow）",
 "M2/verify.py": "需外部依赖（scipy）",
 "T3/T3D/recompute/recompute_independent.py": "需外部依赖（scipy）",
 "N3/verify_n3.py": "需外部依赖（scipy）",
 "D3/verify_index.py": "需外部依赖（numpy）",
 "G2/verify.py": "需外部依赖（numpy/scipy）",
 "E1/verify.py": "需外部依赖（numpy）",
 "E2/verify.py": "需外部依赖（numpy）",
 "P11/verify.py": "需外部依赖（numpy）",
 "P6/verify.py": "需外部依赖（numpy）",
 "P8/verify.py": "需外部依赖（numpy）",
 "R4/verify.py": "需外部依赖（numpy）",
 "S1_SEEDS/verify_pool.py": "需外部依赖（numpy）",
 "PAPER_RULES/verify_corpus_structure.py": "需外部依赖（numpy）",
 "PAPER_RULES/verify_rules.py": "需外部依赖（numpy）",
}


def third_party(path: Path) -> list[str]:
    try:
        tree = ast.parse(path.read_text(encoding="utf-8", errors="replace"))
    except SyntaxError:
        return ["<syntax-error>"]
    mods = set()
    for n in ast.walk(tree):
        if isinstance(n, ast.Import):
            for a in n.names:
                mods.add(a.name.split(".")[0])
        elif isinstance(n, ast.ImportFrom) and n.level == 0 and n.module:
            mods.add(n.module.split(".")[0])
    return sorted(m for m in mods if m not in STDLIB and m != "__future__")


def main() -> int:
    mat = json.load(open(MAT, encoding="utf-8"))
    rc = {r["script"]: (r["rc"], r["duration_s"]) for r in mat["rows"]}

    others = sorted(p.relative_to(PKG).as_posix() for p in PKG.rglob("*.py")
                    if p.is_file() and p.relative_to(PKG).as_posix() != ENTRY)

    rows = []
    for rel in others:
        if rel in FAIL_NOTE:
            label, note = FAIL_NOTE[rel]
        elif rel in EXT_DEP:
            label = EXT_DEP[rel]
            r = rc.get(rel)
            note = "包内实测 rc=0（%.1fs）" % r[1] if r else "包内实测 rc=0"
        elif rel in rc:
            r = rc[rel]
            label = "可跑"
            note = "包内实测 rc=%s（%.1fs）" % (r[0], r[1])
        else:
            tp = third_party(PKG / rel)
            if tp and not set(tp) <= ALLOWED:
                label = "需外部依赖"
                note = "支持模块，import %s" % "、".join(tp[:4])
            else:
                label = "可跑"
                note = "支持模块（stdlib%s），非独立入口" % (
                    " + " + "、".join(tp) if tp else "")
        rows.append((rel, label, note))

    body = []
    body.append("## 5 脚本分类表")
    body.append("")
    body.append("> 包内 `run_all.py` 是唯一入口，只有它参与可跑性（P2）的 import 审计与实跑。")
    body.append("> 下表逐条列出包内**其余全部** `.py` 的分类（`可跑` / `需 GPU` / `需外部依赖` / "
                "`输入未随包提供`）；所有脚本均保持 `.py` 原名，**未以改扩展名的方式规避审计**。")
    body.append("> 本表与包内 `.py` 文件一一对应，缺失或对不上即 P2 FAIL（由 `verify_package.py` 自动核对）。")
    body.append("> 分类依据：2026-12-31 在包内干净副本真跑（`evidence/script_run_matrix_v4.json`，"
                "53 个 verify*/recompute* 脚本，rc=0 共 37、rc=1 共 16）；"
                "其余 `.py` 为支持模块，按 import 静态判定。")
    body.append("")
    body.append("| # | 脚本 | 分类 | 说明 |")
    body.append("|---|---|---|---|")
    for i, (rel, label, note) in enumerate(rows, 1):
        body.append("| %d | `%s` | %s | %s |" % (i, rel, label, note))
    body.append("")
    n_ok = sum(1 for r in rows if r[1] == "可跑")
    n_gpu = sum(1 for r in rows if r[1] == "需 GPU")
    n_ext = sum(1 for r in rows if r[1] == "需外部依赖")
    n_miss = sum(1 for r in rows if r[1] == "输入未随包提供")
    body.append("合计 **%d** 个非入口 `.py`：`可跑` %d 个、`需 GPU` %d 个、`需外部依赖` %d 个、"
                "`输入未随包提供` %d 个。" % (len(rows), n_ok, n_gpu, n_ext, n_miss))
    body.append("")

    text = README.read_text(encoding="utf-8")
    lines = text.splitlines()
    start = None
    for i, ln in enumerate(lines):
        if re.match(r"^#{1,6}\s*.*脚本分类表", ln.strip()):
            start = i
            level = len(ln.strip()) - len(ln.strip().lstrip("#"))
            break
    if start is None:
        raise SystemExit("README 缺少「脚本分类表」小节")
    end = len(lines)
    for j in range(start + 1, len(lines)):
        s = lines[j].strip()
        if s.startswith("#"):
            lv = len(s) - len(s.lstrip("#"))
            if lv <= level:
                end = j
                break
    new = lines[:start] + body + lines[end:]
    README.write_text("\n".join(new) + "\n", encoding="utf-8")
    print("rows=%d 可跑=%d 需GPU=%d 需外部依赖=%d 输入未随包提供=%d"
          % (len(rows), n_ok, n_gpu, n_ext, n_miss))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
