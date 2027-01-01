# 复现包：JEPA 潜在空间预测是否参与决策（同种子配对消融）

- 生成日期：2026-12-30
- 范围：论文（round10 rewrite v2）§8 与附录 B 承诺的**判别性读数、逐局 sidecar（88 个）、
  独立复算脚本、单入口脚本**，以及 2026-12-31 补入的 **406 个复算输入**（449.39 MiB）的匿名副本；
  含 12 个官方公开 checkpoint 权重（`.pt`，MIT，见 §8），**不含** 242 GiB 数据集 H5。
- 本包只做「读已落盘 JSON」的复算，**不需要 GPU**。

## 1 环境

| 项 | 值 |
|---|---|
| 解释器 | Python 3.10（实测 3.10.12，`/usr/bin/python3.10`） |
| 依赖 | 仅 stdlib；另允许 numpy / scipy（实测 numpy 2.2.6、scipy 1.15.3） |
| GPU | 不需要（`CUDA_VISIBLE_DEVICES` 置空亦不影响） |
| 外部资产 | 53 个复算脚本：11 个可直接跑；其余或缺运行库（torch/sklearn/PIL）或缺外部资产（见 §4/§5） |

## 2 复现命令

```bash
tar xzf REPRO_PKG.tar.gz
cd REPRO_PKG
/usr/bin/python3.10 run_all.py     # rc=0 表示 S1-S3 三段包级复算全过
```

`run_all.py` 三段：

| 段 | 做什么 | 期望 |
|---|---|---|
| S1 包完整性 | 按 `manifest.json` 逐文件核对 存在 / 字节数 / sha256，并查未登记文件 | 全对，0 不符（`manifest.json` 不在场时记 SKIP，见下） |
| S2 读数表对账 | 读各 `verification*.json`（P6 用 `checks` 计数）的 `n_checks` / `n_failed`，与论文附录 B 列出的各卡读数逐项对账 | 11 卡 PASS；2 卡 SKIP（未随包，见 FAILURES.md） |
| S3 逐局 sidecar | 88 个 `*.txt.json` 逐局重算：`len(episodes)==num_eval` 且 `success_rate == 100×成功局数/局数` | 88/88 一致 |

**关于 tar 与 manifest**：tar 的 payload **不含** `manifest.json`（否则 `tar.sha256` 会自指），
`manifest.json` 随包目录一并交付（同一目录下 `REPRO_PKG/manifest.json`）。
只拿到 tar 时 `run_all.py` 的 S1 会自动记 SKIP（其余 S2/S3 照跑，rc 仍为 0）；
若需跑 S1，把 `manifest.json` 放回解包目录即可（例如 `cp ../REPRO_PKG/manifest.json .`）。

## 3 包内容清单

| 类别 | 文件数 | 路径/说明 |
|---|---|---|
| 判别性读数 | 129 | `readings.json`(13)、`verification*.json`(25)、`run_status.json`(35)、`evaluate.rc`(54)、`READINGS_ROUND9.json`、`VERIFY_ROUND9.json` |
| 逐局 sidecar | 88 | `**/evaluation.txt.json`（另 4 个为 `*_evaluation.txt.json`），未改写、未裁剪（数值字段逐字段相等） |
| 独立复算脚本 | 53 | 全部保持 `.py` 原名（含 8 个需 torch/sklearn/PIL/h5py 的脚本，分类见 §5） |
| 复算输入（2026-12-31 补入） | 587 | 406 个盘点输入 + 运行期补齐输入；映射与匿名化校验见 §8（`evidence/inputs_anonymize_check.json`，包外） |
| 支持模块（.py） | 11 | 被上述脚本 import/调用的输入代码（`R2/control/*`、`R9_2|R9_3/patched*/*`、`<HOME>/.hermes/scripts/orchestration_gate.py`），分类见 §5 |
| 单入口与说明 | 2 | `reproduce_all.sh`、`README_REPRO.md`（原 round9 的口径，路径已改相对） |
| 验收脚本 | 1 | `PAPER_RULES/patches/verify_p0_4.py`（包内实测 rc=1，见 FAILURES.md） |
| 本包新增 | 4 | `run_all.py`、`README.md`、`FAILURES.md`、`manifest.json` |

`manifest.json`：`entry` = `run_all.py`；`files` 逐项登记相对路径 / 字节数 / sha256；
`tar.sha256` 登记 `REPRO_PKG.tar.gz` 的 sha256（tar 的 payload **不含** `manifest.json`）。

自检命令（包外，校验脚本不随包）：

```bash
/usr/bin/python3.10 verify/verify_package.py --pkg REPRO_PKG --tar REPRO_PKG.tar.gz \
    --json-out evidence/verify_pkg_result.json
```

