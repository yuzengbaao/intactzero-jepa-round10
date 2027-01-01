# 复算脚本输入盘点（只读）— round10/REWRITE_20261230

范围：`REPRO_PKG` 内 53 个 `verify*` / `recompute*` 脚本。只读静态解析，未改动 round9 / REPRO_PKG，未打包。

产物：`evidence/repro_inputs_inventory.json`（逐脚本明细）+ 本文件。生成器：`evidence/build_repro_inputs_inventory.py`。

## 1. 结论数字

| 指标 | 值 |
|---|---|
| 脚本数 | 53 |
| 去重后输入文件数 | 407 |
| 输入总字节 | 471238074 B = 449.41 MiB |
| 其中已在包内 | 1 |
| 需补进包 | 406 文件 / 449.39 MiB |
| 单文件 < 50 MiB 且总量 < 500 MiB（可直接进包） | 407 文件 / 471238074 B |
| 50–500 MiB（需评估） | 0 |
| > 500 MiB（不可进包） | 0 |
| 含敏感串文件数（分词判据） | 168 |
| 含敏感串文件数（纯子串判据） | 190 |
| 分类：可跑 | 38 |
| 分类：需GPU | 0 |
| 分类：需外部资产 | 15 |
| 补齐后包体（现 276 文件 / 67.07 MiB + 待补 449.39 MiB） | ≈ 516.5 MiB |

分档判据（卡面）：单文件 < 50 MiB 且总量 < 500 MiB = 可直接进包；50–500 MiB = 需评估；> 500 MiB 或属 242 GiB 级数据集与权重 = 不可进包。
实测：最大单文件 34.42 MiB；总量 449.41 MiB（< 500），全部落在“可直接进包”档。

## 2. 解析方法（可复算）

1. 对每个脚本做 AST 扫描：取 `import` 名、全部字符串常量中像路径的那些；再用正则抽取源码里的 `A / 'x' / 'y'` 路径链。
2. 按候选逐个解析：依次试 `round9/<脚本所属目录>` → `round9/` → `round10/REWRITE_20261230/` → workdir → `REPRO_PKG`（精确）；未命中再试后缀匹配、`%s/%d` 模板 glob、后缀正则。
3. 脚本里写入的文件（`write_text` / `json.dump` / `open(...,'w')` / `savez` 邻近字面量）记为 output，不计入输入。
4. 三个非字面量脚本手工补：`T3/T3D/recompute/recompute_independent.py`（argv）、`U1/recompute_u1.py`（Windows 常量 BUNDLE/H5）、`D2/raw/verify_probe.py`（Windows 盘符扫描）。`VIZ/verify.py` 的 `P` 字典按 `ROOT='upstream'`（指含 round9/round2/round7 的目录）逐项展开。

已知局限：纯静态解析，模板路径（`%s`）按 round9 现存文件枚举展开；若脚本在运行期另有分支路径，可能未覆盖。

## 3. 53 个脚本一览

| 脚本 | 输入数 | 未找到 | 分类 | 额外依赖 |
|---|---:|---:|---|---|
| `D2/raw/verify_probe.py` | 0 | 2 | 需外部资产 | — |
| `D3/verify_index.py` | 1 | 0 | 可跑 | — |
| `E1/verify.py` | 12 | 0 | 可跑 | — |
| `E2/verify.py` | 15 | 0 | 可跑 | — |
| `F1/verify_f1.py` | 8 | 0 | 可跑 | — |
| `G2/verify.py` | 14 | 0 | 可跑 | — |
| `M2/verify.py` | 8 | 0 | 可跑 | — |
| `N1/verify_n1.py` | 8 | 2 | 需外部资产 | — |
| `N3/verify_n3.py` | 4 | 0 | 可跑 | — |
| `N4/verify_asset_table.py` | 4 | 0 | 可跑 | — |
| `ORG/recompute_orch_acceptance.py` | 4 | 0 | 可跑 | — |
| `P10/verify.py` | 4 | 0 | 需外部资产 | sklearn,torch |
| `P11/verify.py` | 22 | 0 | 可跑 | — |
| `P5B/verify.py` | 5 | 0 | 需外部资产 | sklearn |
| `P5C/verify.py` | 8 | 0 | 需外部资产 | sklearn |
| `P6/verify.py` | 2 | 0 | 可跑 | — |
| `P7/verify.py` | 6 | 0 | 需外部资产 | sklearn |
| `P8/verify.py` | 10 | 0 | 可跑 | — |
| `P9/verify.py` | 3 | 0 | 需外部资产 | sklearn,torch |
| `PAPER/recompute_paper_20261228.py` | 31 | 0 | 可跑 | — |
| `PAPER/verify_paper.py` | 34 | 0 | 可跑 | — |
| `PAPER/verify_paper_20261228.py` | 34 | 0 | 可跑 | — |
| `PAPER_20261230/recompute_paper_new_draft_derived.py` | 31 | 0 | 可跑 | — |
| `PAPER_20261230/venue_panel/verify_panel.py` | 4 | 0 | 可跑 | — |
| `PAPER_20261230/verify_merge.py` | 3 | 0 | 可跑 | — |
| `PAPER_20261230/verify_paper_new_draft_derived.py` | 34 | 0 | 可跑 | — |
| `PAPER_RULES/patches/verify_declarations.py` | 14 | 3 | 需外部资产 | — |
| `PAPER_RULES/patches/verify_p0_2.py` | 5 | 0 | 可跑 | — |
| `PAPER_RULES/patches/verify_p0_4.py` | 17 | 1 | 需外部资产 | — |
| `PAPER_RULES/verify_corpus_structure.py` | 3 | 1 | 需外部资产 | — |
| `PAPER_RULES/verify_rules.py` | 1 | 22 | 需外部资产 | — |
| `R1/recompute.py` | 2 | 0 | 可跑 | — |
| `R2/verify.py` | 6 | 0 | 可跑 | — |
| `R3/verify.py` | 12 | 1 | 需外部资产 | — |
| `R4/verify.py` | 9 | 0 | 可跑 | — |
| `R5/verify.py` | 19 | 0 | 可跑 | — |
| `R6/verify.py` | 12 | 0 | 可跑 | — |
| `R7/verify.py` | 16 | 0 | 可跑 | — |
| `R8/verify.py` | 13 | 0 | 可跑 | — |
| `R9_2/verify.py` | 9 | 0 | 可跑 | — |
| `R9_3/verify.py` | 16 | 0 | 可跑 | — |
| `R9_4/verify.py` | 3 | 0 | 可跑 | — |
| `R9_5/verify.py` | 1 | 0 | 可跑 | — |
| `S1/verify_s1_numbers.py` | 9 | 0 | 可跑 | — |
| `S1_SEEDS/verify_pool.py` | 7 | 0 | 可跑 | — |
| `T3/T3D/recompute/recompute_independent.py` | 2 | 0 | 可跑 | — |
| `U1/recompute_u1.py` | 1 | 1 | 需外部资产 | einops,h5py,hdf5plugin,torch,torchvision |
| `V1/verify.py` | 13 | 0 | 需外部资产 | PIL |
| `V2/verify.py` | 38 | 0 | 需外部资产 | PIL |
| `VIZ/verify.py` | 50 | 0 | 可跑 | — |
| `WRITEUP_20261228/recompute_writeup.py` | 19 | 0 | 可跑 | — |
| `recompute_assets_index.py` | 7 | 0 | 可跑 | — |
| `verify_round9.py` | 16 | 0 | 可跑 | — |

## 4. 未找到的输入（逐条 + 已检索的面）

### D2/raw/verify_probe.py
- `C:\wsl / <WINHOME>\user\SADL_goal_intervention / <WINHOME>\user\.cache / <WINHOME>\user\Miniconda3\pkgs / <WINHOME>\user\AppData\Local\Temp / <WINHOME>\user\izework\intact310 / <WINHOME>\user\SADL_repro\hf / C:\Program Files (VERIFY 列表)` — **未找到**；已检索：本机为 Linux，无 C: 盘；workdir 内不存在上述 Windows 目录
- `<WINHOME>\user\Downloads\myvu .apk, MYVU.apk (HASH_PAIRS)` — **未找到**；已检索：本机为 Linux，无 C: 盘；workdir 内不存在上述 Windows 目录

### N1/verify_n1.py
- `arxiv_all.json` — **未找到**；已检索：casedir(round9/N1)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `txt_%s.txt` — **未找到**；已检索：casedir.glob；round9.glob；round9 后缀匹配

