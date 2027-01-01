# 版本说明（2027-01-01）

**当前发布版：PAPER_ROUND10_REWRITE_v4**（md / pdf / html，均在 `01_paper/`）。

v4 取代 v3。v3 因两处问题被替换：
1. 事实错误：§5.1 把「最小精确 p」写成 Cube 的 1.526e-05，而表 4 的最小值是 PushT 的 4.547e-13。
2. 越界结论：「动作头实际消费 P_1..P_4」超出证据，v4 改为「进入输入槽 ≠ 被因果使用」。

v4 同时做了三处收紧：推理期用/不用预测器的配对（表 7）升为主结果；15/16 `probe_cannot_resolve` 改判为「检验无效」；删除把大模型投票当论据的写法。

**未改**：全部实验读数（表格数值多重集与 v3 完全相等，仅正文那一个 p 值引用按表更正）；复现包内容未变（`02_repro_pkg/` 十个分卷与 manifest 保持原样）。

v3 仍保留在 git 历史中可追溯，但不再是发布版。

## 清单重算（2027-01-01 11:15）

`05_index_sanitized/` 的 9 件与根目录 `VERIFY_GUIDE_sanitized.md` 已按 v4 重算（脱敏规则不变）：
`01_paper` 三件改为 v4 的实测字节数与 sha256；`VERIFY_GUIDE` 的论文结构复算读数改为
7 / 74 / 7960 / 1 / 285 / 0（rc=0）；§0 汇总哈希随 01_paper 三件更新为
`781e57d1579898bce8e22f0b9ee40de6c0b7c1b34e85c68ee2e4726ac35b1887`。
复现包五项校验（P1–P5，rc=0）、02/03/04/05 目录条目、`manifest.json` 与脱敏规则均未改。

v4 三件指纹：
- `PAPER_ROUND10_REWRITE_v4.md`：59097 B，sha256 `1aadbb635b7a101a3433c073fc1e6944cfa16abd7311892f062dfa66a0d742c7`
- `PAPER_ROUND10_REWRITE_v4.pdf`：1663881 B，sha256 `d35e4faa94d9984d742e3511e8661785d8943360d4c8011e7efb22aedae18d9f`
- `PAPER_ROUND10_REWRITE_v4.html`：72214 B，sha256 `1b66d5ffd7cd6610b7c57918ab548611ee364ea428ce26fbb05bff21bd4b898b`
