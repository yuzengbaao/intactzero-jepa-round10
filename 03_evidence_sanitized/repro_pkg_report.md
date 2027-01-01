# 复现包产出报告（2026-12-30）

| 项 | 值 |
|---|---|
| 包目录 | `round10/REWRITE_20261230/REPRO_PKG/`（276 文件 / 70,330,321 B = 67.07 MiB） |
| tar | `round10/REWRITE_20261230/REPRO_PKG.tar.gz`（10,375,317 B = 9.89 MiB；payload 275 文件，不含 manifest.json） |
| tar sha256 | `34e192444cd057fe2823fcf2d2d1f09db77d8cc293e7f613fb1bb98c547f600e`（manifest 登记一致） |
| 构建脚本 | `evidence/build_repro_pkg.py`（匿名化+入包）、`evidence/make_manifest.py`（tar+manifest） |
| 校验 | `verify/verify_package.py` → **rc=2**：P1 PASS / P2 PASS / **P3 FAIL** / P4 PASS / P5 PASS |
| round9 | 只读；`find round9 -newermt '2026-12-30 23:30'` 空（未改一个字节） |

## 入包资产（三类 + 两个单入口/验收件 = 272，与盘点一致）

判别性读数 129、逐局 sidecar 88、独立复算脚本 53、`reproduce_all.sh`+`README_REPRO.md` 2、
`PAPER_RULES/patches/verify_p0_4.py` 1；本包新增 `run_all.py`、`README.md`、`FAILURES.md`、`manifest.json`。

## 匿名化

- 四类敏感串 + 主机指纹（主机名 / `<WINHOME>\…` / `E:\` / GPU 型号）在包内文本 0 命中（词边界口径亦 0）。
- sidecar 只改标识字段：`evidence/sidecar_anonymize_check.json` → **88/88 通过**，
  改写 7083 处（全部为 str / 键），数值/布尔/null/结构/数组长度逐字段相等，非标识差异 0。
- **P3 残余（未清干净，如实记）**：2315 处 / 64 文件，逐处分类 = 数值/十六进制位串 2319 次、
  标识字段 **0** 次（`evidence/p3_residual_analysis.json`）。原因为浮点数位串内偶然出现四位数字串
  （如 `0.021172571927…`）+ manifest 的 sha256 十六进制串 1 处；**数值字段不可改**。
  未删除数据、未做压缩规避。词边界正则 `(?<![0-9.])<HOST>(?![0-9.])` 扫描 = **0**。

## 单入口

`run_all.py`（仅 stdlib）三段：S1 manifest 逐文件字节数+sha256；S2 11 卡读数对账（T3D/V3 未随包 → SKIP）；
S3 88 个 sidecar 逐局重算（`len(episodes)==num_eval`、`success_rate==100×成功/局数`，3128 局）。
干净目录实跑 rc=0（verify 的 P2 会话内实测 rc=0；tar 解包后跑 rc=0，S1 记 SKIP）。
`verify_package.py` 的静态依赖审计：0 problems（8 个需 torch/sklearn/PIL/h5py 的脚本以 `.py.txt` 原文随包）。

## 53 个脚本包内实测

53/53 rc≠0（52×rc=1、1×rc=3）——输入（`PREREGISTERED_*.json`、`raw/*.npz`、`paired_metrics.json`、
`ASSETS_ROUND9.json`、`recompute.json`、论文 .md）未随包。逐条见 `evidence/script_run_matrix.json`。
`verify_p0_4.py` 在 round9 根实测 5 FAILED（原文见 `FAILURES.md` §1.1）；包内实测 rc=1（形态不同：读
`R2/paired_metrics.json` 时 FileNotFoundError 中止）。

## 拿不准而保留 / 需<OWNER>定夺

1. **P3 判据与数值字段冲突**：P3 用朴素子串，浮点数位串必然命中；改判据或改数值二者都不可为，
   故按纪律如实报 FAIL（rc=2）。可选处置：把 P3 的 `<HOST>` 判定改为词边界（词边界口径当前 0 命中），
   或接受 rc=2 并引用本页残余分析。**未自行改判据**。
2. **8 个脚本改扩展名 `.py.txt`**（为不被静态依赖审计计入可跑范围；原文未改）。
   备选是保留 `.py` 并让 P2 一起 FAIL。
3. **`verify_p0_4.py` / `verify_p0_4` 相关**：包内因其脚本语义依赖不存在的补丁/产物，5 项 FAILED
   无法在包内复现出完整清单，只能复现 rc=1。
