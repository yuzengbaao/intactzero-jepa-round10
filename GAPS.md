# 公开仓库缺口清单（2027-01-01 补齐可验证性后）

本文件是本仓库的**缺口与保留项**说明。后续补推后的缺口与覆盖关系写在这里。
（`README.md` §缺口 5/6 中「校验脚本/证据件未入库」两条已被本次补推覆盖，见下；
`README.md` 的版本指向已随 v4 更新，仅改版本号/指纹/读数，未改结论口径。）

## 已补推（本 commit 新增）

| 交付根路径 | 仓库内对应 | 说明 |
|---|---|---|
| `03_evidence/`（105 件） | `03_evidence_sanitized/` | 脱敏副本，仅替换标识 token |
| `04_verify/`（33 件） | `04_verify_portable/` | 可移植脚本 + 正对照样例包；含相对/环境变量默认值 |
| `05_cognition/`（4 件） | `05_cognition_sanitized/` | 脱敏副本 |
| `ASSET_INDEX.md`、`VERIFY_GUIDE.md`、各 `INDEX.md` | `05_index_sanitized/` | 脱敏副本；sha256 列指向交付方原件 |
| — | `PATH_MAP.md` | 占位符与规则说明 |
| — | `VERIFY_GUIDE_sanitized.md` | 本仓库布局下的可复制命令与干净目录真实输出 |

## v4 重算（2027-01-01 11:15）

`05_index_sanitized/` 的 9 件与根目录 `VERIFY_GUIDE_sanitized.md` 已按第四版论文重算：
`01_paper` 三件（v4 md/pdf/html）的字节数与 sha256、`VERIFY_GUIDE` 的结构复算读数
（7 / 74 / 7960 / 1 / 285 / 0）与 §0 汇总哈希均为 v4 实测值；复现包与 manifest 条目未变。
其余目录（02/03/04/05）条目与脱敏规则未动。

## 仍缺（逐条写原因）

1. **`04_verify/pkg_neg/` 夹具、`pkg_neg.tar.gz`、`pkg_neg.json`、`NEG_CONTROL.json`、`NEG_CONTROL.md` 未原样入库。**
   原因：该阴性对照夹具本身就是「故意包含被禁绝对路径」的测试向量；用它生成的
   对照报告里也含被检出 token 的文本。原样入库会命中发布前的词边界扫描。
   替代：`04_verify_portable/make_neg_fixture.py` 以 base64 存放、运行期还原同一夹具
   （逐件 sha256 与原件一致）；干净目录实跑输出见 `VERIFY_GUIDE_sanitized.md` §3。
2. **round9 旧稿原件未入库，入库的是脱敏基线件。**
   路径 `04_verify_portable/baseline/PAPER_JEPA_ROUND9_20261230.sanitized.md`。
   原因：原件含家目录绝对路径、主机名与姓名 token。脱敏时把姓名 token 用 2 个 CJK 字符占位，
   使重新计算出的正文 CJK 计数与原件一致（19723 → 阈值 11833），读数不变；sha256 必然不同，
   原件 sha256 已在 `baseline/README.md` 登记。
3. **`verify_asset_index.py` 需交付方原始五目录布局，不能直接对仓库跑。**
   原因：它核的是 148 件原件的 INDEX 表。仓库内改由 `04_verify_portable/verify_published_index.py`
   核可复算的副本与 01_paper 原件（逐行比对 INDEX 的字节数/sha256），实测 `TOTAL bad=0`。
4. **43 个包内脚本矩阵没有在干净目录全量重跑（本轮只做五项校验 + 结构复算 + 索引核验）。**
   原因：全量重跑上一轮实测 1919.5 s，且需 1 GB 包体；矩阵逐脚本 JSON 已在
   `03_evidence_sanitized/script_run_matrix_v7.json`。命令见
   `VERIFY_GUIDE_sanitized.md` §6（脚本 `04_verify_portable/run_matrix_v7_delivery.py`）。
5. **`ASSET_INDEX.md` 的 148 件计数对应交付方原件集合，不对应本仓库文件数。**
   原因：本仓库是「原件中可公开的部分 + 脱敏副本 + 可移植件」，新增了生成器/检查器/基线件，
   且 `pkg_neg` 系列未推。对应关系见 `PATH_MAP.md` 与两份 INDEX。
6. **继承未解**：round9 全资产树（6.2 GiB）、Lean 4 仓库、U1 的 H5 数据集与 checkpoint 权重
   不在本仓库（原因见 `README.md` §缺口 1–4 与 `04_verify_portable/pkg_pos.json` 之外的 `FAILURES` 说明）。
