# JEPA 的潜在空间预测是否参与决策：同种子配对消融下的通道承重与归因边界

## 0 摘要

本文问的是 JEPA 的潜在空间预测是否真的参与决策，并把该问题拆成 J1（打分路径真实调用计数大于 0）、J2（断开或替换预测模块后同种子配对闭环显著退化，n≥50，精确 McNemar p<0.05）、J3（潜空间可解码且动作头消费该表征）三条可证伪判据，本轮只走 J2。方法是在 SADL/INTACT 官方线 four_task seed3072 的四任务上做同 checkpoint、同种子、同 episodes 的 predictor-bypass 与 predictor-drop 配对消融，配仓外真实调用计数、精确 McNemar 与五项零 rollout 归因诊断，并按源码审计出的动作头输入 P_1..P_4 重测。主结果是推理期用与丢弃预测器的同种子配对闭环：PushT、Cube 与单任务 Reacher 显著更高，TwoRoom 与 four_task Reacher 未达显著；仓外计数 intact 每 solve 调用 predictor 5 次、bypass 0 次。注入 `intent` 的消融（辅助证据）同样显著退化，但差值只能归因到通道承重，不能归因于「预测」；`P_1..P_4` 进入动作头输入槽且与真未来逐格 16/16 过双对照，但进入输入槽 ≠ 被因果使用，P10 Task D 15/16 检验无效、M2 整体判死/不可判定、E4 门 FAIL，故不能写「预测参与决策」，也不能写泛化成立。

## 1 引言

本文要回答的是：在 SADL/INTACT 官方线的 Direct 部署口径下，JEPA 的 predictor 输出是否进入决策链路、进入的是哪几步、这种进入能支持到哪一句；凭什么能回答，是同一 checkpoint、同一训练种子、同种子逐局配对的 predictor-bypass 与 predictor-drop 闭环保真消融（四任务、n=50、精确 McNemar），配仓外真实调用计数与五项零 rollout 归因诊断，再按源码审计出的动作头实际输入 P_1..P_4 重测；答到什么程度为止，是只支持「predictor 输出进入决策闭环的输入槽并对该槽的替换干预敏感（通道承重）」，不支持「预测参与决策」，也不支持泛化成立。

这个问题不能靠「模型用了 JEPA 架构」或「成功率很高」来回答，因为 actor 完全可能只靠当前观测与目标条件走完闭环而不消费预测器的未来输出。因此把它操作化为三条各自可证伪的判据：J1 规划路径上真实打分调用计数大于 0；J2 断开或替换预测模块后同种子配对闭环显著退化；J3 潜在空间可解码决策相关变量且动作头确实消费该表征。本轮只走 J2，不把 J2 的结果外推为 J1 或 J3。

官方线 INTACT/SADL[1] 在 TwoRoom 上有公开能力读数 739/900=82.11%；本机按官方协议跑锚点（tworoom/direct、seeds 0/1/42、每 seed 100 局），原 goal 组 300/300，把 policy-facing goal 全局错位后为 131/300=43.67%。这证明官方线在本机可运行、可配对复现，但不回答预测器是否被消费：要从「goal 很重要」推进到「预测器输出被消费」，必须钉死判据并做消融。

上一轮自建复现的复盘结论是：当时预注册只写了成功率与条件，没有一条判「潜空间预测是否发生」，流程跑通并给出成功率即可交付，结果被指认为「台上没有 JEPA」；根因不在思维链长度，而在任务定义与判据缺项。本文因此把判据写进预注册，并要求每个结论标注已证实／未获支持／未决；同时不回答「JEPA 范式好不好」或路线是否起决定作用——那是路线层经验命题，本文只回答机制层的有限问题：在官方线可运行 checkpoint 上，预测器输出是否被决策链路消费、以什么方式、边界到哪。

## 2 相关工作

本轮只走判据 J2，因此文献只用于界定读数能写到哪一层、哪些对照是必需的，不用作结果外推。检索与筛选按 PRISMA[2] 口径（源、日期与查询式随复现包）：初筛并集 392 条、精读 40 条、纳入 37 条。

**JEPA 与潜空间世界模型。** SADL/INTACT[1] 报告的是控制成功率与坍缩率，不是决策期预测器输出是否被消费；[3] 的反例说明预测损失小不蕴含任务信息被保留；Roll-JEPA[4] 写明「At inference, we discard the latent predictor」，与本轮决策期消费形成路线对照，但基准不同不能外推。表征几何与控制模型方面，[5] 用 relation-Dirichlet 目标研究可控性与诱导动力学，DR-JEPA[6] 把前向预测器在执行期当航位推算，LeJEPA[7]、V-JEPA 2[8] 与 V-JEPA Policy[9] 以表征或规划可用为读数：这些工作都没有把「决策期预测器输出是否被消费」当作消融对象。

**探针与表征。** 常数基线与 V-JEPA 2 在训练损失下误差几乎相同（0.77 与 0.76），检索成功率却是 9.9% 对 87.1%[10]；[11] 指出冻结嵌入是否保留物理状态信息此前未被检验；线性可解码不等于可操控[12]；递归 rollout 中同一潜变量既作读出又作下一步输入[13]，慢特征偏置导致特征压制与坍缩[14]，易预测特征压制任务相关信息[15]。一项预注册流体实验的判据未被通过[16]。故探针分辨不出依赖，不等于无依赖。

**消融、干预与反事实。** 在 LeWM 四任务上，已实现终点评分优于预测终点评分[17]；以目标潜距离为目标的规划会复现同一批失败动作（stall）[18]；[19] 记录想象误差在接触附近可使计划失败，[20] 的 CI-JEPA 明确不构成因果特征发现，[21] 主张可读性与完整响应可预测性须分开测量，[22] 说明排序更好不必然控制更好；手术步骤预测上冻结 V-JEPA 预测器 token 的主要比较被判 inconclusive[23]。本轮据此不把排序敏感度读成决策因果，也不把「预测器输出测不出差异」读成无依赖。

**统计与报告。** 基准汇总应报告区间估计而非只给点估计[24]，可复现性方面有 NeurIPS 2019 三件套[25] 与 REFORMS 的 32 个问题[26]；配对二分结果以 McNemar 检验为基础[27]；等价必须事前写下等价界，大的 p 值不能替代等价[28]；单一总判词不足以支撑回归结论[29]。形式化与可辨识性文献[30]–[37]只留一句：理论强度由前提决定，一维、线性、高斯、有限表格等假设内的定理不蕴含端到端控制可靠，详见附录 A。本轮读数与文献读数逐项对照见表1。

**表1　本轮读数与文献读数的对照**

| # | 主题 | 文献读数 | 本轮读数 | 可比性边界 |
|---|---|---|---|---|
| 1 | 推理期是否用预测器 | Roll-JEPA 推理期丢弃潜变量预测器 | intact 每 solve 调用 5 次、bypass 0 次 | 基准与协议不同，不能外推 |
| 2 | 潜距离与用途 | 常数基线与 V-JEPA 2 同误差、检索 9.9% 对 87.1% | P10 Task B 16/16 过双对照 | 只到「携带未来信息」，不到「预测参与决策」 |
| 3 | 探针与依赖 | 线性可解码不等于可操控 | P10 Task D 15/16 检验无效/无正向证据 | 检验无效不构成依赖与否的证据 |
| 4 | 干预与因果 | 已实现终点评分优于预测终点 | T3/T3D 候选排序由 predictor rollout 决定，属架构事实 | 不得写成「预测参与决策」 |
| 5 | 统计口径 | 点估计忽视不确定性；TOST 需事前等价界 | 精确 McNemar 与预注册 ±8pp TOST；M2 判死/不可判定原样 | 非显著 ≠ 等价（未做 TOST） |

## 3 判据、材料与方法

### 3.1 三条判据与本轮选择

预注册定义三条判据。J1：规划路径上真实打分调用计数 >0。J2：断开或替换 JEPA 预测模块后，同种子配对闭环显著退化（n≥50，精确 McNemar p<0.05）。J3：JEPA 潜空间可解码决策相关变量，且动作头确实消费该表征（探针＋消融）。本轮只走 J2：官方 Direct 路径的 `solve()` 只调 `model.get_action`，把 `get_cost_calls` 等诊断键硬编码为 0.0，从不调用 `model.get_cost`，故 J1 在该路径按设计不满足；J3 所需的冻结编码器接探针与动作头消融本轮未完成，P9/P10 只做到 actor 输入结构审计与 actor 字面基线回归。

