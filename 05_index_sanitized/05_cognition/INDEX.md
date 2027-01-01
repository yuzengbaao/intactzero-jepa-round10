# 05_cognition INDEX

> **脱敏副本**：仅把家目录/主机名/姓名等标识 token 换成占位符（见根目录 `PATH_MAP.md`），
> 数值与表格结构未动。本表 `sha256` 列指向**交付方原件**（不在本仓库）；
> 本仓库里对应的脱敏/可移植副本及其可复算 sha256 见 `03_evidence_sanitized/INDEX.md`、`04_verify_portable/INDEX.md`、`05_cognition_sanitized/INDEX.md`。


> 认知快照：新落认知节点快照 + 技能 + 两个 hub 节点（只读快照）
>
> live 原件在 vault 与 skills 目录；本目录为交付时点快照，sha256 见下表。

生成时点：2027-01-01T09:00:00+08:00 ｜ 本目录文件数：4 ｜ 校验：`sha256sum` 逐件比对下表

| # | 相对路径 | 字节数 | sha256 | 来源绝对路径 | 用途 |
|---|---|---|---|---|---|
| 1 | `SKILL_repro-pkg-closure-delegation.md` | 7476 | `d2331657de21ac738936dbd8a41fac79959a39e2ff04f7a6e42df6c8667d711b` | `<HOME>/.hermes/skills/repro-pkg-closure-delegation/SKILL.md` | 技能快照：repro-pkg-closure-delegation（SKILL.md） |
| 2 | `cognition-20270101-repro-pkg-closure-and-delegated-execution.md` | 12136 | `00b356e9aa7a86bbe913be72ae86af97250baae634db754bedd7d850e44c0c0a` | `<HOME>/llm-wiki-vault/wiki/cognition-20270101-repro-pkg-closure-and-delegated-execution.md` | 认知节点快照：复现包收口与委托执行（vault 节点原件在工作区，本件只读快照） |
| 3 | `hub-net-202612.md` | 81682 | `f8eae950ea0a3d2c6778dc7ea517d1c939035a515af0fe628178889f73f8f064` | `<HOME>/llm-wiki-vault/wiki/hub-net-202612.md` | 第二大脑拓扑 hub（2026-12 月）快照，本节点 relations 挂接目标 |
| 4 | `hub-net-202701.md` | 460 | `fa52a410af915dd6e71f5984d15f483e754cd36a248c613f0bf1f61f2ce77c34` | `<HOME>/llm-wiki-vault/wiki/hub-net-202701.md` | 第二大脑拓扑 hub（2027-01 月）快照，本节点 relations 挂接目标 |

## 自校验命令

```bash
cd <WORK>/DELIVERY_20270101/05_cognition
# 逐件 sha256 复算（与上表逐行比对）
find . -type f ! -name INDEX.md -print0 | sort -z | xargs -0 sha256sum
```