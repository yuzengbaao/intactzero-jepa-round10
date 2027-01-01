# 01_paper INDEX

> **脱敏副本**：仅把家目录/主机名/姓名等标识 token 换成占位符（见根目录 `PATH_MAP.md`），
> 数值与表格结构未动。本表 `sha256` 列指向**交付方原件**（不在本仓库）；
> 本仓库里对应的脱敏/可移植副本及其可复算 sha256 见 `03_evidence_sanitized/INDEX.md`、`04_verify_portable/INDEX.md`、`05_cognition_sanitized/INDEX.md`。


> 终版论文：源稿 v4 + 渲染 PDF + 渲染中间件 + 主线图
>
> 只取 v4（`PAPER_ROUND10_REWRITE_v4.*`）与图 1；v1/v2/v3 留在源目录不入交付（避免版本歧义）。

生成时点：2027-01-01T11:10:40+08:00（按 v4 重算） ｜ 本目录文件数：4 ｜ 校验：`sha256sum` 逐件比对下表

| # | 相对路径 | 字节数 | sha256 | 来源绝对路径 | 用途 |
|---|---|---|---|---|---|
| 1 | `PAPER_ROUND10_REWRITE_v4.html` | 72214 | `1b66d5ffd7cd6610b7c57918ab548611ee364ea428ce26fbb05bff21bd4b898b` | `<WORK>/REWRITE_20261230/PAPER_ROUND10_REWRITE_v4.html` | v4 渲染中间件（md→html→pdf 链的中间产物） |
| 2 | `PAPER_ROUND10_REWRITE_v4.md` | 59097 | `1aadbb635b7a101a3433c073fc1e6944cfa16abd7311892f062dfa66a0d742c7` | `<WORK>/REWRITE_20261230/PAPER_ROUND10_REWRITE_v4.md` | 终版论文源稿（v4），sha256 前半 1aadbb635b7a101a；六项结构复算对象 |
| 3 | `PAPER_ROUND10_REWRITE_v4.pdf` | 1663881 | `d35e4faa94d9984d742e3511e8661785d8943360d4c8011e7efb22aedae18d9f` | `<WORK>/REWRITE_20261230/PAPER_ROUND10_REWRITE_v4.pdf` | 终版论文渲染件（18 页 A4），字节 1,663,881 |
| 4 | `figures/fig1_main_result.png` | 136582 | `7111e0f549990c4a5d64cdc6a7db1e87c9ed3b41c5e32d074a017a0c71edfa7c` | `<WORK>/REWRITE_20261230/figures/fig1_main_result.png` | 论文图 1（主线图）图像源文件 |

## 自校验命令

```bash
cd <WORK>/DELIVERY_20270101/01_paper
# 逐件 sha256 复算（与上表逐行比对）
find . -type f ! -name INDEX.md -print0 | sort -z | xargs -0 sha256sum
```