### PAPER_RULES/patches/verify_declarations.py
- `datasets/LeWM-MIT-LICENSE.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `datasets/cube_single_expert.h5` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `datasets/reacher.h5` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配

### PAPER_RULES/patches/verify_p0_4.py
- `PAPER_RULES/P0-4_repro.md` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配

### PAPER_RULES/verify_corpus_structure.py
- `refacts.json` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配

### PAPER_RULES/verify_rules.py
- `arxiv_1803.09010.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `arxiv_1810.03993.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `asa.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `fair.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `iclr_ag.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `icmje_coi.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `icmje_ethics.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `icmje_overlap.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `icmje_prep.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `icmje_rec.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `mensh.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `n_ethicsguidelines.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `n_maintrackhandbook.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `neurips_checklist.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `pineau.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `prisma.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `reforms.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `sollaci.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `wcag.txt` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `www.nature.com-5d5ce8d7ae.md` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `www.nature.com-ab1187f7b9.md` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配
- `www.nature.com-c7e65eb283.md` — **未找到**；已检索：casedir(round9/PAPER_RULES)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配

### R3/verify.py
- `download_status.json` — **未找到**；已检索：casedir(round9/R3)；round9 根；round10/REWRITE_20261230；workdir；REPRO_PKG；round9 后缀匹配；workdir/round9 后缀匹配

### U1/recompute_u1.py
- `H5 = <WINHOME>\user\SADL_repro\hf\datasets\tworoom.h5` — **未找到**；已检索：<HOME> (maxdepth 6, 名字匹配 tworoom.h5)；<HOME>/work (maxdepth 7, *.h5)

## 5. 敏感串命中

判据：`<OWNER>` / `<OWNER>` / `<HOME>/` / `<HOST>`（分词，排除浮点子串）/ `<DEVICE>` / `<WINHOME>`。

按模式的文件数：
- `<OWNER>`：20
- `<OWNER>`：0
- `<HOME>/`：121
- `<HOST>`：92
- `<DEVICE>`：19
- `<WINHOME>`：37

命中最多的 15 个输入文件：

| 文件 | 命中 |
|---|---|
| `round9/ASSETS_ROUND9.json` | <HOME>/×22599 |
| `<HOME>/team_kanban/kanban/boards/team-jepa-20261226/kanban.db` | <OWNER>×88, <HOME>/×1048, <HOST>×138, <WINHOME>×48 |
| `<HOME>/.hermes/state/deviations.jsonl` | <OWNER>×171, <HOME>/×141, <HOST>×5 |
| `round9/ASSETS_INDEX.md` | <OWNER>×7, <HOME>/×202, <HOST>×18 |
| `<HOME>/work/intactzero-full-20261225/round7/ASSETS_ROUND8.json` | <HOME>/×152 |
| `round9/PAPER_20261230/PAPER_JEPA_ROUND9_20261230.md` | <OWNER>×2, <HOME>/×113, <HOST>×14, <DEVICE>×1, <WINHOME>×2 |
| `round9/VIZ/data.json` | <OWNER>×6, <HOME>/×113, <HOST>×2 |
| `round9/PAPER/PAPER_JEPA_ROUND9_20261228.md` | <OWNER>×2, <HOME>/×108, <HOST>×6 |
| `round9/R8/remote_results/R8_runs/paired_seed0_bypass_n50/result_seed0/evaluation.log` | <WINHOME>×109 |
| `round9/D3/INDEX.json` | <OWNER>×1, <HOME>/×106, <HOST>×1 |
| `round9/WRITEUP_20261228/WRITEUP.md` | <HOME>/×81, <HOST>×3 |
| `round9/R9_1/R9_1_readings.json` | <HOME>/×83 |
| `round9/WRITEUP_20261228/PAPER_TODO.md` | <HOME>/×69 |
| `round9/PAPER/PAPER_JEPA_ROUND9_20261227.md` | <OWNER>×2, <HOME>/×63, <HOST>×2 |
| `round9/S1_SEEDS/seed_pool.json` | <OWNER>×1, <HOME>/×55, <HOST>×3 |

完整清单见 JSON 的 `sensitive_hits`（分词判据）与 `sensitive_hits_substring`（子串判据）。

## 6. 可跑性分类依据（只取脚本实际 import 与文件读取）

- **可跑**：import 仅 stdlib + numpy/scipy，且所有输入均在本机可定位（补齐进包即可）。
- **需GPU**：import torch 且硬性 CUDA（无 cpu 回退）。实测 0 个。`U1/recompute_u1.py` 有 `torch.cuda.is_available()` 回退，故归“需外部资产”而非“需GPU”。
- **需外部资产**：有 stdlib+numpy/scipy 之外的依赖（torch / sklearn / PIL / h5py / einops / torchvision），或输入在本机找不到（数据集、权重、`.hermes` 运行态、Windows 盘）。

- `D2/raw/verify_probe.py` — 需外部资产：输入未在本机找到: 2 项
- `N1/verify_n1.py` — 需外部资产：输入未在本机找到: 2 项
- `P10/verify.py` — 需外部资产：额外依赖: sklearn,torch
- `P5B/verify.py` — 需外部资产：额外依赖: sklearn
- `P5C/verify.py` — 需外部资产：额外依赖: sklearn
- `P7/verify.py` — 需外部资产：额外依赖: sklearn
- `P9/verify.py` — 需外部资产：额外依赖: sklearn,torch
- `PAPER_RULES/patches/verify_declarations.py` — 需外部资产：输入未在本机找到: 3 项
- `PAPER_RULES/patches/verify_p0_4.py` — 需外部资产：输入未在本机找到: 1 项
- `PAPER_RULES/verify_corpus_structure.py` — 需外部资产：输入未在本机找到: 1 项
- `PAPER_RULES/verify_rules.py` — 需外部资产：输入未在本机找到: 22 项
- `R3/verify.py` — 需外部资产：输入未在本机找到: 1 项
- `U1/recompute_u1.py` — 需外部资产：额外依赖: einops,h5py,hdf5plugin,torch,torchvision
- `V1/verify.py` — 需外部资产：额外依赖: PIL
- `V2/verify.py` — 需外部资产：额外依赖: PIL

## 7. 逐脚本输入明细

### D2/raw/verify_probe.py
- 分类：需外部资产（输入未在本机找到: 2 项）
- import：hashlib, json, os, time
- 输入：无（脚本无文件读取）
- 未找到：`C:\wsl / <WINHOME>\user\SADL_goal_intervention / <WINHOME>\user\.cache / <WINHOME>\user\Miniconda3\pkgs / <WINHOME>\user\AppData\Local\Temp / <WINHOME>\user\izework\intact310 / <WINHOME>\user\SADL_repro\hf / C:\Program Files (VERIFY 列表)`、`<WINHOME>\user\Downloads\myvu .apk, MYVU.apk (HASH_PAIRS)`
- 写出（不计输入）：`verify_probe.json`

### D3/verify_index.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：json, os, subprocess, time
- 输入：
  - `round9/D3/INDEX.json` — 34310 B — casedir/exact
- 写出（不计输入）：`INDEX_VERIFY.json`

### E1/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：hashlib, json, math, numpy, os, scipy, sys
- 输入：
  - `round9/E1/AMENDMENTS_E1.json` — 3901 B — casedir/exact
  - `round9/E1/PREREGISTERED_E1.json` — 14241 B — casedir/exact
  - `round9/E1/REPORT.md` — 17059 B — casedir/exact (2 alts)
  - `round9/E1/remote_results/runs/pusht_armA_use_predictor/result_seed0/evaluation.txt.json` — 1981273 B — casedir/suffix (6 alts)
  - `round9/E1/readings.json` — 127360 B — casedir/exact
  - `round9/E1/remote_results/repo_sha256_after.json` — 568 B — casedir/suffix
  - `round9/E1/remote_results/repo_sha256_before.json` — 568 B — casedir/suffix
  - `round9/E1/remote_results/rollouts/e1_rollouts_cube_armA_use_predictor.npz` — 137877 B — casedir/template (8 alts)
  - `round9/E1/remote_results/runs/cube_armA_use_predictor/hooks.meta.json` — 1459 B — casedir/template (8 alts)
  - `round9/E1/remote_results/runs/cube_armA_use_predictor/hooks.npz` — 1604727 B — casedir/template (8 alts)
  - `round9/E1/remote_results/runs/cube_armA_use_predictor/trace.json` — 234895 B — casedir/template (8 alts)
  - `round9/E1/remote_results/runs/tworoom_armA_use_predictor/hooks.meta.json` — 1488 B — casedir/suffix
- 写出（不计输入）：`verification.json`

### E2/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：hashlib, json, math, numpy, os, scipy, sys, time
- 输入：
  - `round9/E2/AMENDMENTS_E2.json` — 4461 B — casedir/exact
  - `round9/E2/PREREGISTERED_E2.json` — 14406 B — casedir/exact
  - `round9/E2/REPORT.md` — 16849 B — casedir/exact (2 alts)
  - `round9/E2/raw/checkpoint/action_stats.json` — 149 B — casedir/suffix
  - `round9/E2/raw/audit_checkpoint.json` — 2212 B — casedir/suffix
  - `round9/E2/raw/checkpoint/config.yaml` — 1238 B — casedir/suffix
  - `round9/E2/remote_results/runs/armA_use_predictor/result_seed0/evaluation.txt.json` — 1095699 B — casedir/suffix (3 alts)
  - `round9/E2/remote_results/runs/armA_use_predictor/hooks.npz` — 2509653 B — casedir/suffix (2 alts)
  - `round9/E2/readings.json` — 33183 B — casedir/exact
  - `round9/E2/remote_results/repo_sha256_after.json` — 568 B — casedir/suffix
  - `round9/E2/remote_results/repo_sha256_before.json` — 568 B — casedir/suffix
  - `round9/E2/remote_results/runs/armA_use_predictor/hooks.meta.json` — 1609 B — casedir/suffix
  - `round9/E2/remote_results/runs/armA_use_predictor/trace.json` — 124844 B — casedir/suffix (2 alts)
  - `round9/E2/raw/checkpoint/training_config.json` — 1061 B — casedir/suffix
  - `round9/E2/raw/checkpoint/weights_epoch_1.pt` — 35973811 B — casedir/suffix
- 写出（不计输入）：`verification.json`

### F1/verify_f1.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：argparse, hashlib, json, os, re, subprocess, sys
- 输入：
  - `round9/F1/CANDIDATES.md` — 23207 B — casedir/exact
  - `round9/F1/COMPARISON_FORMAL.md` — 17546 B — casedir/exact
  - `round9/F1/F1_REPORT.md` — 8773 B — casedir/exact
  - `round9/HANDOFF_20261227_round9_close.md` — 23198 B — round9/exact
  - `round9/F1/OUR_LEAN_INVENTORY.md` — 13299 B — casedir/exact
  - `round9/PREREGISTERED.json` — 3587 B — round9/exact
  - `round9/Z17_REPORT.md` — 27476 B — round9/exact
  - `round9/F1/evidence_f1.json` — 18088 B — casedir/exact
- 写出（不计输入）：`verify_f1_axioms.log`、`verify_f1_build.log`

### G2/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, hashlib, json, math, numpy, pathlib, scipy, sys
- 输入：
  - `round9/E2/remote_results/repo_sha256_before.json` — 568 B — round9/suffix (2 alts)
  - `round9/E2/remote_results/repo_sha256_after.json` — 568 B — round9/suffix (2 alts)
  - `round9/G2/remote_results/e1/runs/pusht_armA_use_predictor/result_seed0/evaluation.txt.json` — 1982995 B — casedir/suffix (6 alts)
  - `round9/G2/PREREGISTERED_G2.json` — 9468 B — casedir/exact
  - `round9/G2/remote_results/e1/runs/pusht_armA_use_predictor/hooks.meta.json` — 1644 B — casedir/suffix (6 alts)
  - `round9/G2/remote_results/e1/runs/pusht_armA_use_predictor/hooks.npz` — 2542972 B — casedir/suffix (6 alts)
  - `round9/G2/readings.json` — 64354 B — casedir/exact
  - `round9/G2/remote_results/e1/runs/pusht_armA_use_predictor/trace.json` — 127397 B — casedir/suffix (6 alts)
  - `round9/G2/raw/checkpoints/seed3073/pusht/training_config.json` — 1096 B — casedir/suffix (4 alts)
  - `round9/G2/raw/weights_epoch_1.pt` — 36091315 B — casedir/suffix (5 alts)
  - `round9/G2/raw/checkpoints/seed3073/cube/weights_epoch_1.pt` — 36091315 B — glob-expand
  - `round9/G2/raw/checkpoints/seed3073/pusht/weights_epoch_1.pt` — 36091315 B — glob-expand
  - `round9/G2/raw/checkpoints/seed3073/reacher/weights_epoch_1.pt` — 36091315 B — glob-expand
  - `round9/G2/raw/checkpoints/seed3073/tworoom/weights_epoch_1.pt` — 36091315 B — glob-expand
- 写出（不计输入）：`verification.json`

### M2/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：json, math, numpy, os, scipy, sys
- 输入：
  - `round9/M2/raw/cube_seed0_hooks.meta.json` — 1635 B — casedir/template (8 alts)
  - `round9/M2/raw/cube_seed0_hooks.npz` — 842570 B — casedir/template (8 alts)
  - `round9/M2/raw/ckpt_sha256.json` — 1578 B — casedir/suffix
  - `round9/M2/readings.json` — 22236 B — casedir/exact
  - `round9/M2/raw/repo_sha256_after.json` — 568 B — casedir/suffix
  - `round9/M2/raw/repo_sha256_before.json` — 568 B — casedir/suffix
  - `round9/M2/raw/sidecar_summary.json` — 55739 B — casedir/suffix
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/result_seed0/cache/checkpoints/model/weights_epoch_1.pt` — None B — round9/suffix (6 alts)
- 写出（不计输入）：`verification.json`

