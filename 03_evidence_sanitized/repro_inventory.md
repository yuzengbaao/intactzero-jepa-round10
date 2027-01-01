# 复现包资产只读盘点（round9）

- 根路径：`<HOME>/work/intactzero-full-20261225/round9`
- 生成：2026-12-30；**只读**（未修改/移动/删除 round9 任何文件，未打包）
- 机器可读版：`repro_inventory.json`；生成脚本：`build_repro_inventory.py`

## 0 结论速览

| 项 | 找到 | 文件数 | 字节 |
|---|---|---|---|
| 1 判别性读数（readings/verification/status/rc/聚合） | 是 | 129 | 1,516,923 B (1.45 MiB) |
| 2 逐局 sidecar（`*.txt.json`） | 是 | 88 | 67,969,814 B (64.82 MiB) |
| 3 独立复算脚本（verify*/recompute*.py） | 是 | 53 | 833,100 B (0.79 MiB) |
| 4 单入口（reproduce_all.sh + README_REPRO.md） | 是 | 2 | 23,887 B (0.02 MiB) |
| 5 verify_p0_4.py | 是 | 1 | 11,911 B (0.01 MiB) |

- **sidecar 真实个数 = 88**（与论文「88 个」一致），分布 85 个目录；合计 67,969,814 B (64.82 MiB)。
- 单入口共 **29 步**；其中 2 步为 `<HOST>-required`（U1_recompute / U1_posctl），1 步 `known-drift`（verify_round9）。
- `verify_p0_4.py` 实测 **rc=1，FAILED=5**。
- 打包预估（272 文件口径）：未压缩 **70,343,724 B (67.09 MiB)**；gzip 逐文件估计 **10,400,926 B (9.92 MiB)**；round9 全树 6,555,676,653 B (6251.98 MiB)（不含 242 GiB H5）。

## 1 判别性读数

路径：`<HOME>/work/intactzero-full-20261225/round9` 下按文件名收集（readings.json / verification*.json / run_status.json / evaluate.rc / READINGS_ROUND9.json / VERIFY_ROUND9.json）。合计 **129 文件 / 1,516,923 B (1.45 MiB)**。

| 文件名 | 个数 | 字节 |
|---|---|---|
| `READINGS_ROUND9.json` | 1 | 26,790 |
| `VERIFY_ROUND9.json` | 1 | 553 |
| `evaluate.rc` | 54 | 162 |
| `readings.json` | 13 | 1,156,304 |
| `run_status.json` | 35 | 16,792 |
| `verification.json` | 24 | 309,545 |
| `verification_v1b.json` | 1 | 6,777 |

各卡 `n_checks` / failed / verify_rc（读自已落盘 verification.json，**未重跑**）：

| 文件 | n_checks | failed | verify_rc |
|---|---|---|---|
| `E1/verification.json` | 185 | 0 | 0 |
| `E2/verification.json` | 87 | 0 | None |
| `G2/verification.json` | 355 | [] | 0 |
| `M2/verification.json` | 188 | 0 | None |
| `P10/verification.json` | 1293 | 0 | 0 |
| `P7/verification.json` | 190 | None | None |
| `P9/verification.json` | 1140 | 0 | 0 |
| `R9_2/verification.json` | 140 | 0 | 0 |
| `R9_3/verification.json` | 87 | 0 | 0 |
| `R9_4/verification.json` | 34 | [] | 0 |
| `V1/verification_v1b.json` | 47 | 0 | None |
| `V2/verification.json` | 241 | 0 | 0 |

> 论文称 R9-2 140 / R9-3 87 / R9-4 34 / V1b 47 均 rc=0 —— 以上四个 n_checks 与 failed=0 均对上；rc 字段在源件里为 `verify_rc`（见上表）。本轮只读，未重跑这些 verify 脚本。

## 2 逐局 sidecar

