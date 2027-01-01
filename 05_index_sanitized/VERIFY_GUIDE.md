# VERIFY_GUIDE —— 独立验证：可复制命令与判据


> **脱敏副本**：仅替换家目录绝对路径与主机名等标识 token（见 `PATH_MAP.md`）；读数、阈值未动。
> 本仓库的可运行指南见根目录 `VERIFY_GUIDE_sanitized.md`（命令与真实输出按仓库布局重跑）。


> 资产根：`<WORK>/DELIVERY_20270101/`
> 生成时点：2027-01-01T09:00:00+08:00 ｜ 重算：2027-01-01T11:10:40+08:00（按 v4）
> 本指南里的每一条命令都在本次交付里**原样跑过**，真实输出贴在命令下方；未在本指南重跑的项单独标注。

```bash
export P=<WORK>/DELIVERY_20270101
cd "$P"
```

通用判据：**命令 rc 与文中 `RC=` 一致、输出与文中一致**。不一致就是交付被改过或环境缺失，先停下核对。

---

## §0 清单完整性（交付根自身的指纹）

**命令**

```bash
cd "$P"
for d in 0[1-5]_*; do printf '%s files=%s rows=%s\n' "$d" \
  "$(find $d -type f ! -name INDEX.md | wc -l)" "$(grep -c '^| [0-9]' $d/INDEX.md)"; done
find 0[1-5]_* -type f ! -name INDEX.md -print0 | sort -z | xargs -0 sha256sum | sha256sum
```

**真实输出**

```
01_paper files=4 rows=4
02_repro_pkg files=2 rows=2
03_evidence files=105 rows=105
04_verify files=33 rows=33
05_cognition files=4 rows=4
781e57d1579898bce8e22f0b9ee40de6c0b7c1b34e85c68ee2e4726ac35b1887  -
```

**判据**：五个目录的 `files == rows`（每目录 INDEX 行数等于文件数，共 148 件，不含 INDEX 与根级两份说明）；根级汇总哈希 `781e57d1…` 必须等于上一行输出。该哈希绑定了本交付时点；任何增删文件都会变。

逐件核对（逐行解析五个 INDEX 的 路径/字节/sha256 并与磁盘实算比对）：

```bash
cd "$P" && /usr/bin/python3.10 04_verify/verify_asset_index.py; echo "RC=$?"
```

**真实输出**

```
checked=148 bad=0
RC=0
```

单目录原始哈希清单：

```bash
cd "$P/01_paper" && find . -type f ! -name INDEX.md -print0 | sort -z | xargs -0 sha256sum
```

---

## §1 论文六项结构复算

判据冻结件：`../REWRITE_20261230/PREREG_20261230.md §3`（阈值不在脚本里改）。

**命令**

```bash
cd "$P/01_paper"
/usr/bin/python3.10 ../04_verify/recompute_structure.py \
  --md PAPER_ROUND10_REWRITE_v4.md --json-out /tmp/recompute_check.json
echo "RC=$?"
```

**真实输出**

```
md: <WORK>/DELIVERY_20270101/01_paper/PAPER_ROUND10_REWRITE_v4.md
baseline body_cjk=19723 -> limit=11833
  h2_count               value=13       INFO
  h3_count               value=15       INFO
  results_subsections    value=7        PASS (thr <= 8)
  table_rows             value=74       PASS (thr <= 120)
  body_cjk               value=7960     PASS (thr <= 11833)
  images                 value=1        PASS (thr >= 1)
  abstract_cjk           value=285      PASS (thr <= 300)
  leak_hits              value=0        PASS (thr == 0)
overall_pass=True exit_code=0
RC=0
```

**阈值表（PREREG §3 原文口径）**

| 量 | 旧稿基线 | 阈值 | 本次读数 | 判定 |
|---|---|---|---|---|
| 结果章子节数 | 21 | ≤ 8 | 7 | PASS |
| 表格行数（`^|`） | 222 | ≤ 120 | 74 | PASS |
| 正文字数（不含附录与参考文献） | 19723 | ≤ 旧稿 60% = 11833 | 7960 | PASS |
| 图片数 | 0 | ≥ 1 | 1 | PASS |
| 摘要字数 | — | ≤ 300 | 285 | PASS |
| 匿名化泄露命中 | ≥ 2 | = 0 | 0 | PASS |

**加分自检（PDF）**：本轮 PDF 页数为 18（`pymupdf` 直读：`pdf_pages= 18`；第 1 页 chars=1674；`pages_with_U+FFFD= none`）。注：`04_verify/check_v3.py` 为 v3 专用自检脚本（历史件），不适用于 v4。
**判据**：`RC=0`、`overall_pass=True`、六项 `PASS` 与上表逐项一致。

---

## §2 复现包五项校验（P1–P5）

**命令**（包体在源目录、只读；tar 用交付根内的硬链接件）

```bash
cd "$P"
/usr/bin/python3.10 04_verify/verify_package.py \
  --pkg <WORK>/REWRITE_20261230/REPRO_PKG \
  --tar "$P/02_repro_pkg/REPRO_PKG.tar.gz" \
  --json-out /tmp/verify_check.json
echo "RC=$?"
```