### N1/verify_n1.py
- 分类：需外部资产（输入未在本机找到: 2 项）
- import：collections, json, os, re, sys
- 输入：
  - `round9/N1/BENEFIT.md` — 18280 B — casedir/exact
  - `round9/N1/CLUSTERS.md` — 6492 B — casedir/exact
  - `round9/L1/COMPARISON.json` — 34510 B — round9/suffix
  - `round9/N1/EDGES.jsonl` — 141566 B — casedir/exact
  - `round9/L1/LANDSCAPE_PAPERS.json` — 218771 B — round9/suffix
  - `round9/N1/N1_REPORT.md` — 17390 B — casedir/exact
  - `round9/N1/PAPERS.jsonl` — 802595 B — casedir/exact
  - `round9/N1/SAMPLE20_REVIEW.md` — 47408 B — casedir/exact
- 未找到：`arxiv_all.json`、`txt_%s.txt`

### N3/verify_n3.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：collections, json, os, re, sys
- 输入：
  - `round9/N3/ENGINEERING_INSTANCES.md` — 53073 B — casedir/exact
  - `round9/N3/FORMAL_VERIFICATION.md` — 42679 B — casedir/exact
  - `round9/N1/PAPERS.jsonl` — 802595 B — round9/suffix
  - `round9/N3/n3_facts.json` — 71809 B — casedir/exact

### N4/verify_asset_table.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：json, os, re, sys
- 输入：
  - `round9/N4/ASSET_TABLE.md` — 9132 B — casedir/exact
  - `round9/N1/BENEFIT.md` — 18280 B — round9/exact
  - `round9/N3/ENGINEERING_INSTANCES.md` — 53073 B — round9/exact
  - `round9/N3/FORMAL_VERIFICATION.md` — 42679 B — round9/exact
- 写出（不计输入）：`asset_table_check.json`

### ORG/recompute_orch_acceptance.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：hashlib, json, os, re, subprocess, sys
- 输入：
  - `round9/HANDOFF_20261228_round9_v2.md` — 13855 B — round9/exact
  - `<HOME>/.hermes/skills/governance/pulsed-orchestration/SKILL.md` — 20829 B — home
  - `<HOME>/.hermes/state/orchestration_gate/runs.jsonl` — 14128 B — home
  - `<HOME>/.hermes/templates/HANDOFF_TEMPLATE.md` — 2309 B — home

### P10/verify.py
- 分类：需外部资产（额外依赖: sklearn,torch）
- import：__future__, collections, hashlib, json, numpy, pathlib, scipy, sklearn, sys, time, torch
- 输入：
  - `round9/P10/remote_results/remote_fidelity.json` — 2042 B — casedir/exact
  - `round9/P10/PREREGISTERED_P10.json` — 14579 B — casedir/exact
  - `round9/P10/readings.json` — 178510 B — casedir/exact
  - `round9/P10/raw/weights_epoch_1.pt` — 36091315 B — casedir/suffix
- 写出（不计输入）：`verification.json`、`verify_detail.json`

### P11/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, hashlib, json, math, numpy, pathlib, sys
- 输入：
  - `round9/P11/process/pusht/ep3/episode_summary.json` — 44642 B — casedir/suffix (6 alts)
  - `round9/P11/raw/pusht/evaluation.txt.json` — 247653 B — casedir/suffix (6 alts)
  - `round9/P11/raw/pusht/frames/ep3/final_frame.png` — 3848 B — casedir/suffix (6 alts)
  - `round9/P11/raw/pusht/frames/ep3/goal.png` — 12299 B — casedir/suffix (6 alts)
  - `round9/P11/raw/pusht/sha256.json` — 690 B — casedir/suffix (4 alts)
  - `round9/P11/process/pusht/ep3/solves.jsonl` — 23680 B — casedir/suffix (6 alts)
  - `round9/P11/process/pusht/ep3/steps.jsonl` — 983748 B — casedir/suffix (6 alts)
  - `round9/P11/raw/pusht/v2_meta.json` — 1551 B — casedir/suffix (6 alts)
  - `round9/P11/raw/pusht/v2_raw.npz` — 2021597 B — casedir/suffix (6 alts)
  - `round9/P11/raw/pusht/z_frames.npz` — 157077 B — casedir/suffix (6 alts)
  - `round9/P11/raw/cube/evaluation.txt.json` — 83070 B — glob-expand
  - `round9/P11/raw/reacher/evaluation.txt.json` — 68533 B — glob-expand
  - `round9/P11/raw/tworoom/evaluation.txt.json` — 46217 B — glob-expand
  - `round9/P11/raw/cube/v2_meta.json` — 1082 B — glob-expand
  - `round9/P11/raw/reacher/v2_meta.json` — 1083 B — glob-expand
  - `round9/P11/raw/tworoom/v2_meta.json` — 1082 B — glob-expand
  - `round9/P11/raw/cube/v2_raw.npz` — 399791 B — glob-expand
  - `round9/P11/raw/reacher/v2_raw.npz` — 319978 B — glob-expand
  - `round9/P11/raw/tworoom/v2_raw.npz` — 140906 B — glob-expand
  - `round9/P11/raw/cube/z_frames.npz` — 34944 B — glob-expand
  - `round9/P11/raw/reacher/z_frames.npz` — 25080 B — glob-expand
  - `round9/P11/raw/tworoom/z_frames.npz` — 9301 B — glob-expand
- 写出（不计输入）：`AMENDMENTS_P11.json`、`PREREGISTERED_P11.json`、`readings.json`、`verification.json`

### P5B/verify.py
- 分类：需外部资产（额外依赖: sklearn）
- import：hashlib, json, numpy, pathlib, scipy, sklearn, sys
- 输入：
  - `round9/P5B/AMENDMENT_001.json` — 1635 B — casedir/exact
  - `round9/P5B/PREREGISTERED.json` — 8021 B — casedir/exact (2 alts)
  - `round9/P5B/readings.json` — 79805 B — casedir/exact
  - `round9/P5B/samples_index.json` — 188252 B — casedir/exact
  - `round9/P5B/samples_vectors.npz` — 1649417 B — casedir/exact
- 写出（不计输入）：`verification.json`

### P5C/verify.py
- 分类：需外部资产（额外依赖: sklearn）
- import：hashlib, json, numpy, pathlib, scipy, sklearn, sys
- 输入：
  - `round9/P5B/AMENDMENT_001.json` — 1635 B — round9/suffix
  - `round9/P5C/AMENDMENT_002.json` — 8667 B — casedir/exact
  - `round9/PREREGISTERED.json` — 3587 B — round9/exact
  - `round9/P5C/PROBE_DIAGNOSIS.md` — 15169 B — casedir/exact
  - `round9/P5C/REPORT.md` — 19037 B — casedir/exact (2 alts)
  - `round9/P5C/readings.json` — 100982 B — casedir/exact
  - `round9/P5C/samples_index.json` — 307251 B — casedir/exact
  - `round9/P5C/samples_vectors.npz` — 2976132 B — casedir/exact
- 写出（不计输入）：`verification.json`

### P6/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：hashlib, json, numpy, os, scipy, sys
- 输入：
  - `round9/P6/PREREGISTERED_P6.json` — 11305 B — casedir/exact
  - `round9/P6/readings.json` — 72539 B — casedir/exact
- 写出（不计输入）：`verification.json`

### P7/verify.py
- 分类：需外部资产（额外依赖: sklearn）
- import：hashlib, json, numpy, os, sklearn, sys, time
- 输入：
  - `round9/P7/PREREGISTERED_P7.json` — 15455 B — casedir/exact
  - `REPRO_PKG/README.md` — 14180 B — pkg/exact
  - `round9/P7/raw/prereg_sha256.txt` — 88 B — casedir/suffix
  - `round9/P7/readings.json` — 58404 B — casedir/exact
  - `round9/P7/raw/taskA_fidelity.json` — 13887 B — casedir/suffix
  - `round9/P7/raw/taskD_probes.json` — 34381 B — casedir/suffix
- 写出（不计输入）：`verification.json`