J2 衡量「替换预测器输出后闭环是否显著退化」，不是「预测本身被证明参与决策」。bypass 臂以目标潜变量 `z_next_star=intent` 顶替预测器 rollout 输出（三个 checkpoint 配置均为 `intent_mode: goal_displacement`），actor、action history、goal observation 通道仍在运行。预注册否决线：n<50 不得作否决依据；任一臂 rc≠0、无 sidecar 或超时降参只能写「未验证」；不得把「表征被消费」写成「潜在空间预测参与决策」。J2 成立后，本轮把措辞钉在「predictor 输出通道承重（对该槽的替换干预敏感）」，并以 R9 系列检验该差值能否归因于「预测」。

### 3.2 材料：checkpoint、任务与成功判据

主 checkpoint 为 `four_task/seed3072/intact`，四任务 `weights_epoch_1.pt` 均为 36,091,315 字节、SHA256 同一（`f380f549…`）。另用第二训练种子 3073、单任务 reacher、LeWM 与 INTACT-Lite bundle，按哈希匹配取用；官方池 52 个权重文件、34 个唯一 sha、5 类。已测 eval seed：TwoRoom 0、1、42；PushT 0、42；Reacher 0；Cube 0。成功判据钉死到源码行（表2）。

**表2　四任务成功判据与源码位置**

| 任务 | 成功判据（源码原文/语义） | 源码位置 | 边界 |
|---|---|---|---|
| TwoRoom | `dist = norm(agent_position − target_position); terminated = dist < 16.0`（严格小于） | `two_room/env.py` 272–273 | 按原 goal 判分；131/300 是 swap 下 orig-goal attainment，非 wrong-goal |
| PushT | 位置差严格 `<20`、角度差严格 `<pi/9`；任一步成功即 episode 成功 | `stable_worldmodel/envs/pusht/env.py:347-355` | 7 维 state/goal 只用前 5 个 pose 值 |
| Reacher | `np.all(np.abs(qpos − target_qpos) < 0.05)`（逐分量严格） | `custom_tasks/reacher.py` 30–32；`reacher.py:188-194` `_is_terminated` | 配置 `task: qpos_match`；episode = any-step terminated |
| Cube | `np.linalg.norm(obj_pos − tar_pos) <= 0.04`（含等号，非严格 `<`） | `cube_env.py:1339` | 卡面原写严格不等式与源码不符；报告、预注册与复算按 `<=`，复算 0 不一致 |

R1 独立复算（未复用旧脚本）确认判据一致：成功谓词 300/300 一致，反解最大成功距离 15.981467596257747、最小失败距离 16.536736220124546。

### 3.3 测量仪器：仓外计数器

本轮不采信官方诊断字段作为测量：两臂官方 `forward_calls` 每 solve 均 5.0、总计 10.0，与 bypass 真实调用 0 次冲突。真实计数由仓外 `model.predictor.register_forward_pre_hook` 在每次模块前向入口加一；仪器正负对照 intact 5 次／bypass 0 次，证明计数器有分辨力（n=2 不参与否决或晋级判定）。四任务、所有已测 eval seed 一致：intact 每 solve `[5,5]`、总计 10；bypass `[0,0]`、总计 0。bypass 臂每次 solve 仍有 goal 事件与 5 次 intent 事件、`predict` 事件为 0。

### 3.4 协议、统计与预注册

判据、阈值、alpha=0.05、n=50、单臂 900 s 超时在首次有效评测前写死在各卡 `PREREGISTERED.json`；本轮未改判据与阈值。固定协议：同一 checkpoint、train seed 3072、同一 eval seed、`num_eval=50`、horizon=5、action_block=5、solver batch size 1、eval_budget=50、goal_offset=25、goal_intervention=false；两臂 50 个 episodes 与 start steps 逐项相同。配对统计用不一致对上的精确双侧 McNemar（二项检验），不用渐近卡方；R9-3 另用 TOST（等价区间 ±8pp、alpha=0.05、配对 Wald SE）。每卡另有不读报告、直接从 sidecar/trace/result/status/哈希重算的独立 `verify.py`，均 rc=0（R9-2 140 项 checks、R9-3 87 项、R9-4 34 项、V1b 47 项，0 failed）。

协议偏离原样保留：卡面 checkpoint 路径缺失时用哈希匹配副本或官方四文件；R3 早段取数遇镜像限流，按纪律停手记 `R3_UNVERIFIED_ASSET_BLOCKED`，属时点状态而非最终结论；评测端 dm_control 1.0.34→1.0.40、`glfw` 后端与仅观测补丁；R9-2 全协方差在 N 不足时秩亏，改用目标前 13 主成分子空间（解释 99.45% 方差），判据/阈值未改；R9-3 v1 发现预注册 episode 映射错误，另立 amendment 只纠正映射与身份传递（v1 的 27/50 保留）；R9-4 为 n=10。

### 3.5 研究卡角色（原表压缩）

原表逐卡列示，此处按回答的问题压缩为四组（表3）。

**表3　研究卡角色（按问题分组）**

| 组 | 卡 | 回答的问题与范围 |
|---|---|---|
| 判据锚点与主消融 | R1、R2、R4–R8 | 成功判据绑哪个 goal 与容差（A2 300 条配对）；四任务换 eval seed 配对消融（TwoRoom 0/1/42、PushT 0/42、Reacher 0、Cube 0，n=50） |
| 归因诊断 | R9-0～R9-4、V1 | 目标简并/step0 白送/表征错配等零成本体检、方差分解、四臂对照、线性 surrogate、输入端操纵（n=10）、16 局可视化复核 |
| 输入口径与两臂闭环 | P6、P9、P10、E1、G2、E2 | actor 输入结构审计、按输入口径重测 `P_1..P_4`、推理期用与丢弃预测器两臂、seed3073 复现、单任务 reacher |
| 门、侧线与盘点 | E3/E4、U1、S1_SEEDS、T3/T3D、V2/V3、M2 | Lite 加载/保真度门 FAIL 与正控、官方池只读盘点、LeWM D 门、三臂回放器、同 solve 反事实替换 |

## 4 结果

主结果为推理期用与丢弃预测器的同种子配对闭环（表4，9 行）；注入 `intent` 的消融降为辅助证据（表5），它测的是「注入异常向量是否降分」而非「预测语义是否被利用」。三臂对照见图1（口径见图注）。

**图1　四任务同种子配对闭环成功率：三臂对照（intact / bypass / 丢弃预测器）**

![图1 四任务×三臂成功率](figures/fig1_main_result.png)

注：intact 与 bypass 两臂来自 §4.2 的注入型配对消融（bypass 以 `z_next_star=intent` 顶替 predictor rollout 输出，多 eval seed 配对、n=50）；「丢弃预测器」臂来自 §4.1 的推理期丢弃实验（`current` 全程为 `z_t`、不调用 predictor，`--seeds 0 --episodes 50`）。两处 intact 基线读数一致，但操纵方式（注入向量 `intent=goal−current` 对 `z_t`）与协议不同，不得跨实验直接比较。

### 4.1 主结果：推理期用 vs 丢弃预测器的同种子配对闭环

这是本文最接近问题的比较：同一 checkpoint、同一训练种子、同一 eval seed、逐局配对，唯一操纵是推理期是否使用预测器输出。

口径：`four_task seed3072`，官方 `evaluate.py --planner direct --seeds 0 --episodes 50`，四任务各 n=50/臂（400 局＝200 对），同种子逐局配对，精确 McNemar 双侧（表4）。臂 A 为官方原样（step 0 用 `z_t`，step 1..4 用 `P_1..P_4`）；臂 B 丢弃预测器，`current` 全程为 `z_t`，不调用 predictor（真实前向 0）。对比基线是丢弃预测器臂，不是「无预测器模型的泛化对照」。

**表4　推理期用 vs 丢弃预测器：两臂逐局配对闭环（n=50/臂）**

| 任务 | 训练种子 | 臂 A | 臂 B | b / c | 双侧精确 p | 冻结分支 |
|---|---|:---:|:---:|---:|---:|---|
| TwoRoom | 3072 | 50/50 | 50/50 | 0 / 0 | — | outcomes_identical_no_discordant_pairs |
| PushT | 3072 | 43/50 | 9/50 | 34 / 0 | 1.164e-10 | predictor_arm_higher |
| Reacher | 3072 | 43/50 | 40/50 | 5 / 2 | 0.4531 | no_significant_difference |
| Cube | 3072 | 50/50 | 34/50 | 16 / 0 | 3.052e-05 | predictor_arm_higher |
| TwoRoom | 3073 | 50/50 | 49/50 | 1 / 0 | 1.000 | no_significant_difference |
| PushT | 3073 | 43/50 | 8/50 | 35 / 0 | 5.82e-11 | predictor_arm_higher |
| Reacher | 3073 | 44/50 | 41/50 | 5 / 2 | 0.4531 | no_significant_difference |
| Cube | 3073 | 50/50 | 33/50 | 17 / 0 | 1.53e-05 | predictor_arm_higher |
| Reacher（单任务） | 3072 | 48/50 | 42/50 | 6 / 0 | 0.03125 | predictor_arm_higher |

