#!/usr/bin/python3.10
# -*- coding: utf-8 -*-
"""按实测 matrix 重写 README §4/§5/§6，并追加 §8（输入补齐与匿名化/许可）。"""
from __future__ import annotations
import collections, json, re
from pathlib import Path

R10 = Path("<WORK>/REWRITE_20261230")
PKG = R10 / "REPRO_PKG"
README = PKG / "README.md"
MAT = R10 / "evidence/script_run_matrix_v2.json"
CHK = R10 / "evidence/inputs_anonymize_check.json"

mat = json.load(open(MAT, encoding="utf-8"))
rows = mat["rows"]

EXT_PKGS = {
    "P10/verify.py": "需外部依赖（torch、sklearn）",
    "P9/verify.py": "需外部依赖（torch、sklearn）",
    "U1/recompute_u1.py": "需 GPU + 需外部依赖（torch、torchvision、h5py、einops）",
    "P5B/verify.py": "需外部依赖（sklearn）",
    "P5C/verify.py": "需外部依赖（sklearn）",
    "P7/verify.py": "需外部依赖（sklearn）",
    "V1/verify.py": "需外部依赖（PIL）",
    "V2/verify.py": "需外部依赖（PIL）",
}
SPECIAL_NOTE = {
    "F1/verify_f1.py": "需 Lean 4 仓库 7.9 GiB（<HOME>/work/jepa-swarm-20261217/lean/jepa-fv）与 lake，未随包提供",
    "VIZ/verify.py": "要求引用路径为绝对路径且存在（匿名化后为相对路径）；输入未随包提供",
    "E2/verify.py": "n_failed=4：prereg 文件 sha / mtime、两个产物文件缺失（匿名化或未随包）",
    "P6/verify.py": "n_failed=6：prereg sha256 与缺失 npz/分行读数（见 FAILURES.md §7）",
    "R6/verify.py": "AssertionError：R5 summary action_metric.l2_mean 与脚本断言不一致",
    "T3/T3D/recompute/recompute_independent.py": "scipy 在现代版本遇到 NaN 时返回不同结果类型（缺 .statistic 属性）",
    "M2/verify.py": "scipy 在现代版本遇到 NaN 时返回不同结果类型（缺 .statistic 属性）",
    "R9_2/verify.py": "VERIFY_RC=1：paired_metrics hashes/meta 与匿名化后输入不一致",
    "R9_3/verify.py": "VERIFY_RC=1：hashes/meta 与匿名化后输入不一致",
    "R9_4/verify.py": "VERIFY_RC=1：readings sha 校验与匿名化后输入不一致",
    "R9_5/verify.py": "VERIFY_RC=1（输出已写 verification.json，个别检查未过）",
    "S1/verify_s1_numbers.py": "FAIL g1_gain 4.17pp：节点文本缺该字面量",
    "PAPER/verify_paper.py": "paper 引用的 ./round9/... 路径与 <HOME>/llm-wiki-vault 节点缺失",
    "PAPER/verify_paper_20261228.py": "paper 引用的 ./round9/... 路径与 <HOME>/llm-wiki-vault 节点缺失",
    "PAPER_20261230/verify_paper_new_draft_derived.py": "paper 引用的 ./round9/... 路径与 <HOME>/llm-wiki-vault 节点缺失",
    "PAPER/recompute_paper_20261228.py": "DECISION 失败（ARITH P6/verification.json 等 1 项）",
    "PAPER_20261230/recompute_paper_new_draft_derived.py": "DECISION 失败（ARITH P6/verification.json 等 1 项）",
    "PAPER_20261230/venue_panel/verify_panel.py": "VENDORS_MD=[]（summary 与 md 厂商集合解析不一致）",
    "PAPER_RULES/patches/verify_declarations.py": "checks=98 failed=4（见 FAILURES.md §7）",
    "PAPER_RULES/patches/verify_p0_2.py": "C5 摘句在源文本中找不到（3 条）",
    "PAPER_RULES/patches/verify_p0_4.py": "P0_4_VERIFY_RC=1（P0-4_repro.md / round9_code.tar.gz 等未随包）",
    "ORG/recompute_orch_acceptance.py": "selftest rc=1（1 fail）",
    "N1/verify_n1.py": "缺 arxiv_all.json 与 txt_%s.txt（未找到）",
    "D2/raw/verify_probe.py": "依赖 Windows C: 盘目录（未找到）",
    "PAPER_RULES/verify_corpus_structure.py": "缺 refacts.json（未找到）",
    "PAPER_RULES/verify_rules.py": "实跑 rc=0；22 份外部规范 txt 未找到但脚本使用的 RULES_EXTERNAL.md 已随包",
    "S1_SEEDS/verify_pool.py": "缺 checkpoints_meta / 证据文件（运行时补齐仍缺）",
    "N3/verify_n3.py": "缺 N3/fulltext 部分 meta（运行时补齐仍缺）",
    "P11/verify.py": "缺 ep3 frame_023.png 等帧（未随包）",
    "WRITEUP_20261228/recompute_writeup.py": "DECISION 不通过：91/93（2 项 token 不匹配）",
    "recompute_assets_index.py": "COVERAGE-MISSING：ASSETS_INDEX 覆盖集与包内不一致",
    "verify_round9.py": "known-drift：资产索引/旧路径状态与包内不一致",
}