### P8/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：hashlib, json, math, numpy, os, scipy, time
- 输入：
  - `round9/P8/AMENDMENTS_P8.json` — 5004 B — casedir/exact
  - `round9/P8/PREREGISTERED_P8.json` — 18166 B — casedir/exact
  - `round9/P8/REPORT.md` — 20336 B — casedir/exact (2 alts)
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/result_seed0/evaluation.txt.json` — 1981146 B — casedir/suffix (6 alts)
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/hooks.meta.json` — 2305 B — casedir/suffix (6 alts)
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/hooks.npz` — 2595763 B — casedir/suffix (6 alts)
  - `round9/P8/raw/p8_rollouts_cube.npz` — 144965 B — casedir/template (8 alts)
  - `round9/P8/readings.json` — 93479 B — casedir/exact
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/run_status.json` — 452 B — casedir/suffix (6 alts)
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/trace.json` — 191418 B — casedir/suffix (6 alts)
- 写出（不计输入）：`verification.json`

### P9/verify.py
- 分类：需外部资产（额外依赖: sklearn,torch）
- import：__future__, hashlib, json, numpy, pathlib, sklearn, sys, time, torch
- 输入：
  - `round9/P9/PREREGISTERED_P9.json` — 14890 B — casedir/exact
  - `round9/P9/readings.json` — 186059 B — casedir/exact
  - `round9/P9/raw/weights_epoch_1.pt` — 36091315 B — casedir/suffix
- 写出（不计输入）：`verification.json`、`verify_detail.json`

### PAPER/recompute_paper_20261228.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：json, math, os, sys
- 输入：
  - `round9/E1/REPORT.md` — 17059 B — round9/exact
  - `round9/E1/verification.json` — 24436 B — round9/exact (2 alts)
  - `round9/E2/REPORT.md` — 16849 B — round9/exact
  - `round9/E2/verification.json` — 11647 B — round9/exact (2 alts)
  - `round9/E3/E3_REPORT.md` — 15441 B — round9/exact
  - `round9/E4/E4_REPORT.md` — 19805 B — round9/exact
  - `round9/E4/E4_RESULT.txt` — 7670 B — round9/exact
  - `round9/G2/REPORT.md` — 13900 B — round9/exact
  - `round9/G2/verification.json` — 34878 B — round9/exact (2 alts)
  - `round9/M2/REPORT.md` — 14986 B — round9/exact
  - `round9/M2/verification.json` — 24974 B — round9/exact (2 alts)
  - `round9/P10/REPORT.md` — 40134 B — round9/exact
  - `round9/P10/verification.json` — 137 B — round9/exact (2 alts)
  - `round9/P6/REPORT.md` — 22953 B — round9/exact
  - `round9/P6/verification.json` — 309 B — round9/exact (2 alts)
  - `round9/P9/REPORT.md` — 23927 B — round9/exact
  - `round9/P9/verification.json` — 136 B — round9/exact (2 alts)
  - `round9/PAPER/PAPER_JEPA_ROUND9_20261227.md` — 67264 B — casedir/exact
  - `round9/PAPER/PAPER_JEPA_ROUND9_20261228.md` — 119204 B — casedir/exact
  - `round9/R9_5/REPORT.md` — 11931 B — round9/exact
  - `round9/S1_SEEDS/SEED_POOL.md` — 34715 B — round9/exact
  - `round9/T3/T3D/CONCLUSION.txt` — 392 B — round9/exact
  - `round9/T3/T3D/REPORT.md` — 7277 B — round9/exact
  - `round9/T3/T3D/recompute/recompute_stdout.txt` — 607 B — round9/exact
  - `round9/T3/T3_PANEL_VERDICT.md` — 5792 B — round9/exact
  - `round9/U1/POSCTRL_REPORT.md` — 5683 B — round9/exact
  - `round9/U1/REPORT.md` — 13866 B — round9/exact
  - `round9/V2/REPORT.md` — 18598 B — round9/exact
  - `round9/V3/REPORT.md` — 6809 B — round9/exact
  - `round9/WRITEUP_20261228/WRITEUP.md` — 30332 B — round9/exact
  - `round9/V3/selftest_output.json` — 6273 B — round9/suffix

### PAPER/verify_paper.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：json, os, re, sys
- 输入：
  - `round9/PREREGISTERED.json` — 3587 B — round9/exact
  - `round9/R1/REPORT.md` — 6414 B — round9/exact
  - `round9/R1/recompute.json` — 5541 B — round9/exact
  - `round9/R2/REPORT.md` — 6800 B — round9/exact
  - `round9/R2/verification.json` — 9248 B — round9/exact (2 alts)
  - `round9/R4/REPORT.md` — 5747 B — round9/exact
  - `round9/R4/verification.json` — 26490 B — round9/exact (2 alts)
  - `round9/R5/REPORT.md` — 7926 B — round9/exact
  - `round9/R5/verification.json` — 15815 B — round9/exact (2 alts)
  - `round9/R6/REPORT.md` — 8857 B — round9/exact
  - `round9/R6/verification.json` — 17113 B — round9/exact (2 alts)
  - `round9/R7/REPORT.md` — 11992 B — round9/exact
  - `round9/R7/verification.json` — 15310 B — round9/exact (2 alts)
  - `round9/R8/REPORT.md` — 13800 B — round9/exact
  - `round9/R8/verification.json` — 15059 B — round9/exact (2 alts)
  - `round9/R9_0/R9_0_readings.json` — 196676 B — round9/exact
  - `round9/R9_0/REPORT.md` — 19458 B — round9/exact
  - `round9/R9_1/R9_1_readings.json` — 168221 B — round9/exact
  - `round9/R9_1/REPORT.md` — 27072 B — round9/exact
  - `round9/R9_2/REPORT.md` — 16704 B — round9/exact
  - `round9/R9_2/verification.json` — 30526 B — round9/exact (2 alts)
  - `round9/R9_3/REPORT.md` — 13473 B — round9/exact
  - `round9/R9_3/verification.json` — 16482 B — round9/exact (2 alts)
  - `round9/R9_4/R9_4_readings.json` — 226928 B — round9/exact
  - `round9/R9_4/REPORT.md` — 9746 B — round9/exact
  - `round9/READINGS_ROUND9.json` — 26790 B — round9/exact (2 alts)
  - `<HOME>/work/intactzero-full-20261225/REPORT.md` — 5025 B — workdir/exact
  - `round9/V1/V1a_REPORT.md` — 11552 B — round9/exact
  - `round9/V1/V1b_REPORT.md` — 10925 B — round9/exact
  - `round9/V1/verification_v1b.json` — 6777 B — round9/exact (2 alts)
  - `round9/P8/verification.json` — 70 B — round9/suffix (6 alts)
  - `round9/PAPER/PAPER_JEPA_ROUND9_20261227.md` — 67264 B — casedir/exact
  - `<HOME>/work/intactzero-full-20261225/round2/A2/RESULT.md` — 4872 B — workdir/exact
  - `<HOME>/work/intactzero-full-20261225/round8/PANEL_Q_J3_route_a.md` — 5557 B — workdir/exact
- 写出（不计输入）：`verify_paper.json`

### PAPER/verify_paper_20261228.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：json, os, re, sys
- 输入：
  - `round9/PREREGISTERED.json` — 3587 B — round9/exact
  - `round9/R1/REPORT.md` — 6414 B — round9/exact
  - `round9/R1/recompute.json` — 5541 B — round9/exact
  - `round9/R2/REPORT.md` — 6800 B — round9/exact
  - `round9/R2/verification.json` — 9248 B — round9/exact (2 alts)
  - `round9/R4/REPORT.md` — 5747 B — round9/exact
  - `round9/R4/verification.json` — 26490 B — round9/exact (2 alts)
  - `round9/R5/REPORT.md` — 7926 B — round9/exact
  - `round9/R5/verification.json` — 15815 B — round9/exact (2 alts)
  - `round9/R6/REPORT.md` — 8857 B — round9/exact
  - `round9/R6/verification.json` — 17113 B — round9/exact (2 alts)
  - `round9/R7/REPORT.md` — 11992 B — round9/exact
  - `round9/R7/verification.json` — 15310 B — round9/exact (2 alts)
  - `round9/R8/REPORT.md` — 13800 B — round9/exact
  - `round9/R8/verification.json` — 15059 B — round9/exact (2 alts)
  - `round9/R9_0/R9_0_readings.json` — 196676 B — round9/exact
  - `round9/R9_0/REPORT.md` — 19458 B — round9/exact
  - `round9/R9_1/R9_1_readings.json` — 168221 B — round9/exact
  - `round9/R9_1/REPORT.md` — 27072 B — round9/exact
  - `round9/R9_2/REPORT.md` — 16704 B — round9/exact
  - `round9/R9_2/verification.json` — 30526 B — round9/exact (2 alts)
  - `round9/R9_3/REPORT.md` — 13473 B — round9/exact
  - `round9/R9_3/verification.json` — 16482 B — round9/exact (2 alts)
  - `round9/R9_4/R9_4_readings.json` — 226928 B — round9/exact
  - `round9/R9_4/REPORT.md` — 9746 B — round9/exact
  - `round9/READINGS_ROUND9.json` — 26790 B — round9/exact (2 alts)
  - `<HOME>/work/intactzero-full-20261225/REPORT.md` — 5025 B — workdir/exact
  - `round9/V1/V1a_REPORT.md` — 11552 B — round9/exact
  - `round9/V1/V1b_REPORT.md` — 10925 B — round9/exact
  - `round9/V1/verification_v1b.json` — 6777 B — round9/exact (2 alts)
  - `round9/P8/verification.json` — 70 B — round9/suffix (6 alts)
  - `round9/PAPER/PAPER_JEPA_ROUND9_20261228.md` — 119204 B — casedir/exact
  - `<HOME>/work/intactzero-full-20261225/round2/A2/RESULT.md` — 4872 B — workdir/exact
  - `<HOME>/work/intactzero-full-20261225/round8/PANEL_Q_J3_route_a.md` — 5557 B — workdir/exact
- 写出（不计输入）：`verify_paper_20261228.json`

### PAPER_20261230/recompute_paper_new_draft_derived.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：json, math, os, sys
- 输入：
  - `round9/E1/REPORT.md` — 17059 B — round9/exact
  - `round9/E1/verification.json` — 24436 B — round9/exact (2 alts)
  - `round9/E2/REPORT.md` — 16849 B — round9/exact
  - `round9/E2/verification.json` — 11647 B — round9/exact (2 alts)
  - `round9/E3/E3_REPORT.md` — 15441 B — round9/exact
  - `round9/E4/E4_REPORT.md` — 19805 B — round9/exact
  - `round9/E4/E4_RESULT.txt` — 7670 B — round9/exact
  - `round9/G2/REPORT.md` — 13900 B — round9/exact
  - `round9/G2/verification.json` — 34878 B — round9/exact (2 alts)
  - `round9/M2/REPORT.md` — 14986 B — round9/exact
  - `round9/M2/verification.json` — 24974 B — round9/exact (2 alts)
  - `round9/P10/REPORT.md` — 40134 B — round9/exact
  - `round9/P10/verification.json` — 137 B — round9/exact (2 alts)
  - `round9/P6/REPORT.md` — 22953 B — round9/exact
  - `round9/P6/verification.json` — 309 B — round9/exact (2 alts)
  - `round9/P9/REPORT.md` — 23927 B — round9/exact
  - `round9/P9/verification.json` — 136 B — round9/exact (2 alts)
  - `round9/PAPER_20261230/PAPER_JEPA_ROUND9_20261230.md` — 170864 B — round9/exact
  - `round9/PAPER/PAPER_JEPA_ROUND9_20261227.md` — 67264 B — round9/suffix
  - `round9/R9_5/REPORT.md` — 11931 B — round9/exact
  - `round9/S1_SEEDS/SEED_POOL.md` — 34715 B — round9/exact
  - `round9/T3/T3D/CONCLUSION.txt` — 392 B — round9/exact
  - `round9/T3/T3D/REPORT.md` — 7277 B — round9/exact
  - `round9/T3/T3D/recompute/recompute_stdout.txt` — 607 B — round9/exact
  - `round9/T3/T3_PANEL_VERDICT.md` — 5792 B — round9/exact
  - `round9/U1/POSCTRL_REPORT.md` — 5683 B — round9/exact
  - `round9/U1/REPORT.md` — 13866 B — round9/exact
  - `round9/V2/REPORT.md` — 18598 B — round9/exact
  - `round9/V3/REPORT.md` — 6809 B — round9/exact
  - `round9/WRITEUP_20261228/WRITEUP.md` — 30332 B — round9/exact
  - `round9/V3/selftest_output.json` — 6273 B — round9/suffix

### PAPER_20261230/venue_panel/verify_panel.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：hashlib, json, os, re, sys
- 输入：
  - `round9/PAPER_20261230/venue_panel/BRIEF.md` — 8221 B — casedir/suffix
  - `round9/PAPER_20261230/venue_panel/SYNTHESIS.md` — 8249 B — casedir/suffix
  - `round9/PAPER_20261230/venue_panel/_prompt_used.md` — 8221 B — casedir/suffix
  - `round9/PAPER_20261230/venue_panel/_run_summary.json` — 1576 B — casedir/suffix

### PAPER_20261230/verify_merge.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：hashlib, os, re
- 输入：
  - `round9/PAPER/PAPER_JEPA_ROUND9_20261228.md` — 119204 B — round9/suffix
  - `round9/PAPER_20261230/PAPER_JEPA_ROUND9_20261230.md` — 170864 B — casedir/exact
  - `round9/README_REPRO.md` — 13781 B — round9/exact (2 alts)

### PAPER_20261230/verify_paper_new_draft_derived.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：json, os, re, sys
- 输入：
  - `round9/PREREGISTERED.json` — 3587 B — round9/exact
  - `round9/R1/REPORT.md` — 6414 B — round9/exact
  - `round9/R1/recompute.json` — 5541 B — round9/exact
  - `round9/R2/REPORT.md` — 6800 B — round9/exact
  - `round9/R2/verification.json` — 9248 B — round9/exact (2 alts)
  - `round9/R4/REPORT.md` — 5747 B — round9/exact
  - `round9/R4/verification.json` — 26490 B — round9/exact (2 alts)
  - `round9/R5/REPORT.md` — 7926 B — round9/exact
  - `round9/R5/verification.json` — 15815 B — round9/exact (2 alts)
  - `round9/R6/REPORT.md` — 8857 B — round9/exact
  - `round9/R6/verification.json` — 17113 B — round9/exact (2 alts)
  - `round9/R7/REPORT.md` — 11992 B — round9/exact
  - `round9/R7/verification.json` — 15310 B — round9/exact (2 alts)
  - `round9/R8/REPORT.md` — 13800 B — round9/exact
  - `round9/R8/verification.json` — 15059 B — round9/exact (2 alts)
  - `round9/R9_0/R9_0_readings.json` — 196676 B — round9/exact
  - `round9/R9_0/REPORT.md` — 19458 B — round9/exact
  - `round9/R9_1/R9_1_readings.json` — 168221 B — round9/exact
  - `round9/R9_1/REPORT.md` — 27072 B — round9/exact
  - `round9/R9_2/REPORT.md` — 16704 B — round9/exact
  - `round9/R9_2/verification.json` — 30526 B — round9/exact (2 alts)
  - `round9/R9_3/REPORT.md` — 13473 B — round9/exact
  - `round9/R9_3/verification.json` — 16482 B — round9/exact (2 alts)
  - `round9/R9_4/R9_4_readings.json` — 226928 B — round9/exact
  - `round9/R9_4/REPORT.md` — 9746 B — round9/exact
  - `round9/READINGS_ROUND9.json` — 26790 B — round9/exact (2 alts)
  - `<HOME>/work/intactzero-full-20261225/REPORT.md` — 5025 B — workdir/exact
  - `round9/V1/V1a_REPORT.md` — 11552 B — round9/exact
  - `round9/V1/V1b_REPORT.md` — 10925 B — round9/exact
  - `round9/V1/verification_v1b.json` — 6777 B — round9/exact (2 alts)
  - `round9/P8/verification.json` — 70 B — round9/suffix (6 alts)
  - `round9/PAPER_20261230/PAPER_JEPA_ROUND9_20261230.md` — 170864 B — round9/exact
  - `<HOME>/work/intactzero-full-20261225/round2/A2/RESULT.md` — 4872 B — workdir/exact
  - `<HOME>/work/intactzero-full-20261225/round8/PANEL_Q_J3_route_a.md` — 5557 B — workdir/exact
- 写出（不计输入）：`PAPER_20261230/verify_paper_new_derived.json`

### PAPER_RULES/patches/verify_declarations.py
- 分类：需外部资产（输入未在本机找到: 3 项）
- import：argparse, hashlib, json, os, re, sys
- 输入：
  - `round9/PAPER_RULES/patches/P0-3_declarations.md` — 12555 B — casedir/suffix
  - `round9/T3/PANEL_Q_T3_protocol.md` — 4485 B — round9/suffix
  - `round9/PAPER/PAPER_JEPA_ROUND9_20261228.md` — 119204 B — round9/suffix
  - `REPRO_PKG/README.md` — 14180 B — pkg/exact
  - `round9/S1_SEEDS/SEED_POOL.md` — 34715 B — round9/suffix
  - `round9/T3/T3_PANEL_VERDICT.md` — 5792 B — round9/suffix
  - `round9/PAPER_RULES/patches/arxiv_meta_20261228.json` — 889 B — casedir/suffix
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/result_seed0/cache/datasets/pusht_expert_train.h5` — None B — round9/suffix (4 alts)
  - `round9/P8/remote_results/runs/tworoom_arm1_intact/result_seed0/cache/datasets/tworoom.h5` — None B — round9/suffix (6 alts)
  - `round9/S1_SEEDS/evidence/gh_README.md` — 14264 B — round9/suffix
  - `round9/S1_SEEDS/evidence/repo.json` — 16487 B — round9/suffix
  - `round9/S1_SEEDS/seed_pool.json` — 187286 B — round9/suffix
  - `round9/S1_SEEDS/evidence/tree.json` — 50697 B — round9/suffix
  - `round9/PAPER_RULES/patches/verify_declarations_result.json` — 12586 B — casedir/suffix
