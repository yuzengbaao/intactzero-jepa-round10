# 包内误入内容剔除报告（2026-12-31）

## 1 结论

| 项 | 清理前 | 清理后 | 净减 |
|---|---|---|---|
| 文件数 | 4677 | 4010 | **−667** |
| 体积 | 1,160,983,155 B（1161.0 MB） | 1,044,634,616 B（1044.6 MB） | **−116,348,539 B（116.3 MB）** |

剔除内容全部来自 `evidence/bulk_add_subtrees.py` / `evidence/batch_add.py` 在 09:17–09:45
把 round9 整棵子树整目录拖进包的那批文件（`evidence/input_supplements_round2.json` 3742 条 +
89 条未登记文件）。**包内不存在** `.hermes` / `llm-wiki-vault` / `work` / 字面 `<HOME>/` 目录
（`find` 全包检索为 0），也**不存在** round9 整棵子树的根目录结构。

## 2 剔除判据（基于清单，非凭感觉）

删除一个文件须**同时**满足四条，任一不满足即保留：

1. **不在盘点清单内** —— 不在 `manifest.json` 登记的 861 个文件里（即不属于
   「判别性读数 129 + 88 sidecar + 53 复算脚本 + 406 盘点输入 + 包自带件」）。
2. **无任何脚本实际读它** —— 在包的干净副本里对 53 个脚本逐个 `strace -f` 实跑
   （`evidence/pkg_opened_files.json`），没有任何**定向**脚本成功 `open`/`stat` 过它。
   排除三个全树遍历脚本（`D3/verify_index.py`、`verify_round9.py`、
   `recompute_assets_index.py`）—— 它们枚举整棵树，不能当作「这是输入」的证据。
3. **不在计数断言目录内** —— `N3/fulltext`（`verify_corpus_structure.py` 断言
   `len(files)==70`）、`V2/frames`（`V2/verify.py` 断言 `disk_frames == n_frames_ref`）、
   `P7/raw` 与 `P7/remote_results`（`P7/verify.py` 用 `os.listdir` 建文件表）、`R3`
   （`R3/verify.py` 用 `rglob('*')` 建 integrity 清单）。
4. **不在当前 rc≠0 脚本的顶层目录内** —— 失败/超时脚本的 trace 不完整（没跑到后面），
   其目录下的文件无法证明「不是输入」。

## 3 剔除过程与一次回滚（如实记录）

- 第一遍按上述四条删了 **1850 个 / 150.6 MB**。
- 随即在干净副本里对受影响脚本复跑，发现 **2 处回归**：
  `P8/verify.py` rc 0→1（`FAIL artifact_exists:remote_control`）、
  `E2/verify.py` rc 0→1（`FAIL artifact_dir_exists:remote_control`）。
  根因：删空了某个目录里的全部文件，目录被回收，而脚本对该**目录存在性**有断言
  （`os.path.exists(ROOT/"remote_control")`），这类断言不 open 文件，strace 看不到。
- **回滚**：把「删除后不再存在的目录」里的 1183 个文件（34.3 MB）全部还原。
  还原清单 `evidence/_restore_plan.json`。还原后 `P8` / `E2` / `P11` / `P6` / `V2` 复跑均 rc=0。
- 最终净剔除 **667 个 / 116.3 MB**（清单 `evidence/pkg_cleanup_removed.json` 的
  `removed_files` 减去 `evidence/_final_cleanup.json` 的 `restored`）。

## 4 剔除内容分类（按顶层目录）

