# 01_paper INDEX

> **脱敏副本**：仅把家目录/主机名/姓名等标识 token 换成占位符（见根目录 `PATH_MAP.md`），
> 数值与表格结构未动。本表 `sha256` 列指向**交付方原件**（不在本仓库）；
> 本仓库里对应的脱敏/可移植副本及其可复算 sha256 见 `03_evidence_sanitized/INDEX.md`、`04_verify_portable/INDEX.md`、`05_cognition_sanitized/INDEX.md`。


> 终版论文：源稿 v3 + 渲染 PDF + 渲染中间件 + 主线图
>
> 只取 v3（`PAPER_ROUND10_REWRITE_v3.*`）与图 1；v1/v2 留在源目录不入交付（避免版本歧义）。

生成时点：2027-01-01T09:00:00+08:00 ｜ 本目录文件数：4 ｜ 校验：`sha256sum` 逐件比对下表

| # | 相对路径 | 字节数 | sha256 | 来源绝对路径 | 用途 |
|---|---|---|---|---|---|
| 1 | `PAPER_ROUND10_REWRITE_v3.html` | 69955 | `dbe520af9ba4dff5f7758492ba1570ee643bb548c4854a9f9da3339e5a9e2c3b` | `<WORK>/REWRITE_20261230/PAPER_ROUND10_REWRITE_v3.html` | v3 渲染中间件（md→html→pdf 链的中间产物） |
| 2 | `PAPER_ROUND10_REWRITE_v3.md` | 57018 | `4b2051f34996e9ebd3eb058db8e441dfd7fd35784f899b1f75aa8d317714bc97` | `<WORK>/REWRITE_20261230/PAPER_ROUND10_REWRITE_v3.md` | 终版论文源稿（v3），sha256 前半 4b2051f34996e9eb；六项结构复算对象 |
| 3 | `PAPER_ROUND10_REWRITE_v3.pdf` | 1641239 | `fd0accc0224404d86c242c83c6cbc21b6a09ad3280ddcc8f3f507014d01d14a9` | `<WORK>/REWRITE_20261230/PAPER_ROUND10_REWRITE_v3.pdf` | 终版论文渲染件（18 页 A4），字节 1,641,239 |
| 4 | `figures/fig1_main_result.png` | 136582 | `7111e0f549990c4a5d64cdc6a7db1e87c9ed3b41c5e32d074a017a0c71edfa7c` | `<WORK>/REWRITE_20261230/figures/fig1_main_result.png` | 论文图 1（主线图）图像源文件 |

## 自校验命令

```bash
cd <WORK>/DELIVERY_20270101/01_paper
# 逐件 sha256 复算（与上表逐行比对）
find . -type f ! -name INDEX.md -print0 | sort -z | xargs -0 sha256sum
```