- 未找到：`datasets/LeWM-MIT-LICENSE.txt`、`datasets/cube_single_expert.h5`、`datasets/reacher.h5`

### PAPER_RULES/patches/verify_p0_2.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：argparse, json, os, re, sys
- 输入：
  - `round9/PAPER_RULES/patches/P0-2_related_work.md` — 48340 B — casedir/suffix
  - `round9/PAPER/PAPER_JEPA_ROUND9_20261228.md` — 119204 B — round9/suffix
  - `round9/PAPER_RULES/patches/p0_2_meta_snapshot.json` — 85392 B — casedir/suffix
  - `round9/PAPER_RULES/patches/p0_2_quotes.json` — 11531 B — casedir/suffix
  - `round9/PAPER_RULES/patches/verify_p0_2_output.txt` — 3564 B — casedir/suffix

### PAPER_RULES/patches/verify_p0_4.py
- 分类：需外部资产（输入未在本机找到: 1 项）
- import：argparse, hashlib, json, math, os, pathlib, re, subprocess, sys, tarfile
- 输入：
  - `round9/PAPER/PAPER_JEPA_ROUND9_20261228.md` — 119204 B — round9/exact
  - `round9/R4/paired_metrics.json` — 43950 B — round9/exact
  - `round9/R4/verification.json` — 26490 B — round9/exact (2 alts)
  - `round9/E1/readings.json` — 127360 B — round9/exact (2 alts)
  - `round9/G2/readings.json` — 64354 B — round9/exact (2 alts)
  - `round9/E2/readings.json` — 33183 B — round9/exact (2 alts)
  - `round9/P10/readings.json` — 178510 B — round9/exact (2 alts)
  - `round9/M2/readings.json` — 22236 B — round9/exact (2 alts)
  - `round9/P9/verification.json` — 136 B — round9/exact (2 alts)
  - `round9/S1_SEEDS/seed_pool.json` — 187286 B — round9/exact
  - `round9/R1/recompute.json` — 5541 B — round9/exact
  - `round9/R2/verification.json` — 9248 B — round9/exact (2 alts)
  - `round9/R5/verification.json` — 15815 B — round9/exact (2 alts)
  - `round9/R6/verification.json` — 17113 B — round9/exact (2 alts)
  - `round9/R7/verification.json` — 15310 B — round9/exact (2 alts)
  - `round9/R8/verification.json` — 15059 B — round9/exact (2 alts)
  - `round9/README_REPRO.md` — 13781 B — round9/exact (2 alts)
- 未找到：`PAPER_RULES/P0-4_repro.md`

### PAPER_RULES/verify_corpus_structure.py
- 分类：需外部资产（输入未在本机找到: 1 项）
- import：json, os, re, statistics, subprocess, sys, tempfile
- 输入：
  - `round9/PAPER_RULES/CORPUS_STRUCTURE.md` — 30450 B — casedir/exact
  - `round9/N1/PAPERS.jsonl` — 802595 B — round9/suffix
  - `round9/PAPER_RULES/structure_facts.json` — 156459 B — casedir/exact
- 未找到：`refacts.json`

### PAPER_RULES/verify_rules.py
- 分类：需外部资产（输入未在本机找到: 22 项）
- import：argparse, json, os, re, subprocess, sys, unicodedata
- 输入：
  - `round9/PAPER_RULES/RULES_EXTERNAL.md` — 75234 B — round9/exact
- 未找到：`arxiv_1803.09010.txt`、`arxiv_1810.03993.txt`、`asa.txt`、`fair.txt`、`iclr_ag.txt`、`icmje_coi.txt`、`icmje_ethics.txt`、`icmje_overlap.txt`、`icmje_prep.txt`、`icmje_rec.txt`、`mensh.txt`、`n_ethicsguidelines.txt`、`n_maintrackhandbook.txt`、`neurips_checklist.txt`、`pineau.txt`、`prisma.txt`、`reforms.txt`、`sollaci.txt`、`wcag.txt`、`www.nature.com-5d5ce8d7ae.md`、`www.nature.com-ab1187f7b9.md`、`www.nature.com-c7e65eb283.md`

### R1/recompute.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：argparse, hashlib, json, math, pathlib
- 输入：
  - `round9/R1/tworoom_source_probe.txt` — 133027 B — round9/exact
  - `<HOME>/work/intactzero-full-20261225/round2/A2/paired_records.jsonl` — 169368 B — workdir/exact
- 写出（不计输入）：`R1/recompute.json`

### R2/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, hashlib, json, math, pathlib, statistics
- 输入：
  - `round9/R2/remote_results/count_intact_n2_r2/result_seed0/evaluation.txt.json` — 46207 B — casedir/suffix (4 alts)
  - `round9/R2/remote_results/count_intact_n2_r2/evaluate.log` — 233 B — casedir/suffix (4 alts)
  - `round9/R2/remote_results/count_intact_n2_r2/result_seed0/evaluation.log` — 3759 B — casedir/suffix (4 alts)
  - `round9/R2/remote_results/count_intact_n2_r2/result_seed0/spec.json` — 416 B — casedir/suffix (4 alts)
  - `round9/R2/remote_results/count_intact_n2_r2/status.json` — 1058 B — casedir/suffix (4 alts)
  - `round9/R2/remote_results/count_intact_n2_r2/trace.json` — 4492 B — casedir/suffix (4 alts)