## 4 排除在可跑范围之外（逐条列明，不计入可跑范围）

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

## 5 脚本分类表

> 包内 `run_all.py` 是唯一入口，只有它参与可跑性（P2）的 import 审计与实跑。
> 下表逐条列出其余 53 个脚本的分类（`可跑` / `需 GPU` / `需外部依赖` / `输入未随包提供`）；
> 所有脚本均保持 `.py` 原名，**未以改扩展名的方式规避审计**。本表与包内 `.py` 文件一一对应，
> 缺失或对不上即 P2 FAIL（由 `verify_package.py` 自动核对）。
> 分类依据：2026-12-31 在包内真跑（`evidence/script_run_matrix_v2.json`）。

| # | 脚本 | 分类 | 说明 |
|---|---|---|---|
| 1 | `D2/raw/verify_probe.py` | 输入未随包提供 | 依赖 Windows C: 盘目录（未找到） |
| 2 | `D3/verify_index.py` | 可跑 | 包内实测 rc=0（2.819s） |
| 3 | `E1/verify.py` | 输入未随包提供 | 缺运行时输入（FileNotFoundError） |
| 4 | `E2/verify.py` | 输入未随包提供 | n_failed=4：prereg 文件 sha / mtime、两个产物文件缺失（匿名化或未随包） |
| 5 | `F1/verify_f1.py` | 输入未随包提供 | 需 Lean 4 仓库 7.9 GiB（<HOME>/work/jepa-swarm-20261217/lean/jepa-fv）与 lake，未随包提供 |
| 6 | `G2/verify.py` | 输入未随包提供 | 缺运行时输入（FileNotFoundError） |
| 7 | `M2/verify.py` | 输入未随包提供 | scipy 在现代版本遇到 NaN 时返回不同结果类型（缺 .statistic 属性） |
| 8 | `N1/verify_n1.py` | 输入未随包提供 | 缺 arxiv_all.json 与 txt_%s.txt（未找到） |
| 9 | `N3/verify_n3.py` | 输入未随包提供 | 缺 N3/fulltext 部分 meta（运行时补齐仍缺） |
| 10 | `N4/verify_asset_table.py` | 可跑 | 包内实测 rc=0（0.096s） |
| 11 | `ORG/recompute_orch_acceptance.py` | 输入未随包提供 | selftest rc=1（1 fail） |
| 12 | `P10/verify.py` | 需外部依赖（torch、sklearn） | 实跑 rc=1（ModuleNotFoundError） |
| 13 | `P11/verify.py` | 输入未随包提供 | 缺 ep3 frame_023.png 等帧（未随包） |
| 14 | `P5B/verify.py` | 需外部依赖（sklearn） | 实跑 rc=1（ModuleNotFoundError） |
| 15 | `P5C/verify.py` | 需外部依赖（sklearn） | 实跑 rc=1（ModuleNotFoundError） |
| 16 | `P6/verify.py` | 输入未随包提供 | n_failed=6：prereg sha256 与缺失 npz/分行读数（见 FAILURES.md §7） |
| 17 | `P7/verify.py` | 需外部依赖（sklearn） | 实跑 rc=1（ModuleNotFoundError） |
| 18 | `P8/verify.py` | 输入未随包提供 | 缺运行时输入（FileNotFoundError） |
| 19 | `P9/verify.py` | 需外部依赖（torch、sklearn） | 实跑 rc=1（ModuleNotFoundError） |
| 20 | `PAPER/recompute_paper_20261228.py` | 输入未随包提供 | DECISION 失败（ARITH P6/verification.json 等 1 项） |
| 21 | `PAPER/verify_paper.py` | 输入未随包提供 | paper 引用的 ./round9/... 路径与 <HOME>/llm-wiki-vault 节点缺失 |
| 22 | `PAPER/verify_paper_20261228.py` | 输入未随包提供 | paper 引用的 ./round9/... 路径与 <HOME>/llm-wiki-vault 节点缺失 |
| 23 | `PAPER_20261230/recompute_paper_new_draft_derived.py` | 输入未随包提供 | DECISION 失败（ARITH P6/verification.json 等 1 项） |
| 24 | `PAPER_20261230/venue_panel/verify_panel.py` | 输入未随包提供 | VENDORS_MD=[]（summary 与 md 厂商集合解析不一致） |
| 25 | `PAPER_20261230/verify_merge.py` | 可跑 | 包内实测 rc=0（0.063s） |
| 26 | `PAPER_20261230/verify_paper_new_draft_derived.py` | 输入未随包提供 | paper 引用的 ./round9/... 路径与 <HOME>/llm-wiki-vault 节点缺失 |
| 27 | `PAPER_RULES/patches/verify_declarations.py` | 输入未随包提供 | checks=98 failed=4（见 FAILURES.md §7） |
| 28 | `PAPER_RULES/patches/verify_p0_2.py` | 输入未随包提供 | C5 摘句在源文本中找不到（3 条） |
| 29 | `PAPER_RULES/patches/verify_p0_4.py` | 输入未随包提供 | P0_4_VERIFY_RC=1（P0-4_repro.md / round9_code.tar.gz 等未随包） |
| 30 | `PAPER_RULES/verify_corpus_structure.py` | 输入未随包提供 | 缺 refacts.json（未找到） |
| 31 | `PAPER_RULES/verify_rules.py` | 可跑 | 包内实测 rc=0（52.334s） |
| 32 | `R1/recompute.py` | 可跑 | 包内实测 rc=0（0.081s） |
| 33 | `R2/verify.py` | 可跑 | 包内实测 rc=0（0.089s） |
| 34 | `R3/verify.py` | 可跑 | 包内实测 rc=0（0.066s） |
| 35 | `R4/verify.py` | 输入未随包提供 | 缺运行时输入（FileNotFoundError） |
| 36 | `R5/verify.py` | 可跑 | 包内实测 rc=0（0.309s） |
| 37 | `R6/verify.py` | 输入未随包提供 | AssertionError：R5 summary action_metric.l2_mean 与脚本断言不一致 |
| 38 | `R7/verify.py` | 可跑 | 包内实测 rc=0（0.227s） |
| 39 | `R8/verify.py` | 可跑 | 包内实测 rc=0（0.296s） |
| 40 | `R9_2/verify.py` | 输入未随包提供 | VERIFY_RC=1：paired_metrics hashes/meta 与匿名化后输入不一致 |
| 41 | `R9_3/verify.py` | 输入未随包提供 | VERIFY_RC=1：hashes/meta 与匿名化后输入不一致 |
| 42 | `R9_4/verify.py` | 输入未随包提供 | VERIFY_RC=1：readings sha 校验与匿名化后输入不一致 |
| 43 | `R9_5/verify.py` | 输入未随包提供 | VERIFY_RC=1（输出已写 verification.json，个别检查未过） |
| 44 | `S1/verify_s1_numbers.py` | 输入未随包提供 | FAIL g1_gain 4.17pp：节点文本缺该字面量 |
| 45 | `S1_SEEDS/verify_pool.py` | 输入未随包提供 | 缺 checkpoints_meta / 证据文件（运行时补齐仍缺） |
| 46 | `T3/T3D/recompute/recompute_independent.py` | 输入未随包提供 | scipy 在现代版本遇到 NaN 时返回不同结果类型（缺 .statistic 属性） |
| 47 | `U1/recompute_u1.py` | 需 GPU + 需外部依赖（torch、torchvision、h5py、einops） | 实跑 rc=1（ModuleNotFoundError） |
| 48 | `V1/verify.py` | 可跑 | 包内实测 rc=0（14.366s） |
| 49 | `V2/verify.py` | 需外部依赖（PIL） | 实跑 rc=1（见 FAILURES.md §7） |
| 50 | `VIZ/verify.py` | 输入未随包提供 | 要求引用路径为绝对路径且存在（匿名化后为相对路径）；输入未随包提供 |
| 51 | `WRITEUP_20261228/recompute_writeup.py` | 输入未随包提供 | DECISION 不通过：91/93（2 项 token 不匹配） |
| 52 | `recompute_assets_index.py` | 输入未随包提供 | COVERAGE-MISSING：ASSETS_INDEX 覆盖集与包内不一致 |
| 53 | `verify_round9.py` | 输入未随包提供 | known-drift：资产索引/旧路径状态与包内不一致 |