- 模式：`*.txt.json`；**88 个 / 67,969,814 B (64.82 MiB)**（论文承诺 88 个）
- 其中官方 `evaluation.txt.json` 84 个，另 4 个为 `*_evaluation.txt.json`（cube / pusht / reacher / tworoom）
- 目录分布（按目录计数）：

  - `P5B/remote_results`：4 个 / 4,274,991 B
  - `E1/remote_results/runs/cube_armA_use_predictor/result_seed0`：1 个 / 1,109,292 B
  - `E1/remote_results/runs/cube_armB_discard_predictor/result_seed0`：1 个 / 1,628,722 B
  - `E1/remote_results/runs/pusht_armA_use_predictor/result_seed0`：1 个 / 1,981,273 B
  - `E1/remote_results/runs/pusht_armB_discard_predictor/result_seed0`：1 个 / 1,980,977 B
  - `E1/remote_results/runs/reacher_armA_use_predictor/result_seed0`：1 个 / 1,095,497 B
  - `E1/remote_results/runs/reacher_armB_discard_predictor/result_seed0`：1 个 / 1,095,542 B
  - `E1/remote_results/runs/tworoom_armA_use_predictor/result_seed0`：1 个 / 87,908 B
  - `E1/remote_results/runs/tworoom_armB_discard_predictor/result_seed0`：1 个 / 87,877 B
  - `E2/remote_results/runs/armA_use_predictor/result_seed0`：1 个 / 1,095,699 B
  - `E2/remote_results/runs/armB_discard_predictor/result_seed0`：1 个 / 1,095,507 B
  - `E2/remote_results/runs/official_ref/result_seed0`：1 个 / 1,094,908 B
  - 其余 73 个目录各 1 个（完整清单见 JSON `sidecar_dirs`）

## 3 独立复算脚本

`<HOME>/work/intactzero-full-20261225/round9` 下 `verify*.py` + `recompute*.py`：**53 文件 / 833,100 B (0.79 MiB)**（`verify.py` 26 个，其余为各方向 verify/recompute 变体）。

| 文件名 | 个数 | 字节 |
|---|---|---|
| `recompute.py` | 1 | 14,107 |
| `recompute_assets_index.py` | 1 | 5,371 |
| `recompute_independent.py` | 1 | 12,938 |
| `recompute_orch_acceptance.py` | 1 | 4,310 |
| `recompute_paper_20261228.py` | 1 | 9,893 |
| `recompute_paper_new_draft_derived.py` | 1 | 9,928 |
| `recompute_u1.py` | 1 | 25,829 |
| `recompute_writeup.py` | 1 | 21,251 |
| `verify.py` | 26 | 505,409 |
| `verify_asset_table.py` | 1 | 2,180 |
| `verify_corpus_structure.py` | 1 | 4,654 |
| `verify_declarations.py` | 1 | 15,157 |
| `verify_f1.py` | 1 | 12,933 |
| `verify_index.py` | 1 | 1,532 |
| `verify_merge.py` | 1 | 4,310 |
| `verify_n1.py` | 1 | 13,196 |
| `verify_n3.py` | 1 | 8,443 |
| `verify_p0_2.py` | 1 | 13,547 |
| `verify_p0_4.py` | 1 | 11,911 |
| `verify_panel.py` | 1 | 3,644 |
| `verify_paper.py` | 1 | 25,515 |
| `verify_paper_20261228.py` | 1 | 25,524 |
| `verify_paper_new_draft_derived.py` | 1 | 25,588 |
| `verify_pool.py` | 1 | 10,488 |
| `verify_probe.py` | 1 | 4,993 |
| `verify_round9.py` | 1 | 29,941 |
| `verify_rules.py` | 1 | 6,317 |
| `verify_s1_numbers.py` | 1 | 4,191 |

## 4 单入口脚本

- `<HOME>/work/intactzero-full-20261225/round9/reproduce_all.sh`（10,106 B）+ `README_REPRO.md`（13,781 B）
- 共 **29 步**；`--smoke` 只跑前 2 步（R1_recompute、R2_verify）
- 已落盘 smoke 记录 `PAPER_RULES/patches/P0-4_run/summary.tsv`：R1_recompute PASS、R2_verify PASS（2026-12-30 21:14）

