# baseline —— 结构复算的基线参照（脱敏副本）

`recompute_structure.py` 的「正文 ≤ 旧稿 60%」判据需要 round9 旧稿的正文 CJK 计数。
本目录放两份原件的脱敏副本，使外部验证者不必拿到作者机器上的源目录也能复算：

| 文件 | 原件 | 脱敏方式 | 原件 sha256 |
|---|---|---|---|
| `PAPER_JEPA_ROUND9_20261230.sanitized.md` | round9 重写前旧稿（170,864 B） | 标识 token → 占位符；其中「<OWNER>」原名 2 处按 **2 个 CJK 字符**占位（匿主）以保持 CJK 计数不变 | `09c4183e030c60f68f7725ec896bd76cff7535db54888d58b8f578359d553eaa` |
| `PREREG_20261230.sanitized.md` | round10 判据冻结件 PREREG_20261230.md | 标识 token → 占位符，阈值数字未动 | `5d25aac3f515f682a61632dd7993d6281c9f19d176d9fae3b90272bd246ac44d` |

校验：`/usr/bin/python3.10 recompute_structure.py --md 01_paper/PAPER_ROUND10_REWRITE_v3.md --json-out /tmp/recompute.json` 应打印 `baseline body_cjk=19723 -> limit=11833`，与交付根 VERIFY_GUIDE §1 的读数一致。
