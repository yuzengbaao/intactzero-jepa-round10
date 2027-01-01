# 02_repro_pkg INDEX

> **脱敏副本**：仅把家目录/主机名/姓名等标识 token 换成占位符（见根目录 `PATH_MAP.md`），
> 数值与表格结构未动。本表 `sha256` 列指向**交付方原件**（不在本仓库）；
> 本仓库里对应的脱敏/可移植副本及其可复算 sha256 见 `03_evidence_sanitized/INDEX.md`、`04_verify_portable/INDEX.md`、`05_cognition_sanitized/INDEX.md`。
> 本仓库以 10 个分卷 + `MERGE.sh` + `PARTS.sha256` 提供（单卷 ≤ 90 MiB）；
> `sh MERGE.sh` 合并后 sha256 应等于上表 `REPRO_PKG.tar.gz` 的 sha256。


> 复现包：仅描述符 manifest.json + 归档 tar.gz（硬链接）
>
> 包体目录 `REPRO_PKG/`（4000 文件 / ~1.0 GB）不复制：其内容由 manifest.json 的 4000 条 sha256 逐文件锁定，路径见 VERIFY_GUIDE §5。tar 以硬链接方式提供（同 inode，链接数 2，磁盘不增）。

生成时点：2027-01-01T09:00:00+08:00 ｜ 本目录文件数：2 ｜ 校验：`sha256sum` 逐件比对下表

| # | 相对路径 | 字节数 | sha256 | 来源绝对路径 | 用途 |
|---|---|---|---|---|---|
| 1 | `REPRO_PKG.tar.gz` | 881923879 | `0703c770f43a12f2a300344272a1e0b59d08fd5f0e1f03e0809b87ac74af0d2e` | `<WORK>/REWRITE_20261230/REPRO_PKG.tar.gz（硬链接）` | 复现包归档（881,923,879 B，sha256 前半 0703c770f43a12f2）；硬链接（inode 与源件相同，未占用额外磁盘） |
| 2 | `manifest.json` | 659203 | `20db8d296ec5c681941d7ffb1b6ff91e95e1c14e7106a7929d4b465a18ec8e1a` | `<WORK>/REWRITE_20261230/REPRO_PKG/manifest.json` | 复现包描述符（4000 文件登记 + entry + tar sha256）；与 REPRO_PKG/manifest.json 同源 |

## 自校验命令

```bash
cd <WORK>/DELIVERY_20270101/02_repro_pkg
# 逐件 sha256 复算（与上表逐行比对）
find . -type f ! -name INDEX.md -print0 | sort -z | xargs -0 sha256sum
```