| # | step | 行号 | tag | 需 GPU/<HOST> 主机 |
|---|---|---|---|---|
| 1 | R1_recompute | 135 | core | 否 |
| 2 | R2_verify | 138 | core | 否 |
| 3 | R4_verify | 140 | core | 否 |
| 4 | R5_verify | 142 | core | 否 |
| 5 | R6_verify | 144 | core | 否 |
| 6 | R7_verify | 146 | core | 否 |
| 7 | R8_verify | 148 | core | 否 |
| 8 | R9_2_verify | 152 | core | 否 |
| 9 | R9_3_verify | 154 | core | 否 |
| 10 | R9_4_verify | 156 | core | 否 |
| 11 | V1_verify | 162 | core | 否 |
| 12 | P6_verify | 166 | core | 否 |
| 13 | P9_verify | 168 | core | 否 |
| 14 | P10_verify | 170 | core | 否 |
| 15 | E1_verify | 172 | core | 否 |
| 16 | G2_verify | 174 | core | 否 |
| 17 | E2_verify | 176 | core | 否 |
| 18 | M2_verify | 178 | core | 否 |
| 19 | P5B_verify | 182 | core | 否 |
| 20 | P5C_verify | 184 | core | 否 |
| 21 | P7_verify | 186 | core | 否 |
| 22 | P8_verify | 188 | core | 否 |
| 23 | P11_verify | 190 | core | 否 |
| 24 | U1_recompute | 195 | <HOST>-required | 是 |
| 25 | U1_posctl | 198 | <HOST>-required | 是 |
| 26 | T3D_recompute | 201 | core | 否 |
| 27 | PAPER_verify_old | 205 | core | 否 |
| 28 | PAPER_recompute_20261228 | 207 | core | 否 |
| 29 | verify_round9 | 212 | known-drift | 否 |

需 <HOST> / Windows 的步骤：**U1_recompute、U1_posctl**（`<HOST>-required`，脚本硬编码 `<WINHOME>\...`，Linux 自动 skip）；其余步骤只读已落盘 JSON/sidecar，不需 GPU。V1_verify 需 `env -u PYTHONPATH`。

## 5 verify_p0_4 实测（5 项 FAILED）

命令：`/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/PAPER_RULES/patches/verify_p0_4.py` → **rc=1**，`P0_4_VERIFY_CHECKS=50 FAILED=5`。

| # | FAILED 项（原文） |
|---|---|
| 1 | `FAIL P10 Task D 15/16 probe_cannot_resolve | n=0/0` |
| 2 | `FAIL artifact exists: patch P0-4_repro.md | <HOME>/work/intactzero-full-20261225/round9/PAPER_RULES/patches/P0-4_repro.md` |
| 3 | `FAIL artifact exists: round9_code.tar.gz | <HOME>/work/intactzero-full-20261225/round9/round9_code.tar.gz` |
| 4 | `FAIL artifact exists: round9_code.sha256 | <HOME>/work/intactzero-full-20261225/round9/round9_code.sha256` |
| 5 | `FAIL README referenced source paths exist | missing=['P5B/P5C/P7/P8/P11', 'P6/P9/P10/E1/G2/E2/M2', 'P9/P10', 'R1_recompute/recompute.json', 'R2/R4/R5/R6/R7/R8', 'R9_2/3/4', 'V1/V1']` |

1 项为读数门槛（P10 Task D 15/16，n=0/0）；3 项为打包产物尚未生成（P0-4_repro.md / round9_code.tar.gz / round9_code.sha256）；1 项为 README 引用的源路径字符串检查（missing 7 个前缀）。

## 6 匿名化命中（4 个指定词 + 主机指纹）

扫描面：上述 C1–C5 全部 **272 文件**（UTF-8 文本；二进制跳过 0 个）。

| 关键词 | 命中文件数 | 命中次数 | 示例（文件:行） |
|---|---|---|---|
| `<OWNER>` | 1 | 1 | `ORG/recompute_orch_acceptance.py:57` |
| `<OWNER>` | 0 | 0 | — |
| `<HOME>/` | 37 | 415 | `READINGS_ROUND9.json:89` |
| `<HOST>` | 95 | 112 | `README_REPRO.md:36` |

补充主机指纹（不在指定 4 词内，但匿名包同样敏感）：