| 54 | `R2/control/process_runner.py` | 可跑 | 支持模块（被 R2 控制脚本调用），非独立入口 |
| 55 | `R2/control/r2_solver.py` | 可跑 | 支持模块（被 R2 控制脚本调用），非独立入口 |
| 56 | `R2/control/trace_hooks.py` | 可跑 | 支持模块（numpy），非独立入口 |
| 57 | `R9_2/patched/evaluate.py` | 可跑 | 支持模块（评测端输入代码），非独立入口 |
| 58 | `R9_2/patched/jepa.py` | 需外部依赖（torch 等） | 支持模块（torch/einops） |
| 59 | `R9_3/patched/evaluate.py` | 可跑 | 支持模块（评测端输入代码），非独立入口 |
| 60 | `R9_3/patched/jepa.py` | 需外部依赖（torch 等） | 支持模块（torch/einops） |
| 61 | `R9_3/patched_v2/evaluate.py` | 可跑 | 支持模块（评测端输入代码），非独立入口 |
| 62 | `R9_3/patched_v2/jepa.py` | 需外部依赖（torch 等） | 支持模块（torch/einops） |
| 63 | `R9_3/patched_v2/policy.py` | 可跑 | 支持模块（数据类/逻辑），非独立入口 |
| 64 | `<HOME>/.hermes/scripts/orchestration_gate.py` | 可跑 | 支持模块（ORG 验收脚本调用），非独立入口 |
合计 **53** 个复算脚本：`可跑` 11 个、`需 GPU` 1 个、`需外部依赖` 6 个、`输入未随包提供` 35 个；另有 11 个支持模块（.py，非独立入口）在表末逐条列出。