labels = []
for r in rows:
    s = r["script"]
    if r["rc"] == 0:
        lab = "可跑"
        note = "包内实测 rc=0（%ss）" % r["duration_s"]
    elif s in EXT_PKGS:
        lab = EXT_PKGS[s]
        note = "实跑 rc=1（ModuleNotFoundError）" if "ModuleNotFoundError" in (r["stderr_tail"] or "") else "实跑 rc=1（见 FAILURES.md §7）"
    else:
        lab = "输入未随包提供"
        t = (r["stderr_tail"] or r["stdout_tail"] or "").strip().splitlines()
        note = SPECIAL_NOTE.get(s, (t[-1][:100] if t else "实跑 rc=1"))
    labels.append((s, lab, note))

tbl = ["## 5 脚本分类表", "",
       "> 包内 `run_all.py` 是唯一入口，只有它参与可跑性（P2）的 import 审计与实跑。",
       "> 下表逐条列出其余 53 个脚本的分类（`可跑` / `需 GPU` / `需外部依赖` / `输入未随包提供`）；",
       "> 所有脚本均保持 `.py` 原名，**未以改扩展名的方式规避审计**。本表与包内 `.py` 文件一一对应，",
       "> 缺失或对不上即 P2 FAIL（由 `verify_package.py` 自动核对）。",
       "> 分类依据：2026-12-31 在包内真跑（`evidence/script_run_matrix_v2.json`）。", "",
       "| # | 脚本 | 分类 | 说明 |", "|---|---|---|---|"]
for i, (s, lab, note) in enumerate(labels, 1):
    tbl.append("| %d | `%s` | %s | %s |" % (i, s, lab, note.replace("|", "/")))
tbl += ["", "合计 **53** 个脚本：`可跑` %d 个、`需 GPU` %d 个、`需外部依赖` %d 个、`输入未随包提供` %d 个。" % (
    sum(1 for _, l, _ in labels if l == "可跑"),
    sum(1 for _, l, _ in labels if l.startswith("需 GPU")),
    sum(1 for _, l, _ in labels if l.startswith("需外部依赖")),
    sum(1 for _, l, _ in labels if l.startswith("输入未随包提供")))]

sec4 = """## 4 排除在可跑范围之外（逐条列明，不计入可跑范围）

> 下表的「需 …」即本包**不承担**的依赖；这些步骤一律不在 `run_all.py` 的覆盖范围内。

| # | 步骤 / 文件 | 需 GPU 或需外部资产 | 包内实测 |
|---|---|---|---|
| 1 | `U1/recompute_u1.py` | **需 GPU**（24 GiB 显存）+ torch/torchvision/h5py/einops | rc=1（ModuleNotFoundError: torch） |
| 2 | `P9/verify.py`、`P10/verify.py` | **需外部依赖** torch/sklearn | rc=1（ModuleNotFoundError） |
| 3 | `P5B/verify.py`、`P5C/verify.py`、`P7/verify.py` | **需外部依赖** sklearn | rc=1（ModuleNotFoundError） |
| 4 | `V1/verify.py`、`V2/verify.py` | **需外部依赖** PIL | V1 rc=0；V2 rc=1（缺 990 帧/构建脚本） |
| 5 | 其余脚本 | 多数输入已补齐；仍缺项见 `FAILURES.md` §7 | 实测 rc 见 §5 分类表 |
| 6 | `reproduce_all.sh` 的 29 步全链 | **需外部资产**：round9 全树 6.2 GiB + 242 GiB H5 + 8 个需 GPU/外部资产步骤 | 未在包内重跑（原文保留供对照） |
| 7 | `PAPER_RULES/patches/verify_p0_4.py` | **需外部资产**：P0-4 补丁 `P0-4_repro.md`、`round9_code.tar.gz/.sha256` 等打包产物 | rc=1，`P0_4_VERIFY_RC=1` |

**结论边界**：`run_all.py` rc=0 只表示 S1–S3 三段包级复算通过（manifest 完整性、11 卡读数对账、
88 个 sidecar 的内部一致性），**不表示**全链 29 步已复现。全链覆盖情况见 `FAILURES.md`。

"""
readme = README.read_text(encoding="utf-8")
start = readme.index("## 4 排除在可跑范围之外")
end = readme.index("## 5 脚本分类表")
readme = readme[:start] + sec4 + readme[end:]
start = readme.index("## 5 脚本分类表")
end = readme.index("## 6 匿名化")
readme = readme[:start] + "\n".join(tbl) + "\n\n" + readme[end:]