- 写出（不计输入）：`paired_metrics.json`、`result.json`、`verification.json`

### R3/verify.py
- 分类：需外部资产（输入未在本机找到: 1 项）
- import：__future__, collections, hashlib, json, math, pathlib, statistics
- 输入：
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/result_seed0/evaluation.txt.json` — 1981146 B — round9/suffix (6 alts)
  - `round9/R3/PREREGISTERED.json` — 5803 B — casedir/exact (2 alts)
  - `round9/R3/remote_control/blocked_status.json` — 1756 B — casedir/suffix
  - `round9/R2/control/checkpoint_post.json` — 671 B — round9/suffix
  - `round9/R5/remote_control/checkpoint_pre.json` — 671 B — round9/suffix (2 alts)
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/evaluate.log` — 197 B — round9/suffix (6 alts)
  - `round9/R3/network_blocked_evidence.json` — 2125 B — casedir/exact
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/result_seed0/evaluation.log` — 1198289 B — round9/suffix (6 alts)
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/result_seed0/spec.json` — 368 B — round9/suffix (6 alts)
  - `round9/R6/remote_results/R6_runs/paired_seed42_intact_n50/status.json` — 1142 B — round9/suffix (6 alts)
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/trace.json` — 191418 B — round9/suffix (6 alts)
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/result_seed0/cache/checkpoints/model/weights_epoch_1.pt` — None B — round9/suffix (6 alts)
- 未找到：`download_status.json`
- 写出（不计输入）：`integrity.json`、`paired_metrics.json`、`result.json`、`verification.json`

### R4/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, hashlib, json, math, pathlib, statistics
- 输入：
  - `round9/R2/verification.json` — 9248 B — round9/exact (2 alts)
  - `round9/R4/remote_results/R4_runs/paired_seed1_bypass_n50/result_seed1/evaluation.log` — 9389 B — casedir/suffix (4 alts)
  - `round9/R4/remote_results/R4_runs/paired_seed1_bypass_n50/result_seed1/evaluation.txt.json` — 85681 B — casedir/suffix (4 alts)
  - `round9/R4/remote_results/R4_runs/paired_seed1_bypass_n50/result_seed1/spec.json` — 416 B — casedir/suffix (4 alts)
  - `round9/R4/remote_results/R4_runs/paired_seed1_bypass_n50/evaluate.log` — 234 B — casedir/suffix (4 alts)
  - `round9/R4/remote_results/R4_runs/paired_seed1_bypass_n50/evaluate.stderr.log` — 0 B — casedir/suffix (4 alts)
  - `round9/R4/remote_results/R4_runs/paired_seed1_bypass_n50/evaluate.stdout.log` — 200 B — casedir/suffix (4 alts)
  - `round9/R4/remote_results/R4_runs/paired_seed1_bypass_n50/status.json` — 1090 B — casedir/suffix (4 alts)
  - `round9/R4/remote_results/R4_runs/paired_seed1_bypass_n50/trace.json` — 149178 B — casedir/suffix (4 alts)
- 写出（不计输入）：`PREREGISTERED.json`、`paired_metrics.json`、`result.json`

### R5/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, hashlib, json, math, pathlib, statistics
- 输入：
  - `round9/R5/PREREGISTERED.json` — 7623 B — casedir/exact (2 alts)
  - `round9/R5/PREREGISTERED.v1.before_pilot.json` — 6452 B — casedir/exact
  - `round9/R5/remote_control/archive_integrity.json` — 418 B — casedir/suffix
  - `round9/R5/remote_control/checkpoint_pre.json` — 671 B — casedir/suffix
  - `round9/R5/remote_control/dataset_integrity.json` — 506 B — casedir/suffix
  - `round9/R5/remote_control/decompress_status.json` — 705 B — casedir/suffix
  - `round9/R5/remote_results/R5_runs/paired_bypass_n50/evaluate.log` — 229 B — casedir/suffix (6 alts)
  - `round9/R5/remote_results/R5_runs/paired_bypass_n50/evaluate.stderr.log` — 0 B — casedir/suffix (3 alts)
  - `round9/R5/remote_results/R5_runs/paired_bypass_n50/evaluate.stdout.log` — 195 B — casedir/suffix (2 alts)
  - `round9/R5/remote_control/final_audit.json` — 2727 B — casedir/suffix
  - `round9/R5/remote_control/preflight_assets.json` — 2629 B — casedir/suffix
  - `round9/R5/remote_control/prepare_manifest.json` — 1555 B — casedir/suffix
  - `round9/R5/remote_control/rename_status.json` — 233 B — casedir/suffix
  - `round9/R5/remote_results/R5_runs/paired_bypass_n50/result_seed0/evaluation.log` — 1194790 B — casedir/suffix (6 alts)
  - `round9/R5/remote_results/R5_runs/paired_bypass_n50/result_seed0/evaluation.txt.json` — 1978192 B — casedir/suffix (5 alts)
  - `round9/R5/remote_results/R5_runs/paired_bypass_n50/result_seed0/spec.json` — 416 B — casedir/suffix (2 alts)
  - `round9/R5/remote_control/space_tools.json` — 616 B — casedir/suffix
  - `round9/R5/remote_results/R5_runs/paired_bypass_n50/status.json` — 1097 B — casedir/suffix (6 alts)
  - `round9/R5/remote_results/R5_runs/paired_bypass_n50/trace.json` — 195303 B — casedir/suffix (6 alts)
- 写出（不计输入）：`integrity.json`、`paired_metrics.json`、`result.json`、`verification.json`

### R6/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, hashlib, json, math, pathlib, statistics
- 输入：
  - `round9/R6/remote_results/R6_runs/paired_seed42_intact_n50/result_seed42/evaluation.log` — 1197182 B — casedir/suffix (2 alts)
  - `round9/R6/remote_results/R6_runs/paired_seed42_intact_n50/result_seed42/evaluation.txt.json` — 1980284 B — casedir/suffix (2 alts)
  - `round9/R6/remote_results/R6_runs/paired_seed42_intact_n50/result_seed42/spec.json` — 416 B — casedir/suffix (2 alts)
  - `round9/R6/PREREGISTERED.json` — 4335 B — casedir/exact (2 alts)
  - `round9/R6/remote_results/R6_runs/paired_seed42_intact_n50/evaluate.log` — 233 B — casedir/suffix (2 alts)
  - `round9/R6/remote_results/R6_runs/paired_seed42_intact_n50/evaluate.stderr.log` — 0 B — casedir/suffix (2 alts)
  - `round9/R6/remote_results/R6_runs/paired_seed42_intact_n50/evaluate.stdout.log` — 199 B — casedir/suffix (2 alts)
  - `round9/R6/remote_control/final_audit.json` — 2667 B — casedir/suffix
  - `round9/R6/remote_control/prepare_manifest.json` — 2982 B — casedir/suffix
  - `round9/R6/remote_results/R6_runs/paired_seed42_intact_n50/status.json` — 1142 B — casedir/suffix (2 alts)
  - `round9/R6/remote_results/R6_runs/paired_seed42_intact_n50/trace.json` — 135040 B — casedir/suffix (2 alts)
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/result_seed0/cache/checkpoints/model/weights_epoch_1.pt` — None B — round9/suffix (6 alts)
- 写出（不计输入）：`integrity.json`、`paired_metrics.json`、`result.json`、`verification.json`

### R7/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, hashlib, json, math, pathlib, statistics
- 输入：
  - `round9/R7/remote_results/R7_runs/paired_seed0_bypass_n50/result_seed0/evaluation.log` — 616346 B — casedir/suffix (2 alts)
  - `round9/R7/remote_results/R7_runs/paired_seed0_bypass_n50/result_seed0/evaluation.txt.json` — 1093644 B — casedir/suffix (2 alts)
  - `round9/R7/remote_results/R7_runs/paired_seed0_bypass_n50/result_seed0/spec.json` — 416 B — casedir/suffix (2 alts)
  - `round9/R7/PREREGISTERED.json` — 6006 B — casedir/exact (2 alts)
  - `round9/R7/remote_results/R7_runs/paired_seed0_bypass_n50/evaluate.log` — 234 B — casedir/suffix (2 alts)
  - `round9/R7/remote_results/R7_runs/paired_seed0_bypass_n50/evaluate.stderr.log` — 0 B — casedir/suffix (2 alts)
  - `round9/R7/remote_results/R7_runs/paired_seed0_bypass_n50/evaluate.stdout.log` — 200 B — casedir/suffix (2 alts)
  - `round9/R7/remote_control/evaluate_patch_report.json` — 1486 B — casedir/suffix
  - `round9/R7/remote_control/final_audit.json` — 5817 B — casedir/suffix
  - `round9/R7/remote_control/prepare_manifest.json` — 4279 B — casedir/suffix
  - `round9/R7/remote_control/probe_glfw.log` — 80 B — casedir/suffix
  - `round9/R7/remote_results/R7_runs/paired_seed0_bypass_n50/status.json` — 960 B — casedir/suffix (2 alts)
  - `round9/R7/remote_results/R7_runs/paired_seed0_bypass_n50/trace.json` — 165005 B — casedir/suffix (2 alts)
  - `round9/R7/remote_assets/reacher_ckpt/weights_epoch_1.pt` — 36091315 B — casedir/suffix
  - `round9/R7/remote_control/world_patch2_report.json` — 2670 B — casedir/suffix
  - `round9/R7/remote_control/world_patch_report.json` — 7400 B — casedir/suffix
- 写出（不计输入）：`integrity.json`、`paired_metrics.json`、`result.json`、`verification.json`

### R8/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, hashlib, json, math, pathlib, statistics
- 输入：
  - `round9/R8/remote_results/R8_runs/paired_seed0_bypass_n50/result_seed0/evaluation.log` — 768135 B — casedir/suffix (2 alts)
  - `round9/R8/remote_results/R8_runs/paired_seed0_bypass_n50/result_seed0/evaluation.txt.json` — 1628172 B — casedir/suffix (2 alts)
  - `round9/R8/remote_results/R8_runs/paired_seed0_bypass_n50/result_seed0/spec.json` — 416 B — casedir/suffix (2 alts)
  - `round9/R8/PREREGISTERED.json` — 7004 B — casedir/exact (2 alts)
  - `round9/R8/partial_scp_aborted_intact/evaluate.log` — 233 B — casedir/suffix (3 alts)
  - `round9/R8/partial_scp_aborted_intact/evaluate.stderr.log` — 0 B — casedir/suffix (3 alts)
  - `round9/R8/partial_scp_aborted_intact/evaluate.stdout.log` — 199 B — casedir/suffix (3 alts)
  - `round9/R8/remote_control/final_audit.json` — 9079 B — casedir/suffix
  - `round9/R8/remote_control/prepare_manifest.json` — 4033 B — casedir/suffix
  - `round9/R8/remote_results/R8_runs/paired_seed0_bypass_n50/status.json` — 954 B — casedir/suffix (2 alts)
  - `round9/R8/remote_results/R8_runs/paired_seed0_bypass_n50/trace.json` — 330969 B — casedir/suffix (2 alts)
  - `round9/R8/partial_scp_aborted_intact/result_seed0/cache/checkpoints/model/weights_epoch_1.pt` — 36091315 B — casedir/suffix
  - `round9/R8/remote_control/world_patch_report.json` — 3660 B — casedir/suffix
- 写出（不计输入）：`integrity.json`、`paired_metrics.json`、`result.json`、`verification.json`

### R9_2/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, hashlib, json, math, numpy, pathlib, sys
- 输入：
  - `round9/R9_2/remote_control/prepare_manifest.json` — 3554 B — casedir/exact
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/result_seed0/evaluation.txt.json` — 1981146 B — round9/suffix (6 alts)
  - `round9/R9_2/PREREGISTERED.json` — 9739 B — casedir/exact (2 alts)
  - `round9/R9_2/calib_transform.npz` — 150968 B — casedir/exact
  - `round9/R9_2/calib_transform_stats.json` — 2528 B — casedir/exact
  - `round9/R9_2/paired_metrics.json` — 32279 B — casedir/exact
  - `round9/R9_0/probes/captures/reacher_bypass_n10_s0_capture.json` — 1151612 B — round9/suffix
  - `round9/R9_2/remote_results/R9_2_runs/noise08/status.json` — 1262 B — casedir/suffix (5 alts)
  - `round9/R9_2/remote_results/R9_2_runs/noise08/trace.json` — 163521 B — casedir/suffix (5 alts)
