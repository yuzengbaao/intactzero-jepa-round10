# 05_cognition_sanitized INDEX

> 本表 `副本字节 / 副本 sha256` 可在本仓库直接复算（`verify_published_index.py` 逐行核）。
> `原件字节 / 原件 sha256` 对应交付方原件（DELIVERY_20270101 下同名文件），**原件不在本仓库**。
> `替换处数` 为脱敏替换的标识 token 次数（规则与占位符含义见根目录 `PATH_MAP.md`）。

| # | 相对路径 | 副本字节 | 副本 sha256 | 原件字节 | 原件 sha256 | 替换处数 | 用途 |
|---|---|---|---|---|---|---|---|
| 1 | `SKILL_repro-pkg-closure-delegation.md` | 7486 | `93d42888ff6a5ab849d300e33afabffc2df1265f1036dd5b08782c5548e1a045` | 7476 | `d2331657de21ac738936dbd8a41fac79959a39e2ff04f7a6e42df6c8667d711b` | 8 | 技能快照：repro-pkg-closure-delegation（SKILL.md） |
| 2 | `cognition-20270101-repro-pkg-closure-and-delegated-execution.md` | 12074 | `e450dd7b4d991f98f761e12a6eaa01abf98c2c06e9a7434b156b0e991bc18633` | 12136 | `00b356e9aa7a86bbe913be72ae86af97250baae634db754bedd7d850e44c0c0a` | 22 | 认知节点快照：复现包收口与委托执行（vault 节点原件在工作区，本件只读快照） |
| 3 | `hub-net-202612.md` | 81682 | `f8eae950ea0a3d2c6778dc7ea517d1c939035a515af0fe628178889f73f8f064` | 81682 | `f8eae950ea0a3d2c6778dc7ea517d1c939035a515af0fe628178889f73f8f064` | 0 | 第二大脑拓扑 hub（2026-12 月）快照，本节点 relations 挂接目标 |
| 4 | `hub-net-202701.md` | 460 | `fa52a410af915dd6e71f5984d15f483e754cd36a248c613f0bf1f61f2ce77c34` | 460 | `fa52a410af915dd6e71f5984d15f483e754cd36a248c613f0bf1f61f2ce77c34` | 0 | 第二大脑拓扑 hub（2027-01 月）快照，本节点 relations 挂接目标 |

## 自校验

```bash
cd <repo> && /usr/bin/python3.10 04_verify_portable/verify_published_index.py
```