| 指纹 | 命中文件数 | 命中次数 | 示例（文件:行） |
|---|---|---|---|
| `<DEVICE>` | 90 | 90 | `E1/remote_results/runs/cube_armA_use_predictor/result_seed0/evaluation.txt.json:39133` |
| `<WINHOME>` | 133 | 7058 | `E1/remote_results/runs/cube_armA_use_predictor/result_seed0/evaluation.txt.json:17` |
| `E:\\` | 38 | 148 | `ENV1/readings.json:157` |
| `<WINUSER>` | 137 | 7077 | `E1/remote_results/runs/cube_armA_use_predictor/result_seed0/evaluation.txt.json:17` |

按类别（命中文件数）：

| 类别 | <OWNER> | <OWNER> | <HOME>/ | <HOST> | <DEVICE> | <WINHOME> | E:\ | <WINUSER> |
|---|---|---|---|---|---|---|---|---|
| C1_readings_discriminative | 0 | 0 | 14 | 2 | 1 | 43 | 3 | 43 |
| C2_episode_sidecars_txt_json | 0 | 0 | 0 | 88 | 88 | 88 | 33 | 88 |
| C3_verify_recompute_scripts | 1 | 0 | 21 | 3 | 0 | 2 | 2 | 5 |
| C4_single_entry | 0 | 0 | 2 | 2 | 1 | 0 | 0 | 1 |
| C5_verify_p0_4 | 0 | 0 | 1 | 1 | 0 | 0 | 0 | 0 |

说明：
- `<HOST>` 用词边界正则统计（`(?<![0-9.])<HOST>(?![0-9.])`），排除了 sidecar 浮点数里的数字串噪声；若按裸子串统计为 101 文件 / 2430 次（见 JSON `leak_scan`）。
- `<OWNER>` 唯一命中在 `ORG/recompute_orch_acceptance.py` 的校验关键词列表字面量（1 处），属人名泄露。
- `<OWNER>` 0 命中。
- sidecar 的 `hostname` 字段为 `<DEVICE>`（90 个文件），并含 `<WINHOME>\\...` 与 `E:\\...` 路径、`gpu_name: NVIDIA GeForce RTX <HOST>` —— **这是匿名化主要缺口**（88 个 sidecar 全部命中 <WINHOME> / <WINUSER> / <HOST> / 主机名）。
- 脚本与读数中的 `<HOME>/...` 绝对路径同为匿名化需处理项（37 文件 / 415 次）。

## 7 打包体积预估

- 口径：C1+C2+C3+C4+C5 去重后 **272 文件**
- 未压缩：**70,343,724 B (67.09 MiB)**
- gzip(level 6) 逐文件估计：**10,400,926 B (9.92 MiB)**（未生成 tar，仅估算）
- round9 全树：6,555,676,653 B (6251.98 MiB)（其中 R4 3.5G / R8 779M 等大数据与权重不入包；242.07 GiB H5 未下载亦不入包）
- 包内不含：H5 数据集、checkpoint 权重（`.pt`）、视频/帧 PNG、npz 大件、`ASSETS_ROUND9.json`（4.2 MB 索引）等非承诺项。

## 8 未找到项

| 预期产物 | 状态 | 已检索面 |
|---|---|---|
| `round9/PAPER_RULES/patches/P0-4_repro.md` | **未找到** | round9 顶层 ls、PAPER_RULES/patches/ ls、find round9 -name 'round9_code*' |
| `round9/round9_code.tar.gz` | **未找到** | round9 顶层 ls、PAPER_RULES/patches/ ls、find round9 -name 'round9_code*' |
| `round9/round9_code.sha256` | **未找到** | round9 顶层 ls、PAPER_RULES/patches/ ls、find round9 -name 'round9_code*' |

（这三件是 verify_p0_4 5 项 FAILED 中的 3 项，属「尚未生成的打包产物」，不是历史资产丢失。）

边界：round9 内有 50 条断链符号链接（示例见 JSON `round9_broken_symlinks`，如 P8 的 result_seed0/cache/checkpoints/model/action_stats.json）；打包时需注意不跟随断链。

## 9 复算本盘点

```bash
cd <WORK>/REWRITE_20261230/evidence
/usr/bin/python3.10 build_repro_inventory.py
/usr/bin/python3.10 build_repro_inventory_md.py
```

预检门：`preflight_gate.py --task ... --track B` 已通过（2026-12-30 23:31，台账 `<HOME>/.hermes/state/preflight_gate/runs.jsonl`）。