**真实输出**

```
========================================================================
verify_package.py  pkg=<WORK>/REWRITE_20261230/REPRO_PKG
tar=<WORK>/DELIVERY_20270101/02_repro_pkg/REPRO_PKG.tar.gz
========================================================================
[P1] 完整性  PASS
[P2] 可跑性  PASS
[P3] 匿名化  PASS
[P4] 校验   PASS
[P5] 诚实   PASS
------------------------------------------------------------------------
OVERALL: PASS  (exit 0)
json-out: /tmp/verify_check.json
RC=0
```

耗时约 25 s（`time` 实测 real 0m24.986s）。

**阴性对照（证明校验器有判别力，不是全放行）**

```bash
/usr/bin/python3.10 04_verify/verify_package.py \
  --pkg 04_verify/pkg_neg --tar 04_verify/pkg_neg.tar.gz
echo "RC=$?"
```

**真实输出**

```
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

**判据**：正例五项 `PASS` + `OVERALL: PASS` + `RC=0`；负例 `RC=2` 且列出被拦项（P1 未登记文件、P3 匿名化命中）。正例的 tar sha256 必须等于 `manifest.json` 的 `tar.sha256`（P4 内部已核）。

---

## §3 43 个脚本矩阵（42 包内 rc=0 + 1 外部资产）

口径：干净副本、`/usr/bin/python3.10`、`CUDA_VISIBLE_DEVICES=`、`HOME=<HOME>`、`PYTHONDONTWRITEBYTECODE=1`、超时 900 s（`P7/verify.py` 1800 s、`F1/verify_f1.py` 600 s）。

### §3.1 清单对数（快，先跑这条）

**命令**

```bash
cd "$P"
/usr/bin/python3.10 - <<'EOF'
import json, pathlib
p = pathlib.Path("../REWRITE_20261230/REPRO_PKG")
scr = sorted(x.relative_to(p).as_posix() for x in p.rglob("*.py")
             if x.is_file() and (x.name.startswith("verify") or x.name.startswith("recompute")))
m = json.load(open("03_evidence/script_run_matrix_v7.json"))
rows = m["rows"]
print("on-disk scripts:", len(scr))
print("matrix rows:", len(rows), m["rc_distribution"])
print("nonzero:", [r["script"] for r in rows if r["rc"] != 0])
print("matrix scripts == disk scripts:", sorted(r["script"] for r in rows) == scr)
EOF
```

**真实输出**

```
on-disk scripts: 43
matrix rows: 43 {'rc=0': 42, 'rc=1': 1}
nonzero: ['U1/recompute_u1.py']
matrix scripts == disk scripts: True
```

### §3.2 抽样真跑（包内单脚本，验证跑法本身能复现）

**命令**

```bash
/usr/bin/python3.10 - <<'EOF'
import shutil, os
p = "<HOME>/.hermes/cache/scratch/rerun_probe"
if os.path.isdir(p): shutil.rmtree(p)
shutil.copytree("<WORK>/REWRITE_20261230/REPRO_PKG", p)
EOF
cd <HOME>/.hermes/cache/scratch/rerun_probe && \
env -i HOME=<HOME> PATH=/usr/bin:/bin CUDA_VISIBLE_DEVICES= PYTHONDONTWRITEBYTECODE=1 \
  /usr/bin/python3.10 D2/raw/verify_probe.py; echo "RC=$?"
