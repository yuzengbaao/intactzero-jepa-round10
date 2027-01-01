# VERIFY_GUIDE_sanitized —— 在公开仓库上独立复算（含真实输出）

> 仓库：`https://github.com/yuzengbaao/intactzero-jepa-round10`
> 运行环境：`/usr/bin/python3.10`、CPU（`CUDA_VISIBLE_DEVICES=""`）、干净目录（`git archive HEAD` 解出）
> 复算时点：2027-01-01 ｜ 本文件记录的命令均在干净目录**原样跑过**，真实输出贴在下方。
> 输出里本机绝对路径/主机名按 `PATH_MAP.md` 规则置换为占位符；其余逐字未改。
> 判据、阈值、读数与交付根 `VERIFY_GUIDE.md` 一致（阈值未动）。

```bash
git clone https://github.com/yuzengbaao/intactzero-jepa-round10.git
cd intactzero-jepa-round10
export R=$PWD
```

---

## §0 合并分卷并核整包指纹

```bash
cd "$R/02_repro_pkg" && sh MERGE.sh; echo "MERGE_RC=$?"
sha256sum REPRO_PKG.tar.gz
```

**真实输出**

```
REPRO_PKG.tar.gz.part001: OK
REPRO_PKG.tar.gz.part002: OK
REPRO_PKG.tar.gz.part003: OK
REPRO_PKG.tar.gz.part004: OK
REPRO_PKG.tar.gz.part005: OK
REPRO_PKG.tar.gz.part006: OK
REPRO_PKG.tar.gz.part007: OK
REPRO_PKG.tar.gz.part008: OK
REPRO_PKG.tar.gz.part009: OK
REPRO_PKG.tar.gz.part010: OK
REPRO_PKG.tar.gz: OK
MERGE_RC=0
0703c770f43a12f2a300344272a1e0b59d08fd5f0e1f03e0809b87ac74af0d2e  REPRO_PKG.tar.gz
```

判据：`MERGE_RC=0`、11 行 `OK`；合并件 sha256 = `0703c770…`（与 `manifest.json` 的 `tar.sha256` 相同；
实测 `881,923,879` 字节）。耗时实测 19.8 s（`cat` + `sha256sum -c`）。

## §1 核 manifest

`manifest.json` 不随 tar 打包（`payload_excludes`），在 `02_repro_pkg/` 里单独提供：

```bash
/usr/bin/python3.10 -c "
import json,hashlib
m=json.load(open('$R/02_repro_pkg/manifest.json'))
print('n_files',m['n_files'],'len',len(m['files']),'entry',m['entry'])
print('manifest_sha256',hashlib.sha256(open('$R/02_repro_pkg/manifest.json','rb').read()).hexdigest())"
```

**真实输出**

```
n_files 4000 len 4000 entry run_all.py
manifest_sha256 20db8d296ec5c681941d7ffb1b6ff91e95e1c14e7106a7929d4b465a18ec8e1a
```

## §2 解包 + 五项校验（P1–P5）

```bash
mkdir -p /tmp/iz_unpack && tar xzf "$R/02_repro_pkg/REPRO_PKG.tar.gz" -C /tmp/iz_unpack
find /tmp/iz_unpack -type f | wc -l          # 解出 4000 个文件
cp "$R/02_repro_pkg/manifest.json" /tmp/iz_unpack/REPRO_PKG/manifest.json   # P1 需要包描述符在包根
/usr/bin/python3.10 "$R/04_verify_portable/verify_package.py" \
  --pkg /tmp/iz_unpack/REPRO_PKG \
  --tar "$R/02_repro_pkg/REPRO_PKG.tar.gz" \
  --json-out /tmp/iz_verify.json; echo "RC=$?"
```

**真实输出**

```
REPRO_PKG
4000
========================================================================
verify_package.py  pkg=<HOME>/.hermes/cache/scratch/cleanverify_20270101/unpack/REPRO_PKG
tar=<HOME>/.hermes/cache/scratch/cleanverify_20270101/repo/02_repro_pkg/REPRO_PKG.tar.gz
========================================================================
[P1] 完整性  PASS
[P2] 可跑性  PASS
[P3] 匿名化  PASS
[P4] 校验   PASS
[P5] 诚实   PASS
------------------------------------------------------------------------
OVERALL: PASS  (exit 0)
json-out: /tmp/iz_verify.json
RC=0
```

机器读数（`--json-out` 的关键字段）：

```
overall PASS exit 0
P1 PASS manifest_files 4000 checked 4000
P2 PASS entry run_all.py run_rc 0 dur 9.079 import_problems 0
P3 PASS scanned 1232 hits 0 skipped_bin 2769
P4 PASS tar_sha 0703c770f43a12f2
P5 PASS bytes 26211
```

判据：`RC=0`、五项全 `PASS`、`OVERALL: PASS`；P1 核 4000 件（字节数 + sha256）、
P2 只在 stdlib ∪ {numpy, scipy} 内跑单入口 `run_all.py` 且 rc=0、P3 文本件 0 命中、
P4 tar sha 与 manifest 一致、P5 `FAILURES.md` 存在且非空（26,211 B）。
（`verify_package.py` 与交付方原件同参数同读数；仅耗时与路径串不同。）

## §3 论文六项结构复算