该 9 行为同一检验族，按原始 p 报告、未做多重校正；单任务 Reacher 一行按探索性看待。

有效性门 F1–F5 全过：臂 A 逐局锚点与官方一致；仓外 pre-hook 计数臂 A 每 run 10 次、臂 B 0 次；`z_t` 为真实编码；臂 B `current==z_t`、`row_u` 全空；官方 6 个文件哈希运行前后一致；独立复算 185 项检查、0 失败。

读数：pusht、cube 与单任务 reacher 显著更高；four_task reacher 与 tworoom 未达显著。第二训练种子 3073 复现同一两臂（四任务方向一致，tworoom 分支标签因 1/0 不一致对而不同）与 P10 Task B 16/16；只有两个训练种子（3074 未跑）、单 eval seed 0。第三类型单任务 reacher 两臂 +12pp，参数量 8,969,540 vs 8,998,910（−29,370，同时含任务集与动作头宽度两个混杂，不做因果归因）。

边界：不能升级为「预测参与决策」或跨种子泛化；**非显著 ≠ 等价**（未做 TOST）；tworoom 无分歧对 ≠ 两臂等价（50/50 双天花板）。

### 4.2 辅助证据：注入 `intent` 的配对消融与归因边界

该消融以 `z_next_star=intent` 顶替 predictor rollout 输出。它测的是「向该输入槽注入异常向量是否降分」，而不是「预测语义是否被利用」；注入向量分布外且与 predictor 输出近乎正交，故本节只作辅助证据，不能单独支撑「预测参与决策」。

固定 `four_task` checkpoint、train seed 3072，同 checkpoint、同 eval seed、同 episodes/start steps 逐局配对（表5），n=50；b 为 intact 成功而 bypass 失败、c 为反向不一致，双侧精确 McNemar p 未做多重校正。

**表5　四任务同种子配对闭环消融（intact vs bypass，n=50）**

| 任务 | eval seed | intact | bypass | b / c | 双侧精确 p |
|---|---:|---:|---:|---:|---:|
| TwoRoom | 0 / 1 / 42 | 50/50 ×3 | 34/50、36/50、34/50 | 16/0、14/0、16/0 | 3.052e-05、1.221e-04、3.052e-05 |
| PushT | 0 / 42 | 43/50 ×2 | 1/50 ×2 | 42/0 ×2 | 4.547e-13 |
| Reacher | 0 | 43/50 | 27/50 | 19/3 | 8.554e-04 |
| Cube | 0 | 50/50 | 33/50 | 17/0 | 1.526e-05 |

仓外真实计数器（`model.predictor.register_forward_pre_hook`）显示 intact 每次 solve 调用 predictor 5 次、bypass 0 次，每 episode 2 次 solve ⇒ intact 10 / bypass 0；官方 `forward_calls` 两臂同为 10.0，与真实计数冲突，不能当测量。

逐任务：TwoRoom 三 seed 均 `first_div_step=1`，第 0 个 action token 相同、预测状态自下一步起影响动作；PushT 两 seed 主结果相同，bypass 49/50 预算耗尽，判定为规划/控制变差而非动作冻结；Reacher 的 bypass 仍成功 27/50 且有 3 个反向不一致，依赖弱于 TwoRoom/PushT；Cube 存在天花板效应——两臂 step 0 已有 19/50 满足判据（38.0%），`c=0` 构造上必然，判据源码为 `<= 0.04`。

锚点：官方线 3 seed × 3 seed 合计 739/900 = 82.11%（官方报 81.5556%）；本机 A2 `tworoom/direct` 原 goal 300/300、全局错位 goal 131/300（43.67%），冻结判据 `B<=150/300` 保住官方线；R1 钉死成功判分绑原 goal（严格 `<16.0`），wrong-goal 158/300、replay-floor 23/300、四象限 147/120/11/22、swap vs floor p=4.59e-41。goal 置换显著改变原目标达成率，只证明「目标条件」进入决策链路，不回答 J2。

边界：四任务同向只是同一 checkpoint/训练种子/已测 eval seed 上的读数，不做等价性检验，不写成通用规律；「归因到通道承重，不归因到预测」，差值不能归因于「预测」。

**归因边界（为什么差值不能写成「预测」）。** R9-0 至 R9-3 四组诊断与对照把差值钉在「通道承重 + 注入扰动」，而不是「预测内容」。

体检（R9-0，n=10 前向）：三任务目标打乱在位置层均非空操作（off-diagonal 中位 44.74 px、3.4825、0.22485 m，打乱后目标变化 1.000），唯 TwoRoom 房间身份仅 21.5% 改变，需降级；step0 白送 Cube 19/50（38.0%），排除后 bypass 保留率 Cube 66%→45.16%、TwoRoom 68%→65.22%、Reacher 配对 62.79%→54.76%；bypass 注入 `intent=goal−current` 而非 goal embedding，与 predictor 输出 cos 中位 −0.006、0.030、−0.185（pred-goal 0.969、0.992、0.597），匹配注入向量均值相对 L2 差 0.593、0.723、0.829，范数出界 34.7%、56.7%、46.7%，无向量 z_rms>3；且 bypass 臂 `goal observation → goal embedding → goal_intent → actor` 仍在运行，bypass 不是无目标信息臂。

前向诊断（R9-1）：goal_emb 单独 R² 只在逐样本方向投影中位口径达 .9393、.9837、.3564，聚合为 .5920、.7935、.4269，pooled 为 .4009、.7235、.2831；随 horizon 上升（step 0 为 .053、.548、.048，step 4 为 .981、.992、.811），`current` 与 goal 高度共线；去 batch 均值后 cos 仍为 .923、.978、.563；注入向量 Mahalanobis 中位 14.27、12.75、11.65 对参照 3.80、3.92、4.46（3.76×、3.25×、2.61×），超参照 95 分位比例 .92、.76、.84；actor 入口直接 `torch.cat([z, intent, z*intent, prev_act_emb])`，无 LayerNorm/L2；solve 内 5 次调用是同一 solve 内 `horizon=5` 的开环自回归 rollout，不是 5 次闭环重规划；`z_{t+k}` 真值无法测，`cos(pred, z_{t+k})` 的判别性比较给不出。

「predictor 是目标重编码」未获支持：上述 goal R² 只在逐样本中位口径对 TwoRoom/Reacher 达 0.9，聚合与 pooled 均低；R9-5 判该回归为相关/共线性读数、不可作因果（见 §4.3）。

对照臂（R9-2，Reacher / eval seed 0 / n=50）与 surrogate（R9-3）见表6：

**表6　Reacher 对照臂与线性 surrogate（n=50）**

| 臂 | success / n | 真实调用 | vs intact p | vs raw bypass p |
|---|---:|---:|---:|---:|
| intact（R7 复用） | 43/50 | 10 | — | — |
| raw bypass（R7 复用） | 27/50 | 0 | — | — |
| calib（矩匹配 k=13） | 21/50 | 0 | 1.05e-05 | 0.2101 |
| noise04（dose 0.4） | 45/50 | 10 | 0.6875 | 1.21e-04 |
| noise08（dose 0.8） | 33/50 | 10 | 0.0213 | 0.1796 |
| swap（predictor-only 交换） | 20/50 | 10 | 2.38e-07 | 0.1671 |
| surrogate v2（主检验） | 25/50 | 0 | 1.211e-4 | 0.8036 |

calib 匹配前 13 主成分均值/协方差后 21/50 落回与 raw bypass 不可区分（p=0.2101），但不能反证所有错配已排除（校准后 93% 样本范数仍在目标观测范围外）；噪声两档存在剂量效应（0.4 档 45/50 与 intact 无显著差，0.8 档 33/50 与 raw bypass 不可区分），但两档不支持「差值可由幅度单独解释」；swap 真实调用 10 次、只沿 solve batch 循环移 1 位输出，成功率 20/50，injected-goal consistency 0/50、own-goal consistency 20/50；random 地板 6/50，所有替换臂均高于随机地板。surrogate v2 留出 R²=0.39788、预注册分支 `3_indistinguishable_from_bypass`；TOST 未通过（vs intact 90% CI [−0.4896, −0.2304]；vs raw bypass [−0.1713, +0.0913]），只能说「与 raw bypass 差异不显著」，不能声称等价；不能推广为「任何重编码都不行」。