```

**真实输出**

```
VERIFY_DONE elapsed=0.0
RC=0
```

### §3.3 全量复跑（43 个，本轮实测 1919.5 s ≈ 32 分钟）

**命令**（复跑器已随交付：`04_verify/run_matrix_v7_delivery.py`；它把结果写到 `<HOME>/.hermes/cache/scratch/script_run_matrix_rerun.json`，不覆盖原证据件）

```bash
cd "$P/04_verify"
/usr/bin/python3.10 run_matrix_v7_delivery.py
echo "RC=$?"
```

**真实输出**

```
loaded v6 baseline: 43 rows, rc0=39
discovered 43 scripts
D2/raw/verify_probe.py                                     rc=0 0.0s (to=900s)
D3/verify_index.py                                         rc=0 12.0s (to=900s)
...
P7/verify.py                                               rc=0 930.2s (to=1800s)
...
U1/recompute_u1.py                                         rc=1 2.9s (to=900s)
V1/verify.py                                               rc=0 6.8s (to=900s)
V2/verify.py                                               rc=0 5.3s (to=900s)
WRITEUP_20261228/recompute_writeup.py                      rc=0 0.1s (to=900s)
DIST {'rc=0': 42, 'rc=1': 1}
REGRESSIONS(0->1 vs v6): []
（该脚本固定 return 0；判据看 DIST 与 REGRESSIONS 两行，不看退出码）
```

**判据**：`discovered 43 scripts`；结束时 `rc=0` 的脚本 42 个、`rc=1` 的仅 `U1/recompute_u1.py`（外部资产守卫），且 `regressions` 为空（v6 基线 rc=0 的脚本没有变 rc≠0）。

**为什么 U1 不算失败**：`U1/recompute_u1.py` 包内缺 `hdf5plugin` 与 H2 数据集 `tworoom.h5` 属预期；它在 GPU 工作站（device=cuda）实跑 rc=0，115 clips，`anchor_pred 0.4824 / pers 0.1927`，耗时 122.3 s，证据 `03_evidence/u1_ws_result.json`、`03_evidence/u1_<HOST>_result.json`、`REPRO_PKG/FAILURES.md §10`。

---

## §4 tar 与关键件指纹核对

**命令**

```bash
cd "$P"
sha256sum 02_repro_pkg/REPRO_PKG.tar.gz 01_paper/PAPER_ROUND10_REWRITE_v4.md 01_paper/PAPER_ROUND10_REWRITE_v4.pdf
stat -c '%s %n' 02_repro_pkg/REPRO_PKG.tar.gz 01_paper/PAPER_ROUND10_REWRITE_v4.pdf
stat -c '%i %h %n' 02_repro_pkg/REPRO_PKG.tar.gz ../REWRITE_20261230/REPRO_PKG.tar.gz
```

**真实输出**

```
0703c770f43a12f2a300344272a1e0b59d08fd5f0e1f03e0809b87ac74af0d2e  02_repro_pkg/REPRO_PKG.tar.gz
1aadbb635b7a101a3433c073fc1e6944cfa16abd7311892f062dfa66a0d742c7  01_paper/PAPER_ROUND10_REWRITE_v4.md
d35e4faa94d9984d742e3511e8661785d8943360d4c8011e7efb22aedae18d9f  01_paper/PAPER_ROUND10_REWRITE_v4.pdf
881923879 02_repro_pkg/REPRO_PKG.tar.gz
1663881 01_paper/PAPER_ROUND10_REWRITE_v4.pdf
1689883 2 02_repro_pkg/REPRO_PKG.tar.gz
1689883 2 ../REWRITE_20261230/REPRO_PKG.tar.gz
```

**判据**：tar = 881,923,879 B / `0703c770…`；论文 md = `1aadbb63…`；PDF = 1,663,881 B / `d35e4faa…`；同 inode（1689883）、链接数 2 → 是硬链接，不是复制件（`df` 未因 tar 减少）。

---

## §5 不在交付里的东西（以及为什么）

| 不在交付里 | 理由 | 依据 / 现在在哪 |
|---|---|---|
| `REPRO_PKG/` 包体目录（4000 文件，约 1.0 GB） | 不复制（磁盘余量约 11 GiB）；由 `manifest.json` 逐文件 sha256 锁定，tar 可完整解包重建 | 源目录 `../REWRITE_20261230/REPRO_PKG/`；`02_repro_pkg/manifest.json` |
| 移出的 10 个脚本（8 个缺系统件/认知节点/round9 旧稿；2 个需 round9 全树 6.2 GiB） | 2026-12-31 裁决：不属论文实验复现需求，整体移出包；留档不删 | `03_evidence/removed_scripts/`（保留原相对路径）、`removed_scripts_v20261231.json`、`FAILURES.md §9` |
| U1 的 H5 数据集（242.07 GiB 总量）、checkpoint 权重、`hdf5plugin` 依赖 | 体积约定不入包；留在 <HOST> GPU 工作站；包内 U1 只留外部资产守卫 | `FAILURES.md §4/§10`、`03_evidence/u1_ws_result.json` |
| Lean 4 仓库（`jepa-fv`、`lean_refrozen_20261231`） | 外部仓，F1 脚本按环境变量 `LEAN_FV_DIR`/`LEAN_MIRROR_DIR` 读取 | `FAILURES.md`、`script_run_matrix_v7.json` env 段 |
| round9 全资产树（6.2 GiB）、`ASSETS_ROUND9.json`（4.2 MB）、视频/帧 PNG | 三类承诺资产之外，按体积约定不入包 | `FAILURES.md §4` |
| `P0-4_repro.md` / `round9_code.tar.gz` / `.sha256` | 打包产物在 round9 内也不存在（verify_p0_4 第 2–4 项 FAILED，已随脚本移出） | `FAILURES.md §1/§4` |
| v1 / v2 旧稿（`PAPER_ROUND10_REWRITE.md`、`_v2.*`） | 留在源目录不入交付，避免版本歧义；交付只认 v4 | `../REWRITE_20261230/` |
| 网盘 / <HOST> / GitHub 三处异地副本 | 属另一条交付线，不在本资产根内；本根只证明本地可核 | 需另行核对（本节点 §4 已标未取证） |

**注（环境依赖）**：`04_verify` 的脚本内部含指向源目录的绝对路径（`<WORK>/REWRITE_20261230`）；若只拿交付根到别的机器，先把 `../REWRITE_20261230/` 按其 tar 解包并改这两处路径（`recompute_structure.py` 的 `OLD_DRAFT_DEFAULT` 与 `verify_package.py` 的 `--pkg` 参数），再跑 §1/§2。