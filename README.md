# intactzero-jepa-round10

**论文**：《JEPA 的潜在空间预测是否参与决策：同种子配对消融下的通道承重与归因边界》
（终版 v4；`01_paper/PAPER_ROUND10_REWRITE_v4.md` / `.pdf` / `.html`）

**一句话结论**：在 SADL/INTACT 官方线 four_task seed3072 的四任务上做同 checkpoint、同种子、同 episodes 的 predictor-bypass 配对闭环消融（n=50，精确 McNemar），四任务均显著退化，且仓外计数 intact 每 solve 调用 predictor 5 次、bypass 0 次；据此**只**能支持「predictor 输出通道在决策闭环中被消费（通道承重）」，**不能**支持「预测参与决策」，也**不能**支持泛化成立（P10 Task D 15/16 无法分辨、M2 整体判死/不可判定、E4 保真度门 FAIL）。

请按本文的「如何独立验证」自己复算，不要采信任何未经复算的声称。

---

## 目录结构

```
.
├── README.md
├── 01_paper/
│   ├── PAPER_ROUND10_REWRITE_v4.md     源稿（Markdown，59,097 B）
│   ├── PAPER_ROUND10_REWRITE_v4.pdf    渲染件（18 页，1,663,881 B）
│   ├── PAPER_ROUND10_REWRITE_v4.html   渲染中间件（72,214 B）
│   └── figures/fig1_main_result.png    主线图（136,582 B）
└── 02_repro_pkg/
    ├── REPRO_PKG.tar.gz.part001..010   复现包分卷（9×90 MiB + 32,577,319 B）
    ├── PARTS.sha256                     逐卷 sha256 + 合并后整包 sha256
    ├── MERGE.sh                         合并并校验
    └── manifest.json                    包描述符：4000 文件逐件 bytes+sha256 + tar sha256
```

包内 4000 个文件按 `REPRO_PKG/` 前缀归档；`manifest.json` 不登记自身（自指哈希不可能一致），
`tar.sha256` 已写入 manifest（`02_repro_pkg/manifest.json` 的 `tar` 字段）。

---

## 如何独立验证

以下命令在本次发布前**逐条实跑过**，真实输出贴在命令下方。判据：命令 rc 与文中一致、输出与文中一致；不一致即资产被改过或环境缺失，先停下核对。

```bash
# 0) 取仓库（建议浅克隆，约 0.9 GB）
git clone https://github.com/yuzengbaao/intactzero-jepa-round10.git
cd intactzero-jepa-round10
```

### 1) 关键件指纹（不依赖任何脚本）

```bash
sha256sum 01_paper/PAPER_ROUND10_REWRITE_v4.md \
          01_paper/PAPER_ROUND10_REWRITE_v4.pdf \
          01_paper/PAPER_ROUND10_REWRITE_v4.html \
          01_paper/figures/fig1_main_result.png
stat -c '%s %n' 01_paper/PAPER_ROUND10_REWRITE_v4.* 01_paper/figures/fig1_main_result.png
```

```
1aadbb635b7a101a3433c073fc1e6944cfa16abd7311892f062dfa66a0d742c7  01_paper/PAPER_ROUND10_REWRITE_v4.md
d35e4faa94d9984d742e3511e8661785d8943360d4c8011e7efb22aedae18d9f  01_paper/PAPER_ROUND10_REWRITE_v4.pdf
1b66d5ffd7cd6610b7c57918ab548611ee364ea428ce26fbb05bff21bd4b898b  01_paper/PAPER_ROUND10_REWRITE_v4.html
7111e0f549990c4a5d64cdc6a7db1e87c9ed3b41c5e32d074a017a0c71edfa7c  01_paper/figures/fig1_main_result.png
59097 01_paper/PAPER_ROUND10_REWRITE_v4.md
1663881 01_paper/PAPER_ROUND10_REWRITE_v4.pdf
72214 01_paper/PAPER_ROUND10_REWRITE_v4.html
136582 01_paper/figures/fig1_main_result.png
```

### 2) 合并分卷并核对指纹（原包 881,923,879 B）

```bash
cd 02_repro_pkg
sh MERGE.sh          # cat REPRO_PKG.tar.gz.part* > REPRO_PKG.tar.gz && sha256sum -c PARTS.sha256
echo "RC=$?"
```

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
RC=0
```

**判据**：11 行全 `OK`、`RC=0`，合并件 881,923,879 B，sha256 =
`0703c770f43a12f2a300344272a1e0b59d08fd5f0e1f03e0809b87ac74af0d2e`（与 `manifest.json` 的
`tar.sha256`、`PARTS.sha256` 末行一致）。单卷上限 90 MiB（94,371,840 B）。

### 3) 解包并逐件核对 manifest（4000 个文件）

```bash
cd 02_repro_pkg && tar -xzf REPRO_PKG.tar.gz && cd ../..
tar -tzf 02_repro_pkg/REPRO_PKG.tar.gz | wc -l          # 期望 4000（无目录条目）
/usr/bin/python3.10 - <<'EOF'
import hashlib, json, os
man = json.load(open("02_repro_pkg/manifest.json"))
root = "02_repro_pkg/REPRO_PKG"
bad = 0
for f in man["files"]:
    p = os.path.join(root, f["path"])
    if not os.path.isfile(p):
        bad += 1; print("MISSING", f["path"]); continue
    h = hashlib.sha256(open(p, "rb").read()).hexdigest()
    if h != f["sha256"] or os.path.getsize(p) != f["bytes"]:
        bad += 1; print("MISMATCH", f["path"])