合起来把归因钉在：intact−bypass 差值由 predictor 输出通道承载，但「预测内容」与「扰动幅度/分布错配」各占多少仍未定；「掉多少目前可由扰动幅度解释」，两档剂量又不支持幅度单独解释；校准不反证所有错配已排除。

### 4.3 输入端操纵：predictor 输出强依赖 `z_current`

R9-4 复用 n=10 intact capture（eval seed 0；行事件 N=55/60/50），零 rollout、只做前向；固定真实 goal、替换喂给 predictor 的 `z_current`；输入端重建最大差 4.8e-7（TwoRoom/Reacher）、0.0（Cube），基线 cos(row0) 中位 ≥0.99999999。

跨 episode 替换使 cos(P,P0) 中位降到 0.0233、−0.0084、−0.0612（均低于低阈值 0.7），相对 L2 中位 1.38–1.46；换 goal 后 predictor 输出完全相同（cos=1.0、相对 L2=0），因为 `SharedJEPA` 的 goal embedding 不是 predictor 的直接输入，goal 只经 actor 的 `intent=goal−current` 进入动作读出，动作块 L2 中位 1.1123、0.8718、1.2681；时间替换 k=1 的 cos 中位 0.8444、0.9559、0.7944，噪声 0.5 档 0.9746、0.9793、0.9819，1.0 档 0.8520、0.8889、0.9106。三任务分支均为 `state_dependent_strong`。

张力与裁决：R9-1 回归侧 goal 单独 R² 对 TwoRoom/Reacher 达 .9393、.9837，看似「主要在重编码目标」；R9-4 操纵侧换 goal 后输出完全不变。R9-5 去共线验证按预注册 B1 判为相关解释（`R9_5_TENSION_RESOLVED_CORRELATION`），不是用回归覆盖操纵：回归的 goal R² 是相关/共线性读数（Reacher 上 G 与 C 中位 cos .935、>0.9 占 53.3%），不能读作 predictor 输入目标或输出重编码目标；因果依赖在 `z_current`、不在 goal。

边界：n=10 只作方向判断、不作否决依据；不能宣称「预测已被证实」，不能跨 seed/checkpoint 外推，也不能把 goal 替换的 P 不变解释为「goal 通道无效」。

### 4.4 动作头的输入槽与 `P_1..P_4`：进入输入槽 ≠ 被因果使用

P9 源码与重建审计：`SharedActor.forward` 输入四槽 `concat(z, intent, z*intent, query)` 共 4×192 = 768 维，`intent=G−z`；step 0 `current=z_t`、step 1–4 `current=P_1..P_4`；`P_5=u_5` 在最后一次 actor 调用之后才追加，**不是 actor 输入**（只进 `terminal_latent_error`）；按官方结构重建 actor 对存储 `AHAT` 的 maxabs ≤2.9e-6。这是结构/源码事实，不是「预测参与决策」的证据，也不能把 `P_s` 进入输入槽等同于它被因果使用。

按动作头输入口径重测（P10，复用 P6 捕获、未跑新 rollout，冻结配对 `P_j↔z_{t+j}`、j=1..4，`P_5` 全程排除），三组检验见表7：

**表7　动作头输入口径 `P_1..P_4` 的三组检验**

| 检验 | 结果 | 关键读数 |
|---|---|---:|
| Task B 未来信息 | 16/16 | 中位 `d_future` 0.47–2.10、`d_current` 3.03–17.66、`d_persistence` 3.25–17.77；n=29–593 行/格；相对降幅 54%–96% |
| Task C 动作依赖 | 48/48 `action_dependent` | 四臂（原动作、另一 solve 真实动作、打乱、全零）× 四任务 × j |
| Task D 动作头是否使用 `P_j` | 15/16 `probe_cannot_resolve_P_dependence`（检验无效） | 唯一正控通过的 reacher j=3 为 `inconclusive`（ΔR²_P=+0.2420；条件增量 +0.0915 [−0.0403, +0.2005]） |

Task B 上界 `P:=z_{t+j}` 每格 `d_future=0`、persistence 基线 `P:=z_t` 给出 `d_future=d_persistence`，`d_future` 随 j 增大单调上升（cube 0.470→0.596→0.757→0.965；tworoom 0.623→0.859→0.980→1.209）。Task D 的两类无效原因不同：tworoom/cube 留出集不小（13–178 行/组），actor 字面基线 `M0=F(z_t;G,prev_emb_j)` 已解释 `a_j` 方差 0.76–0.90，再加 `P_j` 的 ΔR² 在 −0.032～+0.013（低于正控阈值 0.05）；pusht/reacher 留出仅 11–16 行（8–15 组），M0 只有 0.02–0.35，探针分辨力低。`probe_cannot_resolve` 应判为**检验无效/无正向证据**：在 actor 字面基线下探针分辨不出 `P_j` 的增量，这既不构成动作头使用 `P_j` 的证据，也不构成依赖与否的证据，也不能声称 P 带来 ≥5pp 的额外 R²。口径更正：P9 简化基线 cube k=1 的 +0.0805 换成 actor 字面基线后缩到 **+0.0012**，不得沿用为动作头使用证据。

较早口径 `u_5`（P5B/P6）：P5B 整体严格分支 partial——主表 6/8、补充 k=2/3/4 为 12/12、n≥7 的 18/18；TwoRoom k=5 的 n=3、Cube k=5 的 n=1 为 `insufficient_samples_for_test`；留出探针 14 格中仅 Cube k=1 两格支持、其余 12 格 95% CI 跨 0，距离类 R² 多为负（留出 episode 5–15 个），不读成「P 无信息」。P6 Task A 4/4（`supported`）；Task B/C 的 12 格中 10 格 `direction_correct`、2 格 `direction_not_supported`（reacher arm3、cube arm3，如实保留）。`P=u_5` 不是 actor 输入，只作前向动作依赖与方向的较早口径，不作动作头使用证据。

边界：本节是前向潜空间回归/置换读数（单 checkpoint、单训练种子、复用捕获），不是闭环因果消融；Task B 只测 `P_1..P_4` 相对 persistence 是否更接近未来（距离类读数），不测动作头是否使用 `P`；即使 Task B 为 16/16，仍不能把「携带未来信息」升级为「预测参与决策」。

### 4.5 未过的门：INTACT-Lite 保真度门 FAIL 与 U1 未定位

第四类型（INTACT-Lite glyph bundle）先遇加载门：官方任何分支、README、模型卡与训练脚本都没有 INTACT-Lite 的加载或推理入口；用官方 `module.py` 类做适配加载可 strict load，但三处语义未闭合——encoder `1728 = 3×576` 的组装方式无源码依据、predictor heads 拆分、Lite config。

保真度门 FAIL：archived 口径（Direct、seed 42、100 局/任务、RH=1）四任务成功率 tworoom 33.0%、pusht 14.0%、reacher 19.0%、cube 54.0%，均值 **30.00%**（120/400）vs archived mean **94.00%**，差 **−64.00pp**；未放宽门。自监督诊断 `pred_mse` 0.454 > persistence 0.183。且 archived RH=1 下 `get_action` 只执行 plan 第 0 个动作，而第 0 个动作两臂相同（`current=z_t`），两臂在该口径下物理上不可能产生不同动作。**不得把 30.00% 写成 checkpoint 能力定论，也不得写成第四类型两臂结果**。

U1（定位：未定位）：同 bundle、tworoom 纯前向，预注册判据冻结；独立复算脚本不 import E4 adapter，按官方 `module.py` 结构与 bundle 权重 strict 重建（0 missing / 0 unexpected）。排除 8 类假设与 30 余个 encoder 组装候选后，卡点在 encoder `1728 = 3×576` 组装方式官方无定义；唯一边缘候选仅 −12%/−6%、无源码依据，不足以判「已定位」。锚点 pred_mse 0.4824 vs persistence 0.1927、R²=−0.74（比常均值基线 0.2769 还差）。

正控通过：官方 ViT INTACT four_task seed3072 在同口径下 pred_mse 0.029963 vs persistence 0.650237（ratio 0.0461，115/115）⇒ 量具本身没错，问题指向 Lite 的权重/接口；但这不证明 Lite 具体错在哪，也不是 E4 已修好，E4 门仍 FAIL。