- 写出（不计输入）：`verification.json`

### R9_3/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, hashlib, json, math, numpy, pathlib, sys
- 输入：
  - `round9/R9_2/paired_metrics.json` — 32279 B — round9/exact
  - `round9/R9_3/remote_control/prepare_manifest.json` — 3316 B — casedir/exact
  - `round9/R9_3/remote_control_v2/prepare_manifest.json` — 3514 B — casedir/exact
  - `round9/R9_3/PREREGISTERED.json` — 8440 B — casedir/exact (2 alts)
  - `round9/R9_3/PREREGISTERED_AMENDMENT_v2.json` — 2967 B — casedir/exact
  - `round9/R9_3/remote_results/R9_3_runs/surrogate/spec.json` — 721 B — casedir/suffix (2 alts)
  - `round9/R9_3/remote_results/R9_3_runs/surrogate/status.json` — 1441 B — casedir/suffix (2 alts)
  - `round9/R9_3/surrogate_holdout_r2.json` — 9311 B — casedir/exact
  - `round9/R9_3/remote_results/R9_3_runs/surrogate/surrogate_log.jsonl` — 1805 B — casedir/suffix (2 alts)
  - `round9/R9_3/surrogate_models.npz` — 888608 B — casedir/exact
  - `round9/R9_3/surrogate_models.pt` — 452199 B — casedir/exact
  - `round9/R9_3/remote_results/R9_3_runs/surrogate/trace.json` — 153781 B — casedir/suffix (2 alts)
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/result_seed0/cache/checkpoints/model/weights_epoch_1.pt` — None B — round9/suffix (6 alts)
  - `round9/R9_0/probes/captures/reacher_intact_n10_s0_capture.json` — 1252240 B — glob-expand
  - `round9/R7/remote_results/R7_runs/paired_seed0_intact_n50/result_seed0/evaluation.txt.json` — 1094686 B — glob-expand
  - `round9/R7/remote_results/R7_runs/paired_seed0_bypass_n50/result_seed0/evaluation.txt.json` — 1093644 B — glob-expand
- 写出（不计输入）：`verification.json`

### R9_4/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, collections, hashlib, json, numpy, pathlib
- 输入：
  - `round9/R9_4/remote_results/r94_remote_raw.json` — 9136582 B — casedir/exact
  - `round9/R9_4/PREREGISTERED.json` — 6206 B — casedir/exact (2 alts)
  - `round9/R9_4/R9_4_readings.json` — 226928 B — casedir/exact
- 写出（不计输入）：`verification.json`

### R9_5/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, datetime, hashlib, json, numpy, pathlib, re, sys
- 输入：
  - `round9/R9_5/PREREGISTERED.json` — 8152 B — casedir/exact (2 alts)
- 写出（不计输入）：`verification.json`

### S1/verify_s1_numbers.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：io, json, sys
- 输入：
  - `round9/F3/F3_REPORT.md` — 10276 B — round9/exact
  - `round9/F3/FIDELITY_CHECK.md` — 11003 B — round9/exact
  - `round9/G1/EVIDENCE_FULLTEXT.md` — 10070 B — round9/exact
  - `round9/G1/G1_REPORT.md` — 10699 B — round9/exact
  - `round9/P5B/REPORT.md` — 15907 B — round9/exact
  - `round9/P5B/readings.json` — 79805 B — round9/exact (2 alts)
  - `round9/P5B/verification.json` — 75 B — round9/exact (2 alts)
  - `round9/PAPER/PAPER_JEPA_ROUND9_20261227.md` — 67264 B — round9/exact
  - `<HOME>/llm-wiki-vault/wiki/cognition-20261226-jepa-round9-tworoom-predictor-consumption.md` — 18475 B — home
- 写出（不计输入）：`/S1/verify_s1.json`

### S1_SEEDS/verify_pool.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：collections, hashlib, json, pathlib, sys
- 输入：
  - `round9/S1_SEEDS/evidence/JEPA-Training/README.md` — 1224 B — casedir/suffix
  - `round9/S1_SEEDS/evidence/CHECKPOINTS_SHA256.txt` — 5748 B — casedir/suffix
  - `round9/S1_SEEDS/evidence/checkpoints_meta/intact/single_task/seed3073/pusht/config.yaml` — 1238 B — casedir/suffix (6 alts)
  - `round9/S1_SEEDS/evidence/gh_TRAINING.md` — 4416 B — casedir/suffix
  - `round9/S1_SEEDS/seed_pool.json` — 187286 B — casedir/exact
  - `round9/S1_SEEDS/evidence/checkpoints_meta/intact/single_task/seed3073/pusht/training_config.json` — 1057 B — casedir/suffix (6 alts)
  - `round9/S1_SEEDS/evidence/tree.json` — 50697 B — casedir/suffix

### T3/T3D/recompute/recompute_independent.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：json, math, numpy, scipy, sys
- 输入：
  - `round9/T3/T3D/evidence/T3D_EVIDENCE.json` — 512428 B — manual
  - `round9/T3/T3D/PREREG_T3D.json` — 3676 B — manual

### U1/recompute_u1.py
- 分类：需外部资产（额外依赖: einops,h5py,hdf5plugin,torch,torchvision）
- import：argparse, einops, h5py, hdf5plugin, json, math, numpy, os, sys, torch, torchvision
- 输入：
  - `round9/E3/download/J_multitask_bundle_epoch_1.pt` — 29225440 B — manual
- 未找到：`H5 = <WINHOME>\user\SADL_repro\hf\datasets\tworoom.h5`

### V1/verify.py
- 分类：需外部资产（额外依赖: PIL）
- import：PIL, json, pathlib, re, subprocess, sys
- 输入：
  - `round9/R7/paired_metrics.json` — 39171 B — round9/exact
  - `round9/R8/paired_metrics.json` — 37255 B — round9/exact
  - `round9/R9_2/paired_metrics.json` — 32279 B — round9/exact
  - `round9/R9_3/paired_metrics.json` — 34010 B — round9/exact
  - `round9/R9_4/R9_4_readings.json` — 226928 B — round9/exact
  - `round9/R9_1/R9_1_readings.json` — 168221 B — round9/exact
  - `round9/R9_0/R9_0_readings.json` — 196676 B — round9/exact
  - `round9/PREREGISTERED.json` — 3587 B — round9/exact
  - `round9/READINGS_ROUND9.json` — 26790 B — round9/exact (2 alts)
  - `round9/V1/cube_alt_comparison.json` — 1656 B — casedir/exact
  - `round9/V1/jepa_round9_progress.mp4` — 6266011 B — casedir/exact
  - `round9/V1/jepa_round9_progress.srt` — 4345 B — casedir/exact
  - `round9/V1/video_manifest.json` — 26202 B — casedir/exact
- 写出（不计输入）：`verification_v1b.json`

### V2/verify.py
- 分类：需外部资产（额外依赖: PIL）
- import：PIL, json, math, numpy, pathlib, re, subprocess, sys, tempfile
- 输入：
  - `round9/V2/probe/probe_metrics.json` — 5053 B — casedir/exact
  - `round9/P8/remote_results/runs/pusht_arm4_zeros/result_seed0/evaluation.txt.json` — 1981146 B — round9/suffix (6 alts)
  - `round9/V2/REPORT.md` — 18598 B — casedir/exact (2 alts)
  - `round9/V2/data.json` — 421336 B — casedir/exact
  - `round9/V2/jepa_v2_sidebyside.mp4` — 3121399 B — casedir/exact
  - `round9/V2/probe/probe_cube.npz` — 5412 B — casedir/template (4 alts)
  - `round9/V2/raw/cube_swap_action/v2_meta.json` — 912 B — casedir/suffix (6 alts)
  - `round9/V2/raw/cube_swap_action/v2_raw.npz` — 35273 B — casedir/suffix (6 alts)
  - `round9/V2/video_manifest.json` — 3191 B — casedir/exact
  - `round9/V2/raw/cube_swap_action/z_frames.npz` — 1888 B — casedir/suffix (6 alts)
  - `round9/V2/raw/cube_alt_bypass/v2_raw.npz` — 29267 B — glob-expand
  - `round9/V2/raw/cube_alt_intact/v2_raw.npz` — 39280 B — glob-expand
  - `round9/V2/raw/cube_alt_swap_action/v2_raw.npz` — 75055 B — glob-expand
  - `round9/V2/raw/cube_bypass/v2_raw.npz` — 12068 B — glob-expand
  - `round9/V2/raw/cube_intact/v2_raw.npz` — 35300 B — glob-expand
  - `round9/V2/raw/pusht_bypass/v2_raw.npz` — 21584 B — glob-expand
  - `round9/V2/raw/pusht_intact/v2_raw.npz` — 36643 B — glob-expand
  - `round9/V2/raw/pusht_swap_action/v2_raw.npz` — 67408 B — glob-expand
  - `round9/V2/raw/reacher_bypass/v2_raw.npz` — 15782 B — glob-expand
  - `round9/V2/raw/reacher_intact/v2_raw.npz` — 50306 B — glob-expand
  - `round9/V2/raw/reacher_swap_action/v2_raw.npz` — 50323 B — glob-expand
  - `round9/V2/raw/tworoom_bypass/v2_raw.npz` — 19683 B — glob-expand
  - `round9/V2/raw/tworoom_intact/v2_raw.npz` — 34969 B — glob-expand
  - `round9/V2/raw/tworoom_swap_action/v2_raw.npz` — 49735 B — glob-expand
  - `round9/V2/raw/cube_alt_bypass/z_frames.npz` — 71783 B — glob-expand
  - `round9/V2/raw/cube_alt_intact/z_frames.npz` — 26858 B — glob-expand
  - `round9/V2/raw/cube_alt_swap_action/z_frames.npz` — 71744 B — glob-expand
  - `round9/V2/raw/cube_bypass/z_frames.npz` — 1888 B — glob-expand
  - `round9/V2/raw/cube_intact/z_frames.npz` — 1888 B — glob-expand
  - `round9/V2/raw/pusht_bypass/z_frames.npz` — 70426 B — glob-expand
  - `round9/V2/raw/pusht_intact/z_frames.npz` — 34822 B — glob-expand
  - `round9/V2/raw/pusht_swap_action/z_frames.npz` — 47198 B — glob-expand
  - `round9/V2/raw/reacher_bypass/z_frames.npz` — 49778 B — glob-expand
  - `round9/V2/raw/reacher_intact/z_frames.npz` — 45509 B — glob-expand
  - `round9/V2/raw/reacher_swap_action/z_frames.npz` — 42785 B — glob-expand
  - `round9/V2/raw/tworoom_bypass/z_frames.npz` — 71604 B — glob-expand
  - `round9/V2/raw/tworoom_intact/z_frames.npz` — 23297 B — glob-expand
  - `round9/V2/raw/tworoom_swap_action/z_frames.npz` — 28303 B — glob-expand
- 写出（不计输入）：`verification.json`

### VIZ/verify.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：__future__, collections, datetime, hashlib, html, json, pathlib, re, sqlite3, sys
- 输入：
  - `round9/PREREGISTERED.json` — 3587 B — workdir/exact
  - `round9/READINGS_ROUND9.json` — 26790 B — workdir/exact
  - `round9/ASSETS_ROUND9.json` — 4228044 B — workdir/exact
  - `round9/Z3_REPORT.md` — 5242 B — workdir/exact
  - `round9/VERIFY_ROUND9.json` — 553 B — workdir/exact
  - `round9/Z4_REPORT.md` — 8316 B — workdir/exact
  - `<HOME>/work/intactzero-full-20261225/HANDOFF_20261226_round8_v2.md` — 15617 B — workdir/exact
  - `round9/VIZ/data.json` — 152544 B — casedir/exact
  - `<HOME>/.hermes/state/deviations.jsonl` — 254159 B — home
  - `<HOME>/.hermes/state/jepa_round9_cognition_evidence_20261226.md` — 8609 B — home
  - `<HOME>/.hermes/state/jepa_round9_orchestration_methodology_evidence_20261227.md` — 9961 B — home
  - `<HOME>/.hermes/state/jepa_round9_pusht_cognition_evidence_20261226.md` — 12271 B — home
  - `<HOME>/.hermes/state/jepa_round9_recall_results_20261226.json` — 10252 B — home
  - `<HOME>/.hermes/state/panel_jepa_round9_route_a_J3_20261226_1949.md` — 34640 B — home
  - `round9/PREREGISTERED.json` — 3587 B — manual
  - `round9/R1/REPORT.md` — 6414 B — manual
  - `round9/R1/recompute.json` — 5541 B — manual
  - `<HOME>/work/intactzero-full-20261225/round2/A2/RESULT.md` — 4872 B — manual
  - `<HOME>/work/intactzero-full-20261225/round2/A2/audit.json` — 1625 B — manual
  - `<HOME>/work/intactzero-full-20261225/round7/PC1/REPORT.md` — 9094 B — manual
  - `<HOME>/work/intactzero-full-20261225/round7/H3/verification.json` — 91058 B — manual
  - `<HOME>/.hermes/state/panel_jepa_round9_route_a_J3_20261226_1949.md` — 34640 B — manual
  - `<HOME>/team_kanban/kanban/boards/team-jepa-20261226/kanban.db` — 1388544 B — manual
  - `<HOME>/.hermes/state/deviations.jsonl` — 254159 B — manual
  - `<HOME>/work/intactzero-full-20261225/HANDOFF_20261226_round8_v2.md` — 15617 B — manual
  - `round9/R2/REPORT.md` — 6800 B — manual
  - `round9/R2/verification.json` — 9248 B — manual
  - `round9/R4/REPORT.md` — 5747 B — manual
  - `round9/R4/verification.json` — 26490 B — manual
  - `round9/R5/REPORT.md` — 7926 B — manual
  - `round9/R5/verification.json` — 15815 B — manual
  - `round9/R6/REPORT.md` — 8857 B — manual
  - `round9/R6/verification.json` — 17113 B — manual
  - `round9/R6/paired_metrics.json` — 41020 B — manual
  - `round9/R7/REPORT.md` — 11992 B — manual
  - `round9/R7/verification.json` — 15310 B — manual
  - `round9/R7/paired_metrics.json` — 39171 B — manual
  - `round9/R8/REPORT.md` — 13800 B — manual
  - `round9/R8/verification.json` — 15059 B — manual
  - `round9/R8/paired_metrics.json` — 37255 B — manual
  - `round9/READINGS_ROUND9.json` — 26790 B — manual
  - `round9/ASSETS_ROUND9.json` — 4228044 B — manual
  - `round9/Z3_REPORT.md` — 5242 B — manual
  - `round9/VERIFY_ROUND9.json` — 553 B — manual
  - `round9/Z4_REPORT.md` — 8316 B — manual
  - `round9/Z4/selfcheck.log` — 432 B — manual
  - `<HOME>/.hermes/state/jepa_round9_cognition_evidence_20261226.md` — 8609 B — manual
  - `<HOME>/.hermes/state/jepa_round9_recall_results_20261226.json` — 10252 B — manual
  - `<HOME>/.hermes/state/jepa_round9_pusht_cognition_evidence_20261226.md` — 12271 B — manual
  - `<HOME>/.hermes/state/jepa_round9_orchestration_methodology_evidence_20261227.md` — 9961 B — manual

### WRITEUP_20261228/recompute_writeup.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：hashlib, json, os, re, sys
- 输入：
  - `round9/E1/REPORT.md` — 17059 B — round9/exact
  - `round9/E2/REPORT.md` — 16849 B — round9/exact
  - `round9/E4/E4_REPORT.md` — 19805 B — round9/exact
  - `round9/E4/E4_RESULT.txt` — 7670 B — round9/exact
  - `round9/G2/REPORT.md` — 13900 B — round9/exact
  - `round9/P10/REPORT.md` — 40134 B — round9/exact
  - `round9/P5B/REPORT.md` — 15907 B — round9/exact
  - `round9/P6/REPORT.md` — 22953 B — round9/exact
  - `round9/P9/REPORT.md` — 23927 B — round9/exact
  - `round9/PAPER/PAPER_JEPA_ROUND9_20261227.md` — 67264 B — round9/exact
  - `round9/PAPER/PAPER_JEPA_ROUND9_20261227.pdf` — 1833616 B — round9/exact
  - `round9/PAPER/verify_paper.json` — 216 B — round9/exact
  - `round9/WRITEUP_20261228/PAPER_TODO.md` — 13740 B — casedir/exact
  - `round9/S1_SEEDS/SEED_POOL.md` — 34715 B — round9/exact
  - `round9/T3/T3D/CONCLUSION.txt` — 392 B — round9/exact
  - `round9/T3/T3D/REPORT.md` — 7277 B — round9/exact
  - `round9/T3/T3D/recompute/recompute_stdout.txt` — 607 B — round9/exact
  - `round9/T3/T3_PANEL_VERDICT.md` — 5792 B — round9/exact
  - `round9/WRITEUP_20261228/WRITEUP.md` — 30332 B — casedir/exact
- 写出（不计输入）：`verify_writeup_result.json`

### recompute_assets_index.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：datetime, hashlib, json, os, re, sys, time
- 输入：
  - `round9/ASSETS_INDEX.md` — 75831 B — casedir/exact (2 alts)
  - `round9/ASSETS_ROUND9.json` — 4228044 B — casedir/exact (2 alts)
  - `round9/HANDOFF_20261228_round9_v2.md` — 13855 B — casedir/exact (2 alts)
  - `<HOME>/.hermes/skills/governance/pulsed-orchestration/SKILL.md` — 20829 B — home
  - `<HOME>/.hermes/skills/governance/pulsed-orchestration/references/panel-and-pool-operations.md` — 2038 B — home
  - `<HOME>/.hermes/skills/governance/pulsed-orchestration/references/vault-write-gates.md` — 2331 B — home
  - `<HOME>/.hermes/templates/HANDOFF_TEMPLATE.md` — 2309 B — home

### verify_round9.py
- 分类：可跑（仅 stdlib+numpy/scipy，输入均在本机可定位）
- import：argparse, hashlib, json, math, os, pathlib, re, statistics, sys, traceback
- 输入：
  - `round9/ASSETS_ROUND9.json` — 4228044 B — casedir/exact (2 alts)
  - `round9/R1/recompute.json` — 5541 B — casedir/exact (2 alts)
  - `round9/R1/tworoom_source_probe.txt` — 133027 B — casedir/exact (2 alts)
  - `round9/R2/REPORT.md` — 6800 B — casedir/exact (2 alts)
  - `round9/R2/paired_metrics.json` — 18613 B — casedir/exact (2 alts)
  - `round9/R2/verification.json` — 9248 B — casedir/exact (3 alts)
  - `round9/R4/PREREGISTERED.json` — 4424 B — casedir/exact (2 alts)
  - `round9/R4/REPORT.md` — 5747 B — casedir/exact (2 alts)
  - `round9/R4/paired_metrics.json` — 43950 B — casedir/exact (2 alts)
  - `round9/R4/verification.json` — 26490 B — casedir/exact (3 alts)
  - `round9/R5/PREREGISTERED.json` — 7623 B — casedir/exact (2 alts)
  - `round9/R5/REPORT.md` — 7926 B — casedir/exact (2 alts)
  - `round9/R5/paired_metrics.json` — 39036 B — casedir/exact (2 alts)
  - `round9/R5/verification.json` — 15815 B — casedir/exact (3 alts)
  - `round9/READINGS_ROUND9.json` — 26790 B — casedir/exact (3 alts)
  - `<HOME>/work/intactzero-full-20261225/round7/ASSETS_ROUND8.json` — 56105 B — workdir/exact
- 写出（不计输入）：`VERIFY_ROUND9.json`