## 6 匿名化

- 已清除：人名两类、家目录符号开头的绝对路径、GPU 型号写法、主机名、Windows 用户目录路径。
- 脚本与 JSON 里的绝对路径一律改成**相对包根**的路径；包外（上游 round）的路径改成 `upstream/…` 相对标记。
- 逐局 sidecar **只改标识字段**（`imported_sources` 的路径键、`dataset_file`、`output_file`、
  `trace_hooks`、主机名、设备名字符串）；**数值/布尔/null/数组长度/结构一律未动**。
  逐文件改写前后校验（除标识字段外逐字段相等）见 `evidence/sidecar_anonymize_check.json`（88/88 通过）。
- 已知残留：浮点数与十六进制位串里偶然出现的四位数字串，按**词边界口径**（前后不紧邻数字或小数点）扫描命中 0；
  朴素子串口径的旧读数保留在 `FAILURES.md` §5（数值一个都没改）。
- 8 个需第三方库的脚本**保持 `.py` 原名**，在 §5 分类表里标注为「需外部依赖」，不参与 P2 的 import 审计；
  此前一度改名为 `.py.txt` 的做法已撤销（AMENDMENT 2 · A2-2：改扩展名属规避量具，不予追认）。


### 6.1 2026-12-31 补入输入的匿名化（`evidence/inputs_anonymize_check.json`）

- 处理对象：盘点列出的 406 个输入（403 个可读文件 + 3 个指向 Windows `C:` 的断链，后者跳过并单列）
  及真跑暴露后补齐的运行时输入文件。
- 只改标识字段：家目录绝对路径、主机名（数字，词边界）、设备名、Windows 用户目录路径、人名；
  数值、布尔、null、数组长度与嵌套结构**一律未动**。
- 逐文件校验：**479 个文本/JSON 文件全部通过**（JSON 结构逐字段相等且等于 transform_tree(旧)；
  文本逐行 `新行 == anon_text(旧行)` 且纯数值 token 多重集不变）；**325 个二进制文件不适用**
  （权重/数组/图像/数据库，单独列出，sha256 记录在案）。失败 **0**。
- 匿名化后 sha256 发生变化属预期；依赖自哈希校验的脚本因此 rc≠0，已如实记入 `FAILURES.md` §7。

## 7 未随包提供 / 未跑通

一律列在 `FAILURES.md`（含 `verify_p0_4.py` 的 5 项 FAILED 原文、`verify_round9` 的 known-drift、
53 个脚本的包内 rc、2 卡读数文件缺件）。

## 8 输入补齐（2026-12-31）与第三方许可

- 依据 `evidence/repro_inputs_inventory.json`：53 个脚本共需 407 个唯一输入，其中 406 个需补
  （449.39 MiB，最大单文件 34.42 MiB）。实际处理：**403 个可读文件入包**（其中 355 个新拷、
  48 个与既有包内文件同相对路径，保留既有匿名版本），**3 个断链**指向
  `//?/C:/Users/<WINUSER>/...`（`P8/.../cache/{checkpoints,datasets}/...`）无法读取，跳过并
  记入 FAILURES。
- 真跑暴露的静态盘点未覆盖输入（动态拼接路径）按同一口径补入，逐文件记录在同名 check JSON；
  这些属补充输入，不改变「406」这个盘点口径数。
- 映射规则（与匿名化改写一致）：`round9/** -> 包根**`；上游 `round*/** -> upstream/**`；
  家目录前缀 `** -> <HOME>/**`（脚本字面量即为 `<HOME>/...`，按包内字面目录可解析）。
- **官方权重来源与许可**：`weights_epoch_1.pt`（12 份，34.42/34.31 MiB）与
  `J_multitask_bundle_epoch_1.pt` 等来自 Hugging Face `DavidSunok/SADL`
  （revision `d44b6a05eeebe8e6c3440f038cb549b058c8c156`），许可 **MIT**（仓库 `LICENSE`）；
  四任务数据集派生自 LeWM 基准（PushT/Cube/Reacher/TwoRoom，MIT）。权重原样入包（二进制不做
  文本匿名化），sha256 记入 `manifest.json`。
- 其余文本输入的历史来源：round9 工作树与上游 round2/round7/round8 的只读产物；本包仅改标识字段。