### 4.6 M2 同 solve 反事实替换：整体不可判定

口径（表8）：`four_task seed3072`，主样本为每任务 seed 0 的 solve-0 行 n=50（同种子配对，共 200 行），seed 1 只作跨 solve 供体池与次要复现；`P` 替换发生在 s=1..4 的 actor `current` 槽（同 solve 批内 `[z_t;G]` L2 + Hungarian 一一匹配，goal、动作历史、`a_0` 固定）；控制臂 `cf_cross`、`cf_noise`、`pbar` 与剂量 `P_α=P̄+α·r_k`；翻转率为动作块 `sign(a_s)` 任一分量改变；`ΔQ = Q(cf) − Q(base)`，`Q = −cost`；独立复算 188 项检查、0 失败。

**表8　M2 同 solve 反事实替换：四任务翻转率、ΔQ、剂量与分支**

| 任务 | 翻转率 main / noise | ΔQ main 均值 | ΔQ noise 均值 | ΔQ main vs noise p | 剂量 ρ | 任务分支 |
|---|---:|---:|---:|---:|---:|---|
| TwoRoom | 0.94 / 0.94 | −225.2 | −226.9 | 1.000 | 1.00 | 不可判定（effect_at_noise_floor） |
| PushT | 0.98 / 0.98 | −148.6 | −130.1 | 0.188 | 0.40 | 不可判定（effect_at_noise_floor + dose_not_monotone） |
| Reacher | 0.98 / 0.98 | −111.8 | −44.7 | 6.51e-05 | 1.00 | 通过（限定该任务） |
| Cube | 1.00 / 1.00 | −281.3 | −118.0 | 7.24e-10 | 1.00 | 通过（限定该任务） |

整体判定：**判死 / 不可判定（整体）**。主终点翻转率四任务全部饱和（0.94–1.00，与匹配噪声臂相同，精确 McNemar p=1，无分辨力）；ΔQ 仅 reacher 与 cube 显著超过匹配噪声底、残差剂量单调且 step0 为 0；tworoom 落噪声底（p=1），pusht 噪声底且残差剂量不单调（ρ=0.40）。step0 阴性对照 flip 0/50；跨 solve 与主臂无显著差异。

即使 reacher/cube 子集通过，最小表述只能是「在固定 `z_t`、goal、动作历史与官方 Direct planner 口径下，动作选择对预测器输出 P 的分布内反事实替换敏感」；不得说「预测参与决策」。n=50 下翻转率配对差 MDE 0–0.11、ΔQ 主−噪声 MDE 42–66，MDE 偏大且 seed-1 次要复现不稳定，故**未扩样**。

### 4.7 LeWM/CEM 单列路线：架构事实与 D 门

LeWM 路线与 INTACT 的 predictor-drop 消融不是同一命题：在 LeWM/CEM 口径下候选动作排序由 predictor rollout 唯一决定，这是架构事实而非实验命题；可实验的只剩「预测对动作是否敏感、排序是否准到能支撑成功、goal 条件是否被用」。本文未把大模型投票作为证据：所谓「同义反复」只按架构事实陈述（候选排序由 predictor rollout 决定），模型面板的一致读数不构成独立互证，正文也不作论据采用（见 §8）。

D 门通过：官方 LeWM four_task seed3072、官方 CEM 超参，K=128、20 个 info、每类配对 2560 对；仅改一步 mean|Δcost| 57.06 [54.53, 59.69]、整段重采 112.85 [108.90, 116.93]；重复前向噪声带 0.0；top-30 精英集 20/20 改变；Kendall τ 0.4694 / −0.0137；动作可归因 cost 方差占比 0.2802、跨候选极差÷跨 episode 极差 0.6466；仪器 predictor forward=1000、intent_actor=0；独立复算 39/39。

边界：LeWM 该读数**不得**表述为「预测参与决策」，也不是 INTACT 消融的升级；signed Δ 的 CI 跨 0 不构成「等价」；C（局部排序保真度＋oracle 上界＋预算扫描）、E（goal 条件性）与闭环成功率未做。

## 5 讨论

### 5.1 结论能支持到哪一句

按证据强度分三层，层内只写被读数直接支撑的部分。

1. **主结果：任务依赖的闭环差（表4）与结构事实**：推理期用 vs 丢弃预测器的差在 pusht（43/50 vs 9/50，p=1.164e-10）、cube（50/50 vs 34/50，p=3.052e-05）与单任务 reacher（48/50 vs 42/50，p=0.03125）显著；tworoom（50/50 vs 50/50）与 four_task reacher（43/50 vs 40/50，p=0.4531）未达显著。LeWM 侧 D 门通过只说明 `get_cost` 对候选动作敏感；U1 正控只把 E4 的 `pred>pers` 指向 Lite 权重/接口。
2. **通道承重（辅助证据，表5）**：在 `four_task seed3072` 单 checkpoint、train seed 3072、已测 eval seed 与冻结 n=50 配对协议下，把 predictor 输出替换为 `intent=goal−current` 后，TwoRoom（seed 0/1/42）、PushT（seed 0/42）、Reacher（seed 0）、Cube（seed 0）的闭环成功率均显著退化（精确 p 最小为 PushT 的 4.547e-13，最大为 Reacher 的 8.554e-04），仓外真实计数 intact 每 solve 5 次、bypass 0 次。**归因到通道承重，不归因到「预测」**：差值可能含注入向量的扰动幅度与分布错配（R9-0/R9-1/R9-4）；**bypass 不是无目标信息臂**（goal observation → goal embedding → goal_intent → actor 仍在运行）。
3. **动作头输入槽（结构事实）**：`SharedActor.forward` 四槽 768 维，step 1–4 的 `current` 槽送入 `P_1..P_4`，`P_5=u_5` 不是 actor 输入；P10 Task B 16/16 说明 `P_1..P_4` 相对 persistence 更接近未来（距离类读数），Task C 48/48 说明其随动作变化，seed3073 复现 Task B 16/16。但**进入输入槽 ≠ 被因果使用**：Task D 15/16 为检验无效/无正向证据，故只能写「`P_1..P_4` 在 solve 内进入动作头输入槽并携带未来信息」，不能写「动作头实际消费/使用了 `P_1..P_4`」；P5B/P6 的 `u_5` 读数保留为较早口径，不能作动作头使用证据。

三层之上不加层；本文的结论上限句逐字见 §7。

### 5.2 未获支持的是什么

- **「潜在空间预测参与决策」**：J2 只测到「替换预测器输出导致退化」；P10 Task D 在 actor 字面基线下 **15/16** 格 `probe_cannot_resolve_P_dependence`、reacher j=3 `inconclusive`（ΔR²_P=+0.2420，条件增量 +0.0915 [−0.0403, +0.2005]），`probe_cannot_resolve` 应判为**检验无效/无正向证据**、均不构成动作头使用 `P_j` 的证据，也不能声称 P 带来 ≥5pp 额外 R²；P9 简化基线 cube 的 +0.0805 换成字面基线缩到 +0.0012。**M2 整体判死/不可判定**（tworoom 落噪声底、pusht 噪声底且剂量不单调；仅 reacher/cube 子集通过；翻转率饱和、MDE 偏大、未扩样），即使子集通过，最小表述只能是「动作选择对分布内反事实替换敏感」。LeWM/CEM 口径下「预测参与」的判词只按架构事实陈述，未采用模型投票作论据。故不能升级。
- **「predictor 是目标重编码」**：goal R² 只在逐样本中位口径对 TwoRoom/Reacher 达 .9393/.9837，聚合 .5920/.7935、pooled .4009/.7235；R9-1 回归读数不作因果，R9-4 换 goal 输出不变。
- **「J1 在 Direct 路径成立」与「J3 已完成」**：官方 Direct `solve()` 不调 `model.get_cost`，真实打分调用 0；J3 本轮未做（P5B 留出探针 14 格仅 Cube k=1 两格支持，其余 12 格 CI 跨 0）。
- **「泛化」与「等价」**：仅两个训练种子（3072/3073）、单 eval seed 0、每任务 n=50，seed3074 未跑；非显著处均未做 TOST（R9-3 TOST 未通过），不能写「已跨种子泛化」「等价」。
- **E4 / U1 / LeWM**：E4 门 FAIL 不得写成 checkpoint 能力定论或第四类型两臂结果；U1 未定位；LeWM 该读数不得表述为「预测参与决策」，也不是 INTACT 消融的升级。**不宣称**复现 INTACT-Zero、解决 JEPA、真机零样本。