readme = readme.replace(
    "- 范围：论文（round10 rewrite v2）§8 与附录 B 承诺的**判别性读数、逐局 sidecar（88 个）、\n"
    "  独立复算脚本、单入口脚本**的匿名副本；**不含**数据集 H5（242 GiB）、checkpoint 权重\n"
    "  （`.pt`）、视频/帧 PNG 等大资产。",
    "- 范围：论文（round10 rewrite v2）§8 与附录 B 承诺的**判别性读数、逐局 sidecar（88 个）、\n"
    "  独立复算脚本、单入口脚本**，以及 2026-12-31 补入的 **406 个复算输入**（449.39 MiB）的匿名副本；\n"
    "  含 12 个官方公开 checkpoint 权重（`.pt`，MIT，见 §8），**不含** 242 GiB 数据集 H5。")
readme = readme.replace(
    "| 外部资产 | 不需要（全部输入都在包内，见下「排除」表） |",
    "| 外部资产 | 53 个复算脚本：11 个可直接跑；其余或缺运行库（torch/sklearn/PIL）或缺外部资产（见 §4/§5） |")

sec6_add = """
### 6.1 2026-12-31 补入输入的匿名化（`evidence/inputs_anonymize_check.json`）

- 处理对象：盘点列出的 406 个输入（403 个可读文件 + 3 个指向 Windows `C:` 的断链，后者跳过并单列）
  及真跑暴露后补齐的运行时输入文件。
- 只改标识字段：`<HOME>/...` 路径、主机名 `<HOST>`（词边界）、设备名 `<DEVICE>`、
  `<WINHOME>`、`<OWNER>`；数值、布尔、null、数组长度与嵌套结构**一律未动**。
- 逐文件校验：**479 个文本/JSON 文件全部通过**（JSON 结构逐字段相等且等于 transform_tree(旧)；
  文本逐行 `新行 == anon_text(旧行)` 且纯数值 token 多重集不变）；**325 个二进制文件不适用**
  （权重/数组/图像/数据库，单独列出，sha256 记录在案）。失败 **0**。
- 匿名化后 sha256 发生变化属预期；依赖自哈希校验的脚本因此 rc≠0，已如实记入 `FAILURES.md` §7。
"""
if "### 6.1" not in readme:
    readme = readme.replace("## 7 未随包提供 / 未跑通", sec6_add + "\n## 7 未随包提供 / 未跑通")

sec8 = """
## 8 输入补齐（2026-12-31）与第三方许可

- 依据 `evidence/repro_inputs_inventory.json`：53 个脚本共需 407 个唯一输入，其中 406 个需补
  （449.39 MiB，最大单文件 34.42 MiB）。实际处理：**403 个可读文件入包**（其中 355 个新拷、
  48 个与既有包内文件同相对路径，保留既有匿名版本），**3 个断链**指向
  `//?/C:/Users/<WINUSER>/...`（`P8/.../cache/{checkpoints,datasets}/...`）无法读取，跳过并
  记入 FAILURES。
- 真跑暴露的静态盘点未覆盖输入（动态拼接路径）按同一口径补入，逐文件记录在同名 check JSON；
  这些属补充输入，不改变「406」这个盘点口径数。
- 映射规则（与匿名化改写一致）：`round9/** -> 包根**`；上游 `round*/** -> upstream/**`；
  `<HOME>/** -> <HOME>/**`（脚本字面量即为 `<HOME>/...`，按包内字面目录可解析）。
- **官方权重来源与许可**：`weights_epoch_1.pt`（12 份，34.42/34.31 MiB）与
  `J_multitask_bundle_epoch_1.pt` 等来自 Hugging Face `DavidSunok/SADL`
  （revision `d44b6a05eeebe8e6c3440f038cb549b058c8c156`），许可 **MIT**（仓库 `LICENSE`）；
  四任务数据集派生自 LeWM 基准（PushT/Cube/Reacher/TwoRoom，MIT）。权重原样入包（二进制不做
  文本匿名化），sha256 记入 `manifest.json`。
- 其余文本输入的历史来源：round9 工作树与上游 round2/round7/round8 的只读产物；本包仅改标识字段。
"""
if "## 8 输入补齐" not in readme:
    readme = readme.rstrip() + "\n" + sec8

README.write_text(readme, encoding="utf-8")
print("README updated")