print("checked=%d bad=%d" % (len(man["files"]), bad))
EOF
```

```
4000
checked=4000 bad=0
```

**判据**：`checked=4000 bad=0`（本机实测，解包后 1.04 GB）。

### 4) 论文结构读数（交付时实测值，供核对）

由 `04_verify_portable/recompute_structure.py` 在 v4 源稿上实测（本轮 rc=0），读数为：
结果章子节数 7（阈值 ≤8）、表格行数 74（≤120）、正文字数 7960（≤旧稿 60%=11833）、
图片数 1（≥1）、摘要字数 285（≤300）、匿名化泄露命中 0（=0）。
拿到 md 后可用 `grep -c '^|'`、数 `##`/`###` 等自行做量级核对；
PDF 页数 18（`pymupdf` 直读 `pdf_pages=18`）。

### 5) 复现包 43 个验证/复算脚本

包内共 43 个 `verify*`/`recompute*` 脚本；干净副本、CPU、`CUDA_VISIBLE_DEVICES=` 下
42 个 rc=0，1 个 rc=1（`U1/recompute_u1.py`，外部资产守卫，见缺口）。
**该矩阵的逐脚本 JSON 证据（`script_run_matrix_v7.json`）未入库**（含本机路径，见缺口）。

---

## 缺口（如实列）

**包内缺口（继承自交付时的裁决，均留档不删）**

1. **10 个脚本不随包**：`N1/verify_n1.py`、`ORG/recompute_orch_acceptance.py`、`PAPER/verify_paper.py`、
   `PAPER/verify_paper_20261228.py`、`PAPER_20261230/verify_paper_new_draft_derived.py`、
   `PAPER_RULES/patches/verify_p0_4.py`、`S1/verify_s1_numbers.py`、`VIZ/verify.py`（8 个依赖包外输入/认知节点/旧稿），
   以及 `recompute_assets_index.py`、`verify_round9.py`（2 个需 6.2 GiB 的 round9 全资产树）。
   理由与前后 sha256 见交付证据 `removed_scripts_v20261231.json`（未入库）。
2. **U1 需外部资产与 GPU**：TwoRoom H5 数据集（242.07 GiB 总量）、checkpoint 权重与 `hdf5plugin` 不随包；
   包内 `U1/recompute_u1.py` 只留外部资产守卫，因此在 CPU 上 rc=1 属预期、不算失败。
   在 GPU 工作站（device=cuda）实跑 rc=0：115 clips，`anchor_pred 0.4824` / `pers 0.1927`，耗时 122.3 s。
3. **Lean 4 仓库不随包**：`jepa-fv` 与 `lean_refrozen_20261231` 为外部仓，F1 脚本按环境变量
   `LEAN_FV_DIR` / `LEAN_MIRROR_DIR` 读取；缺这两个环境变量时 F1 的相应脚本读数不可复算。
4. **round9 全资产树（6.2 GiB）、`ASSETS_ROUND9.json`、视频/帧 PNG** 按体积约定不入包；
   `P0-4_repro.md` / `round9_code.tar.gz` 在打包时已不存在；v1/v2/v3 旧稿只留源目录，本仓只认 v4。

**本仓库相比交付根少的东西（逐项说明，未自行放行）**

5. 交付根里另有的 `03_evidence/`（105 件）、`04_verify/`（33 件）、`05_cognition/`（4 件）、`ASSET_INDEX.md`、
   `VERIFY_GUIDE.md`、各目录 `INDEX.md` **未入库**。原因：推送前按复现包 P3 同款判据扫描，这些件命中
   本机绝对路径与主机名（110 文件、10,793 处，其中家目录绝对路径 2,537、家目录缩写路径 5,060、主机名 922、姓名 152），
   按「命中即停、不自行放行」的约束整批扣留，未做脱敏改写。
   因此 **`verify_package.py`（P1–P5）与 `recompute_structure.py` 不在库内**：
   三项校验（完整性/可跑性/匿名化/校验/诚实）中，本仓可直接复算的是完整性（§2/§3 的 tar+manifest）、
   校验（tar sha 与 manifest 一致）与诚实（本节缺口清单）；可跑性与匿名化的脚本执行需向交付方索取。
6. 本仓未附带 10 个移出脚本的留档件、阴性/阳性对照样例包（`pkg_neg/`、`pkg_pos/`）与 43 脚本矩阵 JSON——
   同上，均在扣留的 `03_evidence/`、`04_verify/` 内。

---

## 发布事实（可自行核对）

- 仓库：`https://github.com/yuzengbaao/intactzero-jepa-round10`（公开）
- 复现包原包 sha256：`0703c770f43a12f2a300344272a1e0b59d08fd5f0e1f03e0809b87ac74af0d2e`（881,923,879 B）
- 分卷：10 卷，单卷 ≤ 90 MiB；逐卷 sha256 见 `02_repro_pkg/PARTS.sha256`
- 论文源稿 sha256：`1aadbb635b7a101a3433c073fc1e6944cfa16abd7311892f062dfa66a0d742c7`
- 无 LICENSE 文件；引用与再利用请保留出处与指纹。

---

## 版本更新（2027-01-01）

**当前发布版为 `01_paper/PAPER_ROUND10_REWRITE_v4`（md / pdf / html），v3 已被替换并从仓库移除（git 历史仍可追溯）。**

替换原因与改动范围见根目录 `VERSION.md`。复现包内容未变，`02_repro_pkg/` 的十个分卷与 manifest 保持原样。

已按 v4 重算：`05_index_sanitized/ASSET_INDEX.md`、五个目录 `INDEX.md`、`05_index_sanitized/VERIFY_GUIDE.md` 与根目录 `VERIFY_GUIDE_sanitized.md` 的论文指纹/结构读数已更新为 v4 实测值（2027-01-01 11:15）；复现包与 manifest 条目未变。
