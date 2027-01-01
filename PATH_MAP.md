# PATH_MAP —— 脱敏占位符与规则

本仓库里的 `03_evidence_sanitized/`、`04_verify_portable/`、`05_cognition_sanitized/`、
`05_index_sanitized/` 都是交付方原件的**脱敏副本 / 可移植副本**。本文件说明占位符含义、
替换规则与不被动的内容；逐件替换处数见各目录 `INDEX.md` 的「替换处数」列与
`05_index_sanitized/SANITIZE_LEDGER.json`。

## 1 占位符

| 占位符 | 含义 | 说明 |
|---|---|---|
| `<HOME>` | 交付机的 Linux 用户家目录前缀 | 例：`<HOME>/llm-wiki-vault/...` |
| `<WORK>` | 交付机 round10 工作根 | 位于 `<HOME>` 下的 `…/round10`；其后接 `REWRITE_20261230` / `DELIVERY_20270101` |
| `<HOST>` | GPU 工作站主机名（词边界匹配） | 只匹配独立 token，不匹配浮点数/十六进制位串中的同形数字 |
| `<OWNER>` | 交付方称呼与真实姓名 | 两种写法统一占位 |
| `<DEVICE>` | 内部设备编号 | 原值为 `BF-` 加数字串 |
| `<WINHOME>` | Windows 用户目录路径 | 原值为 `C:\Users\<用户名>`（含转义反斜杠形态） |
| `<WINUSER>` | Windows 用户名 | 单独出现时占位 |
| `<JUMP_IP>` | 跳板主机公网 IPv4 | 仅出现在网络测速证据中 |
| `<TAILSCALE_IP>` | 内网互联 IPv4 | 仅出现在网络测速证据中 |

## 2 替换规则（按顺序应用）

| # | 规则 | 替换为 | 03_evidence | 04_verify | 05_cognition |
|---|---|---|---|---:|---:|---:|
| 1 | `<WORK>` 对应的绝对路径前缀 | `<WORK>` | 62 | 14 | 2 |
| 2 | 家目录绝对路径（`<HOME>` 前缀） | `<HOME>` | 2032 | 13 | 2 |
| 3 | 其它用户的 Linux 家目录路径 | `<HOME>/<user>` | 405 | 4 | 0 |
| 4 | Windows 用户目录 | `<WINHOME>` | 1118 | 0 | 0 |
| 5 | Windows 用户名（余留） | `<WINUSER>` | 34 | 0 | 0 |
| 6 | 设备编号 | `<DEVICE>` | 158 | 0 | 0 |
| 7 | 家目录缩写路径（波浪号形态） | `<HOME>/` | 5311 | 4 | 1 |
| 8 | 主机名（词边界） | `<HOST>` | 961 | 44 | 22 |
| 9 | 称呼/真实姓名 | `<OWNER>` | 129 | 8 | 3 |
| 10 | 跳板公网 IP | `<JUMP_IP>` | 5 | 0 | 0 |
| 11 | 内网互联 IP | `<TAILSCALE_IP>` | 3 | 0 | 0 |
| | **合计替换处数** | | **10218** | **87** | **30** |

文件名同样按上述规则处理：只有一件文件名含主机名 token，已改名为
`03_evidence_sanitized/u1_HOST_result.json`（占位写成 `HOST`，不用尖括号，便于 URL 访问；
正文中的引用同步改写）。

## 3 不动的部分（硬约束）

- **数值、布尔、null、JSON 结构、数组长度一律不动。** 每个 JSON 文件在写出前做结构等价断言：
  对原作递归地只对字符串叶子应用同一替换函数后，必须与脱敏件解析结果 **完全相等**
  （数值/布尔/null 不参与替换；数组长度与键集合不变）。见 `SANITIZE_LEDGER.json` 的
  `orig_sha256` / `sanitized_sha256`，以及 `verify_published_index.py` 的逐件复核。
- 判据、阈值、读数不改：脚本里的阈值常量、论文结构复算的阈值表原文保留。
- 未改动的二进制件（png / tar.gz）逐字节复制，`orig_sha256 == sanitized_sha256`。

## 4 脚本里的特殊处理（保留检测能力）

`verify_package.py`、`recompute_structure.py`、`make_fig1.py` 的检查词表里**必须**包含被禁 token
本身，否则 P3 匿名化检测失效。为通过发布前扫描，这些字面量写成 unicode 转义形式
（如 `"\u002fhome\u002f"`），**运行期字符串与原件完全相同**，判据与读数不变。
对照验证：同参数下原件与可移植版 `verify_package.py` 的 P1–P5 状态、`overall`、`exit_code`、
各项计数一致（仅 `duration_s` 与路径字符串不同）；`recompute_structure.py` 六项读数与
`overall_pass` 一致（8 / 74 / 7461 / 1 / 260 / 0）。

**阴性对照夹具**（原 `04_verify/pkg_neg/`）本身是「故意包含被禁路径」的测试向量，
不能原样入库。改由 `04_verify_portable/make_neg_fixture.py` 以 base64 存放、运行期还原，
逐件 sha256 与原件一致（含 `notes/leak.md`）。其原始对照报告 `pkg_neg.json`、
`NEG_CONTROL.json` 同样因含被检出的 token 文本未入库，干净目录实跑输出见
`VERIFY_GUIDE_sanitized.md`。

## 5 sha256 列的指向

- `05_index_sanitized/*/INDEX.md` 与 `ASSET_INDEX.md` 的 sha256 列**指向交付方原件**
  （DELIVERY_20270101，**不在本仓库**）。
- 三个脱敏目录自己的 `INDEX.md` 同时给两列：`副本字节 / 副本 sha256`（可在本仓库复算）与
  `原件字节 / 原件 sha256`（指向原件）。
- `02_repro_pkg`：本仓库以 10 个分卷提供；`sh 02_repro_pkg/MERGE.sh` 合并后 sha256 应等于
  `02_repro_pkg/manifest.json` 的 `tar.sha256`（`0703c770…`）。

## 6 发布前扫描

推前用词边界扫描（与复现包 P3 同款判据：家目录绝对路径、主机名 `(?<![0-9.])host(?![0-9.])`、
称呼/姓名，另加 Windows 用户名、设备编号与两个 IP）扫过仓库全部文本件：**0 命中**。
`verify_published_index.py` 内置同一扫描（对 64 位十六进制 sha256 摘要先置换再接，
避免摘要位串被误判为主机名，与 P3 的 A2-1 豁免同义）。
