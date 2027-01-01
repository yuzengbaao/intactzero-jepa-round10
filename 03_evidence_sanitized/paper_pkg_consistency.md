# 论文 v2 复现包相关陈述 × 实物 逐条核对（2027-01-01）

对象：`PAPER_ROUND10_REWRITE_v2.md`（只读） → `PAPER_ROUND10_REWRITE_v3.md`（本轮产出）
判据：陈述与磁盘实物（tar / 文件系统 / 包检 JSON / 脚本矩阵）逐条比对；真值口径见
`evidence/verify_pkg_result_v7.json`、`evidence/script_run_matrix_v7.json`、
`evidence/u1_ws_result.json`、`evidence/removed_scripts_v20261231.json`、
`REPRO_PKG/README.md`、`REPRO_PKG/FAILURES.md`、`evidence/pkg_cleanup_report.md`。

## 0 实物复核（本轮亲测，非抄数）

| 项 | 本轮实测 | 来源/命令 |
|---|---|---|
| tar 字节数 | 881,923,879 | `stat -c '%s' REPRO_PKG.tar.gz` |
| tar sha256 | `0703c770f43a12f2a300344272a1e0b59d08fd5f0e1f03e0809b87ac74af0d2e`（前 16 位 `0703c770f43a12f2`） | `sha256sum REPRO_PKG.tar.gz` |
| tar 载荷条数 | 4000（不含根部 `manifest.json`） | `tar tzf REPRO_PKG.tar.gz \| wc -l` |
| 包目录文件数 | 4001（4000 + 根部 `manifest.json`） | `find REPRO_PKG -type f \| wc -l` |
| manifest 登记 | 4000 个文件，`n_files=4000`，`entry=run_all.py`，`manifest.json` 不在 files 内 | `REPRO_PKG/manifest.json` |
| 包检 | `overall=PASS`，rc=0，P1–P5 全 PASS（P1 4000/4000、P3 扫描 1232 文件 0 命中、P4 tar sha 一致） | `evidence/verify_pkg_result_v7.json` |
| 单入口 run_all.py | rc=0，5.089s；S1 4000/4000 一致、S2 11 卡 PASS / 2 卡 SKIP（T3D、V3）、S3 88/88 一致 | `verify_pkg_result_v7.json` `checks.P2.run` |
| 复算脚本 | 43 个（矩阵 43 行，均在包内存在）；rc=0 42，rc=1 1（`U1/recompute_u1.py`） | `evidence/script_run_matrix_v7.json` |
| U1 外部实跑 | rc=0，device=cuda，115 clips，anchor_pred 0.4824 / pers 0.1927，122.3s | `evidence/u1_ws_result.json` |
| 移出脚本 | 10 个（8 类①缺输入 + 2 类⑤需全资产树），4011→4001 文件 | `evidence/removed_scripts_v20261231.json`；实物在 `evidence/removed_scripts/`（10 个文件） |
| 逐局 sidecar | 88 个 `*evaluation.txt.json` | `find REPRO_PKG -name "*evaluation.txt.json" \| wc -l` |
| 包内 .py | 182 个（43 复算 + 支持模块）；README 分类表 181 行 + `run_all.py` | `find REPRO_PKG -name "*.py" \| wc -l`；`verify_pkg_result_v7.json` `P2.script_class_table` |
| requirements.txt | numpy/scipy/scikit-learn/torch/torchvision/h5py/einops/pillow | `REPRO_PKG/requirements.txt` |

## 1 逐条对照

状态：一致 / 不一致 / 缺（文档未写但实物有、且影响读者理解）。