| 目录 | 文件数 | 体积 | 性质 |
|---|---|---|---|
| P8 | 130 | 57.02 MB | `P8/raw/hooks_*_arm*.npz` 未被读的臂位 hook 数组 |
| P6 | 18 | 42.01 MB | `p6_cube_p0/p1.npz` 分片、`remote_control/*.bat|py`、`*.log`、`*_meta.json` |
| E1 | 57 | 5.90 MB | `remote_results/runs/*/{evaluate.log,result.json,spec.json}`、`raw/*`、`remote_control/*` |
| P11 | 101 | 4.10 MB | `raw/**/frames/ep*/frame_*.png` 冗余帧、`process/*/curve_by_step.csv` |
| R9_0 | 11 | 2.34 MB | `probes/captures/*.json`、`source_readonly/*.py` |
| E2 | 25 | 1.91 MB | `remote_results/runs/*/{evaluate.log,result.json,spec.json}` |
| P10 | 32 | 0.88 MB | `raw/source/*.py`、`raw/task*.json`、`remote_control/*` |
| G2 | 25 | 0.60 MB | `remote_results/capture/*.npz`、`remote_control/*` |
| D2 | 18 | 0.44 MB | Windows 盘盘点产物（`INDEX_TREE.md`、`inventory_c.json` 等） |
| P9 | 15 | 0.26 MB | `raw/scratch_reads/*`、`remote_control/*`、`remote_results/*` |
| V2 | 32 | 0.20 MB | `raw/*/trace.json`、`audio/*`、`screenshots/*` |
| 其余 12 个目录 | 203 | 0.71 MB | `S1_SEEDS` 56、`R9_3` 27、`R9_2` 31、`R4` 31、`M2` 22、`P5C` 9、`P5B` 9、`R9_1` 3、`R9_5` 3、`R9_4` 4、`N3` 8 |

**统一性质**：都是 round9 的**过程/中间产物**（日志、探针、驱动脚本、分片 npz、帧图、
盘点报告），不是判别性读数、不是 88 个 sidecar、不是 53 个复算脚本、也不是脚本实际读取的输入。

## 5 保留的「超出 manifest」内容（1731 个 / 408.3 MB）—— 拿不准，一律保留

`manifest.json`（09:36 冻结）之后补入、但**被脚本实际读取**的输入，全部保留：

| 读取它的脚本 | rc | 打开文件数 |
|---|---|---|
| `V2/verify.py` | 0 | 993 |
| `P11/verify.py` | 0 | 383 |
| `N3/verify_n3.py` | 0 | 106 |
| `S1_SEEDS/verify_pool.py` | 0 | 81 |
| `PAPER_RULES/verify_corpus_structure.py` | 0 | 71 |
| `P8/verify.py` | 0 | 33 |
| `P5C/verify.py` | 0 | 30 |
| 其余 16 个脚本 | — | 34 |

其中 **1702 个（407.1 MB）被至少一个当前 rc=0 的脚本读取** —— 删掉会把已通过的脚本改回失败，
故保留。**29 个（1.2 MB）只被当前失败的脚本读取**，按判据 4 同样保留（失败脚本 trace 不完整）。

## 6 未剔除但需说明

- `PAPER_RULES/__pycache__/verify_rules.cpython-314.pyc`（1 个 .pyc 字节码）不在盘点清单内，
  但它位于 `PAPER_RULES` 顶层目录（当前 rc=1 脚本 `verify_declarations.py` 所在），按判据 4 保留。
- 包内**没有** `.hermes` / `llm-wiki-vault` / `work` / 字面 `<HOME>/` 目录 —— 任务点名的三类误入
  在本包中不存在（09:36 之前已被清零，manifest 里 15 条 `<HOME>/…` 登记项对应的实物已不在包内）。

## 7 证据文件

| 文件 | 内容 |
|---|---|
| `evidence/pkg_opened_files.json` | 53 脚本 strace 实跑的 opened / missing / dirs_listed 全量 |
| `evidence/pkg_cleanup_removed.json` | 第一遍删除清单 + 判据 + 分目录统计 |
| `evidence/_restore_plan.json` | 回滚还原清单（1183 个） |
| `evidence/_final_cleanup.json` | 最终净剔除清单（667 个 / 116,348,539 B） |
| `evidence/pkg_cleanup.py` | 执行脚本（判据写在 docstring） |