判据冻结件：`04_verify_portable/baseline/PREREG_20261230.sanitized.md §3`（阈值不在脚本里改）。
旧稿基线由 `baseline/PAPER_JEPA_ROUND9_20261230.sanitized.md` 提供（脱敏副本，姓名 token 用
2 个 CJK 字符占位以保持正文 CJK 计数不变）。

```bash
/usr/bin/python3.10 "$R/04_verify_portable/recompute_structure.py" \
  --md "$R/01_paper/PAPER_ROUND10_REWRITE_v3.md" \
  --json-out /tmp/iz_recompute.json; echo "RC=$?"
```

**真实输出**

```
md: <HOME>/.hermes/cache/scratch/cleanverify_20270101/repo/01_paper/PAPER_ROUND10_REWRITE_v3.md
baseline body_cjk=19723 -> limit=11833
  h2_count               value=13       INFO
  h3_count               value=16       INFO
  results_subsections    value=8        PASS (thr <= 8)
  table_rows             value=74       PASS (thr <= 120)
  body_cjk               value=7461     PASS (thr <= 11833)
  images                 value=1        PASS (thr >= 1)
  abstract_cjk           value=260      PASS (thr <= 300)
  leak_hits              value=0        PASS (thr == 0)
overall_pass=True exit_code=0
RC=0
```

判据：`overall_pass=True`、`RC=0`，六项有阈值量逐项与交付根 `VERIFY_GUIDE.md §1` 一致
（8 / 74 / 7461 / 1 / 260 / 0）；基线 `19723 → limit 11833` 一致。

## §4 发布索引 / 指纹自校验

```bash
/usr/bin/python3.10 "$R/04_verify_portable/verify_published_index.py"; echo "RC=$?"
```

**真实输出**

```
01_paper checked=4 bad=0
02_repro_pkg parts=10 bad=0 (merged sha 见 manifest.tar.sha256)
03_evidence_sanitized checked=105 bad=0
04_verify_portable checked=27 bad=0
05_cognition_sanitized checked=4 bad=0
sensitive_scan files=145 hits=0
TOTAL bad=0
RC=0
```

判据：`TOTAL bad=0`、`RC=0`、敏感扫描 0 命中。它逐行核各 `INDEX.md` 的字节数/sha256，
并用 P3 同款词边界规则扫脱敏目录（64 位十六进制摘要先置换再扫，避免摘要位串误判）。

## §5 阴性对照（证明校验器有判别力）

`pkg_neg` 夹具本身是「故意含被禁路径」的测试向量，不能原样入库；由生成器还原，
归档逐字节 = 交付方原件（sha256 `de0420e7…`）。

```bash
/usr/bin/python3.10 "$R/04_verify_portable/make_neg_fixture.py" \
  --out /tmp/iz_neg --tar /tmp/iz_neg.tar.gz | tail -2
/usr/bin/python3.10 "$R/04_verify_portable/verify_package.py" \
  --pkg /tmp/iz_neg --tar /tmp/iz_neg.tar.gz; echo "RC=$?"
```

**真实输出**

```
tar: /tmp/iz_neg.tar.gz de0420e720d91a8fc7178fe1f904b7e4a2141c94f0279af840de47d4785c0fee matches_orig=True
files_bad=0
========================================================================
verify_package.py  pkg=/tmp/iz_neg
tar=/tmp/iz_neg.tar.gz
========================================================================
[P1] 完整性  FAIL
[P2] 可跑性  PASS
[P3] 匿名化  FAIL
[P4] 校验   PASS
[P5] 诚实   PASS
------------------------------------------------------------------------
FAIL 明细:
  - P1: manifest 未登记文件: data/measurements.json
  - P3: 匿名化命中 1 处: notes/leak.md:3 命中「<HOME>/」
------------------------------------------------------------------------
OVERALL: FAIL  (exit 2)
RC=2
```

判据：`RC=2`、被拦项为 P1（未登记文件）与 P3（匿名化命中，测试向量中的绝对路径前缀，
文本已按占位符显示）；P4/P5 PASS，与交付根 `NEG_CONTROL` 同结论。

## §6 43 个包内脚本矩阵（本轮未在干净目录全量重跑）

全量重跑上一轮实测 1919.5 s（≈32 分钟），本轮干净目录验证只做五项校验 + 结构复算 + 索引核验。
逐脚本读数已在 `03_evidence_sanitized/script_run_matrix_v7.json`（43 行；`rc=0` 42 个，
`rc=1` 仅 `U1/recompute_u1.py` 外部资产守卫）。需要复跑时：

```bash
export IZ_R10="$R"            # 仓库根（需先按 §2 解出 REPRO_PKG 到 $R/REPRO_PKG）
/usr/bin/python3.10 "$R/04_verify_portable/run_matrix_v7_delivery.py"
```

（该脚本时间较长；`U1` 需 <HOST> GPU 工作站的外部数据集与权重，CPU 上 rc=1 属预期。）

## §7 与交付根 `VERIFY_GUIDE.md` 的差异

- 路径默认值：`04_verify_portable` 的脚本改为仓库相对路径或环境变量
  （`IZ_R10` / `IZ_REPRO_PKG` / `IZ_DELIVERY_ROOT` / `IZ_OLD_DRAFT` / `IZ_PREREG` 等）。
- `verify_asset_index.py` 仍面向交付方原始五目录布局；本仓库用 `verify_published_index.py` 代替。
- 判据、阈值、读数均未改；详见 `PATH_MAP.md` 与 `GAPS.md`。