### 5.3 R9-1 与 R9-4 的张力

R9-1 回归侧 goal 单独 R² 偏高（逐样本中位 .9393/.9837）；R9-4 操纵侧换 goal 输出完全不变（cos=1.0）、跨 episode 换 `z_current` 输出 cos 中位 0.0233/−0.0084/−0.0612。R9-5 去共线验证判 `R9_5_TENSION_RESOLVED_CORRELATION`：高 R² 由与 `z_current` 的共线性承载，**判为相关解释（`R9_5_TENSION_RESOLVED_CORRELATION`），不是用回归覆盖操纵**——回归读数仍是相关读数，操纵建立的因果依赖在 `z_current`、不在 goal；也不能读成「已证实预测 `z_{t+k}`」或「参与决策」。

## 6 局限

1. **种子与 checkpoint 覆盖**：主结果限于 `four_task seed3072` 单 checkpoint；训练种子仅 3072/3073，seed3074 与跨 checkpoint 未跑，seed0/seed42 属缺资产、未验证。
2. **eval seed 不均**：TwoRoom 3 个、PushT 2 个、Reacher 1 个、Cube 1 个；其余 seed 与其他 checkpoint 未测。
3. **样本量与探针功效**：每配对 n=50；R9-0/R9-1/R9-4 为 n=10 capture（N=55/60/50，Cube intact 仅 1 个 solve），只作方向判断、无跨 seed/checkpoint 推断；P10 复用 P6 捕获、高 j 格小（cube j4 312、reacher j4 29、tworoom j4 42）、留出功效有限（pusht/reacher 11–16 行 / 8–15 组）；P5B k=5 的 TwoRoom n=3、Cube n=1；U1 仅 tworoom 单任务 adapter、115 clips、单 checkpoint 单种子，0.48 不得读成能力定论。
4. **口径与协议依赖**：R² 用逐样本方向投影（N<dim），聚合/pooled 口径结论不同；Mahalanobis 依赖 λ 收缩、PCA 残差依赖 k；R9-2 的 p 为 10 组固定比较的原始 p、未多重比较校正；n=50 下 TOST 功效有限；动作块 L2 是归一化 solver 输出而非 raw 物理动作 L2，跨臂共同块受提前终止影响；协议偏离/环境改动原样记录。
5. **Cube 天花板**：intact 50/50、两臂 step 0 已有 19/50 满足判据、c=0 构造必然；判据源码为 `<= 0.04`。
6. **E4/U1**：adapter 带假设、三处未闭合（encoder `1728=3×576` 组装、predictor heads 拆分、Lite config）；自监督诊断 pred MSE 0.454 > persistence 0.183；archived RH=1 下两臂物理上不可能不同；U1 排除 8 类假设与 30 余组装仍**未定位**，正控只指向 Lite 权重/接口。
7. **M2**：ΔQ 主−噪声 MDE 42–66、flip 0–0.11，n=50 下过大；seed-1 次要复现不稳；翻转率主终点饱和、无分辨力；**未扩样**；仅 reacher/cube 子集通过。
8. **LeWM 与部署模式**：D 门只到 `get_cost` 对候选动作敏感；C/E 与闭环成功率未做；4 家同载荷不构成独立互证；结论只覆盖 Direct 模式，Guarded / CEM 未测，真机迁移未做。**决策期闭环干预、跨 seed/checkpoint 复验、TwoRoom per-step trace、E2 的两项混杂（参数 8,969,540 vs 8,998,910）与 V2/V3 每任务 2 局（非新统计证据）同为未闭合项**。

## 7 结论

**能支持到哪一句**：predictor 输出进入决策闭环的输入槽并对该槽的替换干预敏感（归因到通道承重，不归因到「预测」）；`P_1..P_4` 在 solve 内进入动作头输入槽，且携带当前状态与 persistence 之外的未来信息（进入输入槽 ≠ 被因果使用）；推理期用 vs 丢弃预测器的闭环差是任务依赖的。上限句逐字如下：

> 在单 checkpoint（four_task seed3072）/ 单训练种子（并有 seed3073 第二训练种子复现部分读数）/ eval seed 0 / n=50 配对协议下，进入动作头输入槽的 P_1..P_4 携带当前状态与 persistence 之外的未来信息（P10 Task B 16/16；seed3073 16/16），但进入输入槽不等于被因果使用；推理期使用预测器相对丢弃预测器在 pusht/cube 与单任务 reacher 上成功率显著更高（tworoom 与 four_task reacher 未达显著，非等价未证；单任务 reacher 未做多重校正，作探索性读数）；但现有 intact−bypass 差值不能归因于「预测」，能写的是「predictor 输出通道承重」；P10 Task D 15/16 检验无效、M2 整体判死/不可判定、E4 门 FAIL ⇒ 不能写「预测参与决策」，也不能写泛化成立。

**不能支持**：「预测参与决策」（P10 Task D 15/16 检验无效、M2 整体判死/不可判定、LeWM/CEM 口径只按架构事实陈述）；「predictor 是目标重编码」；「已跨种子泛化」；「等价」（非显著 ≠ 等价）；E4 为第四类型结果或 checkpoint 能力定论；LeWM 读数升级；J1（Direct）成立；J3 完成；以及复现 INTACT-Zero、解决 JEPA、真机零样本。

## 8 声明与数据可得性

**利益冲突与资助**：作者声明不存在竞争性利益冲突，未接受 SADL/INTACT 官方作者及模型/数据/基准提供方的资助或财务与非财务支持；未获特定资助，使用研究者自有算力与自费 API。

**数据与代码可得性**：官方模型、代码与四任务数据集为公开资产（`DavidSunok/SADL` revision `d44b6a05…`，MIT）；判别性读数、逐局 sidecar（88 个，未改写、未裁剪）、43 个独立复算脚本与两条单入口（`run_all.py`、`reproduce_all.sh`）**随匿名化复现包提供**。复现包已落盘（2026-12-31 冻结）：`REPRO_PKG.tar.gz`，881,923,879 B，SHA-256 `0703c770f43a12f2…`（前 16 位）；tar 载荷 4000 个文件，`manifest.json` 不在 tar 内、随包目录交付（目录合计 4001 个文件）；包检五项（完整性、可跑性、匿名化、校验、诚实）全部 PASS、rc=0。43 个复算脚本中 42 个在包内 rc=0（依赖见 `requirements.txt`），`U1/recompute_u1.py` 需外部资产（GPU 工作站、外部权重包与 tworoom.h5），包内按设计记 rc=1、已在 GPU 工作站 `device=cuda` 实跑 rc=0（115 clips）。原 53 个脚本中 10 个不属论文实验复现（8 个依赖本机系统件、旧稿或认知节点路径，2 个需 6.2 GiB round9 全资产树），已按裁决移出包外留档（去向与理由见 `FAILURES.md` §9）；其余缺口同列于 `FAILURES.md`。包级单入口 `run_all.py` 只需 Python 3.10 与 stdlib/numpy/scipy，全链覆盖见附录 B。

**第三方资产**：官方代码 `zju3dv/SADL`（commit `193a5062…`，MIT），权重与数据许可 MIT，`src/model` 部分派生自 LeWM（MIT）。

**AI/LLM 使用披露**：LLM 不是核心方法组件；路线判断所用四家 LLM 为公开 API、同一载荷多轮原样重送（有效 4 家 / 4 厂商），仅作专家判断、非验证、不构成独立互证，正文未采用模型投票作为证据；写作与复算脚本编制有 LLM 代理辅助，数字与声称由作者对照源件核对，模型输出不具备作者身份或裁决权。

## 附录 A 形式化与路线对照（F3/G1）

**C01 忠实性**：本轮 bypass 写入的是 `intent = goal − current`（`intent_mode=goal_displacement`），端点按 H 奇偶取 `z0`（偶）或 `zg − z0`（奇），不是目标潜变量 `zg`；Direct solver 不传 `prefix_actions`。故 **C01 字面假设不忠实**；忠实版 `c01_faithful_bypass_no_exact_fit` 已证，字面版 `c01_bypass_endpoint_no_exact_fit` 保留为对照，C02 忠实。形式化检查项与读数见表9。

**表9　形式化检查项与读数**