| # | 论文行（v2 → v3） | 陈述（摘） | 实物 | 判定 |
|---|---|---|---|---|
| 1 | L19 → L19 | PRISMA「源、日期与查询式随复现包」 | 包内有 `PAPER_RULES/patches/P0-2_related_work.md`（源/查询正则）、`screen_p0_2.py`、`p0_2_screening_counts.json`（392/40/37）、`p0_2_meta_snapshot.json`（`fetched_at` 2026-12-28T16:56:55） | 一致 |
| 2 | L60 → L60 | R1 独立复算（未复用旧脚本） | `REPRO_PKG/R1/recompute.py` 在包内，v7 rc=0 | 一致 |
| 3 | L68 → L68 | 各卡独立 `verify.py` 均 rc=0（R9-2 140、R9-3 87、R9-4 34、V1b 47） | v7：`R9_2/verify.py`、`R9_3/verify.py`、`R9_4/verify.py`、`V1/verify.py` 均 rc=0；run_all S2 读数 140/87/34/47 全 PASS | 一致 |
| 4 | L192 → L192 | E1 独立复算 185 项、0 失败 | v7 `E1/verify.py` rc=0，n_checks=185 n_failed=0 | 一致 |
| 5 | L204 → L204 | U1 独立复算脚本不 import E4 adapter、strict 重建 | `REPRO_PKG/U1/recompute_u1.py` 自建 module 类，无 E4 adapter import；v7 包内 rc=1（外部资产守卫） | 一致（脚本归属说明不受影响） |
| 6 | L210 → L210 | M2 独立复算 188 项、0 失败 | v7 `M2/verify.py` rc=0，n_checks=188 n_failed=0 | 一致 |
| 7 | L229 → L229 | T3D 独立复算 39/39 | v7 `T3/T3D/recompute/recompute_independent.py` rc=0，输出 `COMPARE 39/39 match`；包内 `T3/T3D/REPORT.md` 同；但 `T3D/verification.json` 未随包（run_all S2 SKIP） | 一致（附注见 #13） |
| 8 | L280 → L280 | 逐局 sidecar 88 个，未改写、未裁剪 | 包内 88 个 `*evaluation.txt.json`；run_all S3 88/88 一致 | 一致 |
| 9 | L280 原句 | 「全部独立复算脚本……随复现包提供」 | 实物 43 个（原 53 个中 10 个按 2026-12-31 裁决移出到 `evidence/removed_scripts/`，未删除） | **不一致** → v3 改为「43 个独立复算脚本」，并交代 53→43 与 10 个去向/理由 |
| 10 | L280 原句 | 「截至本版代码快照与匿名包尚未生成，tar SHA-256 未提供」 | 包已生成：tar 881,923,879 B，sha256 `0703c770f43a12f2…`；包检五项 PASS rc=0 | **不一致** → v3 改为已落盘口径（tar 指纹、4000+1 文件、五项 PASS） |
| 11 | L280 原句 | 「复算只需 Python 3.10 与 numpy/scipy 读已落盘 JSON，不需 GPU」 | `run_all.py` 只需 stdlib+numpy/scipy；但 8 个复算脚本需 torch/sklearn/PIL/h5py（requirements.txt），U1 需 GPU+外部 H5+权重包 | **不一致** → v3 限定为「包级单入口 run_all.py 只需……」并写明 42/43 包内 rc=0、U1 外部资产实跑 rc=0 |
| 12 | L280 原句 | 「单入口脚本」仅提一个 | 实物两条入口：`run_all.py`（S1–S3）与 `reproduce_all.sh`（29 步链，随包） | **缺** → v3 列明两条 |
| 13 | L329 原句 | 仅以 `reproduce_all.sh` 为「单入口」；未提包级入口与 S2 两卡 SKIP | 包级入口 run_all.py rc=0；S2 对 T3D、V3 记 SKIP（两卡 `verification.json` 未随包） | **缺** → v3 补 run_all.py 口径与 T3D/V3 SKIP 说明（数值仍指向包内 REPORT/selftest_output） |
| 14 | L329 原句 | `verify_p0_4.py` 为「独立验收脚本」，FAILED=5 失败项含「匿名包……尚未生成」 | 该脚本已按 2026-12-31 裁决移出包，留档于 `evidence/removed_scripts/PAPER_RULES/patches/verify_p0_4.py`；原 FAILED=5 读数保留在 `FAILURES.md` §1（属 2026-12-28 时点读数） | **不一致（现状口径）** → v3 保留读数原文，补「已移出包外留档」与出处 |
| 15 | L335 → L335 | V1b `verify.py` 47 项 0 failed | v7 `V1/verify.py` rc=0，`VERIFY_CHECKS=47 FAILED=0` | 一致 |
| 16 | L339 → L339 | V3 单文件 4,760,171 B，离线自测 34/34 | 包内 `V3/selftest_output.json`：bytes=4760171，34/34 pass；`V3/REPORT.md` 34/34；HTML 本体未随包（论文未声称随包） | 一致（仅记录 HTML 未随包） |

统计：一致 10 条；**不一致 4 条**（#9、#10、#11、#14）；**缺 2 条**（#12、#13）。

## 2 v3 改动（只改上述不一致/缺，未动任何读数、判据、边界句）

| 处 | v3 行 | 原行 | 改动理由 |
|---|---|---|---|
| 1 | L280 | L280 | §8 数据与代码可得性整段按实物改写：43 脚本、两条入口、tar 指纹与 4000+1 文件、五项 PASS、42/43 包内 rc=0 + U1 外部 rc=0、10 个移出脚本去向与理由、`run_all.py` 依赖口径 |
| 2 | L329 | L329 | 附录 B 复现与校验入口：补 `run_all.py`（S1–S3 rc=0、T3D/V3 SKIP）、`reproduce_all.sh` 29 步需外部资产、`verify_p0_4.py` 已移出包外留档（FAILED=5 读数原样保留） |

合计 2 处段落改写，涉及 6 处不一致/缺口条目；其余 419 行逐字节与 v2 相同（`diff` 仅 280、329 两行）。
未改：任何实验读数、边界句、负结果、判据、阈值；未新增实验。

## 3 复算与渲染

- `verify/recompute_structure.py --md PAPER_ROUND10_REWRITE_v3.md --json-out evidence/recompute_v3.json` → rc=0，六项 PASS：
  结果子节 8（≤8）、表行 74（≤120）、正文 CJK 7461（≤11833）、摘要 CJK 260（≤300）、泄露 0、图片 1（≥1）。
- `verify/render_v3.py` → `PAPER_ROUND10_REWRITE_v3.pdf`，1,641,239 B，18 页，sha256 `fd0accc0224404d8…`；
  `verify/check_v3.py` → `VERDICT=PASS`（A4、无空页、无 U+FFFD、CJK 全部可解码、37/37 参考文献、1 图在第 5 页）。

## 4 遗留观察（不属本轮改动范围）

- `REPRO_PKG/README.md` 的脚本分类说明以 v4 分类快照为表内标签（正文已加最终矩阵 v7 说明），属包内文档的历史标注；论文已按 v7 口径写。
- `REPRO_PKG/run_all.py` 模块 docstring 仍写「53 个脚本无一可独立跑通」（历史口径），实际 43 个中 42 个 rc=0；包内文档不改，论文不引用该 docstring。
- `REPRO_PKG/FAILURES.md` §3 标题「53 个独立复算脚本——包内无一 rc=0」为 v4 时点读数，§10 已由 v7 最终矩阵覆盖；论文引用 §9/§10 口径。
- `V3/jepa_v2_player_standalone.html`（4,760,171 B）未随包，包内仅 `REPORT.md` + `selftest_output.json`；论文未声称其随包。
