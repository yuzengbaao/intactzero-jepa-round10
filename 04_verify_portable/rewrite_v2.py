#!/usr/bin/env python3.10
# -*- coding: utf-8 -*-
"""v1 -> v2 机械整改（六项）"""
import re
from pathlib import Path

D = Path("<WORK>/REWRITE_20261230")
src = D / "PAPER_ROUND10_REWRITE.md"
dst = D / "PAPER_ROUND10_REWRITE_v2.md"

t = src.read_text(encoding="utf-8")
log = []

# ---------- 1. 删除 [证据: ...] 标记 ----------
n_before = t.count("[证据:")
t, n = re.subn(r"\[证据:[^\]]*\]", "", t)
assert n == n_before, (n, n_before)
t = re.sub(r"[ \t]+$", "", t, flags=re.M)
log.append(f"删除证据标记 {n} 处")

def rep(old, new, expect=1):
    global t
    c = t.count(old)
    assert c == expect, f"count={c} for {old[:60]!r}"
    t = t.replace(old, new)

# ---------- 2. 一级总标题 ----------
assert t.startswith("## 0 摘要")
TITLE = "# JEPA 的潜在空间预测是否参与决策：同种子配对消融下的通道承重与归因边界\n\n"
t = TITLE + t
log.append("加一级总标题")

# ---------- 4. 附录 B 标题去旧节号 ----------
rep("## 附录 B 资产盘点与复现环境（S1_SEEDS/§4.8）",
    "## 附录 B 资产盘点与复现环境")

# ---------- 5a. 参考文献出版年不重复 ----------
rep("BMJ 372: n71 (2021).", "BMJ 372: n71.")
rep("JMLR 22(164): 1–20 (2021);", "JMLR 22(164): 1–20;")
rep("Science Advances 10: eadk3452 (2024);", "Science Advances 10: eadk3452;")
rep("Psychometrika 12(2): 153–157 (1947).", "Psychometrika 12(2): 153–157.")
rep("8(4): 355–362 (2017).", "8(4): 355–362.")

# ---------- 5b. 正文以编号引用图表 ----------
rep("详见附录 A。", "详见附录 A。本轮读数与文献读数逐项对照见表1。")
rep("同 episodes/start steps 逐局配对，n=50；",
    "同 episodes/start steps 逐局配对（表4），n=50；")
rep("与 surrogate（R9-3）：", "与 surrogate（R9-3）见表5：")
rep("`P_5` 全程排除）：", "`P_5` 全程排除），三组检验见表6：")
rep("同种子逐局配对，精确 McNemar 双侧。", "同种子逐局配对，精确 McNemar 双侧（表7）。")
rep("口径：`four_task seed3072`，主样本为", "口径（表8）：`four_task seed3072`，主样本为")
rep("**官方 checkpoint 池（只读盘点，未跑实验）**：",
    "**官方 checkpoint 池（只读盘点，未跑实验，表10）**：")
rep("**两端环境（2026-12-28 实测记录，偏离原样保留）**",
    "**两端环境（2026-12-28 实测记录，偏离原样保留；表11）**")
rep("保留为对照，C02 忠实。\n",
    "保留为对照，C02 忠实。形式化检查项与读数见表9。\n")
rep("## 4 结果\n\n**图1",
    "## 4 结果\n\n四任务三臂对照见图1（三臂口径见图注）。\n\n**图1")

# ---------- 5c. p 值写法统一 ----------
rep("| 1/32768、1/8192、1/32768 |", "| 3.052e-05、1.221e-04、3.052e-05 |")
rep("| 42/0 ×2 | 1/2199023255552 |", "| 42/0 ×2 | 4.547e-13 |")
rep("| 19/3 | 897/1048576 |", "| 19/3 | 8.554e-04 |")
rep("| 17/0 | 1/65536 |", "| 17/0 | 1.526e-05 |")
rep("（最小精确 p 为 Cube 的 1/65536、Reacher 的 897/1048576）",
    "（最小精确 p 为 Cube 的 1.526e-05、Reacher 的 8.554e-04）")
rep("| 5 / 2 | 0.453125 |", "| 5 / 2 | 0.4531 |")
rep("p=0.453125", "p=0.4531")
rep("| 1.0 | 1.00 | 不可判定（effect_at_noise_floor） |",
    "| 1.000 | 1.00 | 不可判定（effect_at_noise_floor） |")
for a, b in [("1.05e-5", "1.05e-05"), ("1.21e-4", "1.21e-04"), ("2.38e-7", "2.38e-07"),
             ("1.53e-5", "1.53e-05"), ("6.51e-5", "6.51e-05")]:
    rep(a, b)
rep("tworoom 落噪声底（p=1.0）", "tworoom 落噪声底（p=1）")

# ---------- 5d. 术语变体统一 ----------
t, n_term = re.subn(r"(?<!丢)弃预测器", "丢弃预测器", t)
log.append(f"术语统一 弃预测器->丢弃预测器 {n_term} 处")
assert "丢丢弃" not in t

# ---------- 6. 重复边界句合并 ----------
rep("未达显著，**非显著 ≠ 等价（未做 TOST）**。", "未达显著。")
rep("n=50 下 TOST 功效有限，未做 TOST 处非显著 ≠ 等价；", "n=50 下 TOST 功效有限；")
rep("actor、action history、goal observation 通道仍在运行，不能写成「没有预测」或「无目标信息臂」。",
    "actor、action history、goal observation 通道仍在运行。")
rep("；R9-4 n=10 只作方向判断、不作否决依据。", "；R9-4 为 n=10。")
rep("不在 goal；n=10 只作方向判断、不作否决依据，也不能读成",
    "不在 goal；也不能读成")

# ---------- 3. 图 1 题注口径注 ----------
NOTE = (
    "\n注：intact 与 bypass 两臂来自 §4.1 的同种子配对消融（bypass 以 `z_next_star=intent` 顶替 "
    "predictor rollout 输出，多 eval seed 配对、n=50）；「丢弃预测器」臂来自 §4.5 的推理期丢弃实验"
    "（`current` 全程为 `z_t`、不调用 predictor，`--seeds 0 --episodes 50`）。两处 intact 基线读数一致，"
    "但操纵方式（注入向量 `intent=goal−current` 对 `z_t`）与协议不同，不得跨实验直接比较。\n"
)
rep("![图1 四任务×三臂成功率](figures/fig1_main_result.png)\n",
    "![图1 四任务×三臂成功率](figures/fig1_main_result.png)\n" + NOTE)

dst.write_text(t, encoding="utf-8")
print("\n".join(log))
print("written", dst, len(t))