| 检查项 | 读数 |
|---|---|
| 新增定理/引理与定义 | 12 条定理/引理（含 1 个 lemma）+ 3 个 def；`lake build` rc=0（18487 jobs） |
| 机器检查 | 注释剥离后全库 scan `sorry=0 / admit=0 / axiom=0`；12 条声明公理闭包 `[propext, Classical.choice, Quot.sound]`（`AXIOM_BAD=[]`）；第二内核 Lean checker rc=0；`reproduce.sh` 连续两次 rc=0 |
| 检查器三值自检 | rc=0：正例 PASS、负例 FAIL（显式 witness）、越界例 UNKNOWN；UNKNOWN 按未判定处理 |

**边界**：C01 的线性仿射模型是理想化，不是 R9 非线性网络的性质；未形式化其他候选（C10/C11/C09/C16 等）；未建立 checkpoint 满足假设的结论。

**G1 路线对照（Roll-JEPA）**：训练目标为动作监督 + 未来潜在预测 MSE（λ_next 与 λ_future 默认 1），共享 encoder / action head / latent predictor，无独立 target network、无 stop-gradient、无 EMA target；原文「At inference, we discard the latent predictor」（23M→20M 参数）——训练期用预测、推理期丢弃。与本轮决策期消费 predictor（intact 每 solve 5 次、bypass 0 次）形成路线对照；两者基准、checkpoint、评测协议不同，不能外推；该文自报读数（LIBERO 96.7%、DexJoCo 64.3%、RoboTwin 2.0 86.3%/83.7%、有效秩降 79%、成功率 +4.17pp）本机未复现，不能当作本轮证据；其 +4.17pp 来自训练期未来损失消融，不是决策期 predictor 因果消融，不能说「预测参与决策」。

## 附录 B 资产盘点与复现环境

**官方 checkpoint 池（只读盘点，未跑实验，表10）**：HF `DavidSunok/SADL` rev `d44b6a05eeebe8e6c3440f038cb549b058c8c156`，三方核对（HF LFS oid / `CHECKPOINTS_SHA256.txt` / `JEPA-Training/SHA256SUMS`），`verify_pool.py` 1837 项检查、0 失败。

**表10　官方 checkpoint 池只读盘点**

| 盘点项 | 读数 |
|---|---|
| 权重文件 | 52 个（48 个 SharedJEPA 任务目录 `weights_epoch_1.pt` + 4 个 Lite bundle） |
| 唯一 sha256 | 34 个（30 SharedJEPA + 4 bundle）；6 个重复组，重复多占 649,643,670 B |
| 类型 | 5 类：T1 INTACT×four_task、T2 INTACT×single_task、T3 LeWM×four_task、T4 LeWM×single_task、T5 INTACT-Lite glyph |
| 已跑覆盖 | 仅 T1 的 seed3072、seed3073 与 T2 的 reacher（E2）；其余 32 个唯一 sha 未跑 |
| 未跑原因 | T3/T4 的 predictor-drop 两臂不可直接定义（objective=lewm、无 actor loss、官方评测为 CEM）；T5 无官方加载入口且 E4 门 FAIL |
| 数据集 H5 | 四项合计 259,925,213,184 B（242.07 GiB），本卡未下载，仅记录字节数 |

**边界**：盘点不是实验覆盖，不得把「池里有多少」写成「验证过多少」。另：官方 `forward_calls` 诊断键硬编码，不能当测量。

**两端环境（2026-12-28 实测记录，偏离原样保留；表11）**

**表11　两端复现环境（2026-12-28 实测记录）**

| 端 | 环境 |
|---|---|
| 复算端 | Ubuntu 22.04.5 LTS，8 vCPU，14.71 GiB RAM；Python 3.10.12，torch 2.12.1+cu130（CUDA 不可用，无 GPU）；numpy 2.2.6、scipy 1.15.3、h5py 3.16.0、mujoco 3.13.0 |
| 评测端 | Windows 11 build 26300，Ryzen 9 5950X，63.9 GiB RAM，24,576 MiB 显存 GPU（sm_86）；Python 3.13.0，torch 2.6.0+cu124，dm_control 1.0.40、mujoco 3.8.1、stable-worldmodel 0.1.0、ogbench 1.2.1 |
| 环境偏离 | dm_control 1.0.34→1.0.40（旧版报 `MjModel` 无 `cam_orthographic`）；工作副本 `evaluate.py` 的 `MUJOCO_GL`/`PYOPENGL_PLATFORM` 默认值由 egl 改 glfw；`world.py` 仅观测补丁；官方仓库与 checkpoint 未改 |

**复现与校验入口**：包级单入口 `run_all.py` 覆盖 S1 manifest 完整性（4000/4000 一致）、S2 读数表对账（11 卡通过、2 卡 SKIP）、S3 88 个 sidecar 内部一致性（88/88 一致），包检实测 rc=0；S2 对 T3D、V3 记 SKIP，因两卡 `verification.json` 未随包（数值见包内 `REPORT.md` 与 `selftest_output.json`）。沿用 round9 的 `reproduce_all.sh`（配 `README_REPRO.md`）把各卡独立复算串成一条链；每步判据为进程 rc == 期望值，不满足即 `FAIL`，标 `known-drift` 的步骤（目前仅 `verify_round9`）原样记 rc、不当通过。**实测范围**：`bash reproduce_all.sh --smoke` 实测 rc=0，仅覆盖 `R1_recompute` 与 `R2_verify`；完整链 29 步需 round9 全资产树（6.2 GiB）与 242 GiB H5，未在包内重跑，不得读作「全量已复现」。独立验收脚本 `verify_p0_4.py` 于 2026-12-28 实测 `P0_4_VERIFY_CHECKS=50 FAILED=5`、rc=1（失败项含 P10 Task D 校验读数为 0/0，及代码快照、匿名包与部分 README 引用尚未生成）；该脚本已按 2026-12-31 裁决移出包外留档，原读数与归因见 `FAILURES.md` §1、§9。各卡独立复算结果：P9 1140/0、P10 1293/0、P6 764/0、E1 185/0、G2 355/0、E2 87/0、M2 188/0、T3D 39/39、V3 34/34。

## 附录 C 可视化复核与交付件（V1/V2/V3）

**V1a 素材**：原记录无图像帧，用独立控制副本按同 episodes/start steps 重跑渲染 16 局（4 任务 × 2 臂 × ep0/ep1），共 494 帧 PNG；16/16 局 success 与已存 sidecar 逐项相等；浮点尾差最大 0.007812（未改变任何 success/criterion/终止步）；Cube 固定局两臂均在 step 0 终止、只有 1 帧。

**V1b 成片**：`jepa_round9_progress.mp4`，224.636 s，1280×720，30 fps，6735 帧，6,266,011 字节，H.264 + AAC，六段齐全；`verify.py` 输出 `VERIFY_CHECKS=47 FAILED=0 rc=0`；Cube 另选 eval 序号 3、7 仅作展示，字幕注明「另选、不计入任何成功率」。

**V2 并排回放器**：三臂并排（`intact`/`bypass`/`swap_action`）+ 留出集线性探针解码的未来轨迹；`swap_action` 固定 `z_t,G` 只替换喂给 predictor 的动作上下文，不是「没有预测」。共 30 局 / 990 帧（标准 24 局 + cube_alt 另选 6 局，后者仅展示运动、不计入成功率）；每处「画出来的预测」标注探针留出 R² 与中位绝对误差，失败局全部保留。

**V3 自包含单文件**：`jepa_v2_player_standalone.html` 4,760,171 B，990/990 帧内嵌（data URI），无 http(s)/外部脚本；离线自测 34/34 PASS；页面顶部常驻验收边界框（6 条 + 四任务探针留出表）。

**边界**：V1/V2/V3 均为对既有读数的可视化复核与交付封装，**不是新统计证据**，不新增实验结论；样本为单 checkpoint、单训练种子、eval seed 0、每任务 2 局，不能写「预测参与决策」。

## 参考文献

按正文首次出现顺序编号 [1]–[37]；预印本标 `arXiv (preprint)`。

[1] Sun, J.; Feng, Y.; Liu, M.; et al. SADL: On the Demand-Supply Geometry of Representation Collapse. 2026. arXiv:2611.21596 (preprint). https://arxiv.org/abs/2611.21596

[2] Page, M.J.; McKenzie, J.E.; Bossuyt, P.M.; et al. The PRISMA 2020 statement: an updated guideline for reporting systematic reviews. 2021. BMJ 372: n71. https://doi.org/10.1136/bmj.n71

[3] Toso, L.F.; LeCun, Y.; Anderson, J.; et al. Preserving Unstable Modes Through Inverse Dynamics in JEPA World Models. 2026. arXiv:2610.07540 (preprint). https://arxiv.org/abs/2610.07540

[4] Yang, F.; Su, Y.; You, Y.; et al. Roll-JEPA: Compressing the World Without Losing Control. 2026. arXiv:2612.37438 (preprint). https://arxiv.org/abs/2612.37438

[5] Das, A.; Lee, J.; Kaski, S. Designing JEPAs for Control: Spectral Geometry and Controllable Affine Dynamics. 2026. arXiv:2612.31136 (preprint). https://arxiv.org/abs/2612.31136

[6] Wang, Y.; Zhang, Y.; Du, D.; et al. DR-JEPA: Dead Reckoning with JEPA World Models for Long-Horizon Manipulation under Unreliable Vision. 2026. arXiv:2612.35193 (preprint). https://arxiv.org/abs/2612.35193

[7] Balestriero, R.; LeCun, Y. LeJEPA: Provable and Scalable Self-Supervised Learning Without the Heuristics. 2025. arXiv:2511.08544 (preprint). https://arxiv.org/abs/2511.08544

[8] Assran, M.; Bardes, A.; Fan, D.; et al. V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning. 2025. arXiv:2506.09985 (preprint). https://arxiv.org/abs/2506.09985

[9] Zhang, Y.; Zhao, J.; Fan, C.; et al. V-JEPA Policy: Building Effective World-Action Models on Predictive Visual Latents. 2026. arXiv:2609.37250 (preprint). https://arxiv.org/abs/2609.37250

[10] Rozza, A.; Mambelli, D.; Taresch, J.; et al. Closer is not always better: evaluating latent predictions for video world models. 2026. arXiv:2612.35131 (preprint). https://arxiv.org/abs/2612.35131

[11] Fan, Y.; Qiu, C.; Dong, R.; et al. Do Embeddings Know the Physical States? A Benchmark for Representations of Environmental Ecosystems. 2026. arXiv:2612.40380 (preprint). https://arxiv.org/abs/2612.40380

[12] Das, V.; Khetan, V. Topology Governs Steerability: Geometry and Causal Control of Physical Variables in V-JEPA 2. 2026. arXiv:2612.18975 (preprint). https://arxiv.org/abs/2612.18975

[13] Lai, X.; Ding, Z.; Chen, W.; et al. State-Readout Decoupling for Latent World Models. 2026. arXiv:2612.36436 (preprint). https://arxiv.org/abs/2612.36436

[14] Karmann, M.; Li, S.; Internò, C.; et al. MotionJEPA: Preventing Temporal Feature Collapse by Capturing Visual Changes in Latent Space. 2026. arXiv:2609.23881 (preprint). https://arxiv.org/abs/2609.23881

[15] Kappiyath, A.; Zhu, X.; Yin, L. Mitigating Feature Suppression in JEPA through Temporal Discrimination and Difficulty Prediction. 2026. arXiv:2612.16728 (preprint). https://arxiv.org/abs/2612.16728

[16] Modgil, M. Readable Is Not Steerable: Pre-Registered Tests of Physical Structure in Learned Fluid Representations. 2026. arXiv:2611.05577 (preprint). https://arxiv.org/abs/2611.05577

[17] Lei, Y. How World Models Misjudge Actions: A Case Study of LeWM. 2026. arXiv:2612.32755 (preprint). https://arxiv.org/abs/2612.32755

[18] Lin, C.; Wang, H.; Tu, Y.; et al. When World Models Stall: Execution-Conditioned Planning in Latent Space. 2026. arXiv:2612.37206 (preprint). https://arxiv.org/abs/2612.37206

[19] Yan, B.; Zhang, Q.; Kan, Z.; et al. You Only Dream Once: Checking Where Imagination Errors Differ in World-Model Planning. 2026. arXiv:2612.35444 (preprint). https://arxiv.org/abs/2612.35444

[20] Dutta, M.; Vyas, R.; Roy, M. CI-JEPA: A Counterfactual Analysis of Latent Representations in Joint-Embedding Predictive Architectures for Self-Supervised Learning. 2026. arXiv:2610.05043 (preprint). https://arxiv.org/abs/2610.05043

[21] Zhu, M.; Zhang, A. MultiEcho: Paired Counterfactual Experiments for Interpreting Frozen World Models. 2026. arXiv:2609.33347 (preprint). https://arxiv.org/abs/2609.33347

[22] Pandya, K. pico-WAM: Evaluating Counterfactual Prediction and Planning Error in a Compact World Action Model. 2026. arXiv:2611.01039 (preprint). https://arxiv.org/abs/2611.01039

[23] Garcia, L.G.R.; Moreno, S.M.; Gomez, M.E.; et al. Rollout or Routine? A Frozen V-JEPA Predictor versus Workflow Priors for Surgical Step Anticipation. 2026. arXiv:2612.23371 (preprint). https://arxiv.org/abs/2612.23371

[24] Agarwal, R.; Schwarzer, M.; Castro, P.S.; et al. Deep Reinforcement Learning at the Edge of the Statistical Precipice. 2021. NeurIPS 2021; arXiv:2108.13264 (preprint). https://arxiv.org/abs/2108.13264

[25] Pineau, J.; Vincent-Lamarre, P.; Sinha, K.; et al. Improving Reproducibility in Machine Learning Research (A Report from the NeurIPS 2019 Reproducibility Program). 2021. JMLR 22(164): 1–20; arXiv:2003.12206 (preprint). https://arxiv.org/abs/2003.12206

[26] Kapoor, S.; Cantrell, E.; Peng, K.; et al. REFORMS: Consensus-based Recommendations for Machine-learning-based Science. 2024. Science Advances 10: eadk3452; arXiv:2308.07832 (preprint). https://doi.org/10.1126/sciadv.adk3452

[27] McNemar, Q. Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages. 1947. Psychometrika 12(2): 153–157. https://doi.org/10.1007/BF02295996

[28] Lakens, D. Equivalence Tests. 2017. Social Psychological and Personality Science 8(4): 355–362. https://doi.org/10.1177/1948550617697177

[29] Huo, J.; Wan, Z.; Mao, Z.; et al. One Verdict Is Not Enough: Regression Testing Learned World Models and Their Test Harnesses. 2026. arXiv:2610.41130 (preprint). https://arxiv.org/abs/2610.41130

[30] Çelik, R.K.; Göloğlu, C. Beyond Full Rank: Jacobian Volume Inversion in Gaussianized JEPAs. 2026. arXiv:2612.41268 (preprint). https://arxiv.org/abs/2612.41268

[31] Chen, T. Why JEPA and LeJEPA Can Fail at Every Global Optimum: A Mathematical Impossibility Result for Predictive Representation Learning. 2026. arXiv:2612.26987 (preprint). https://arxiv.org/abs/2612.26987

[32] Balestriero, R.; LeCun, Y. Proving and Improving the Platonic Representation Hypothesis with JEPAs. 2026. arXiv:2610.39302 (preprint). https://arxiv.org/abs/2610.39302

[33] Li, X. Same-State Pairs Make One JEPA Proof of the Platonic Representation Hypothesis Vacuous. 2026. arXiv:2611.16182 (preprint). https://arxiv.org/abs/2611.16182

[34] Liu, Y.; Huang, Z.; Shi, J.Q. I Act Therefore I Am: When Is JEPA's Action-Conditioning Enough to Learn Causal Mechanisms? 2026. arXiv:2609.31161 (preprint). https://arxiv.org/abs/2609.31161

[35] Wang, C.; Gao, X. Resolving Rotational Ambiguity in JEPA World Models with Anisotropic Predictors. 2026. arXiv:2612.24874 (preprint). https://arxiv.org/abs/2612.24874

[36] Wu, J.; Fan, W.; Zhang, D. Order-Consistent Latent Geometry for Reliable Short-Horizon Planning in World Models. 2026. arXiv:2610.18570 (preprint). https://arxiv.org/abs/2610.18570

[37] Kim, T.; Yuceel, E.; Hong, S.; et al. JEPA-Shield: Safe Diffusion Planning with Latent World Models via Conformal Shielding. 2026. arXiv:2611.29609 (preprint). https://arxiv.org/abs/2611.29609

**说明**：[24] 的 arXiv 记录标注为 NeurIPS 2021 Outstanding Paper Award（arXiv API `comment` 字段，已核）；[25] 的 `comment` 为「To appear at JMLR」，故记 2021 JMLR 并附 arXiv 号；[26] 期刊版为 Science Advances 10(18): eadk3452（2024），预印本 arXiv:2308.07832（2023，题名略异）。三者的年份依据均来自快照/arXiv 元数据，不是记忆。
