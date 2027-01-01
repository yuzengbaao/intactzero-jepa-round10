# JEPA 潜在空间预测是否参与决策：基于 SADL/INTACT 官方线四任务 predictor-bypass 配对消融的阶段性研究报告（Round 9）

**版本**：2026-12-30（Round 9 投稿化稿 · 合入 P0-2 相关工作与引用体系、P0-3 声明块、P0-4 复现包）　**工作目录**：`<HOME>/work/intactzero-full-20261225/round9/`　**体裁**：阶段性研究论文（内部预印本）

---

## 0 摘要

**目的与问题**：本轮要回答的问题是「JEPA 的潜在空间预测是否真的参与了决策」。它被拆成三条可判定的判据：J1（规划路径上真实打分调用计数 > 0）、J2（断开/替换 JEPA 预测模块后，同种子配对闭环显著退化，n≥50，精确 McNemar p<0.05）、J3（潜在空间可解码决策相关变量，且动作头确实消费该表征）。本轮走 J2，并在补全版把「动作头实际消费的 P_1..P_4」单独重测（P9/P10）。

**方法**：在 SADL/INTACT 官方线（`four_task` checkpoint，train seed 3072）的四个任务（TwoRoom、PushT、Reacher、Cube）上，用 `bypass` 开关把预测器 rollout 输出替换为 `intent = goal − current`，保持同一 checkpoint、同 train seed、同 eval seed、同 episodes/start steps 做 n=50 配对消融；用仓外 `model.predictor.register_forward_pre_hook` 统计真实调用；用精确 McNemar 检验；并追加 R9-0 至 R9-4 五项零 rollout 诊断/对照/输入操纵用于界定差值归因。补全版另纳入同一官方线上的消费口径重测（P9/P10）、`u_5` 动作依赖（P6）、推理期用/弃预测器对照（E1 seed3073 G2、单任务 reacher E2）、第四类型前置门（E3/E4 与 U1 定位/正控）、官方 checkpoint 池盘点（S1_SEEDS）、LeWM 路线异构面板与 D 门（T3/T3D）、可视化回放（V2/V3）、同 solve 内 P 反事实替换（M2）；全部新读数均带口径、基线、样本量与源文件指针（§5.11–§5.21、§11）。

**已证实**（均限写明的 checkpoint / 训练种子 / 评测种子 / 样本量 / 基线，不是无条件结论）：
1. **旧 bypass 主结果（归因到通道承重，不归因到预测）**：在单 checkpoint（four_task seed3072）、单 train seed（3072）与已测 eval seed 上，四任务同种子配对闭环均显著退化（TwoRoom 三个 eval seed 50/50 vs 34–36/50；PushT 43/50 vs 1/50；Reacher 43/50 vs 27/50；Cube 50/50 vs 33/50），仓外真实计数器显示 intact 每次 solve 调用 predictor 5 次、bypass 0 次；据此只能写「predictor 输出通道在决策闭环中被消费（表征被消费／通道承重）」。差值可能含注入向量的扰动幅度/分布错配（R9-0/R9-1/R9-4），**不能归因于「预测」**。
2. **按动作头消费口径（P9/P10）**：`SharedActor.forward` 四槽 768 维 `concat(z, intent=G−z, z*intent, query(SharedCore([z,G], prev_emb)))`，step 0 `current=z_t`、step 1–4 `current=P_1..P_4`，`P_5=u_5` 在最后一次 actor 调用后才产生、**不是 actor 输入**。P10 Task B：动作头实际消费的 `P_1..P_4` 与真未来 `z_{t+j}`（j=1..4）逐格 **16/16** 通过冻结双对照（中位 `d_future` 0.47–2.10、`d_current` 3.03–17.66、`d_persistence` 3.25–17.77；逐格 n=29–593 行；相对降幅 54%–96%）；Task C 48/48 个 (任务, 臂, j) 格 `action_dependent`；第二训练种子 seed3073 复现 Task B **16/16**（G2）。
3. **推理期使用 vs 丢弃预测器的闭环差别是任务依赖的（E1/G2/E2）**：臂 A 官方原样、臂 B 丢弃预测器（`current=z_t`、predictor 真实前向 0）；pusht 43/50 vs 9/50（p=1.164e-10；seed3073 43/50 vs 8/50，p=5.82e-11）、cube 50/50 vs 34/50（p=3.052e-05；seed3073 50/50 vs 33/50，p=1.53e-5）、单任务 reacher 48/50 vs 42/50（+12pp，p=0.03125）显著更高；tworoom 50/50 vs 50/50（seed3073 50/50 vs 49/50，p=1.000）与 four_task reacher 43/50 vs 40/50（p=0.453125）未达显著，**非显著 ≠ 等价**（未做 TOST）。
4. **P5B 的 `u_5` 前向读数（口径更正后保留）**：在固定 checkpoint / eval seed 0 / 每任务 50 episodes 上，`P=u_5` 在潜空间距离上显著更接近未来而非当前状态、且显著优于 persistence（主表 6/8 格过、补充 k=2/3/4 12/12 格过、n≥7 的 18/18 格过，整体严格分支 partial）。**口径更正**：P9/P10 查实 actor 消费的是 `P_1..P_4`，`P_5=u_5` 不是 actor 输入，故 P5B/P5C/P6 的 `u_5` 读数不能直接作为动作头消费内容的证据；消费口径见上条 P10。
5. **形式化与路线对照**：F3 判 C01 字面假设不忠实（bypass 写入 intent=goal−current，端点为 z0 与 zg−z0 交替），忠实版已证；12 条新定理、零 sorry、build rc=0、公理闭包三条、检查器三值自检 rc=0。G1 全文：Roll-JEPA 写明「At inference, we discard the latent predictor」——训练期用预测、推理期丢弃，与本轮 checkpoint 决策期消费 predictor 形成路线对照。
6. **LeWM 侧（T3/T3D，单列路线）**：异构面板 4 家/4 个不同厂商 4/4 判「同义反复」——在 LeWM/CEM 口径下候选动作排序由 predictor rollout 唯一决定，是**架构事实、非实验命题**；4/4 判自训练 (b) 砍、C 须与 oracle 上界和预算扫描同报。D 门通过：仅改一步 mean|Δcost| 57.06 [54.53, 59.69]、整段重采 112.85 [108.90, 116.93]、重复前向噪声带 0.0、top-30 精英集 20/20 改变、Kendall τ 0.4694 / −0.0137、动作可归因 cost 方差占比 0.2802、极差比 0.6466、predictor forward=1000、intent_actor=0、独立复算 39/39。该读数只说明 `get_cost` 对候选动作敏感，**不得表述为「预测参与决策」**，也不是 INTACT 消融的升级。
7. **U1 正控（限定）**：官方 ViT INTACT four_task 在与 U1 相同的 probe 口径下 pred 0.029963 vs persistence 0.650237（ratio 0.046，115/115 clips pred<pers）⇒ probe 口径本身可产出正常读数；E4 的 `pred>pers` 归因指向 INTACT-Lite 权重/接口（encoder 1728 组装、z 空间/head 语义），**不在量具**。同一 U1 诊断在 Lite 上仍是 `pred 0.4824 > persistence 0.1927`、**未定位**（排除 8 类假设与 30 余个组装候选）；这不等于 E4 已修好。

**未获支持**：
- P5B 更新与 P10 消费口径重测后，仍不能把「predictor 输出携带未来信息」或「表征被消费」升级为「预测参与决策」。P10 Task D 在 actor 字面基线下 **15/16** 个 (任务, j) 格为 `probe_cannot_resolve_P_dependence`，唯一正控通过的 reacher j=3 为 `inconclusive`（ΔR²_P=+0.2420，条件增量 +0.0915 [−0.0403, +0.2005]）；P9 简化基线 cube k=1 的 +0.0805 在 P10 换成 actor 字面基线后缩到 +0.0012。`probe_cannot_resolve` **不能读成「无依赖」**，也不能声称 P 带来 ≥5pp 的额外 R²。
- P5B 留出探针未普遍显示任务变量解码优势（14 格中仅 Cube k=1 两格支持，其余 12 格 95% CI 跨 0）；「predictor 是目标重编码」未获支持；J1 在 Direct 路径上不成立（官方 stats 键硬编码为 0，真实调用为 0），J3 本轮未做。
- **M2（同 solve 内 P 的分布内反事实替换）整体判死/不可判定**：四任务翻转率全部饱和（0.94–1.00，与匹配噪声臂相同，精确 McNemar p=1，无分辨力）；ΔQ 主−噪声：tworoom p=1.0（落噪声底，判死）、pusht p=0.188 且残差剂量不单调（ρ=0.40，判死）；仅 reacher（p=6.51e-5，ρ=1）与 cube（p=7.24e-10，ρ=1）通过，整体 **不可判定**；step0 阴性对照严格 0；MDE 偏大（ΔQ 主−噪声 42–66）且 seed-1 次要复现不稳定，**未扩样**。即使该两任务子集通过，最小表述只能是「动作选择对预测器输出的分布内反事实替换敏感」，不得写「预测参与决策」。
- **E4 的保真度门 FAIL**：mean 30.00% vs 归档 94.00%（−64.00pp，120/400）；4 任务 strict load 通过（每任务 307 keys）只是权重可加载；encoder `1728=3×576` 组装、predictor heads 拆分、Lite config 三处未闭合；自监督诊断 pred MSE 0.454 > persistence 0.183；archived RH=1 下两臂物理上不可能产生不同动作。不得把 30.00% 写成 checkpoint 能力定论，也不得写成第四类型两臂结果。
- **T3 面板与 LeWM 侧**：CEM 口径下「预测参与」是架构事实/同义反复，非实验命题；C（局部排序保真度 + oracle 上界 + 预算扫描）、E（goal 条件性）与闭环成功率均未做。
- **泛化未成立**：仅两个训练种子（3072/3073）、单个 eval seed 0、每任务 n=50，seed3074 未跑；tworoom 分支标签种子间不一致。非显著 ≠ 等价；不能写「已跨种子泛化」。本论文不宣称复现 INTACT-Zero、不宣称解决 JEPA、不宣称真机零样本。另有 J3 未做；F3 判 C01 字面假设不忠实；G1 的 Roll-JEPA 属路线对照、其论文读数本机未复现。

**未决**：决策期 predictor 是否被因果消费仍未测（P10 Task D 15/16 无法分辨 + M2 只到「动作选择对分布内反事实替换敏感」的限定子集）；U1 未定位（官方无 INTACT-Lite 模型类/config/加载器，卡在 encoder 1728=3×576 组装与 z 空间语义）；M2 是否扩样（当前 n=50、MDE 偏大、跨 seed 不稳）待裁；P5B k=5 仅 n=3/1；跨 checkpoint 外推未验；留出探针功效不足（留出 episode 5–15 个、距离类 R² 多为负）。R9-1 回归与 R9-4 操纵的张力已由 R9-5 去共线验证按预注册 B1 判为相关解释（`R9_5_TENSION_RESOLVED_CORRELATION`）：回归的 goal R² 是相关/共线性读数，不能读作 predictor 输入目标或输出重编码目标，因果依赖在 `z_current`；差值中「预测内容」与「扰动幅度/分布错配」各占多少仍未定；G1/Roll-JEPA 与其它外部论文读数本机未复现。

**关键词**：JEPA；潜在空间预测；SADL/INTACT；predictor-bypass；配对消融；精确 McNemar；归因边界；R9 诊断；P10 消费口径；LeWM/CEM 架构事实；M2 反事实；E4 保真度门

---

## 1 引言与问题

### 1.1 问题是什么

匿主在 2026-12-26 收敛后的目的句是：**验证 JEPA 的潜在空间预测是否真的参与了决策**。这个问题不能靠「模型用了 JEPA 架构」或「成功率很高」来回答，因为一个 actor 完全可能只靠当前观测与目标条件走完闭环，而不消费预测器的未来输出。因此本轮把它操作化为三条各自可证伪的判据 J1/J2/J3（见 §3），并把「模型是否参与」与「哪条证据路径成立、范围到哪里」分开记录。[源：`<HOME>/work/intactzero-full-20261225/round9/PREREGISTERED.json`]

### 1.2 背景一：官方线的能力宣称与本机复现锚点

官方线 INTACT/SADL[1] 在 TwoRoom 上有公开能力读数：`round8` 的专家组背景材料记录「INTACT 官方线训练 3 seed × 评测 3 seed 合计 739/900 = 82.11%（官方报 81.5556%）」[源：`<HOME>/work/intactzero-full-20261225/round8/PANEL_Q_J3_route_a.md`]。本机在 A2 实验中按官方协议跑锚点：`tworoom/direct`、seeds 0/1/42、每 seed 100 局，原 goal 组为 300/300（100%），把 policy-facing goal 全局错位后为 131/300（43.6667%）[源：`<HOME>/work/intactzero-full-20261225/round2/A2/RESULT.md`]。这说明官方线在本机可运行、可配对复现；但「原 goal 300/300」只证明锚点成立，不回答 JEPA 是否在决策中被消费。要从「goal 很重要」推进到「预测器输出被消费」，必须钉死判据、做消融。

### 1.3 背景二：「台上没有 JEPA」的指认与判据缺项

2026-12-24 的认知归档记录了对上一轮自建复现的复盘：当时预注册只写了成功率与 S 条件，**没有一条判「潜空间预测是否发生」**，流程跑通并给出成功率即可交付，结果被匿主指认为「台上没有 JEPA」。复盘的结论是：根因不是思维链长度，而是任务定义/判据缺项这个结构层；修法是下一版预注册必须含在场判据（M1–M4），任一项不存在就不得称「JEPA 复现」。[源：`<HOME>/llm-wiki-vault/wiki/cognition-20261224-jepa-not-in-loop-task-definition.md`]

因此本轮把判据写在预注册里（J1/J2/J3），并要求每个结论标注「已证实／未获支持／未决」；本轮**只走 J2**，不把 J2 的结果外推为 J1 或 J3。

### 1.4 本轮的问题边界

本轮不回答「JEPA 这个范式好不好」或「JEPA 路线是否起决定性作用」——那是路线层经验命题，只能由外部实证判定，Lean 形式化证明的是论文 arXiv:2610.07540[2] 的两条定理（线性条件式），不是 JEPA 架构与路线 [源：`<HOME>/llm-wiki-vault/wiki/cognition-20261222-jepa-route-vs-theorem-boundary.md`]。本轮只回答工程层/机制层的有限问题：在官方线可运行 checkpoint 上，预测器输出是否被决策链路消费，消费的方式与边界是什么，以及我们距离「JEPA 理论指导工程化应用」还差哪些步骤。

---

## 2 相关工作

本节按五个主题梳理与本轮问题直接相关的一手文献：2.1 JEPA 与潜空间世界模型；2.2 潜空间探针与表征；2.3 消融、干预与反事实；2.4 形式化与定理；2.5 统计与报告规范。检索源、查询词、检索日期与纳入排除口径见表 2-B；每条外引的原文坐标与摘句随附于本节的引用证据表（§11.5），正文引用一律按首现顺序编号。本轮只走判据 J2（§3），因此文献只用于界定「本轮读数能写到哪一层、哪些对照是必需的」，不用作结果外推。

### 2.1 JEPA 与潜空间世界模型

本轮 checkpoint 取自 SADL/INTACT 官方线 [1]。SADL 指出，在 JEPA 中「投影器输出受良好约束」本身并不阻止表征坍缩：初始化起编码器表征即被跨输入共享的成分主导，正则化若只加在投影器之后便无法纠正；其主张是在编码器侧按「供给—需求」直接约束，并在 LeWM 与 INTACT 的单任务/四任务实验上报告坍缩率与成功率读数 [1]。这与本轮关心的问题差一层：官方线报告的是「控制成功率是否高」，而不是「决策期预测器输出是否被消费」。理论上，Toso 等 [2] 给出反例：JEPA 的标准配方（next-step 预测 + 反坍缩正则 SIGReg）其目标可以在编码器丢掉全部不稳定模态时仍被最小化，因此预测损失小并不蕴含控制论信息被保留；本轮 §5.10 的 Lean 4 复证只针对该文的线性条件式定理，不构成对 JEPA 路线的一般结论。路线层面存在两种相反做法：Roll-JEPA [3] 在训练期使用未来潜变量预测，但写明「At inference, we discard the latent predictor」（约 23M→20M 参数），即推理期不用预测器。表征几何方面，Das 等 [4] 用 relation-Dirichlet 目标研究 JEPA 控制模型的可控性与诱导动力学结构；与之相对，DR-JEPA [5] 把前向预测器在执行期当作「航位推算」使用，以估计被观测噪声破坏的当前状态。本轮 §5.11–§5.12 的消费口径重测正是在「推理期丢弃 vs 决策期消费」这一分歧上给出可复核的实测条件。表征正则与大规模预训练方面，LeJEPA [6] 把反坍缩正则化为各向同性高斯（SIGReg）并给出理论依据，V-JEPA 2 [7] 用超过 100 万小时互联网视频预训练无动作 JEPA 再以不足 62 小时机器人视频后训练出规划器 V-JEPA 2-AC，V-JEPA Policy [8] 在冻结的 V-JEPA 2.1 潜空间上训练世界-动作模型。上述工作均以「表征/规划可用」为读数，没有一项把「决策期预测器输出被消费」当作消融对象，因此本轮问题在口径上互补而非重复。

### 2.2 潜空间探针与表征

第二类是「潜空间量度是否可信」的文献。Rozza 等 [9] 在 Something-Something v2 上发现：一个跨视频共享的常数基线与 V-JEPA 2 在训练损失下的相对误差几乎相同（0.77 与 0.76），但用同一距离从五个续帧中检索正确者的成功率分别是 9.9% 与 87.1%；其建议是对照常数基线、检验是否区分 horizon、并按下游读者评估。这与本轮以 persistence 为基线、以留出探针读增量 R² 的做法同向（§5.12 表）。[10] 构建冻结嵌入的基准，指出「嵌入是否真的保留了刻画物理状态所需的信息」此前基本未被检验；[11] 在简化的 16 帧单盘测试台上发现，方向、速度、加速度三个变量都线性可解码且冗余度可比（线性探针擦除 67–71 轮才使 R² 减半），但线性可解码不等于可操控，原文写明「satisfying a linear probe is not the same as steering a world model」。本轮 P10 Task D 的 15/16 格 `probe_cannot_resolve_P_dependence` 属同一类边界（§5.12）：探针分辨不出依赖，不等于无依赖。表征结构方面：[12] 指出递归 rollout 中同一潜变量既是预测读出又是下一步转移的输入，预测误差会直接回流到后续动力学；[13] 报告标准 JEPA 训练对慢特征的归纳偏置导致特征抑制与潜表征坍缩；[14] 用三项预注册的流体实验逐项在留出数据上检验一次，Study 1 中「JEPA 的潜变量围绕流体量组织优于同架构未训练网络」的预注册判据未被通过（原文标 not supported），并公开全部预注册、偏离与输出；[15] 指出 JEPA 会偏好易预测特征而压制其他任务相关信息。方法学上，[14] 与本轮把预注册与负结果一并写出（§4.5、§7）属同一规范取向。

### 2.3 消融、干预与反事实

第三类文献直接处理「用干预分离机制」。[16] 在 LeWM 的 Reacher、TwoRoom、Cube、PushT 四个任务上做匹配候选执行，并对物理状态、指令、评分与输出形成施加受控干预，结论是「已实现终点」评分在四个任务上都比「预测终点」评分排序更好，且偏差双向存在；本轮 §5.19 对 LeWM/CEM 路线的结论（`get_cost` 对候选动作敏感是架构事实，不构成「预测参与决策」）与它共享同一口径约束：排序敏感度不能被读成决策因果。[17] 指出以目标潜距离为目标的马尔可夫式规划在模型偏差或非凸潜几何下会让从近似同一状态出发的重规划复现同一批失败动作（stall）；本轮对 bypass 与重规划周期的读数受同一结构约束。[18] 指出想象误差在接触附近可使「leader」计划失败，只能用少量更贵的检查器抽查；[19] 用对指定视觉干预的表示变化训练 CI-JEPA，但作者明确它不构成因果特征发现；[20] 提出成对反事实协议并主张「可读性、完整响应可预测性、编码未来物理对应」必须分开测量；[21] 的组件诊断说明「排序更好」不必然带来「控制更好」。与本轮问题最接近的负结果是 [22]：在手术步骤预测上，冻结 V-JEPA 预测器 token 使 macro-F1 在每个 horizon 改变都不足 1 分，且与 token 匹配对照相同，作者判定主要比较 inconclusive——这正对应本轮「加上预测器输出也测不出差异」的 P10 Task D 形态。

### 2.4 形式化与定理

第四类是形式化与命题。[23] 在一维密度下证明 LeJEPA 的 SIGReg 把编码器斜率压到 1/p(x) 的常数倍（KL 目标则含障碍项），核心界在 Lean 4 中零 sorry 核验（53 条定理与辅助引理），并明确声明「秩、协方差与探针精度都不能认证 Jacobian 型 OOD 分数，须直接检验排序」；[24] 构造一个平稳过程与固定任务，使输入允许 99% 准确率而每个全局最优编码只允许 1%，并按作者自陈以 Lean 4 核验有限反例、内点精度网格与风险端点；[25] 证明 Platonic Representation Theorem（多模态 JEPA 只差一个旋转，前提是「好视图」且否则错配有界），[26] 则指出在硬白化目标下同态正对使诱导世界核成为单位阵、唯一性前提落空，使该证明在相同状态对情形下变得空泛——两条并读说明理论强度由前提决定。可辨识性方面：[27] 说明准确预测一般不必然蕴含恢复因果状态，并给出（含充分动作诱导变化在内的）可辨识条件；[28] 说明在旋转不变目标下恢复逐坐标因子需「子空间 + 基」两件事同时到位；[29] 证明终端欧氏潜距离不排除按真实过渡进度反向排序（自逼近条件）；[30] 的 conformal 屏蔽在交换性与 initial-backup 假设下才给出动作块边界的概率约束满足。共性边界：这些结论都写在各自模型与假设内部（一维、线性、高斯、有限表格、可交换、可辨识条件），不蕴含端到端训练收敛或真机控制可靠；本轮因此只把它们当作判据与反例的来源，不当作路线证据（§5.10、§8）。

### 2.5 统计与报告规范

第五类是统计与报告口径。[31] 指出深度 RL 基准多以点估计（均值/中位数）汇总、忽视有限次运行带来的统计不确定性，主张报告区间估计、性能剖面与 IQM 等更稳的聚合量；[32] 记录 NeurIPS 2019 可复现性项目的三件套（代码提交政策、复现挑战、ML Reproducibility Checklist）；[33] 的 REFORMS 给出 32 个问题与配套指引、分八个模块（含数据泄漏、指标与不确定性、泛化与局限）。检索口径上，PRISMA 2020 [34] 的 27 条清单要求写出「检索了哪些来源、各来源最后检索/咨询的日期」与完整检索式，表 2-B 即按该口径列出源、日期、查询式与筛选计数。检验口径上，配对二分结果的相关比例检验以 McNemar [35] 为基础（本轮用精确 McNemar、同种子配对、n≥50）；而「不显著 ≠ 等价」由等价检验与 TOST [36] 规定：等价界须事先写下（本轮预注册 ±8pp、alpha=0.05），大的 p 值不能替代等价。报告实践上，[37] 报告两个 V-JEPA 2 harness 修订只让模态准确率变动 0.2 与 2.6 个点，却改变 11 与 214 个测试标签，另有 43 个回退保持模态判词不变——单一总判词不足以支撑回归结论；这与本轮「口径/计数/探针/源码审计分栏、每条读数可回指源文件」的做法同向（§4.5、§11.1）。

**表 2-A｜本轮读数与文献读数的对照（两列）**

| # | 主题 | 文献读数（一手，坐标见 §11.5 证据表） | 本轮读数（按新节号） | 可比性边界（不得越界） |
|---|---|---|---|---|
| 1 | 推理期是否用预测器 | Roll-JEPA 在推理期丢弃潜变量预测器（[3]） | intact 每 solve 调用 predictor 5 次、bypass 0 次（§5.2、§4.4） | 基准、checkpoint、评测协议均不同，不能外推；本轮的差值是「替换输出通道」的结果 |
| 2 | 潜距离与用途 | 常数基线与 V-JEPA 2 同误差、检索 9.9% vs 87.1%（[9]） | P10 Task B：动作头实际消费的 `P_1..P_4` 与真未来逐格 16/16 过双对照（§5.12） | 只到「动作头消费的预测携带未来信息」，不到「预测参与决策」 |
| 3 | 探针与依赖 | 线性可解码 ≠ 可操控（[11]） | P10 Task D：15/16 `probe_cannot_resolve_P_dependence`，唯一正控 reacher j=3 为 inconclusive（§5.12） | 探针无分辨力 ≠ 无依赖（同 [11] 的口径） |
| 4 | 干预与因果 | LeWM 上已实现终点评分优于预测终点评分（[16]） | T3/T3D：LeWM/CEM 口径下候选排序由 predictor rollout 决定，属架构事实（§5.19） | 该读数不写成「预测参与决策」，也不是 INTACT 消融的升级 |
| 5 | 统计口径 | 点估计忽视不确定性（[31]）；TOST 需事前等价界（[36]） | 精确 McNemar + 预注册 ±8pp TOST（§4.5）；M2 判死/不可判定原样 | 非显著 ≠ 等价；单 checkpoint / 单训练种子（§7、§9） |

**表 2-B｜检索与筛选覆盖元数据（PRISMA 2020 口径；[34] 条目 6/7）**

| 项 | 内容 |
|---|---|
| 检索日期 | 2026-12-28（元数据抓取时刻见 `patches/p0_2_meta_snapshot.json` 的 `fetched_at`） |
| 信息源 | ① N1 本地语料 `round9/N1/PAPERS.jsonl`（788 条，字段 title/arxiv/方向分类/一句话关键结论/证据层级）；② 本地全文 `round9/N3/fulltext/`（70 篇 arXiv HTML 转文本，含 38 篇 D 类与 25 篇工程化实例）；③ arXiv API（34 个 id 的题名/作者/日期/摘要）；④ Crossref API（4 个 DOI 的题名/作者/年份/卷页）；⑤ PubMed（PRISMA 摘要，PMID 33782057）；⑥ OpenAlex（McNemar 1947、Lakens 2017 的摘要记录） |
| 查询式（题名正则，可复算） | T1: `(JEPA\|joint-embedding predictive\|latent world model\|world-action model\|V-JEPA\|LeJEPA\|LeWM)`；T2: `(probe\|linear decodab\|linear readout\|representation\|embeddings? know\|feature suppression\|collapse)`；T3: `(ablation\|counterfactual\|intervention\|misjudge\|stall\|verdict\|regression test\|paired)`；T4: `(prove\|proving\|theorem\|impossibility\|identifiab\|formal\|Lean 4\|certified\|conformal\|geometry)`；T5: `(pre-?regist\|reproducib\|reporting\|checklist\|statistical\|uncertainty\|significance\|bootstrap)` |
| 初筛命中（题名，可重叠） | T1 323；T2 90；T3 23；T4 36；T5 4；并集 392（`screen_p0_2.py` 输出） |
| 精读候选 | 40 条（= 纳入 37 + 排除 3）；其中 32 条来自 N1 语料，8 条为语料外领域标准文献（5 条 arXiv 经典 [6][7][31][32][33] + 3 条 DOI 条目 [34][35][36]） |
| 纳入 | 37 条：五主题 8/7/7/8/7；每条一手（arXiv 原文摘要或本地全文，或期刊/DOI 元数据），每条有可核坐标与逐字摘句 |
| 排除（3 条，语料内） | 2612.32781（ChangeJEPA，T1 名额已满且无对照/消融读数）；2612.29612（Action-coordinate world models，T1 重复）；2610.06582（Mind the Execution Gap，T3 主题重复） |
| 排除规则（对全库） | 二手转述或本机报告（迁「数据与代码可得性」）；仅转引、未核原文（如原参考文献条目 3 的 arXiv:2609.39235，标未核实、不入表）；取不到原文且无官方摘要；与 J2 判据无对照关系；同主题名额已满（每主题上限 8） |
| 复核命令 | `python3 screen_p0_2.py`（计数）→ `python3 build_p0_2_quotes.py`（摘句定位）→ `python3 verify_p0_2.py --patch P0-2_related_work.md`（本表与 §4/§5 全部验收） |

---

---

## 3 判据：J1 / J2 / J3（本轮走 J2）

预注册原文（逐字）[源：`<HOME>/work/intactzero-full-20261225/round9/PREREGISTERED.json` `j_definitions`]：

- **J1（打分路径在场）**：规划路径上真实打分调用计数 > 0。按【部署模式】分别报：Direct / Guarded A / Actor-disabled CEM。Direct 路径的官方 stats 键为硬编码 0.0，不得当测量值。
- **J2（消融对照）**：断开/替换 JEPA 预测模块后，同种子配对闭环显著退化（n≥50，精确 McNemar p<0.05）。
- **J3（表征消费）**：JEPA 潜在空间可解码决策相关变量，且动作头确实消费该表征（探针＋消融）。

**本轮走 J2**。原因：官方 Direct（免搜索）路径的结构是 `solve()` 只调 `model.get_action`、把 `get_cost_calls` 等诊断键硬编码为 0.0，从不调用 `model.get_cost`，因此 J1 在 Direct 路径上按设计不满足；J3 需要冻结编码器接探针与动作头消融，本轮未完成（补全版 P9/P10 只做了 actor 输入结构审计与 actor 字面基线回归，见 §5.11–§5.12）。[源：`<HOME>/work/intactzero-full-20261225/round8/PANEL_Q_J3_route_a.md`；`<HOME>/work/intactzero-full-20261225/round9/PREREGISTERED.json`]

J2 的准确含义与上限：

1. 它衡量的是「**替换预测器输出后闭环是否显著退化**」，不是「预测本身被证明参与决策」。bypass 臂的精确定义是「用目标潜变量 `z_next_star=intent` 顶替预测器 rollout 输出」，actor 与 action history 仍在运行，goal 条件仍在，因此**不能写成「没有预测」或「无目标信息臂」**。
2. 预注册否决线：n<50 不得作否决依据；任一臂 rc≠0 / 无 sidecar / 超时降参 ⇒ 只能写「未验证」；不得把「表征被消费」写成「潜在空间预测参与决策」。[源：`<HOME>/work/intactzero-full-20261225/round9/PREREGISTERED.json` `R2.veto_lines`]
3. J2 成立后，本轮把措辞钉在「表征被消费 / predictor 输出通道承重」，并追加 R9 系列去检验这个差值能否归因于「预测」。

---

## 4 材料与方法

### 4.1 Checkpoint、训练种子与四个任务

- **Checkpoint**：`four_task` / `seed3072` / `intact`，train seed 3072；四个任务的 `weights_epoch_1.pt` 均为 36,091,315 字节、SHA256 `f380f5493d0ec06f75c6c74f95e02c21ee93ca6d2ff2cc8df28d015ee0b3f2d8`。[源：`<HOME>/work/intactzero-full-20261225/round9/R5/REPORT.md`；`<HOME>/work/intactzero-full-20261225/round9/R7/REPORT.md`；`<HOME>/work/intactzero-full-20261225/round9/R8/REPORT.md`]
- **Pusht 资产**：压缩包 13,136,247,974 字节，SHA256 `7cfbd6d90fa2f27876379a5ff169715a36ed82edbda64f9e5b5bfa34d212f318`；解压后 `pusht_expert_train.h5` 为 46,300,921,856 字节，SHA256 `b6ebd9ac94bbe9e383f6e7a9cd92d74e9aa665ea57b758ed3717b0ee7df8d4fb`。R6 未重算 46.3 GB 哈希，沿用 R5 冻结值、仅复验字节数。[源：`<HOME>/work/intactzero-full-20261225/round9/R5/REPORT.md`；`<HOME>/work/intactzero-full-20261225/round9/R6/REPORT.md`]
- **Reacher 资产**：压缩包 23,750,614,946 字节，SHA256 `4ff2385e49712caa89f21b8e0a246e2614b621d3f22cf2d1224d845e879a1cc2`；解压后 `reacher.h5` 为 98,905,882,624 字节，SHA256 `85a7dddfa1801302abcb175a80a23bb69c78291dd977ce40d69aedcb9123da06`。[源：`<HOME>/work/intactzero-full-20261225/round9/R7/REPORT.md`]
- **Cube 资产**：压缩包 46,184,624,478 字节，SHA256 `3725d6a01abd492164441ef0a27e588f52b94a118fab56b96987b1a34a6c2600`；解压后 `cube_single_expert.h5` 为 101,942,558,720 字节，SHA256 `0664d507c4ff12009010644c9ae950836f954e700c172ccf22e7423af1a55625`。[源：`<HOME>/work/intactzero-full-20261225/round9/R8/REPORT.md`]
- **覆盖的 eval seed**：TwoRoom 0、1、42；PushT 0、42；Reacher 0；Cube 0。[源：`<HOME>/work/intactzero-full-20261225/round9/READINGS_ROUND9.json`；`<HOME>/work/intactzero-full-20261225/round9/R4/verification.json`]

- **补全版新增 checkpoint 与池级事实**：第二训练种子 `four_task seed3073`（四任务权重 sha256 `348868b4f3da9f88cb31661920be3ec082a9890c1964cf4cc643561f26423673`）、单任务 `single_task seed3072 reacher`（权重 sha256 `a4371262ccbcb3e8e7031924cda092d9a4a4f77260e4c8a95524447c40a05493`）、LeWM `four_task seed3072`（sha `21d9be7b4ed00233d953525e0d751988322d31f68be986e4bd6d5dbfcfb88f53`）与 INTACT-Lite bundle `J/multitask_bundle_epoch_1.pt`（sha `961c054258e1524ebb7244bc33dc66ce56d6439d4bc9d6ba7e3a1cc414fbf615`，29,225,440 B）。官方池共 52 个权重文件、34 个唯一 sha、5 类（T1–T5）。[源：`<HOME>/work/intactzero-full-20261225/round9/G2/REPORT.md` §1；`.../E2/REPORT.md` §1；`.../T3/T3D/REPORT.md` G0；`.../E3/E3_REPORT.md` §0；`.../S1_SEEDS/SEED_POOL.md` §0]

### 4.2 成功判据钉死到源码行

| 任务 | 判据（源码原文/语义） | 源码位置 | 边界 |
|---|---|---|---|
| TwoRoom | `dist = norm(agent_position − target_position); terminated = dist < 16.0`（严格小于） | `two_room/env.py` 第 272–273 行（step 起于 262；源码 SHA256 `5e1d392d…c61f0`） | 环境按**原 goal** 判分；131/300 是 orig-goal attainment under swap，不是 wrong-goal attainment |
| PushT | 位置差严格 `<20`、角度差严格 `<pi/9`；episode 按任一步成功聚合 | `stable_worldmodel/envs/pusht/env.py:347-355`（SHA256 `c6d2104a…1daa2`） | 7 维 state/goal 只用前 5 个 pose 值 |
| Reacher | `np.all(np.abs(qpos − target_qpos) < 0.05)`（逐分量严格小于） | `custom_tasks/reacher.py` 行 30–32；`reacher.py:188-194` `_is_terminated` | 配置 `task: qpos_match`；episode = any-step terminated |
| Cube | `np.linalg.norm(obj_pos − tar_pos) <= 0.04`（**含等号**，非严格 `<`） | `cube_env.py:1339`（SHA256 `143e5e81…4c19`） | 卡面原写「严格不等式」与源码不符；报告、预注册与复算按源码 `<=`，复算 0 不一致 |

数据来源：`<HOME>/work/intactzero-full-20261225/round9/R1/REPORT.md`、`.../R5/REPORT.md`、`.../R6/REPORT.md`、`.../R7/REPORT.md`、`.../R8/REPORT.md`。

R1 的独立复算（未复用旧脚本）确认：B 臂环境 success 131/300 = 43.6666666667%；反解最大成功距离 15.981467596257747、最小失败距离 16.536736220124546，成功谓词 300/300 一致；wrong-goal attainment 158/300 = 52.6666666667%；orig-goal attainment under swap 131/300；replay-floor 23/300 = 7.6666666667%；四象限 `inj_only/orig_only/both/neither = 147 / 120 / 11 / 22`；swap vs replay-floor 精确 McNemar `b=135, c=0, p=4.591774807899561e-41`。[源：`<HOME>/work/intactzero-full-20261225/round9/R1/REPORT.md`；`.../R1/recompute.json`]

### 4.3 仓外真实计数器与「官方 stats 键硬编码为 0」的坑

本轮不采信官方诊断字段作为测量：

- 官方 `last_direct_diagnostics["forward_calls"]` 在 intact 与 bypass 两臂均为每 solve 5.0、总计 10.0，**与 bypass 臂真实调用 0 次的计数冲突**；它是原诊断值，不能当测量。[源：`.../R2/REPORT.md` §1；`.../R5/REPORT.md`]
- 真实计数由仓外 `model.predictor.register_forward_pre_hook` 在每次模块前向入口加一获得；n=2 仪器正负对照显示 intact 5 次 / bypass 0 次，证明计数器有分辨力（n=2 不参与否决或晋级判定）。[源：`.../R2/REPORT.md` §2]
- 四个任务、所有已测 eval seed 的一致读数：intact 每次 solve `[5,5]`、总计 10；bypass `[0,0]`、总计 0；官方 forward_calls 总计两臂均 10.0。[源：`.../R2/REPORT.md`、`.../R4/REPORT.md`、`.../R5/REPORT.md`、`.../R6/REPORT.md`、`.../R7/REPORT.md`、`.../R8/REPORT.md`]

### 4.4 bypass 的准确语义

bypass 不是移除整个 JEPA，也不是「没有预测」：它是把每个 horizon step 的 `z_next_star` 置换为 `intent = goal − current`（三个 checkpoint config 均为 `intent_mode: goal_displacement`），actor、action history、goal observation 通道均仍在运行；capture 中 bypass 臂每次 solve 仍有 goal 事件与 5 次 intent 事件，`predict` 事件为 0。[源：`.../R9_0/REPORT.md` §3–§4；`.../R9_1/REPORT.md` §5]

### 4.5 预注册冻结、配对协议与统计

- 判据、阈值、alpha=0.05、n=50、单臂 900 s 超时在首次有效评测前写死在各卡 `PREREGISTERED.json`；本轮未改判据与阈值。[源：`.../R2/PREREGISTERED.json` 等；`.../R9_2/PREREGISTERED.json`；`.../R9_3/PREREGISTERED.json` + `PREREGISTERED_AMENDMENT_v2.json`]
- 固定协议：同一 checkpoint、train seed 3072、同一 eval seed、`num_eval=50`、horizon=5、action_block=5、solver batch size 1、eval_budget=50、goal_offset=25、goal_intervention=false；两臂的 50 个 episodes 与 start steps 逐项相同。[源：`.../R2/REPORT.md` §3；`.../R5/REPORT.md`；`.../R7/REPORT.md` §5；`.../R8/REPORT.md` §5]
- 配对统计：`b` = 前者成功且后者失败，`c` = 前者失败且后者成功；使用不一致对上的**精确双侧 McNemar（二项检验）**，不用渐近卡方。R9-3 另用 TOST 等价检验（预注册等价区间 ±8pp、alpha=0.05、配对 Wald SE）。
- 独立复算：每卡另有不读 `REPORT.md` 的 `verify.py`，直接从 sidecar/trace/result/status/哈希重算；R2 返回 `verdict=R2_PAIRED_ABLATION_VALID`，R4 返回 `R4_PAIRED_ABLATION_VALID_J2_REPRODUCED`，R5/R6/R7/R8 各自 `verdict` 与 rc=0；R9-2 为 140 项 checks / 0 failed，R9-3 为 87 项 / 0 failed，R9-4 为 34 项 / 0 failed，V1b 为 47 项 / 0 failed。[源：`.../R2/verification.json`、`.../R4/verification.json`、`.../R5/verification.json`、`.../R6/verification.json`、`.../R7/verification.json`、`.../R8/verification.json`、`.../R9_2/verification.json`、`.../R9_3/verification.json`、`.../R9_4/verification.json`、`.../V1/verification_v1b.json`]

### 4.6 R1–R8 与 R9-0 至 R9-4 的角色

| 卡 | 回答的问题 | 范围 |
|---|---|---|
| R1 | 官方成功判据绑哪个 goal、容差多少；WGA / replay-floor / 四象限 / McNemar 独立复算 | 300 条配对记录（A2） |
| R2 | Direct 路径 predictor 是否被调用；同种子配对消融 | TwoRoom / eval seed 0 / n=50 |
| R4 | 换 eval seed 是否复现 | TwoRoom / eval seed 1、42 / n=50 |
| R5 | 跨任务（PushT）是否复现 | PushT / eval seed 0 / n=50 |
| R6 | PushT 换 eval seed 是否复现 | PushT / eval seed 42 / n=50 |
| R7 | 第三任务（Reacher）是否复现 | Reacher / eval seed 0 / n=50 |
| R8 | 第四任务（Cube）是否复现 | Cube / eval seed 0 / n=50 |
| R9-0 | 目标简并、step0 白送、表征错配、目标通路四项零成本体检 | 复用 R2/R4/R7/R8 + n=10 前向 probe |
| R9-1 | 方差分解、中心化余弦、出界程度、入口归一化、solve 内 5 次调用语义、失败模式 | n=10 前向 probe + 既有 trace |
| R9-2 | reacher 四臂对照（校准 / 噪声两档 / predictor-only 交换）+ 随机地板 | Reacher / eval seed 0 / n=50 |
| R9-3 | PCA+岭回归 surrogate（线性重编码）能否顶替 predictor 输出 | Reacher / eval seed 0 / n=50 |
| R9-4 | 输入端操纵：固定真目标，换 `z_current`（跨 episode / 时间 / 噪声）与 goal 替换参照 | n=10 capture 前向，零 rollout |
| V1 | 直观验证素材与进度视频（四任务各 2 局并排 + cube 另选两局） | 16 局 494 帧；成片 224.636 s |
| P9 | 动作头到底吃 predictor 的哪几步（输入结构审计） | 源码只读 + actor 重建（maxabs ≤2.9e-6）× 4 任务 |
| P10 | 按动作头消费口径重测 P_1..P_4（Task B/C/D） | four_task seed3072；复用 P6 捕获；无新 rollout |
| P6 | `P=u_5` 的动作依赖与反事实方向 | 四任务 capture（N=364/65/69/1094）；四臂；零新 rollout |
| E1 | 推理期用 vs 丢弃预测器两臂闭环对照 | seed3072；四任务；eval seed 0；n=50/任务/臂 |
| G2 | 换训练种子（seed3073）复现 P10 Task B、P6 Task A、E1 两臂 | seed3073；四任务；eval seed 0；n=50 |
| E2 | 第三类型：单任务 reacher checkpoint 两臂对照 | `single_task seed3072 reacher`；eval seed 0；n=50 |
| E3/E4 | 第四类型前置：INTACT-Lite bundle 加载门与保真度门 | bundle 只读；archived 口径 100 局/任务；门 FAIL |
| S1_SEEDS | 官方 checkpoint 池盘点与类型分组（T1–T5） | 只读盘点；1837/0；未跑实验 |
| T3/T3D | LeWM 侧异构面板裁决 + D 门（cost 动作敏感性） | 4 家/4 厂商；20 info × K=128；去重 2560 对/类 |
| V2/V3 | 三臂并排回放器 + 自包含单文件 | 30 局/990 帧；单文件 4,760,171 B；自测 34/34 |
| U1 | 定位 E4 预测器重建未对齐 + 官方 ViT 正控 | tworoom 115 clips；8 类假设 + 30 余组装；正控 115/115 |
| M2 | 同 solve 内 P 的分布内反事实替换 → 翻转率与 ΔQ | seed 0 solve-0 n=50/任务；seed 1 次要；188/0 |

数据来源：各卡 `REPORT.md`；`<HOME>/work/intactzero-full-20261225/round9/READINGS_ROUND9.json`；`<HOME>/work/intactzero-full-20261225/round9/V1/V1a_REPORT.md`、`V1b_REPORT.md`。

### 4.7 协议偏离与处理（原样保留，不抹平）

本轮多次遇到资产/环境偏离，均在 `REPORT.md` 原样记录，不改变判据：

- **checkpoint 路径缺失**：R5/R6 卡面官方路径不存在，使用哈希匹配的 R3 四文件副本；R7/R8 改从 HF `DavidSunok/SADL` 取四文件，权重 sha 与 HF 清单一致。[源：`.../R5/REPORT.md`、`.../R6/REPORT.md`、`.../R7/REPORT.md`、`.../R8/REPORT.md`]
- **R3 的时点阻塞**：本轮早段尝试取 Pusht 数据时，HF 镜像返回 `egress-limits`（实测镜像 234,034 B/s、官方直连 0 B/s），按纪律停手并记 `verdict=R3_UNVERIFIED_ASSET_BLOCKED`；后续 R5/R7/R8 取件补齐，R3 的「未验证」只是时点状态，不是最终结论。[源：`.../R3/REPORT.md` §关键行]
- **R7 环境改动**：Windows 上 dm_control 1.0.34→1.0.40，`evaluate.py` 支持 glfw 后端，`world.py` 仅观测补丁；首次 intact 试跑 EGL 报错留档。[源：`.../R7/REPORT.md` §7]
- **R8 观测补丁与 scp 残留**：`world.py` 增加仅观测 cube 判据分支；`scp -r` 跟随符号链接超时留下 partial 拷贝，改名保留。[源：`.../R8/REPORT.md` §7]
- **R9-2 校准子空间化**：全 192×192 协方差在 N=90/60<192 下秩亏，改用目标前 13 主成分子空间矩匹配（解释 99.45% 方差），判据/阈值未改。[源：`.../R9_2/REPORT.md` §6]
- **R9-3 v1→v2**：v1 发现预注册的 capture episode 映射事实错误（0/50 命中、min goal 距离 0.347 >> 1e-2），v1 的 27/50 产物保留；v2 前写 `PREREGISTERED_AMENDMENT_v2.json` 只纠正 episode 映射与身份传递，k/alpha/等价区间/n/检验/结论分支未改。[源：`.../R9_3/REPORT.md` §5]
- **R9-4 n=10**：只作方向判断、不作否决依据；temporal k=1 仅 j≥1 可用（j=0 无更早 capture z，排除并报分母）；cross-episode 要求 batch≥2。[源：`.../R9_4/REPORT.md` §0, §4]

### 4.8 环境与软件版本

以下为复现包实测记录（2026-12-28）；环境偏离原样保留，不抹平。

- **本机（VPS，复算端）**：Ubuntu 22.04.5 LTS，内核 `5.15.0-125-generic`；8 vCPU（Intel Xeon Platinum），内存 14.71 GiB；Python **3.10.12**；torch **2.12.1+cu130**（`torch.version.cuda=13.0`，`torch.cuda.is_available()=False`，本机无 NVIDIA GPU）；numpy 2.2.6、scipy 1.15.3、h5py 3.16.0、mujoco 3.13.0。只做编排与轻量复算，不跑闭环评测。
- **<HOST> 节点（Windows 11，评测端）**：主机 `<DEVICE>`，Windows 11 build 26300，AMD Ryzen 9 5950X（16C/32T），63.9 GiB RAM；NVIDIA GeForce RTX <HOST>，24,576 MiB，sm_86，驱动 **610.88**；`SADL_env`：Python **3.13.0**、torch **2.6.0+cu124**（CUDA 可用）、dm_control **1.0.40**、mujoco 3.8.1、stable-worldmodel 0.1.0、ogbench 1.2.1、numpy 2.2.6、scipy 1.16.0、h5py 3.16.0。
- **官方仓库**：Hugging Face `DavidSunok/SADL`，revision **`d44b6a05eeebe8e6c3440f038cb549b058c8c156`**（lastModified 2026-11-21T12:42:25Z）。
- **环境偏离（原样保留）**：R7 起 Windows 上 dm_control **1.0.34 → 1.0.40**（mujoco 3.8.1 下旧版报 `MjModel` 无 `cam_orthographic`；wheel sha256 `cd15b1d95f5b320b7924e518715b8ac132043d575588b7e122f21016f49c7e89`）；工作副本 `evaluate.py` 的 `MUJOCO_GL`/`PYOPENGL_PLATFORM` 默认值由 egl 改为 glfw（sha256 `42063f80…` → `0dd9f2eb…`）；`world.py` 仅观测补丁；首次 intact 试跑 EGL 报错留档。官方仓库与 checkpoint 未改。[源：`R7/REPORT.md` §7]
- **两端 Python/torch 不同**：复算端 3.10.12 / torch 2.12.1+cu130（CPU），评测端 3.13.0 / torch 2.6.0+cu124（GPU）。复算脚本只依赖标准库/numpy/scipy 且读已落盘 JSON，因此不受此差异影响。

---

**AI/LLM 使用的边界**：除 §10.6 披露的 T3 路线专家判断（四家 LLM 对同一载荷的意见，非验证）与写作/复算辅助外，本研究不使用 LLM 作为被测模型、训练目标、规划器或评测判据的一部分。全部成功判据、配对统计与独立复算均由确定性脚本完成并可复算；LLM 的意见仅用于研究路线取舍，采纳与否由作者裁决，不改变任何已冻结的判据与阈值。

---

## 5 结果

### 5.1 官方线锚点（INTACT 739/900、A2 131/300、R1 判据钉死）

- **官方线能力读数（转引官方线背景材料）**：INTACT 训练 3 seed × 评测 3 seed 合计 739/900 = 82.11%（官方报 81.5556%）[源：`<HOME>/work/intactzero-full-20261225/round8/PANEL_Q_J3_route_a.md`]。
- **本机 A2 锚点**：`tworoom/direct`、seeds 0/1/42、每 seed 100 局，原 goal 组 300/300（100%），全局循环错位 goal 组 131/300（43.6667%）；冻结判据为 `B <= 150/300` 保住官方线、`B >= 285/300` 杀掉官方线，实测 131 进入「保住官方线」[源：`<HOME>/work/intactzero-full-20261225/round2/A2/RESULT.md`]。
- **R1 判据钉死**：环境成功判分绑**原 goal**，官方容差是严格 `<16.0`（`TwoRoomEnv.step` 272–273 行）；因此 A2 的 131/300 是 **orig-goal attainment under swap**，不是 wrong-goal attainment；独立复算的 wrong-goal attainment 是 **158/300**，replay-floor 23/300，四象限 `147 / 120 / 11 / 22`，swap vs replay-floor 精确 McNemar `b=135, c=0, p=4.591774807899561e-41`[源：`<HOME>/work/intactzero-full-20261225/round9/R1/REPORT.md` §3；`.../R1/recompute.json`]。
- 含义：goal 置换显著改变原目标达成率（300/300 → 131/300），说明 goal 条件进入决策链路是真实可测的；但这是「目标条件」而非「预测器输出」的证据，不能直接回答 J2。

### 5.2 四任务配对消融（J2 主结果）

固定协议下 n=50 同种子配对，b = 前者成功且后者失败，c = 前者失败且后者成功；双侧精确 p 未做多重比较校正。[源：`.../R2/REPORT.md`、`.../R4/REPORT.md`、`.../R5/REPORT.md`、`.../R6/REPORT.md`、`.../R7/REPORT.md`、`.../R8/REPORT.md`；汇总表见 `.../READINGS_ROUND9.json`]

| 任务 | eval seed | intact | bypass | b / c | 双侧精确 p | 真实调用 intact / bypass | 官方 forward_calls |
|---|---:|---:|---:|---:|---:|---:|---:|
| TwoRoom | 0 | 50/50 | 34/50 | 16 / 0 | 1/32768 = 0.000030517578125 | 10 / 0 | 10 / 10 |
| TwoRoom | 1 | 50/50 | 36/50 | 14 / 0 | 1/8192 = 0.0001220703125 | 10 / 0 | 10 / 10 |
| TwoRoom | 42 | 50/50 | 34/50 | 16 / 0 | 1/32768 = 0.000030517578125 | 10 / 0 | 10 / 10 |
| PushT | 0 | 43/50 | 1/50 | 42 / 0 | 1/2199023255552 = 4.547473508864641e-13 | 10 / 0 | 10 / 10 |
| PushT | 42 | 43/50 | 1/50 | 42 / 0 | 1/2199023255552 = 4.547473508864641e-13 | 10 / 0 | 10 / 10 |
| Reacher | 0 | 43/50 | 27/50 | 19 / 3 | 897/1048576 = 0.0008554458618164062 | 10 / 0 | 10 / 10 |
| Cube | 0 | 50/50 | 33/50 | 17 / 0 | 1/65536 = 1.52587890625e-05 | 10 / 0 | 10 / 10 |

**逐任务说明**：

- **TwoRoom**：三个 eval seed 方向一致（seed 0 来自 R2，seed 1/42 来自 R4；R4 未重跑 seed 0）；三 seed 均为 `first_div_step=1`（50/50 局，对应 primitive action index 5），说明第 0 个 action token 完全相同、预测状态从下一步开始影响动作。归一化 solver 输出块 L2 均值：seed 0 为 3.0474994183，seed 1 为 3.1575372810，seed 42 为 3.0485030194（不是 raw 物理动作 L2）。[源：`.../R2/REPORT.md` §3–§4；`.../R4/REPORT.md`]
- **PushT**：两个 eval seed 主结果完全相同（43/50 vs 1/50，b=42 c=0，p=1/2199023255552）；动作块 L2 均值 seed 0 为 5.576754154445569（65 个共同块），seed 42 为 5.38639061500008（69 个共同块），差异来自两 seed 抽到的 50 局 episode 集合不同（重叠 1/50），判据未变。[源：`.../R5/REPORT.md`；`.../R6/REPORT.md`]
- **Reacher**：intact 43/50 vs bypass 27/50，b=19 c=3（存在 3 个反向不一致局），p=897/1048576；bypass 仍成功 27/50，依赖弱于 TwoRoom/PushT；共同块 68，L2 均值 2.5202795065527197。[源：`.../R7/REPORT.md` §6]
- **Cube**：intact 50/50 vs bypass 33/50，b=17 c=0，p=1/65536；**intact 存在天花板效应**：两臂 step 0 已有 19/50 局满足判据（同一初始状态与目标），`c=0` 在构造上必然，差异来自其余 31 局中的 17 局；判据源码为 `<= 0.04`（非严格 `<`）；共同块 51，L2 均值 10.2420722127777。[源：`.../R8/REPORT.md` §3, §6]

**四任务并排的边界**：按读数记 PushT 依赖最强（bypass 1/50），Reacher 最弱一档（bypass 27/50 且 c=3），Cube 与 TwoRoom 居中（33/50、34–36/50）；但这只是四个任务在同一 checkpoint/种子上的同向读数，不做统计等价性检验，不提前写成通用规律。[源：`.../R8/REPORT.md`；`.../R9_0/REPORT.md`]

### 5.3 R9-0 体检（目标简并、step0 白送、表征错配、目标通路）

R9-0 只复用既有资产与源码，未重跑 50 局评测，仅做 n=10 极小前向统计。[源：`<HOME>/work/intactzero-full-20261225/round9/R9_0/REPORT.md`]

**(a) 目标简并 / 打乱剂量**：

- TwoRoom：目标 xy 唯一 50/50；off-diagonal 物理距离中位 44.74 px，打乱后每 episode 目标变化比例 1.000；但**房间身份仅 21.5% 改变**（seed0 顶部房间 44/50，房间二元熵 0.529 bit），房间级 shuffle 对照剂量偏低。
- Reacher：off-diagonal 欧氏距离中位 3.4825，打乱后目标变化 1.000。
- Cube：off-diagonal 位置距离中位 0.22485 m，四元数角差中位 1.5993 rad，打乱后目标变化 1.000。
- 结论：三任务打乱在位置层面都不是空操作；唯一需降级的是 TwoRoom 的房间身份（21.5% 跨房间）。

**(b) step0 白送率与排除后 bypass 保留率**：主口径为 trace step 0（执行第一步动作后的首个日志状态，与 R7/R8 trace 可比）；TwoRoom 无逐步 trace，用 pre-action h5 start proprio 计算。

| 任务 | 口径 | step0 已满足 | 子集 n | bypass 子集成功率 | 配对保留率 | 原全量 bypass |
|---|---|---:|---:|---:|---:|---:|
| TwoRoom | pre-action | 4/50（8.0%） | 46 | 30/46 = 65.22% | 65.22% | 34/50 = 68% |
| Reacher | trace step0（主） | 1/50（2.0%） | 49 | 26/49 = 53.06% | 23/42 = 54.76% | 27/50；配对 27/43 = 62.79% |
| Cube | trace step0（主） | 19/50（38.0%） | 31 | 14/31 = 45.16% | 45.16% | 33/50 = 66% |

敏感性（pre-action）：Reacher step0 0/50，配对保留 24/43 = 55.81%；Cube step0 18/50，保留 15/32 = 46.88%。结论：排除 step0 白送后，Cube 保留率从 66% 降至 45.16%（与专家面板预估 ~45% 一致），TwoRoom 从 68% 降至 65.22%，Reacher 配对保留从 62.79% 降至 54.76%；Cube 的高保留有 38% 来自判据白送，归因时必须单列。（源同上，表见 `R9_0/REPORT.md` §2）

**(c) 表征错配（n=10 前向 capture）**：bypass 注入的不是 goal embedding，而是 `intent = goal − current`（目标位移）；注入向量与 predictor 输出配对 cos 中位为 TwoRoom −0.006、Reacher 0.030、Cube −0.185，而 predictor 输出与 goal embedding 的配对 cos 中位为 0.969 / 0.992 / 0.597；匹配注入向量的均值相对 L2 差为 0.593 / 0.723 / 0.829，范数落在参照范围之外的比例为 34.7% / 56.7% / 46.7%，无任何向量 z_rms>3。[源：`.../R9_0/REPORT.md` §3.1]

**(d) 目标信息通路审计**：bypass 臂中 `goal observation → goal embedding → goal_intent → actor` 每个 solve 仍在运行（capture 中 goal 事件 2/2/1、intent 5 次/solve）；runtime info 另有真实 target 张量（P2/P5）与终止反馈（P6），本模型路径虽不读 P2/P5，但审计上标记为潜在泄漏通路。[源：`.../R9_0/REPORT.md` §4]

### 5.4 R9-1 前向诊断（方差分解、中心化余弦、出界程度、入口归一化、5 次调用、失败模式）

R9-1 只复用 R9-0 capture 与既有 trace/sidecar，未跑 rollout，未改判据。[源：`<HOME>/work/intactzero-full-20261225/round9/R9_1/REPORT.md`]

**(a) 方差分解**：N=55/60/50（TwoRoom/Reacher/Cube），dim=192，因 N<d 主口径为逐样本方向投影 R²。

| 任务 | goal_emb 单独 R²（中位 / 聚合 / pooled） | z_current 中位 | joint 中位 | 偏 R² G\|C 中位 |
|---|---|---:|---:|---:|
| TwoRoom | **.9393** / .5920 / .4009 | .8538 | .9898 | .4345 |
| Reacher | **.9837** / .7935 / .7235 | .9442 | .9946 | .6905 |
| Cube | **.3564** / .4269 / .2831 | .6290 | .8505 | .3228 |

按 horizon step 分：goal R² 中位在早期并不高（step 0：.053 / .548 / .048），随自回归推进上升（step 4：.981 / .992 / .811）。因此「goal_emb 单独 R²≥0.9」只在逐样本中位口径下对 TwoRoom/Reacher 成立；跨样本聚合/pooled 口径三者均 <0.9。**不能据此干净改称「目标重编码」，也不能宣称「预测」已被证实**。[源：`.../R9_1/REPORT.md` §1.1–§1.3]

**(b) 中心化余弦**：cos(pred, goal) 中位 raw 为 .969 / .992 / .597，去 batch 均值后为 .923 / .978 / .563；DC 能量占比 P 为 .135 / .096 / .061。共享均值分量不是高余弦的来源，去均值后仍高。[源：`.../R9_1/REPORT.md` §2]

**(c) 出界程度**：λ=.1 收缩 Mahalanobis 注入中位 14.27 / 12.75 / 11.65，对参照 3.80 / 3.92 / 4.46，即 3.76× / 3.25× / 2.61×；注入 > 参照 95 分位比例 .92 / .76 / .84。PCA 残差中位：k=95%(10/10/14 PC) 为 .164 / .272 / .129；「>30% 坐实」的硬判据只有 Reacher 在 k≥10 的某些设定过线，TwoRoom/Cube 未过线，故不宣称三任务普遍坐实。[源：`.../R9_1/REPORT.md` §3]

**(d) 入口归一化**：源码审计 `IntentActionActor.actor_features`（module.py:306-317）直接 `torch.cat([z, intent, z*intent, prev_act_emb])`，**入口无 LayerNorm/L2/标准化**；首个 Linear 之后才有 `nn.LayerNorm(1024)`；未做运行时 scale 敏感性测试，层内 LN 吸收了多少范数效应未量化。[源：`.../R9_1/REPORT.md` §4]

**(e) solve 内 5 次调用的用途**：5 次 = 同一个 solve 内 `for step in range(horizon=5)` 的自回归开环 rollout（预测 embedding 再喂下一步 current），**不是** iterative refine 或 5 次闭环重规划；actor 使用全部 5 个动作（展平成 25 个 primitive 步，action_block=5），50 步预算内 replan 发生在 step 0 与 step 25 ⇒ 每 episode 2 次 solve。[源：`.../R9_1/REPORT.md` §5]

**(f) bypass 失败模式**：PushT 两 eval seed 一致：bypass 49/50 预算耗尽（长度均值 49.56 / 49.20，intact 43/50 成功终止，长度均值 25.74 / 27.28）；bypass 动作范数中位 .689 / .662（intact .805 / .775），|a|≥1 比例 11.8% / 9.3%（intact 18.5% / 14.5%），逐步变化中位 .307 / .272（intact .178 / .178），无 episode 动作 std<0.01、无连续步完全相同。判定：PushT `1/50` 不是动作冻结/退化，而是规划/控制变差；现有证据不能区分内容错配与格式错配的贡献。[源：`.../R9_1/REPORT.md` §6]

**(g) `z_{t+k}` 无法测**：R9-0 capture 只保存 goal/current/intent/predict，不含真实未来观测的 encoder 潜变量 `z_{t+k}`；要得到它必须 rollout，本卡禁止。因此 `cos(pred, z_{t+k})` 与 `cos(pred, z_{t+k}) vs cos(pred, z_goal)` 的判别性比较无法给出。[源：`.../R9_1/REPORT.md` §1.4]

### 5.5 R9-2 对照臂（校准、噪声两档、predictor-only 交换、随机地板）

任务：Reacher / Direct / train seed 3072 / eval seed 0 / 每臂 n=50 同种子配对；基线复用 R7 的 intact 43/50 与 raw bypass 27/50，未重跑。[源：`<HOME>/work/intactzero-full-20261225/round9/R9_2/REPORT.md`]

| 臂 | success / n | 真实 predictor 调用 | vs intact b / c（p） | vs raw bypass b / c（p） |
|---|---:|---:|---|---|
| intact（R7 复用） | 43/50 | 10 | — | b=19, c=3（0.0008554459） |
| raw bypass（R7 复用） | 27/50 | 0 | — | — |
| calib（矩匹配，k=13） | 21/50 | 0 | b=2, c=24（1.0490417e-05） | b=5, c=11（0.21011353） |
| noise04（dose 0.4） | 45/50 | 10 | b=4, c=2（0.6875） | b=20, c=2（0.00012111664） |
| noise08（dose 0.8） | 33/50 | 10 | b=3, c=13（0.021270752） | b=10, c=4（0.17956543） |
| swap（predictor-only 交换） | 20/50 | 10 | b=0, c=23（2.3841858e-07） | b=6, c=13（0.16706848） |
| random（随机动作地板） | 6/50 | 0 | b=2, c=39（7.8398443e-10） | b=1, c=22（5.7220459e-06） |

[p 值为预注册 10 组固定比较的原始双侧精确 p，未做多重比较校正；数据来源：`.../R9_2/REPORT.md` §2；`.../R9_2/verification.json`。]

四臂的指向（只到证据能到的一层）：

- **calib**：校准后 21/50，显著低于 intact，与 raw bypass 27/50 无显著差异（p=0.21011353）。按预注册判据「若仍接近 bypass ⇒ 错配不是主因」：在该矩匹配校准下，二阶表征错配不是 intact−bypass 差值的主因；但校准只匹配前 13 主成分子空间的均值/协方差，不能反证「所有错配已被排除」；校准后 93% 样本范数仍在目标观测范围之外。[源：`.../R9_2/REPORT.md` §4, §7]
- **noise-matched**：dose 0.4 为 45/50（与 intact 无显著差异，p=0.6875），dose 0.8 为 33/50（显著低于 intact，p=0.021270752；与 raw bypass 不可区分，p=0.17956543）。存在剂量效应；至 0.8 档时与 raw bypass 已不可区分，因此归因汇总结论写「掉多少目前可由扰动幅度解释」；R9-2 报告自己同时保留：预注册判据要求「噪声也掉到接近 bypass ⇒ 差值可由幅度单独解释」，两档读数并不支持「差值可由幅度单独解释」，且 dose 与 R9-0 的均值相对 L2 0.723 不是同一标尺。[源：`.../R9_2/REPORT.md` §4, §7]
- **swap**：真实 predictor 调用 10 次（非 bypass），只把输出沿 solve batch 循环移 1 位（episode 配对打乱），成功率 20/50，显著低于 intact（p=2.3841858e-07），与 raw bypass 差异不显著（p=0.16706848）；**injected-goal consistency = 0/50**（终态完全没有跟随被换入 episode 的目标，2D 距离中位 3.96838，own goal 距离中位 0.28799、own-goal consistency 20/50）。这说明 predictor 输出与当前 episode 的配对/内容特异性是成功所必需；但它同时改变自回归后续步的 current，不能单独推导出更强的「预测参与决策」。[源：`.../R9_2/REPORT.md` §3–§4]
- **random 地板**：6/50，标定下界；所有替换臂均高于随机地板，intact 明显高于所有替换臂。[源：`.../R9_2/REPORT.md` §4]

### 5.6 R9-3 surrogate 臂（线性重编码替代 predictor 输出）

拟合：`x = concat(goal_emb[192], z_current[192]) ∈ R^384`，目标 `P = predictor out_last ∈ R^192`；N=60 < 384，训练特征中心化后 PCA 取 top-k=16，岭回归 alpha=10.0；k/alpha 在评测前写死。留出规则：按 capture 的 10 个 episode 做 LOO，整体 out-of-fold `heldout R² = 0.39788`（逐样本中位 0.44045；full 模型 in-sample R²=0.96293）。[源：`<HOME>/work/intactzero-full-20261225/round9/R9_3/REPORT.md` §1]

| 臂 | success / n | 真实调用 | vs intact b / c（p） | vs raw bypass b / c（p） |
|---|---:|---:|---|---|
| intact（R7 复用） | 43/50 | 10 | — | — |
| raw bypass（R7 复用） | 27/50 | 0 | — | — |
| **surrogate v2（主检验）** | **25/50** | **0** | **b=2, c=20（1.211166e-4）** | **b=7, c=9（0.80361938）** |
| surrogate v1（敏感性，已取代） | 27/50 | 0 | b=3, c=19（0.0008554459） | b=8, c=8（1.0） |

[p 值：`.../R9_3/REPORT.md` §3；`.../R9_3/verification.json`。]

- **TOST（±8pp，alpha=0.05）**：v2 vs intact `d = −0.36`，SE=0.07879，90% CI `[−0.4896, −0.2304]`，等价不成立；v2 vs raw bypass `d = −0.04`，SE=0.07980，90% CI `[−0.1713, +0.0913]`，TOST 未通过 ⇒ 只能说「与 raw bypass 差异不显著」，**不能声称与 raw bypass 等价**。[源：`.../R9_3/REPORT.md` §3]
- **预注册分支**：`3_indistinguishable_from_bypass`。能说的：在该 checkpoint、eval seed 0、n=50 与该 PCA(k=16)+岭(alpha=10) 线性 surrogate（留出 R²=0.398）下，用 `(goal_emb, z_current)` 的线性重编码顶替 predictor 输出没有追平 intact，其成功率落回与 raw bypass 不可区分的水平；证据与「目标/状态信息在这条线性重编码下不足以重建 predictor 投递的内容」相容。**不能**推广为「任何重编码都不行」或「predictor 的预测没有贡献」。[源：`.../R9_3/REPORT.md` §4]
- v1 的 27/50 因 episode 映射事实错误被 v2 取代；v2 前以 `PREREGISTERED_AMENDMENT_v2.json` 显式映射（`{3:0,7:1,8:2,12:3,15:4,18:5,24:6,33:7,41:8,44:9}`），k/alpha/±8pp/n/检验/分支未改；v1 产物保留未删。[源：`.../R9_3/REPORT.md` §5]

### 5.7 R9-4 输入端操纵（跨 episode / 时间 / 噪声 / goal swap）

对象：R9-1 已采集的 n=10 intact capture（eval seed 0；行事件 N=55/60/50），零 rollout、只做前向；固定真实 goal，替换喂给 predictor 的 `z_current`。预注册阈值：高 cos 0.9、低 cos 0.7；n=10 只作方向判断、不作否决依据；输入端重建与 capture 的最大差为 4.8e-7（TwoRoom/Reacher）、0.0（Cube），基线 cos(row0) 中位 ≥0.99999999。[源：`<HOME>/work/intactzero-full-20261225/round9/R9_4/REPORT.md` §0–§2]

下表每格为 cos(P,P0) 中位（n 为该条件行事件数）：[源：`.../R9_4/REPORT.md` §2；`.../R9_4/R9_4_readings.json`]

| 条件 | TwoRoom（N=55） | Reacher（N=60） | Cube（N=50） |
|---|---:|---:|---:|
| temporal k=1 | 0.8444（n=44） | 0.9559（n=48） | 0.7944（n=40） |
| cross-episode | **0.0233**（n=50） | **−0.0084**（n=60） | **−0.0612**（n=50） |
| noise rel 0.5 | 0.9746（n=55） | 0.9793（n=60） | 0.9819（n=50） |
| noise rel 1.0 | 0.8520（n=55） | 0.8889（n=60） | 0.9106（n=50） |
| goal swap 参照 | 1.0000（n=50） | 1.0000（n=60） | 1.0000（n=50） |

- **跨 episode 替换** `z_current` 使 cos(P,P0) 中位掉到 ~0（0.0233 / −0.0084 / −0.0612，均低于低阈值 0.7），相对 L2 中位 1.38–1.46；**换 goal 后 predictor 输出完全相同**（cos=1.0、相对 L2=0），原因是 checkpoint config 为 `SharedJEPA`，goal embedding 不是 predictor 的直接输入；goal 通道只经 actor 的 `intent=goal−current` 进入动作读出（goal swap 处动作块 L2 中位 1.1123 / 0.8718 / 1.2681）。[源：`.../R9_4/REPORT.md` §0, §2, §3]
- 时间替换 k=1 的 cos 中位 0.8444 / 0.9559 / 0.7944（Reacher 仍 >0.9，TwoRoom/Cube 落在 0.7–0.9）；噪声 0.5 档 0.9746 / 0.9793 / 0.9819，1.0 档 0.8520 / 0.8889 / 0.9106。[源：`.../R9_4/REPORT.md` §2]
- **结论分支**：三任务均为 `state_dependent_strong`（跨 episode 替换下 cos 中位 <0.7）。能说的：在本 checkpoint、本 n=10 capture 上，predictor 输出**因果上强依赖当前状态内容**，不是「主要在重编码目标」；不能说的：不能宣称「预测已被证实」，不能把 n=10 方向性结果当否决依据或跨 seed/checkpoint 统计推断，也不能把 goal 替换的 P 不变解释为「goal 通道无效」。[源：`.../R9_4/REPORT.md` §3]

### 5.8 可视化复核与视频（V1）

- **V1a 素材**：因 R2/R4–R8 原记录没有图像帧（只有 solve 级动作与低维 criterion trace），在 <HOST> 上用独立控制副本按同 episodes/start steps（episode 28/55、60/115、27/53 等）重跑渲染 16 局（4 任务 × 2 臂 × ep0/ep1），共 494 帧 PNG；16/16 局 success 与已存 sidecar 逐项相等；浮点尾差最大 0.007812（未改变任何 success/criterion/终止步）。Cube 固定局两臂均在 step 0 终止、只有 1 帧。[源：`<HOME>/work/intactzero-full-20261225/round9/V1/V1a_REPORT.md`]
- **V1b 成片**：`jepa_round9_progress.mp4`，时长 224.636 s（3 分 44.6 秒），1280×720，30 fps，6735 帧，6,266,011 字节，H.264 + AAC，六段齐全（目的与判据 / 直观验证 / 已证实的层级 / 未获支持与未决 / 边界 / 差距清单）；`verify.py` 输出 `VERIFY_CHECKS=47 FAILED=0 rc=0`。Cube 另选 eval 序号 3（episode 165）与 7（episode 409）用于展示运动，字幕注明「另选、不计入任何成功率」，与 R8 冻结 success 逐项一致。[源：`.../V1/V1b_REPORT.md` §1–§6]
- 边界：视频只是对既有读数的可视化复核，不新增实验结论。

### 5.9 P5B 未来真值 z_{t+5k} 检验（真实 rollout）

P5B 用官方 `evaluate.py --planner direct` 在四个任务上做真实 rollout（four_task seed3072 / eval seed 0 / 每任务 50 episodes），保存每步 encoder embedding，并由同一 checkpoint 编码真实未来观测得到 `z_{t+k}`；k 为 predictor horizon step（k=1 对应环境前进 5 步，k=5 对应 25 步）。四任务 rc=0，每任务 2 次 solve（t=0、25）、每 solve 5 次 predict 调用（predictor_calls=10，bypass=0），成功数 TwoRoom 50/50、PushT 43/50、Reacher 43/50、Cube 50/50。预注册与修订：`.../P5B/PREREGISTERED.json`、`.../P5B/AMENDMENT_001.json`；读数 `.../P5B/readings.json`；报告 `.../P5B/REPORT.md`；独立复算 `.../P5B/verify.py` 输出 `VERIFY_CHECKS=4295 FAILED=0 rc=0`（`.../P5B/verification.json` checks=4295、failed_count=0、verify_rc=0）。

| 任务 | k | 有效 n | 中位 d_future | 中位 d_current | 中位 d_persistence | Wilcoxon p（主 / persistence） | 分支 |
|---|---:|---:|---:|---:|---:|---:|---|
| TwoRoom | 1 | 40 | 0.585 | 7.972 | 7.882 | 9.09e-13 / 9.09e-13 | future_info_beyond_current_and_persistence |
| TwoRoom | 5 | 3 | 1.575 | 19.228 | 19.303 | 0.125 / 0.125 | no_future_advantage_evidence（低功效） |
| PushT | 1 | 59 | 0.807 | 5.124 | 5.106 | 1.20e-11 / 1.32e-11 | future_info_beyond_current_and_persistence |
| PushT | 5 | 15 | 3.498 | 19.832 | 19.661 | 3.05e-05 / 3.05e-05 | future_info_beyond_current_and_persistence |
| Reacher | 1 | 50 | 1.209 | 3.025 | 3.245 | 2.28e-07 / 1.57e-10 | future_info_beyond_current_and_persistence |
| Reacher | 5 | 19 | 1.473 | 12.136 | 12.443 | 1.91e-06 / 1.91e-06 | future_info_beyond_current_and_persistence |
| Cube | 1 | 26 | 0.462 | 11.590 | 11.596 | 1.49e-08 / 1.49e-08 | future_info_beyond_current_and_persistence |
| Cube | 5 | 1 | — | — | — | — | insufficient_samples_for_test |

- **口径更正（P9/P10）**：本节的 `P` 是 `u_5`；P9 查实 actor 在 solve 内只消费 `P_1..P_4`，`P_5=u_5` 在最后一次 actor 调用之后才产生、**不是 actor 输入**。因此 P5B/P5C/P6 的 `u_5` 读数**不能直接作为动作头消费内容的证据**；按动作头消费口径的重测见 §5.12。[源：`<HOME>/work/intactzero-full-20261225/round9/P9/REPORT.md` §1；`.../P10/REPORT.md` §5]
- **主判据**：单侧 Wilcoxon `d_current − d_future > 0`（p<0.05 且中位差>0 且中位相对降幅>0.10 且 P(d_future<d_current)>0.5）；persistence 判据 `d_persistence − d_future > 0`（p<0.05 且中位差>0 且 P(d_future<d_persistence)>0.5）。上界对照 `P:=z_{t+k}` 与 persistence 基线 `P:=z_t` 见 `.../P5B/REPORT.md` §2。
- **整体**：主表 6/8 格达到冻结双判据；AMENDMENT_001 追加的补充 k=2/3/4 共 12/12 格达到门槛（n=7–58，p 7.8e-3 到 1.8e-12）；n≥7 的 18/18 格达到门槛；整体严格分支为 `partial`（TwoRoom k=5 n=3、Cube k=5 n=1 因提前成功导致未来窗口样本不足）。
- **留出探针**：可拟合 14 个 task×k×target 格中，仅 Cube k=1 两格支持「P 比 z_t 更好解码未来任务变量」——`block_0_pos_vector` Δ=0.247 [0.009, 0.492]、`distance_to_goal` Δ=1.047 [0.574, 1.537]；其余 12 格 Δ 的 95% CI 跨 0；Cube k=5 n=1 不可划分留出集。距离类 R² 多为负（留出 episode 5–15 个），不读成「P 无信息」。
- **结论分层（P5B 更新此前「预测内容未获支持」）**：能说——predictor 输出在潜空间距离意义上携带当前状态之外的未来信息，且显著优于 persistence；不能说——探针未普遍显示任务变量解码优势；不能说「预测参与决策」（仍需闭环）；不宣称复现 INTACT-Zero、解决 JEPA、真机零样本。

### 5.10 F3 形式化（C01/C02 忠实性）与 G1 路线对照（Roll-JEPA）

**F3**（Lean 4，`.../F3/F3_REPORT.md`、`.../F3/FIDELITY_CHECK.md`）：

- **C01 字面假设不忠实**：R9 bypass 写入的是 `intent = goal − current`（`intent_mode=goal_displacement`，源码 `jepa.py:164-175, 357-364`），端点按 H 奇偶取 `z0`（偶）或 `zg − z0`（奇），不是目标潜变量 `zg`；Direct solver 不传 `prefix_actions`，端点对动作序列 `a` 为常数。
- **忠实版已证**：`zH a = bypassEndpoint zg (F x0 + b) H` 对应 `c01_faithful_bypass_no_exact_fit`；字面版 `c01_bypass_endpoint_no_exact_fit` 保留为对照；C02 忠实（`ep_idm_ker_reachable_eq_zero` 的逐量词逆否）。
- **机器检查**：新增 12 条定理/引理（含 1 个 lemma）与 3 个 def；`lake build` rc=0（18487 jobs）；注释剥离后全库 scan `sorry=0 / admit=0 / axiom=0`；12 条声明公理闭包为 `[propext, Classical.choice, Quot.sound]`（`AXIOM_BAD=[]`）；第二内核 Lean checker rc=0；`reproduce.sh` 连续两次 rc=0。
- **检查器三值自检 rc=0**：正例 PASS（`theorem_id=JepaFv.t1_witness_certificate`）、负例 FAIL（显式 witness）、越界例 UNKNOWN（性能声称）；UNKNOWN 按未判定处理。
- **边界**：C01 的线性仿射模型是理想化，不是 R9 非线性网络的性质；未在 <HOST> 重读现文件（依据官方副本、R2 overlay 副本与 R9_0 留档同 SHA）；未形式化其他候选（C10/C11/C09/C16 等）；未建立 checkpoint 满足假设的结论。

**G1**（Roll-JEPA，arXiv 2612.37438v2 全文，`.../G1/G1_REPORT.md`、`.../G1/EVIDENCE_FULLTEXT.md`）：

- **全文确认训练目标**：动作监督 + 未来潜在预测 MSE（λ_next 与 λ_future 默认 1），共享 encoder / action head / latent predictor；无独立 target network、无 stop-gradient、无 EMA target。
- **推理期丢弃 predictor**：原文「Table 1 reports 23M parameters for Roll-JEPA. At inference, we discard the latent predictor and use approximately 20M parameters.」（行 1829–1832）——训练期用预测、推理期丢弃。
- **路线对照**：本轮 SADL/INTACT checkpoint 在决策期消费 predictor（intact 每 solve 5 次、bypass 0 次）；Roll-JEPA 在推理期不使用 latent predictor。两者基准、checkpoint、评测协议不同，不能外推；该文论文自报读数（LIBERO 96.7%、DexJoCo 64.3%、RoboTwin 2.0 86.3%/83.7%、有效秩降 79%、成功率 +4.17pp）本机未复现，不能当作本轮证据；其 +4.17pp 来自训练期未来损失消融，不是决策期 predictor 因果消融，不能说「预测参与决策」。

### 5.11 P9 动作头输入结构审计（actor 到底吃 P 的哪几步）

对象：`four_task seed3072` checkpoint（train seed 3072），源码只读审计 + 本地权重按官方 `module.py/shared_model.py` 结构重建 actor，对 P6 四任务捕获逐步重算并对比存储 `AHAT`；保真度 maxabs 9.5e-7–2.9e-6；独立复算 `verify.py` **1140 项检查、0 失败**（rc=0），另用裸 state_dict 张量实现重算 ≤1e-4 通过。[源：`<HOME>/work/intactzero-full-20261225/round9/P9/REPORT.md` §1、§7；`.../P9/ACTOR_INPUT_AUDIT.md`；`.../P9/verification.json`]

- **actor 输入张量**（`SharedActor.forward`，`shared_model.py:119-129`）：`features = concat(z, intent, z*intent, query)`，4×192 = **768 维**；`intent = G − z`；`query = SharedCore(actor=True)` 对 state tokens `[z, z+intent=G]` 与 action token `previous_embedding` 的 2 层 cross-attention（4 heads）输出；`previous_embedding = action_encoder(上一动作)`（先 pad 到 25 维）。网络 `Linear(768→576)→LayerNorm→GELU→Linear(576→576)→…→Linear(576→50)`，`action_mean` 截到 `task_action_dim`。[源：`.../P9/REPORT.md` §1]
- **逐步对应**：官方 `--planner direct`、`horizon=5 / action_block=5 / receding_horizon=5`；step 0 `current=z_t`，step 1–4 `current=P_1..P_4`；`P_5=u_5` 在最后一次 actor 调用**之后**才被追加，**不是 actor 输入**（只进 `last_direct_diagnostics.terminal_latent_error`）。[源：`.../P9/REPORT.md` §1；`.../P9/ACTOR_INPUT_AUDIT.md`]
- **语义后果**：`s≥1` 时 actor 字面输入里没有独立 `z_t` 槽；`G` 经 `intent` 与 `query` 的 state token `z+intent=G` 在输入里；`P_s` 进入 `z` 槽并同时经 `intent`、`z*intent`、`query` 三条通路影响输出。因此 P9 中的 `M0 a~[z_t,G]` 是**指定简化基线**，不是 actor 的字面输入集合；P10 改用 actor 字面基线重测（§5.12）。[源：`.../P9/REPORT.md` §1–§2]
- **边界**：这是结构/源码事实与前向重建核验，不是「预测参与决策」的证据；也不能把 `P_s` 进入输入槽等同于它被因果使用（见 P10 Task D）。

### 5.12 P10 按动作头消费口径重测 P_1..P_4

口径：冻结配对 `P_j ↔ z_{t+j}`（j=1..4；`P_5=u_5` 全程排除、不配任何 j），目标动作 `a_j = AHAT[:,0,j]`；数据复用 P6 捕获（四任务行数 364 / 65 / 69 / 1094；pusht/reacher eval seed 0；tworoom seeds 0–6；cube seeds 0–20，含 P5C 补样本），**未跑新 rollout**；本地与 <HOST> 官方源码重建 actor 输出对存储 `AHAT` 的 maxabs ≤2.921e-6（门限 1e-5），恒等式 maxabs=0；独立复算 **1293 项检查、0 失败**（rc=0）。[源：`<HOME>/work/intactzero-full-20261225/round9/P10/REPORT.md` §0–§1；`.../P10/readings.json`；`.../P10/verify.py`；`.../P10/verification.json`]

- **Task B（未来信息，逐 j）**：**16/16** 个 (任务, j) 格达到 `future_info_beyond_current_and_persistence`；中位 `d_future` **0.47–2.10**、`d_current` 3.03–17.66、`d_persistence` 3.25–17.77；逐格 n=29–593 行 / 22–572 episodes；相对降幅 54%–96%；主判与 persistence 判 Wilcoxon p 全部 <1e-6（多数 <1e-50）；随 j 增大 `d_future` 中位单调上升（cube 0.470→0.596→0.757→0.965，tworoom 0.623→0.859→0.980→1.209）。上界对照 `P:=z_{t+j}` 每格 `d_future=0`；persistence 基线 `P:=z_t` 给出 `d_future=d_persistence`。[源：`.../P10/REPORT.md` §2；`.../P10/readings.json`]
- **Task C（动作依赖性，逐 j）**：固定 `z_t,G` 只替换喂给 predictor 的 5 块动作序列（arm1 原动作 / arm2 另一 solve 真实动作 / arm3 打乱 / arm4 全零）；**48/48** 个 (任务, 臂, j) 格 `action_dependent`（median cos<0.999、median rel_l2>0.01、Wilcoxon 单侧 p<0.05）；逐格 n=28–1094；改变幅度总体随 j 增大（全零臂 cube cos 0.765→0.221、tworoom 0.738→0.040）。arm3/arm4 是分布外动作输入；本读数测的是前向动作依赖，不是闭环决策。[源：`.../P10/REPORT.md` §3]
- **Task D（动作头消费，actor 字面基线）**：线性主探针 **15/16** 格 `probe_cannot_resolve_P_dependence`；唯一通过正控的 reacher j=3 为 `inconclusive`（ΔR²_P=+0.2420 [0.0567, 0.3911]；条件增量 ΔR²_P|future=+0.0915 [−0.0403, +0.2005]；n=34、留出 11 行/8 组）。两类失败原因不同：tworoom/cube 留出集不小（13–178 行/组），actor 字面基线 `M0=F(z_t;G,prev_emb_j)` 已解释 `a_j` 方差 **0.76–0.90**，再加 `P_j` 的 ΔR² 在 −0.032～+0.013（低于正控阈值 0.05）；pusht/reacher 留出仅 11–16 行（8–15 组），M0 只有 0.02–0.35，探针分辨力低。**`probe_cannot_resolve_P_dependence` 不能读成「无依赖」**，也不能声称 P 带来 ≥5pp 额外 R²。[源：`.../P10/REPORT.md` §4]
- **口径更正（P9 → P10）**：P9 简化基线 cube k=1 的 ΔR²_P=+0.0805 [0.0538, 0.1079]，在 P10 换成 actor 字面基线后缩到 **+0.0012**；P9 的「cube 正控通过」不沿用为动作头消费证据。P5B/P5C/P6 测的是 `u_5`，不能直接作为动作头消费内容证据。[源：`.../P9/REPORT.md` §3；`.../P10/REPORT.md` §4–§5]
- **边界**：本节是前向潜空间回归/置换读数（单 checkpoint、单训练种子、复用 P6 捕获），不是闭环因果消融；**不写「预测参与决策」**；Task D 正控失败不能读成无依赖。

### 5.13 P6：`u_5` 动作依赖与反事实方向（P5B/P5C 之后）

口径：`four_task seed3072`，复用 arm1_original 捕获（四任务 N=364 / 65 / 69 / 1094；`n(solve0)=350/50/50/1050`，`n(solve25)=14/15/19/44`）；`P=u_5`（**注意：P9/P10 已查实 `P_5=u_5` 不是 actor 输入**，故本节只读作 `u_5` 的前向动作依赖与反事实方向，不作动作头消费内容证据）；predictor 单步前向、外部循环 5 次自回归 rollout。[源：`<HOME>/work/intactzero-full-20261225/round9/P6/REPORT.md` §1–§3；`.../P6/readings.json`；`.../P6/verification.json`]

- **四臂定义（冻结）**：arm1 原 solve 真实动作块；arm2 同一 episode 另一条 solve 的真实动作块；arm3 同组 5 块按确定性置换打乱；arm4 全零动作块；`z_t`、goal、初始历史块、权重跨臂固定。保真度门先于结论：predictor 重建 maxabs ≤1e-4 且 cos ≥0.9999；arm1 环境 rollout 未来对 capture `z_steps` 中位 cos ≥0.999、中位 max-abs-diff ≤1e-3，全部通过。[源：`.../P6/REPORT.md` §2–§3]
- **Task A（动作依赖）**：固定 `z_t` 与 goal、只替换 5 块动作序列，四任务 **4/4** 通过（每任务 ≥2 条臂 `action_dependent`；overall=`supported`）；判据 median cos<0.999 且 median rel_l2>0.01 且 Wilcoxon 单侧 p<0.05；例：tworoom arm4 n=364 median cos 0.0182、rel_l2 1.3775，arm3 n=364 median cos 0.9984、rel_l2 0.0569；`arm2_other_solve` 在 tworoom/cube 因 n=4/2 不足不判。独立复算 **764 项检查、0 失败**（rc=0）。[源：`.../P6/REPORT.md` §4、§7；`.../P6/verification.json`]
- **Task B/C（反事实方向）**：用环境真实 rollout 取反事实未来 `z_{t+25}^{(arm)}` 后，12 个 (任务×臂) k=5 格中 **10 格 `direction_correct`**、2 格 `direction_not_supported`（reacher arm3、cube arm3，如实保留）；双对照：上界=真未来直接当 P（距离 0）、persistence 基线 `z_t` 当 P（在 arm4 全零动作的 pusht/reacher/cube 等格 persistence 接近或更优，如实保留）。中间步 `u_1..u_5` 到最终未来 `z_{t+25}` 的距离随 j 明显下降（如 tworoom arm1 17.46→1.65）。[源：`.../P6/REPORT.md` §1、§5–§6]
- **边界**：仍不等于「预测参与决策」（闭环/策略依赖未测）；不宣称复现 INTACT-Zero/解决 JEPA/真机零样本；`u_5` 读数不得写成 actor 消费证据。

### 5.14 E1：推理期使用 vs 丢弃预测器（seed3072，四任务配对）

口径：`four_task seed3072`，官方 `evaluate.py --planner direct --seeds 0 --episodes 50`，四任务，eval seed 0，n=50/任务/臂（共 400 局=200 对），同种子逐局配对，精确 McNemar 双侧。**臂 A** `armA_use_predictor` 官方原样（s=0 `current=z_t`，s=1..4 `current=P_s`）；**臂 B** `armB_discard_predictor` 丢弃预测器（s=0..4 `current=z_t`，不调用 `rollout_one_step`/`self.predict`，predictor 真实前向 0）。对比基线 = **丢弃预测器臂**（不是「无预测器模型的泛化对照」）。[源：`<HOME>/work/intactzero-full-20261225/round9/E1/REPORT.md` §0–§2；`.../E1/readings.json`；`.../E1/verify.py`；`.../E1/verification.json`]

| 任务 | 臂 A vs 臂 B | a / b / c / d | b / c | 双侧精确 p | 冻结分支 |
|---|---:|---|---:|---:|---|
| tworoom | 50/50 vs 50/50 | 50 / 0 / 0 / 0 | 0 / 0 | — | outcomes_identical_no_discordant_pairs |
| pusht | 43/50 vs 9/50 | 9 / 34 / 0 / 7 | 34 / 0 | 1.164e-10 | predictor_arm_higher |
| reacher | 43/50 vs 40/50 | 40 / 5 / 2 / 3 | 5 / 2 | 0.453125 | no_significant_difference |
| cube | 50/50 vs 34/50 | 34 / 16 / 0 / 0 | 16 / 0 | 3.052e-05 | predictor_arm_higher |

- **有效性门 F1–F5（全过）**：F1 臂 A 逐局锚点与官方原样一致（50 / 43 / 43 / 50）；F2 仓外 `model.predictor` pre-hook 计数：臂 A 每 run **10 次**（[5,5]，2 solves）、臂 B 每 run **0 次**，与官方 sidecar 一致；F3 `z_t` 为真实编码（maxabs=0.0 ≤1e-5）；F4 臂 B `current==z_t`（maxabs 0）、`row_u` 全 NaN；F5 官方 repo 6 个文件 sha 运行前后一致且等于预注册值。独立复算 **185 项检查、0 失败**（rc=0）。[源：`.../E1/REPORT.md` §1–§2、§4；`.../E1/verification.json`]
- **能说的准确句子**：在本协议、本 checkpoint 上，推理期使用预测器相对丢弃预测器，pusht、cube（及 E2 单任务 reacher）成功率显著更高；four_task reacher 与 tworoom 未达显著。**不能**升级为「预测参与决策」或跨任务/跨种子泛化；**非显著 ≠ 等价**（未做 TOST）；tworoom 无分歧对 ≠ 两臂等价（50/50 双天花板）。k=5 轨迹到真实未来距离按构造 ≈0（重规划周期=25 环境步与 horizon 一致），不能读成两臂轨迹质量差异。[源：`.../E1/REPORT.md` §0、§3、§6]

### 5.15 G2：第二训练种子复现（seed3073）

口径：`four_task seed3073`（train seed 3073；四任务 `weights_epoch_1.pt` sha256 `348868b4f3da9f88cb31661920be3ec082a9890c1964cf4cc643561f26423673`，与官方 `CHECKPOINTS_SHA256.txt` 一致；另有 seed3074 **未跑**）；官方 `evaluate.py --planner direct --seeds 0 --episodes 50`，四任务，eval seed 0，n=50/局/任务/臂，同种子逐局配对；独立复算 **355 项检查、0 失败**（rc=0）。另查清 <HOST> 本地 `checkpoints` 的 8 个文件只是 seed3072 的单 epoch 任务拷贝，不是第二种子。[源：`<HOME>/work/intactzero-full-20261225/round9/G2/REPORT.md` §0–§2；`.../G2/readings.json`；`.../G2/CHECKPOINT_INVENTORY.md`；`.../G2/verification.json`]

- **R1（P10 Task B 口径，P_1..P_4 逐 j 双对照）**：**16/16** 格 `future_info_beyond_current_and_persistence`，与 seed3072 完全复现；逐格 n=9–58（tworoom j4 n=9 标 low_power）。[源：`.../G2/REPORT.md` §3 R1]
- **R2（P6 Task A 口径）**：shuffled/zeros **32/32** 格 `action_dependent`（n=51–66）；`arm2_other_solve` 在 tworoom/cube 因 n=4/2 不足不判。[源：`.../G2/REPORT.md` §3 R2]
- **R3（E1 两臂）**：tworoom **50/50 vs 49/50**（b=1,c=0，p=1.000，分支 `no_significant_difference`；seed3072 为 b=c=0 的 `outcomes_identical_no_discordant_pairs`，方向一致但分支标签不同）；pusht **43/50 vs 8/50**（b=35,c=0，p=5.82e-11，`predictor_arm_higher`）；reacher **44/50 vs 41/50**（b=5,c=2，p=0.4531，`no_significant_difference`）；cube **50/50 vs 33/50**（b=17,c=0，p=1.53e-5，`predictor_arm_higher`）。[源：`.../G2/REPORT.md` §3 R3]
- **边界**：只有两个训练种子、单个 eval seed 0，**不宣称泛化成立**；非显著 ≠ 等价；不宣称「预测参与决策」/复现 INTACT-Zero/解决 JEPA/真机零样本。

### 5.16 E2：第三类型——单任务 reacher 的两臂对照

口径：`INTACT single_task seed3072 reacher`（id `INTACT_REACHER_S3072`；权重 35,973,811 B，sha256 `a4371262ccbcb3e8e7031924cda092d9a4a4f77260e4c8a95524447c40a05493`；`training_config.tasks=["reacher"]`）；官方 `evaluate.py --planner direct --seeds 0 --episodes 50 --task reacher`，eval seed 0，n=50/臂，同种子逐局配对；独立复算 **87 项检查、0 失败**（rc=0）。[源：`<HOME>/work/intactzero-full-20261225/round9/E2/REPORT.md` §0–§1；`.../E2/readings.json`；`.../E2/verification.json`]

- **两臂结果**：臂 A **48/50 (96%)** vs 臂 B **42/50 (84%)**，差 **+12pp**；配对 2×2 `a=42, b=6, c=0, d=2`；精确 McNemar 双侧 **p=0.03125**（单侧 0.015625）⇒ 冻结分支 `predictor_arm_higher`；predictor 调用臂 A 10/run、臂 B 0。[源：`.../E2/REPORT.md` §0、§2]
- **类型差异**：单任务版 vs four_task 版参数量 **8,969,540 vs 8,998,910**（差 **−29,370**，来自 action_encoder / 动作头最后一层宽度 10 vs 25；部署 `task_action_dim` 同为 10）；actor 主干与 four_slot 布局同构；与 four_task reacher（E1 差 3/50=6pp）的差值之差为 **+6pp**。该差异同时含「任务集/数据量不同」与「action encoder/head 宽度不同」两个混杂，**不做因果归因**。[源：`.../E2/REPORT.md` §1.3–§1.4；`.../E2/verify.py`]
- **边界**：单 checkpoint/单种子/eval seed 0/n=50；不推广到别的类型或任务域；不写「预测参与决策」；非显著 ≠ 等价。

### 5.17 E3/E4 第四类型前置：INTACT-Lite 加载门与保真度门（含 U1 未定位与正控）

**E3（加载门）**：bundle `JEPA-Training/J/multitask_bundle_epoch_1.pt`，sha256 `961c054258e1524ebb7244bc33dc66ce56d6439d4bc9d6ba7e3a1cc414fbf615`，29,225,440 B（HF `DavidSunok/SADL` rev `d44b6a05…`）；官方任何分支/README/模型卡/训练脚本**没有 INTACT-Lite 加载或推理入口**；用官方 `module.py` 类做适配加载可 strict load，但三处语义未闭合：encoder `1728 = 3×576` 组装方式（`features` 为 torchvision `mobilenet_v3_small().features` 576 通道，`projection=Linear(1728,144)+LN(144)`，3 从何而来无源码）、predictor heads 拆分（`heads × dim_head = 144`、depth=2、mlp=576、带 `adaLN_modulation` 与恒有 `attn.to_out.0`）、Lite config；action_stats 仅部分闭合（外部同名四任务文件，max|Δmean| ≤2.9e-6，max|Δstd| ≤8.7e-4）。[源：`<HOME>/work/intactzero-full-20261225/round9/E3/E3_REPORT.md` §0–§5；`.../E3/two_arm_definability.md`；`.../E3/bundle_inventory.json`]

**E4（保真度门 FAIL）**：archived 口径（Direct / seed 42 / 100 局/任务 / RH=1「replanning after each action」）四任务成功率为 tworoom **33/100 (33.0%)**、pusht **14/100 (14.0%)**、reacher **19/100 (19.0%)**、cube **54/100 (54.0%)**，均值 **30.00%** vs archived mean **94.00%**（差 **−64.00pp**，mean 为 **120/400**）；未放宽门。每任务 307 keys strict load 通过只是权重可加载的证据，不是 forward 语义正确；自监督诊断 `pred_mse 0.454 > persistence 0.183`（E4_RESULT.txt；E4_REPORT 记 `≈0.48`，同量级）；archived RH=1 下 `get_action` 只执行 plan 的第 0 个动作，而第 0 个动作两臂相同（`current=z_t`）⇒ **两臂在该口径下物理上不可能产生不同动作**。**边界**：不得把 30.00% 写成 checkpoint 能力定论，不得把 E4 写成「第四类型两臂结果」；门 FAIL 原样保留。[源：`<HOME>/work/intactzero-full-20261225/round9/E4/E4_REPORT.md` §0–§6；`.../E4/E4_RESULT.txt`；`.../E4/adapter/out/probe_var.log`]

**U1（定位：未定位）**：对象为同一 Lite bundle、tworoom、<HOST> 纯前向；预注册判据冻结；独立复算脚本不 import E4 adapter，按官方 `module.py` 结构 + bundle 权重 strict 重建（0 missing / 0 unexpected）。结论（三态之一）：**未定位**——排除 **8 类假设**（H1 动作归一化、H2 BN 口径、H3 配对/残差、H4 动作块偏移/转置、H7 heads 拆分、H8 h 输入、H9 预处理、H6 条件注入布局）与 **30 余个 encoder 组装候选**；卡点在 encoder `1728 = 3×576` 组装方式官方无定义；唯一边缘候选仅 −12%/−6%、无源码依据，不足以判「已定位」。锚点（A 集 tworoom 115 clips，seed 0）：`pred_mse 0.4824`、`persistence_mse 0.1927`、`z_var 0.2770`、`R² = −0.74`（比常均值基线 0.2769 还差）；逐层 BN 一致性显示图像—encoder 段对齐（34 层均值 0.997），projector BN 与实测激活失配（emp_var/run_var 0.30，mean 7.2×）；正/负对照：oracle=z_{i-1} 的 MSE 与 persistence 逐位相等、oracle=z_i=0.0。[源：`<HOME>/work/intactzero-full-20261225/round9/U1/REPORT.md` §0–§7；`.../U1/recompute_u1.py`；`.../U1/u1_results.json`]

**U1 正控（通过）**：官方 ViT INTACT four_task seed3072，在与 U1 相同 probe 口径下（同采样 115 clips、同预处理/预测窗/指标公式）`pred_mse = 0.029963` 远低于 `persistence_mse = 0.650237`（ratio 0.0461；**115/115** clips pred<pers；cos_mean 0.976；norm 臂 0.002278、zero 臂 0.648512≈persistence）⇒ **probe 口径本身没错**，U1 的 `pred>pers` 归因指向 **INTACT-Lite 的权重/接口**（encoder 1728 组装、z 空间/head 语义），**不在量具**。这只把问题定位到 Lite 侧，**不证明 Lite 具体错在哪，也不是 E4 已修好**：E4 保真度门仍 FAIL、30.00% 仍是带假设 adapter 的读数、U1 的「未定位」原样保留。[源：`<HOME>/work/intactzero-full-20261225/round9/U1/POSCTRL_REPORT.md` §0–§4；`.../U1/posctl_results.json`；`.../U1/posctl_recompute.py`]

### 5.18 S1_SEEDS：官方 checkpoint 池与类型分组

口径：只读盘点（未跑实验），HF `DavidSunok/SADL` rev `d44b6a05eeebe8e6c3440f038cb549b058c8c156`，三方核对（HF LFS oid / `CHECKPOINTS_SHA256.txt` / `JEPA-Training/SHA256SUMS`）；`verify_pool.py` 复算 **1837 项检查、0 失败**（rc=0）。[源：`<HOME>/work/intactzero-full-20261225/round9/S1_SEEDS/SEED_POOL.md` §0–§8；`.../S1_SEEDS/seed_pool.json`；`.../S1_SEEDS/verify_output.txt`]

- **池级事实**：**52 个**权重文件（48 个 SharedJEPA 任务目录 `weights_epoch_1.pt` + 4 个 Lite bundle）、**34 个**唯一 sha256（30 SharedJEPA + 4 bundle）、**5 类**（T1 INTACT×four_task、T2 INTACT×single_task、T3 LeWM×four_task、T4 LeWM×single_task、T5 INTACT-Lite glyph）、**6 个重复组**、重复多占 **649,643,670 B**；数据集 H5 共 **242.07 GiB**（259,925,213,184 B，本卡未下载）。
- **已跑覆盖**：仅 T1 的 seed3072、seed3073 与 T2 的 reacher（E2）；其余 32 个唯一 sha 全部未跑。T3/T4 现行 predictor-drop 两臂不可直接定义（objective=lewm、无 actor loss、官方评测为 CEM）；T5 官方无加载入口、E4 门 FAIL。
- **边界**：盘点不是实验覆盖；不得把「池里有多少」写成「验证过多少」。[源：同上 §0、§5、§8]

### 5.19 LeWM 侧：CEM 架构事实与 D 门（T3/T3D；单列路线）

本节属 **LeWM 路线**，与 INTACT 的 predictor-drop 消融不是同一命题；**LeWM 结论不能升级 INTACT 的消融，INTACT 结论也不能升级 LeWM**。[源：`<HOME>/work/intactzero-full-20261225/round9/T3/T3_PANEL_VERDICT.md` §2、§4]

- **T3 异构面板裁决（专家判断，非验证）**：三轮**原样**重送同一载荷；实得 A 组 **2**（请求 3；kimi 直连 429 月度配额耗尽）、B 组 **0**（gpt/gemini 429 配额、claude 400 端点报错，记缺席不记反对）、C 组补齐 **2**（无缺席）；**有效 4 家 / 4 个不同厂商**（智谱 / 阿里 / DeepSeek / 月之暗面），故记账为 **A 2/3、B 0/3、C 2/2**。**4/4 判「是」同义反复**：在 LeWM/CEM 口径下候选动作排序由 predictor rollout 唯一决定，是**架构事实、非实验命题**；可实验的只剩「预测对动作是否敏感、排序是否准到能支撑成功、goal 条件是否被用」。路线处置：**A 砍（4/4）**、**B 只留作负对照（3/4）**、**D 先做（4/4）**、**C 作主终点**但须改成 CEM 实际候选分布内的局部排序保真度（成对一致率 / top-k regret，2/4 显式要求）并与 oracle 上界、预算扫描同报；E 作 goal 条件性辅助（3/4）；**(b) 自训练砍（4/4）**。**边界**：4 家读同一载荷，只证明「对同一输入的相同解读」，**不构成独立互证**。[源：`.../T3/T3_PANEL_VERDICT.md` §0–§4]
- **T3D D 门（已跑并通过）**：官方 LeWM `four_task seed3072`（sha `21d9be7b4ed00233d953525e0d751988322d31f68be986e4bd6d5dbfcfb88f53`，36,091,315 B），官方 CEM 超参 300/30/30/1.0/`warm=False`；K=128、**20 个 info**（四任务各 5）、每类配对 **2560** 对：仅改一步 mean|Δcost| = **57.06** [54.53, 59.69]；整段重采 = **112.85** [108.90, 116.93]；重复前向**噪声带 0.0**；top-30 精英集 **20/20** info 改变；Kendall τ **0.4694 / −0.0137**；效应量另报：动作可归因 cost 方差占比 **0.2802**、跨候选极差 ÷ 跨 episode 极差 **0.6466**；仪器 predictor forward=**1000**、intent_actor=**0**；独立复算 **39/39** 一致（`COMPARE 39/39 match`、`DECISION 通过`）。判定：**通过**。[源：`.../T3/T3D/CONCLUSION.txt`；`.../T3/T3D/REPORT.md` G0/D/效应量/独立复算；`.../T3/T3D/recompute/recompute_stdout.txt`]
- **边界（写死）**：LeWM 侧任何读数**不得**表述为「预测参与决策」；signed Δ 的 CI 跨 0 不构成「等价」；C（局部排序保真度 + oracle 上界 + 预算扫描）、E（goal 条件性）与闭环成功率未做。

### 5.20 可视化复核与自包含回放（V2/V3）

- **V2 并排回放器**：三臂并排（`intact` / `bypass` / `swap_action`）+ 留出集线性探针解码的未来轨迹；`swap_action` 固定 `z_t,G` 只替换喂给 predictor 的动作上下文，不是「没有预测」。共 **30 局 / 990 帧**（标准 24 局 + cube_alt 另选 6 局；cube_alt 仅展示运动、不计入任何成功率）；每处「画出来的预测」均标注探针留出 R² 与中位绝对误差，失败局全部保留。**边界**：单 checkpoint、单训练种子、eval seed 0、**每任务 2 局**，样本小，只作可视化复核，**不是新统计证据**。[源：`<HOME>/work/intactzero-full-20261225/round9/V2/REPORT.md` §0–§1；`.../V2/video_manifest.json`]
- **V3 自包含单文件**：`jepa_v2_player_standalone.html` **4,760,171 B**，**990/990** 帧内嵌（data URI），无 http(s)/无外部脚本/无 `frames/` 相对路径；离线 Chrome 自测 **34/34 PASS**；页面顶部常驻「验收边界（必读）」橙色框（6 条 + 四任务探针留出表：TwoRoom 0.9992/0.3092、PushT 0.9054/9.6136、Reacher 0.9988/0.0023、Cube 0.8393/0.0114）。[源：`.../V3/REPORT.md` §1–§4；`.../V3/ACCEPTANCE_GUIDE.md`；`.../V3/selftest_output.json`]
- **边界**：V2/V3 是可视化复核与交付封装，不新增实验结论；不能写「预测参与决策」。

### 5.21 M2：同 solve 内 P 的分布内反事实替换（翻转率与 ΔQ）

口径：`four_task seed3072`，官方 `evaluate.py --planner direct --seeds {0,1} --episodes 50`；主样本每任务 seed 0 的 **solve-0 行 n=50**（同种子配对，共 200 行），seed 1 仅作跨 solve 供体池与次要复现；`P` 替换发生在 s=1..4 的 actor `current` 槽（同 solve 批内 `[z_t;G]` 384 维 L2 + Hungarian 一一匹配，充分制，goal、动作历史、`a_0` 固定）；控制臂 `cf_cross`（seed1 供体）、`cf_noise`（同批残差方向 + 逐 step 等幅）、`pbar`、剂量 `P_α=P̄+α·r_k`（α∈{0,.25,.5,.75,1}）；`ΔQ_i = Q(cf) − Q(base)`，`Q=−cost`（官方 `JEPA.get_cost` 终点潜变量到 goal MSE）；翻转率 = 动作块 `sign(a_s)`（s=1..4）任一分量改变；独立复算 **188 项检查、0 失败**（rc=0）。[源：`<HOME>/work/intactzero-full-20261225/round9/M2/REPORT.md` §1–§2；`.../M2/readings.json`；`.../M2/verify.py`；`.../M2/verification.json`]

| 任务 | flip main / noise | ΔQ main 均值 | ΔQ noise 均值 | ΔQ main vs noise p | 剂量 ρ | 任务分支 |
|---|---:|---:|---:|---:|---:|---|
| tworoom | 0.94 / 0.94 | −225.2 | −226.9 | 1.0 | 1.00 | 不可判定（effect_at_noise_floor） |
| pusht | 0.98 / 0.98 | −148.6 | −130.1 | 0.188 | 0.40 | 不可判定（effect_at_noise_floor + dose_not_monotone） |
| reacher | 0.98 / 0.98 | −111.8 | −44.7 | 6.51e-5 | 1.00 | 通过（限定该任务） |
| cube | 1.00 / 1.00 | −281.3 | −118.0 | 7.24e-10 | 1.00 | 通过（限定该任务） |

- **整体判定：判死 / 不可判定（整体）**（四任务里 2 个通过、2 个触发判死项；分支 **不可判定（整体）**）。主终点翻转率四任务全部饱和（main 0.94–1.00，与匹配噪声臂 0.94–1.00 相同，精确 McNemar p=1，无分辨力）；ΔQ 仅 reacher/cube 显著超过匹配噪声底、残差剂量单调且 step0=0；tworoom 落噪声底（p=1.0）、pusht 噪声底且残差剂量不单调（ρ=0.40）。step0 阴性对照严格 0（maxabs 0.0、flip 0/50）；跨 solve 与主臂无显著差异；OOD 距离低/高两半均显著（不触发 ood_high_only）。[源：`.../M2/REPORT.md` §0、§3–§4、§7]
- **MDE 与稳定性**：n=50 下 MDE（α=.05 双侧，power=.80）ΔQ 主效应 36–69、ΔQ 主−噪声配对差 **42–66**、flip 配对差 0–0.11；**MDE 偏大且 seed-1 次要复现不稳定**（tworoom p 0.0012 vs seed0 1.0；cube p 0.245 vs seed0 7.24e-10）⇒ **未扩样**，先报待裁。[源：`.../M2/REPORT.md` §6]
- **边界（写死）**：即使 reacher/cube 子集通过，最小表述只能是「在固定 `z_t`、goal、动作历史与官方 Direct planner 口径下，动作选择对预测器输出 P 的分布内反事实替换敏感」；**不得说「预测参与决策」**；不得外推其它 checkpoint/种子/任务域；非显著 ≠ 等价。


---

## 6 讨论

### 6.1 结论能支持到哪一句

把全部证据按强度分三层，结论上限写在最后一层的第一句：

- **【已证实·第一层：通道承重】「predictor 输出通道在决策闭环中被消费（表征被消费／通道承重）」已获支持**：在 `four_task seed3072` checkpoint、train seed 3072、已测 eval seed 与冻结 n=50 配对协议下，把 predictor 输出替换为 `intent=goal−current` 后，TwoRoom（seed 0/1/42）、PushT（seed 0/42）、Reacher（seed 0）、Cube（seed 0）四任务的闭环成功率均显著退化（最小精确 p 为 Cube 的 1/65536、Reacher 的 897/1048576），且仓外真实计数显示 intact 每 solve 调用 predictor 5 次、bypass 0 次。**归因到通道承重，不归因到「预测」**：差值可能含注入向量的扰动幅度/分布错配（R9-0/R9-1/R9-4）。[源：`.../R2/REPORT.md`–`.../R8/REPORT.md`；`.../READINGS_ROUND9.json`]
- **【已证实·第二层：按动作头消费口径】动作头在 solve 内实际消费 `P_1..P_4`，且每步都携带当前状态与 persistence 之外的未来信息**：P9 源码+重建审计 `SharedActor.forward` 四槽 768 维，step 1–4 `current=P_1..P_4`，`P_5=u_5` 不是 actor 输入；P10 Task B **16/16** 格通过冻结双对照（中位 `d_future` 0.47–2.10，n=29–593 行/格），Task C **48/48** 格 `action_dependent`；第二训练种子 seed3073 复现 Task B **16/16**（G2）。P5B/P6 的 `u_5` 读数保留为较早口径，不能直接作为动作头消费内容证据。[源：`.../P9/REPORT.md` §1；`.../P10/REPORT.md` §2–§3；`.../G2/REPORT.md` §3 R1]
- **【已证实·第三层：任务依赖的闭环差与结构事实】**：推理期使用 vs 丢弃预测器的两臂闭环差是任务依赖的——pusht 43/50 vs 9/50（p=1.164e-10；seed3073 43/50 vs 8/50，p=5.82e-11）、cube 50/50 vs 34/50（p=3.052e-05；seed3073 50/50 vs 33/50，p=1.53e-5）、单任务 reacher 48/50 vs 42/50（+12pp，p=0.03125）显著；tworoom 50/50 vs 50/50（seed3073 50/50 vs 49/50，p=1.000）与 four_task reacher 43/50 vs 40/50（p=0.453125）未达显著，非等价未证（未做 TOST）。LeWM 侧 D 门通过（57.06 [54.53, 59.69] / 112.85 [108.90, 116.93]，噪声带 0.0，39/39），只说明 `get_cost` 对候选动作敏感。U1 正控通过（0.029963 vs 0.650237，115/115）只把 E4 的 `pred>pers` 定位到 Lite 权重/接口。[源：`.../E1/REPORT.md` §2；`.../G2/REPORT.md` §3 R3；`.../E2/REPORT.md` §2；`.../T3/T3D/CONCLUSION.txt`；`.../U1/POSCTRL_REPORT.md` §0]
- **【辅助已证实的限定事实】**：① 官方 `forward_calls` 诊断键两臂同为 10.0，与真实计数冲突，**不能当测量**；② 判据口径已钉死到源码行（TwoRoom 严格 `<16.0` 且绑原 goal；PushT `<20` 与 `<pi/9`；Reacher 逐分量 `<0.05`；Cube `<=0.04`）；③ bypass 臂 goal observation → goal embedding → intent → actor 仍在运行，**bypass 不是无目标信息臂**；④ 注入向量是 `intent` 而非 goal embedding，它与 predictor 输出几乎正交、存在可测的均值/尺度错配；⑤ R9-4 在 n=10 capture 上显示 predictor 输出因果上强依赖 `z_current`（跨 episode cos 中位 0.0233 / −0.0084 / −0.0612），换 goal 不变（cos=1.0）。[源：`.../R2/REPORT.md`；`.../R1/REPORT.md`；`.../R9_0/REPORT.md`；`.../R9_4/REPORT.md`]

**结论上限的那一句**（可直接引用）：

> 在单 checkpoint（four_task seed3072）/ 单训练种子（并有 seed3073 第二训练种子复现部分读数）/ eval seed 0 / n=50 配对协议下，动作头在 solve 内消费的 P_1..P_4 携带当前状态与 persistence 之外的未来信息（P10 Task B 16/16；seed3073 16/16），推理期使用预测器相对丢弃预测器在 pusht/cube 与单任务 reacher 上成功率显著更高（tworoom 与 four_task reacher 未达显著，非等价未证）；但现有 intact−bypass 差值不能归因于「预测」，能写的是「表征被消费／通道承重」；P10 Task D 15/16 无法分辨、M2 整体判死/不可判定、E4 门 FAIL ⇒ 不能写「预测参与决策」，也不能写泛化成立。

### 6.2 未获支持的是什么

- **「潜在空间预测参与决策」**：J2 只测到「替换预测器输出导致退化」，未做决策期闭环因果干预；P10 Task D 在 actor 字面基线下 **15/16** 格 `probe_cannot_resolve_P_dependence`、reacher j=3 `inconclusive`（ΔR²_P=+0.2420，条件增量 +0.0915 [−0.0403, +0.2005]），`probe_cannot_resolve` 不能读成「无依赖」，也不能声称 P 带来 ≥5pp 额外 R²；P9 简化基线 cube +0.0805 换成字面基线后缩到 +0.0012。**M2 整体判死/不可判定**（tworoom 落噪声底、pusht 噪声底且剂量不单调；仅 reacher/cube 子集通过；翻转率饱和无分辨力；MDE 42–66 偏大、跨 seed 不稳、未扩样），即使子集通过，最小表述只能是「动作选择对预测器输出的分布内反事实替换敏感」。**T3 面板 4/4 判 LeWM/CEM 口径下「预测参与」是同义反复/架构事实非实验命题**；C/E/闭环均未做。故不能升级为「预测参与决策」。[源：`.../P10/REPORT.md` §4–§5；`.../P9/REPORT.md` §3；`.../M2/REPORT.md` §0、§7；`.../T3/T3_PANEL_VERDICT.md` §2]
- **「predictor 是目标重编码」**：R9-1 的 goal R² 只在逐样本方向投影中位口径下对 TwoRoom/Reacher 达 .9393/.9837，聚合口径为 .5920/.7935、pooled 为 .4009/.7235；Reacher 上 `current` 与 goal 几乎同高；且 R9-4 换 goal 后输出完全不变；R9-5 判该回归读数为相关/共线性，不能读作 predictor 输入目标或输出重编码目标。[源：`.../R9_1/REPORT.md` §1.1–§1.3；`.../R9_4/REPORT.md` §3；`.../R9_5/REPORT.md` §0]
- **「J1 在 Direct 路径成立」**：官方 Direct `solve()` 不调 `model.get_cost`，`get_cost_calls` 等键硬编码 0.0，真实打分调用 0；J1 按设计只可能在 Guarded/CEM 等模式成立，本轮未测那些模式。[源：`<HOME>/work/intactzero-full-20261225/round8/PANEL_Q_J3_route_a.md`；`.../PREREGISTERED.json`]
- **「J3 表征可解码 + 动作头消融」**：本轮做了 P9/P10 的输入结构审计与 actor 字面基线回归（Task D 15/16 无法分辨）和 P5B 留出探针（14 格仅 Cube k=1 两格支持、其余 CI 跨 0），但没有完成 J3 要求的「可解码 + 动作头因果消融」；不能把 P10 Task B 的「携带未来信息」写成 J3 成立。[源：`.../PREREGISTERED.json`；`.../P10/REPORT.md` §4；`.../P5B/REPORT.md` §3–§4]
- **「等价」类断言**：R9-3 TOST 未通过（vs intact 90% CI 在 ±8pp 外；vs raw bypass 90% CI 超出 ±8pp）；E1/G2/E2 的 tworoom/reacher 未做 TOST；只能写「差异不显著」，不能写「等价」。[源：`.../R9_3/REPORT.md` §3；`.../E1/REPORT.md` §0；`.../G2/REPORT.md` §4]
- **「泛化」成立**：只有两个训练种子（3072/3073）、单个 eval seed 0、每任务 n=50；seed3074 未跑；tworoom 分支标签种子间不同（seed3072 outcomes_identical vs seed3073 no_significant_difference）；**不能写「已跨种子泛化」**。[源：`.../G2/REPORT.md` §0、§4]
- **「E4 是第四类型的结论 / 30.00% 是 checkpoint 能力 / E4 已修好」**：E4 保真度门 **FAIL**（30.00% vs 94.00%，−64.00pp，120/400）；adapter 带假设且三处未闭合（encoder 1728=3×576、predictor heads 拆分、Lite config）；自监督诊断 pred MSE 0.454 > persistence 0.183；archived RH=1 下两臂物理上不可能不同；U1 **未定位**（排除 8 类假设 + 30 余组装），正控只把问题指向 Lite 权重/接口，不代表 E4 已修好。[源：`.../E4/E4_REPORT.md` §0–§3；`.../E4/E4_RESULT.txt`；`.../U1/REPORT.md` §0；`.../U1/POSCTRL_REPORT.md` §0]
- **LeWM 侧任何读数不得表述为「预测参与决策」**：CEM 架构事实；D 门只证明 `get_cost` 对候选动作敏感；LeWM 结论不能升级 INTACT 消融，反之亦然；4 家面板是专家判断、同载荷不构成独立互证。[源：`.../T3/T3_PANEL_VERDICT.md` §2、§4；`.../T3/T3D/CONCLUSION.txt`]
- **不宣称**：复现 INTACT-Zero、解决 JEPA、真机零样本；本论文任何数字都不支持这三项。

### 6.3 R9-1 与 R9-4 的张力（R9-5 去共线验证判为相关解释）

- **R9-1 回归侧**：goal_emb 单独对 predictor 输出的逐样本方向投影 R² 中位为 TwoRoom `.9393`、Reacher `.9837`；去 batch 均值后 cos(pred, goal) 中位仍为 `.923 / .978`；R9-1 的偏 R² 显示 goal 与 current 都有独立增量（G|C 中位 .4345/.6905/.3228；C|G 中位 .7155/.6701/.5568），两者在 rollout 中高度共线。[源：`.../R9_1/REPORT.md` §1.1, §2]
- **R9-4 操纵侧**：固定真实目标、只替换喂给 predictor 的 goal（同跨 episode derangement 配对），predictor 输出与基线完全相同（cos 1.0、相对 L2 0），因为 `SharedJEPA` 中 goal embedding 不是 predictor 的直接输入；改变的是 actor 动作块（L2 中位 1.1123 / 0.8718 / 1.2681）；跨 episode 换 `z_current` 时输出 cos 中位 0.0233 / −0.0084 / −0.0612。[源：`.../R9_4/REPORT.md` §0, §2, §3]
- **R9-5 去共线验证（已做）**：按预注册 `branch_priority` 先查 B2、全过后记 B1，判定 **`R9_5_TENSION_RESOLVED_CORRELATION`**：R9-1 回归里 goal 单独 R² 偏高是**相关性的**，由与 `z_current` 的共线性承载（C1 复现锚点；C2 描述性读数显示 reacher 的 G 与 C 中位 cos .935、>0.9 占 53.3%，tworoom/cube 中位共线中等但分布宽尾 p90 .991/.982；C3 在 G 与 C 同时入模后 partial_G|C 仍在中位 .434/.691/.323，即给定 C 后 G 仍有残余解释量，因此「高 R² 完全由共线性承载」应理解为**回归读数不可作因果解读**，而非「partial_G|C 为零」）；由 R9-4 操纵建立的因果依赖在 `z_current`、不在 goal（C4 goal 非 predictor 直接输入 + goal 交换恒等读数；C5 跨局换 `z_current` 输出 cos 中位 0.023/−0.008/−0.061）。R9-5 是 n=10 capture 的零 rollout 方向性读数，不作否决依据；不能把它读成「predictor 已证实在预测 `z_{t+k}`」或「参与决策」。[源：`.../R9_5/REPORT.md` §0、VERDICT 段；`.../R9_5/R9_5_readings.json`]
- **口径说明**：上一版论文 §5.3 写「本轮未做去共线验证」，与摘要/§8 已引用 R9-5（`R9_5_TENSION_RESOLVED_CORRELATION`）及上一版 §7.2 第 7 条冲突；以 R9-5 报告事实为准，本版已统一改正。张力按预注册 B1 判为相关解释，不是「用回归覆盖操纵」：R9-1 回归读数仍是回归读数（不作因果），R9-4 操纵是因果读数（依赖 `z_current`）；两者方向一致、不调和成更强结论。[源：`.../R9_5/REPORT.md` §0–§5]

---

### 6.4 论证进度：到哪几步、还有多少没论证

把本轮的论证链拆成连续的步骤，可以直接读出「走到哪」：

1. **判据与预注册**：J1/J2/J3 冻结，本轮走 J2；P9/P10/E1/G2/E2/E4/T3D/M2 各有冻结判据（已做）。
2. **测量仪器**：成功判据钉到源码行（含 Cube `<=` 更正）+ 仓外真实计数器（含 n=2 正负控）；U1 正控显示 probe 口径在官方 ViT 上可产出 pred<<pers 读数（已做）。
3. **同种子配对消融**：四任务、四个 eval seed 组合、n=50、精确 McNemar（已做）。
4. **独立复算**：R1 recompute + R2–R8 / R9-2 / R9-3 / R9-4 / V1b 的 verify.py；P9 1140/0、P10 1293/0、P6 764/0、E1 185/0、G2 355/0、E2 87/0、M2 188/0、T3D 39/39（已做）。
5. **归因边界**：R9-0 step0 白送/目标通路/错配，R9-1 方差分解与出界，R9-2 对照臂，R9-3 surrogate，R9-4 输入端操纵（已做，限定证据）。
6. **J3 表征探针与动作头消融**：**部分做**。P9 查实 actor 输入结构与 `P_1..P_4` 消费；P10 Task D 按 actor 字面基线重测，**15/16 格 `probe_cannot_resolve_P_dependence`、reacher j=3 `inconclusive`**；动作头**因果消融**（在闭环里替换/干预真实策略）仍未做。
7. **`z_{t+k}` 真值检验**：**已做前向层**。P5B 用真实 rollout 比对 `u_5`（主表 6/8、n≥7 18/18、整体 partial）；P10 按动作头消费口径重测 `P_1..P_4`（Task B 16/16）；seed3073 复现 16/16；但这仍不是决策期闭环因果检验。
8. **goal 与 `z_current` 去共线验证**：**已做**。R9-5 判 `R9_5_TENSION_RESOLVED_CORRELATION`（回归读数不可作因果解读；因果依赖在 `z_current`）；n=10 方向性。
9. **跨 train seed / 跨 checkpoint 复验**：**部分做**。seed3073 复现 P10 Task B 16/16、P6 Task A 32/32、E1 R3（pusht/cube 显著、tworoom/reacher 不显著）；单任务 reacher（E2）为第三类型（48/50 vs 42/50）；seed3074 未跑；跨 checkpoint 未做。
10. **非 Direct 模式（Guarded / Actor-disabled CEM）**：**部分做**。LeWM 侧 T3 面板 + T3D D 门通过（只到架构事实与 `get_cost` 对候选动作敏感）；INTACT 的 Guarded/CEM 未测；LeWM 的 C/E 与闭环成功率未做。
11. **真机零样本与路线层判断**：本机做不了。

前五步落地，第 6–10 步部分落地（关键缺口是 J3 动作头因果消融、P10 Task D 分辨力、M2 未扩样、U1 未定位、LeWM C/E），第 11 步不在本机能力范围。也就是说：本轮把「J2 这一格」测到了可复算、可归因边界清楚的程度，并把「动作头实际消费的 P_1..P_4 携带未来信息」按消费口径重测通过；但仍未走到「预测参与决策」这一层。


---

## 7 局限

1. **单 checkpoint 主导；训练种子仅两个**：主结果限于 `four_task seed3072`；第二训练种子 seed3073 已部分复现（G2：R1 16/16、R2 32/32、R3 两任务显著），但只有两个训练种子、seed3074 未跑；round10 R6 的 seed0/seed42 目录不存在属「缺资产，未验证」 [源：`<HOME>/work/intactzero-full-20261225/round9/G2/REPORT.md` §0；`<WORK>/R6/REPORT.md`]。
2. **评测种子覆盖不均**：TwoRoom 3 个、PushT 2 个、Reacher 1 个、Cube 1 个 eval seed；其余 seed、其他 checkpoint 未测。
3. **样本量 n=50 / 前向 n=10**：每个配对 n=50；R9-0/R9-1/R9-4 的诊断基于 n=10 capture（N=55/60/50 向量，Cube intact 仅 1 个 solve），只作方向判断、无跨 seed/checkpoint 统计推断。
4. **`z_{t+k}` 真值（已由 P5B 更新）**：P5B 已用真实 rollout 构造前向真值并完成距离比对（见 §5.9）；仍缺的是决策期闭环干预/消融、跨 seed / 跨 checkpoint 复验，以及任务变量探针的更大留出样本。
5. **TwoRoom 无逐步 trace**：R2/R4 的 tworoom sidecar 无 per-step criterion trace，episode 长度/终止 step 无法测；step0 白送用 h5 start proprio 近似；动作统计只用 solve0 的 25 步前缀。
6. **口径依赖**：R² 用逐样本方向投影（N<dim），聚合/pooled 口径结论不同；Mahalanobis 依赖 λ 收缩、PCA 残差依赖 k；R9-4 的 n=10 结果不能外推；R9-2 p 值为 10 组固定比较的原始 p，未做多重比较校正；TOST 在 n=50 下功效有限。
7. **Cube 天花板与判据等号**：intact 50/50、两臂 step 0 已有 19/50 满足判据，c=0 构造必然；判据源码为 `<= 0.04`，卡面原「严格不等式」与源码不符。
8. **L2 口径**：动作块 L2 是归一化 solver 输出块的 L2，不是 raw 物理动作 L2；跨 arm 共同块集合受提前终止影响。
9. **协议偏离**：R5/R6/R7/R8 有 checkpoint 路径缺失、环境版本/后端改动、仅观测补丁、partial scp 残留等偏离；R9-2 校准只匹配前 13 主成分；R9-3 v1 被 v2 取代（v1 产物保留）；这些都在各 `REPORT.md` 原样记录，未抹平。
10. **结论外推限制**：四任务同向读数只覆盖 Direct 部署模式；Guarded / Actor-disabled CEM 模式未测；代表性/跨分布/真机迁移未做。
11. **单 eval seed 0 / n=50**：E1/G2/E2 全部闭环对照只在 eval seed 0、每任务 n=50、同种子配对下完成；未做 TOST，非显著不能写成等价；E2 的 +12pp 恰在 p=0.03125 过线。
12. **P10 高 j 样本小且复用 P6 capture**：P10 样本池为 P6 全量捕获（四任务 364/65/69/1094 行，无新 rollout）；高 j 格 n 较小（cube j4 n=312、reacher j4 n=29、tworoom j4 n=42），且 `P_5` 不进 actor 输入（不参与任何 j）；P9/P10 探针留出功效有限（pusht/reacher 留出 11–16 行/8–15 组）。
13. **P5B k=5 小样本**：TwoRoom k=5 n=3、Cube k=5 n=1（提前成功导致未来窗口不足），整体严格分支 partial；P5B 的 `P` 是 `u_5`，不是动作头消费内容。
14. **E2 两个差异混杂**：单任务 vs four_task 同时含「任务集/数据量不同」与「action encoder/action head 宽度 10 vs 25」两个差异（参数 8,969,540 vs 8,998,910，差 −29,370），不做因果归因。
15. **E4 adapter 带假设、三处未闭合**：encoder `1728=3×576` 组装、predictor heads 拆分、Lite config 未闭合；action_stats 仅部分闭合；自监督诊断 pred MSE 0.454 > persistence 0.183；archived RH=1 下两臂物理上不可能不同；U1 已排除 8 类假设 + 30 余组装但**未定位**，正控只把问题指向 Lite 权重/接口，不等于已修。
16. **LeWM 侧 C/E 与闭环未做**：T3D D 门只到 `get_cost` 对候选动作敏感；C（局部排序保真度 + oracle 上界 + 预算扫描）、E（goal 条件性）、闭环成功率均未做；面板 4 家同载荷不构成独立互证。
17. **仅 Direct 部署模式**：INTACT 的 Guarded / Actor-disabled CEM 未测；LeWM 是 CEM 路线，结论不能与 INTACT 消融互升。
18. **V2/V3 样本仅每任务 2 局**：30 局/990 帧中 cube 标准两局 step 0 即终止（1 帧），cube_alt 仅展示；探针为留出岭回归、标注 R²/中位绝对误差；只作可视化复核，不是新统计证据。
19. **M2 的 MDE 与稳定性**：n=50 下 ΔQ 主−噪声配对差 MDE 42–66、flip 0–0.11；seed-1 次要复现不稳定（tworoom 0.0012 vs seed0 1.0；cube 0.245 vs seed0 7.24e-10）；翻转率主终点饱和无分辨力；**未扩样**，等裁定。
20. **U1 仅 tworoom 单任务 adapter 诊断**：115 clips、单 checkpoint、单训练种子；不得把 0.48 或已排除项读成该 checkpoint 能力差的定论。

---

## 8 距离「JEPA 理论指导工程化应用」的差距清单

本节的判据是「要能让 JEPA 理论去指导工程化应用，还缺什么」。按证据状态分三类：**已做**（本轮已完成并有实物/复算）、**未做**（本机可做但本轮未做）、**做不了**（本机条件或题目性质决定，不能由本轮回答）。

### 8.1 已做（10 条）

1. **判据先冻结**：J1/J2/J3 写进预注册，本轮只走 J2，否决线与禁止宣称写明；各卡预注册跑前写死、未改判据。[源：`.../PREREGISTERED.json`]
2. **成功判据钉到源码行**：四任务判据（TwoRoom 严格 `<16.0`、PushT `<20`/`<pi/9`、Reacher `<0.05`、Cube `<=0.04`）与官方判分绑哪个 goal 钉死并独立复算（300/300 一致）。[源：`.../R1/REPORT.md`]
3. **真实计数器与量具正负控**：仓外 forward pre-hook 实测 intact 5 次/solve、bypass 0 次；官方 `forward_calls` 硬编码坑揭出并降为诊断。[源：`.../R2/REPORT.md` §2]
4. **四任务 J2 配对消融**：TwoRoom 3 个 eval seed、PushT 2 个、Reacher 1 个、Cube 1 个，n=50 同种子配对、精确 McNemar 全部显著；并附动作块 L2 与 first_div_step=1。[源：`.../READINGS_ROUND9.json`]
5. **独立复算链**：R1 recompute、R2–R8 `verify.py`、R9-2（140 checks）、R9-3（87）、R9-4（34）、V1b（47）全部 rc=0、0 failed。[源：各卡 `verification.json`]
6. **归因边界的五项诊断/对照**：step0 白送与保留率、目标通路审计、方差分解/中心化余弦/出界、入口无归一化、5 次调用语义、PushT 失败模式；R9-2 四臂+随机地板；R9-3 surrogate；R9-4 输入端操纵。据此把「差值不能归因于预测」写成边界。[源：`.../R9_0/REPORT.md`–`.../R9_4/REPORT.md`]
7. **可复核的可视化证据**：16 局 494 帧渲染素材与 224.636 s、1280×720 的六段论证进度视频，47 项校验通过。[源：`.../V1/V1a_REPORT.md`、`V1b_REPORT.md`]
8. **按动作头消费口径重测**：P9 动作头输入结构审计 + P10 Task B 16/16 / Task C 48/48 / Task D 15/16 无法分辨（1293/0）；P6 `u_5` 动作依赖与反事实方向（4/4、10/2、764/0）。[源：`.../P9/REPORT.md`、`.../P10/REPORT.md`、`.../P6/REPORT.md`]
9. **跨种子与类型扩展（部分）**：G2 seed3073 复现（16/16、32/32、R3 两任务显著）；E2 单任务 reacher 48/50 vs 42/50（p=0.03125）；E3/E4 Lite 前置门（门 FAIL）+ U1 未定位 + 官方 ViT 正控通过（115/115）。[源：`.../G2/REPORT.md`；`.../E2/REPORT.md`；`.../E4/E4_REPORT.md`；`.../U1/REPORT.md`；`.../U1/POSCTRL_REPORT.md`]
10. **LeWM 路线面板与 D 门 / 反事实替换与可视化**：T3 4 家面板（4/4 架构事实）+ T3D D 门通过（39/39）；M2 同 solve 反事实替换（整体判死/不可判定，188/0）；V2 30 局 990 帧 + V3 自包含 34/34。[源：`.../T3/T3_PANEL_VERDICT.md`；`.../T3/T3D/CONCLUSION.txt`；`.../M2/REPORT.md`；`.../V2/REPORT.md`；`.../V3/REPORT.md`]

### 8.2 未做（10 条，本机可做）

1. **J3 探针＋动作头因果消融**：冻结编码器接线性/非线性探针解码任务相关变量（位置/目标/方块状态），再在闭环里对动作头做因果消融；本轮只做了 P9/P10 的输入结构审计与 actor 字面基线回归（Task D 15/16 无法分辨）+ P5B 留出探针（14 格仅 2 格支持），**动作头因果消融仍未做**。
2. **跨训练种子（seed3074 与更多种子）**：seed3073 已部分复现（G2）；seed3074 未跑；round10 R6 的 seed0/seed42 目录不存在，需新卡补资产（下载须批准）。
3. **跨 checkpoint**：同任务不同训练阶段/不同 checkpoint 的复验（判据与配对协议已有，缺资产与时间）。
4. **reacher / cube 扩 eval seed**：各仅 1 个 eval seed，需补 seed 1/42 的 n=50 配对。
5. **`z_{t+k}` 决策期闭环检验**（前向层已由 P5B 的 `u_5` 与 P10 的 `P_1..P_4` 消费口径完成；见 §5.9/§5.12）：仍缺决策期闭环干预/反事实「真未来 vs 预测」操纵，不能把前向距离读数当因果。
6. **R9-2 / R9-3 扩任务**：对照臂与 surrogate 目前只在 Reacher eval seed 0；TwoRoom / PushT / Cube 上的校准、噪声匹配、swap、surrogate 未做。
7. **非 Direct 部署模式**：Guarded local verification、Actor-disabled CEM 的 J1/J2（真实打分调用与消融）；以及更大 n / 多重比较校正 / 与随机地板的等价检验扩展。
8. **M2 扩样与否待裁**：当前 n=50、MDE（ΔQ 主−噪声）42–66、seed-1 次要不稳；若要扩样上限 300–400 对，需另立卡；翻转率主终点需重新设计（候选池/阈值型）。
9. **U1/E4 定位**：需要官方 INTACT-Lite 模型类/config/加载器或 archived 评测脚本；否则 encoder `1728=3×576` 组装与 z 空间/head 语义无法闭合；U1 已给出后续可做清单（含官方 ViT 正控已完成）。
10. **LeWM C/E 与闭环**：局部排序保真度（成对一致率/top-k regret）＋oracle 上界＋预算扫描、goal 条件性、闭环成功率均未做。

### 8.3 做不了（4 条，本机/本轮不可回答）

1. **真机零样本**：本机没有机械臂/真实环境，任何「真机零样本」声称都无实测依据。
2. **无法复现 INTACT-Zero 官方演示**：官方零样本演示是否使用 JEPA 仍无一手材料/代码可核，本轮只能复现公开的 SADL 官方线，不等于复现 INTACT-Zero。
3. **由 Lean 定理推出工程保证**：现有形式化只覆盖论文 arXiv:2610.07540 的 T1/T2 线性条件式（A2/A3 仍带假设、κ 未实例化），不是 JEPA 架构或工程性能定理；路线层「JEPA 起决定性作用」只能由外部实证判定。[源：`<HOME>/llm-wiki-vault/wiki/cognition-20261222-jepa-route-vs-theorem-boundary.md`]
4. **跨模态/跨分布通用性**：从四任务 Direct checkpoint 外推到其他视觉/语言/具身任务，本轮既没有该数据，也没有相应预注册判据。

---

## 9 结论

本轮（含 2026-12-28 补全版）在 SADL/INTACT 官方线的单 checkpoint（four_task seed3072）、单 train seed（3072）上，完成四任务 predictor-bypass 同种子配对消融、五项零 rollout 诊断，并按动作头消费口径重测 P_1..P_4；另有第二训练种子 seed3073 的部分复现、单任务 reacher 对照、LeWM 侧 D 门、M2 反事实替换与 U1 定位/正控。可以站的结论只有一层一层划界：

- **已证实**：① predictor 输出通道被决策闭环消费——替换它后四任务显著退化（TwoRoom 三个 eval seed、PushT 两个 eval seed、Reacher、Cube 均为精确 McNemar p<0.05），且仓外真实计数 intact 5 次/solve、bypass 0 次；**归因到通道承重，不归因到预测**。② 动作头在 solve 内实际消费 `P_1..P_4`（P9：`P_5=u_5` 不是 actor 输入）；P10 Task B 16/16、Task C 48/48；seed3073 复现 Task B 16/16。③ 推理期使用 vs 丢弃预测器的闭环差任务依赖：pusht/cube/单任务 reacher 显著更高，tworoom/four_task reacher 未达显著（非等价未证）。④ P5B 的 `u_5` 前向读数（主表 6/8、n≥7 的 18/18、整体 partial）保留，但已标为较早口径。⑤ LeWM 侧 T3 面板 4/4 判 CEM 下为架构事实非实验命题，T3D D 门通过（57.06/112.85，39/39），只说明 `get_cost` 对候选动作敏感。⑥ U1 正控通过（0.029963 vs 0.650237，115/115），把 E4 的 `pred>pers` 指向 Lite 权重/接口。
- **未获支持**：不能把「表征被消费」或「P_1..P_4 携带未来信息」升级为「潜在空间预测参与决策」；P10 Task D 15/16 无法分辨、reacher j=3 inconclusive；M2 整体判死/不可判定（tworoom/pusht 触发判死项，reacher/cube 仅限定子集通过，翻转率饱和，MDE 偏大、跨 seed 不稳、未扩样）；E4 保真度门 FAIL（30.00% vs 94.00%，−64.00pp），带假设 adapter 三处未闭合，不能当 checkpoint 能力或第四类型两臂结果；U1 **未定位**（排除 8 类假设 + 30 余组装）；「predictor 是目标重编码」不获支持；J1（Direct）不成立，J3 未做；不宣称泛化成立（仅两个训练种子、单 eval seed、n=50）；不宣称复现 INTACT-Zero、解决 JEPA、真机零样本；非显著 ≠ 等价。
- **未决**：决策期预测是否被因果消费（P10 Task D 分辨力、M2 是否扩样、闭环干预未做）；U1 定位（官方 Lite 定义缺失）；跨 checkpoint 与 seed3074 复验；探针功效；差值中预测内容 vs 扰动幅度的份额；R9-1/R9-4 张力已由 R9-5 判为相关解释（`R9_5_TENSION_RESOLVED_CORRELATION`），但为 n=10 方向性读数。

距离「JEPA 理论指导工程化应用」，本轮跨过的是「判据—真实计数—配对消融—归因边界—按消费口径重测」这几步；尚缺 J3 动作头因果消融、P10 Task D 分辨力、M2 扩样、U1 定位、LeWM 的 C/E 与闭环、跨 checkpoint 复验、非 Direct 模式的判据验证。这些已列入 §8；本论文是阶段性报告，不是对 JEPA 的终局判断。

---

## 10 声明

### 10.1 Competing interests（利益冲突）

**Competing interests（利益冲突）**：作者声明不存在竞争性利益冲突。本研究未接受 SADL/INTACT 官方作者及其所属机构、模型/数据/基准提供方的资助、赞助、顾问费或其他财务与非财务支持；研究设计、数据解释、结论裁决与稿件撰写均由作者负责。本文 T3 路线判断所用四家 LLM 服务为公开 API，供应方不参与研究设计、判据制定、结论裁决或写作。

### 10.2 Funding（资助）

**Funding（资助）**：未获特定资助（no specific grant）。本工作使用研究者自有的本机与 GPU 工作站算力及自费 API 调用。

### 10.3 Data availability（数据可得性）

- **官方模型与数据仓库**：Hugging Face `DavidSunok/SADL`（https://huggingface.co/DavidSunok/SADL ），revision `d44b6a05eeebe8e6c3440f038cb549b058c8c156`（lastModified 2026-11-21T12:42:25Z，仓库 tree 共 209 个文件条目）。仓库发布 52 个权重文件（48 个 SharedJEPA 任务目录的 `weights_epoch_1.pt` 与 4 个 INTACT-Lite 的 `multitask_bundle_epoch_1.pt`），去重后 34 个唯一 SHA-256；官方指纹清单为根目录 `CHECKPOINTS_SHA256.txt` 与 `JEPA-Training/SHA256SUMS`。
- **本轮实际使用的权重（SHA-256，HF 同 revision）**：
  - INTACT `four_task` seed3072：`f380f5493d0ec06f75c6c74f95e02c21ee93ca6d2ff2cc8df28d015ee0b3f2d8`（36,091,315 B）
  - INTACT `four_task` seed3073：`348868b4f3da9f88cb31661920be3ec082a9890c1964cf4cc643561f26423673`（36,091,315 B）
  - INTACT `single_task` seed3072 reacher：`a4371262ccbcb3e8e7031924cda092d9a4a4f77260e4c8a95524447c40a05493`（35,973,811 B）
  - LeWM `four_task` seed3072：`21d9be7b4ed00233d953525e0d751988322d31f68be986e4bd6d5dbfcfb88f53`（36,091,315 B）
  - INTACT-Lite bundle `JEPA-Training/J/multitask_bundle_epoch_1.pt`：`961c054258e1524ebb7244bc33dc66ce56d6439d4bc9d6ba7e3a1cc414fbf615`（29,225,440 B）
- **数据集（HDF5，同仓库 `datasets/`）**：`cube_single_expert.h5` 101,942,558,720 B、`pusht_expert_train.h5` 46,300,921,856 B、`reacher.h5` 98,905,882,624 B、`tworoom.h5` 12,775,849,984 B，合计 **259,925,213,184 B（242.07 GiB）**。获取方式按官方 README：`hf download DavidSunok/SADL datasets/<文件名>.h5 --local-dir hf`（或整目录 `hf download DavidSunok/SADL --include "datasets/*.h5" --revision d44b6a05eeebe8e6c3440f038cb549b058c8c156 --local-dir hf`）。本轮 S1_SEEDS 盘点未下载 H5（仅记录字节数）；R5/R7/R8 使用的任务数据经 HF 镜像 `hf-mirror.com` 获取，解压后字节数及压缩包 SHA-256 已逐项记录（见 §4.1）。
- **许可**：模型/代码仓库为 MIT（根目录 `LICENSE`，1,096 B，git blob `c4d1dd24904afa49ed5c8e33e09c381e0f7e8bc7`；HF 模型卡 `license: mit`）。数据集源自 LeWorldModel benchmark，MIT；上游版权与许可声明见仓库 `datasets/LeWM-MIT-LICENSE.txt`（1,067 B）。
- **本轮读数与 sidecar 打包说明**：每次评测的逐局结果以官方 sidecar（`result_seed*/evaluation.txt.json`）、`trace.json`、`run_status.json` 与 `evaluate.rc` 原样保留在 round9 各卡目录（树内 `*.txt.json` sidecar 共 88 个），未改写、未裁剪。打包方式：随匿名复现包按 `round9/<卡>/...` 目录结构原样打包为 tar 并附 SHA-256；截至本版匿名包尚未生成，**tar SHA-256 未提供**。全部聚合读数见 round9 `READINGS_ROUND9.json`、`VERIFY_ROUND9.json` 及各卡 `verification.json`。
- **本机报告与读数件（非外部文献，不入参考文献表）**：round9 各卡报告（`R1`…`R9_4`、`P5B`、`P6`、`P9`、`P10`、`E1`、`G2`、`E2`、`E3`、`E4`、`U1`、`S1_SEEDS`、`T3`、`T3/T3D`、`V1`、`V2`、`V3`、`M2` 的 `REPORT.md`）、写实件 `WRITEUP_20261228/WRITEUP.md`、总读数 `READINGS_ROUND9.json` 与 `VERIFY_ROUND9.json`；逐项入口见 §11.1。它们属本项目内部证据件，仅在本节与 §11.1 登记，不作为学术文献引用。

### 10.4 Code availability（代码可得性）

- **对结论关键的自定义代码**：各分析卡均提供独立复算脚本（各卡目录下的 `verify*.py`，逐卡清单见 §11.1），直接从 sidecar / trace / 结果文件与哈希重算，不读 `REPORT.md`；另有总校验 `verify_round9.py`、论文数字核对 `PAPER/verify_paper_20261228.py`（SHA-256 `12b3487b705b50f95630d0cc51bfa214d01186259e874cc751972ad76034e55a`）与 `PAPER/recompute_paper_20261228.py`（SHA-256 `7d361440d362a93e76d00da08633a63c7f227378f3615991f8035856fe1fd89e`），以及 `S1_SEEDS/verify_pool.py`（1837 项检查、0 失败）、`T3/T3D/recompute/recompute_independent.py`、`U1/recompute_u1.py`。复算命令清单见 §11.2。
- **单入口脚本（已落盘）**：`round9/reproduce_all.sh`（10,106 B，SHA-256 `001dc1d3f00e30a34b92e8c1356c910f14d3242f0babc31c0096beec73de7657`），配套 `round9/README_REPRO.md`（SHA-256 `f037d49ae970ea677dbd5d3a75b29d7e377582bec08b2a3f2d6c0de8076c8104`）与运行记录 `PAPER_RULES/patches/P0-4_run/summary.tsv`；用法、结果索引与限制见 §11.4。**已测范围**：本轮 `bash reproduce_all.sh --smoke` 实测 rc=0，仅覆盖 `R1_recompute` 与 `R2_verify` 两步（均 PASS）；完整链其余步骤（R4–R8、R9_2–R9_4、V1、P6/P9/P10/E1/G2/E2/M2、P5B/P5C/P7/P8/P11、U1、T3D、PAPER 核对、verify_round9）**未在 smoke 中覆盖**，不得读作「全量已复现」。
- **代码快照与匿名包**：截至本版 `round9_code.tar.gz` 与匿名包 tar 均尚未生成，SHA-256 未提供。
- **限制**：脚本内含绝对路径（`<HOME>/work/intactzero-full-20261225/round9/`（绝对路径前缀）及 <HOST> 侧的 `<WINHOME>\...`），迁址需统一改写路径前缀；运行环境为 Python 3.10（`/usr/bin/python3.10`）；部分卡的原始数据采集（R2/R4–R8 重跑、P6/P9/P10、T3D、U1、E4）依赖 <HOST> 工作站与官方 SADL 仓库工作副本（GPU 前向），本机仅做读数校验与独立重算。本轮新增脚本的许可尚未声明（未指定）。

### 10.5 第三方资产、许可与官方引用（Licenses and official citations）

- **官方论文（SADL/INTACT 线）**：见参考文献 [1]（Sun 等, 2026, arXiv:2611.21596v2）。
- **官方代码**：`zju3dv/SADL`，commit `193a50621ddfc47a5a5f07c5a93c700b2b22fefc`（https://github.com/zju3dv/SADL ）；许可 MIT（`LICENSE`，© 2026 Junhan Sun, Hao Zhao, and Guofeng Zhang）；`src/model` 部分派生自 LeWM，见 `third_party/LeWM-MIT-LICENSE.txt`（MIT，© 2026 Lucas Maes）及 `NOTICE.md`。
- **官方权重与数据**：`DavidSunok/SADL` revision `d44b6a05eeebe8e6c3440f038cb549b058c8c156`（https://huggingface.co/DavidSunok/SADL ），许可 MIT（`LICENSE`）；四任务数据集派生自 LeWM 基准（PushT / Cube / Reacher / TwoRoom，MIT），见 `datasets/LeWM-MIT-LICENSE.txt`。
- **相关 JEPA 论文**：见参考文献 [2]（Toso 等, 2026, arXiv:2610.07540v1）。

### 10.6 AI/LLM 使用披露（AI/LLM usage disclosure）

按 NeurIPS Paper Checklist 第 16 项（"Does the paper describe the usage of LLMs if it is an important, original, or non-standard component of the core methods in this research?"）：**否**——LLM 不是本文核心方法中重要、原创或非标准的组件；模型训练、生成、规划与评测全部由官方 SADL/INTACT 代码与本项目脚本执行，LLM 不参与被测模型或评测闭环。为透明起见，如实披露以下用途：

1. **专家判断（T3/T3D 路线裁决，仅作意见、非验证）**：2026-12-28 将同一份协议载荷 `PANEL_Q_T3_protocol.md`（4,485 B，SHA-256 `c5b0a37528cfbb2dcf087636648bcb3ac7734c317cda441103baf4ae21909b72`）**三轮原样重送**（未改题）给不同厂商的 LLM。有效响应 4 家：`zai-glm-5.4`（智谱）、`qwen4-max`（阿里）、`deepseek-v4-flash`（DeepSeek）、`kimi-k3.1-pro`（月之暗面，经 OpenRouter 通道）；另有 3 家请求缺席（`gpt-6.3-astra`、`gemini-4-neon` 配额 429；`claude-fable-5.2` 端点 400），记缺席、不记反对。载荷与提示词要点：设定角色为"求解 + 裁决"而非评审、允许答"不值得做/无解"、全文 ≤900 字；给出 7 条已核实源码事实（LeWM 与 INTACT 同 keyset、`intent_actor.*` 在 `objective=lewm` 时损失权重为 0、官方评测为 CEM 等）、5 个候选方向（A–E）与 6 个问题（Q1–Q6），并附 4 条纪律（不得宣称复现 INTACT-Zero / 解决 JEPA / 真机零样本；不得把"表征被消费"升级为"预测参与决策"；不得把回归读数当因果；结论须给可核判据）。四家读的是同一载荷，只证明"对同一输入的相同解读"，不构成独立互证；正文中一律标注为**专家判断，非验证**。
2. **写作与复算辅助**：论文的写作、编辑与复算脚本编制使用 LLM 代理（Hermes Agent）辅助，运行环境记录的模型包括 MiniMax 系与 DeepSeek 系（本声明由 `deepseek-flash` 生成并经 `verify_declarations.py` 独立复核）。所有数字、引文与声称均由作者对照源件核对，LLM 生成内容不冒充人类作者的独立结论，也不作为学术文献来源被引用。
3. **人类采纳方式**：模型输出不具备作者身份、判据权或裁决权。是否采纳由作者逐条裁决，记录于 `T3_PANEL_VERDICT.md` §3——**采纳**：A（经典两臂）砍、B 降为负对照、D（动作依赖性）先做、C 改为主终点（CEM 实际候选分布内的局部排序保真度，须与 oracle 上界、预算扫描同报）、E 作 goal 条件性辅助、路线 (c)（按现边界写实）立即可做、(b)（自训练）砍；**部分采纳**：保真度门取"最省可判版"（G0），因 PushT/Reacher 官方种子间 SD 过大；**不采纳**：把 E 设为硬门（单家意见，且与 goal 编码退化这一替代解释不可区分）。作者对全文的准确性、完整性与结论口径负责。

---

## 参考文献

按正文首次出现顺序编号 [1]–[37]；预印本标 `arXiv (preprint)`。

| 序号 | 作者 | 题名 | 年份 | Venue | 链接 |
|---|---|---|---|---|---|
| [1] | Sun, J.; Feng, Y.; Liu, M.; et al. | SADL: On the Demand-Supply Geometry of Representation Collapse | 2026 | arXiv:2611.21596 (preprint) | https://arxiv.org/abs/2611.21596 |
| [2] | Toso, L.F.; LeCun, Y.; Anderson, J.; et al. | Preserving Unstable Modes Through Inverse Dynamics in JEPA World Models | 2026 | arXiv:2610.07540 (preprint) | https://arxiv.org/abs/2610.07540 |
| [3] | Yang, F.; Su, Y.; You, Y.; et al. | Roll-JEPA: Compressing the World Without Losing Control | 2026 | arXiv:2612.37438 (preprint) | https://arxiv.org/abs/2612.37438 |
| [4] | Das, A.; Lee, J.; Kaski, S. | Designing JEPAs for Control: Spectral Geometry and Controllable Affine Dynamics | 2026 | arXiv:2612.31136 (preprint) | https://arxiv.org/abs/2612.31136 |
| [5] | Wang, Y.; Zhang, Y.; Du, D.; et al. | DR-JEPA: Dead Reckoning with JEPA World Models for Long-Horizon Manipulation under Unreliable Vision | 2026 | arXiv:2612.35193 (preprint) | https://arxiv.org/abs/2612.35193 |
| [6] | Balestriero, R.; LeCun, Y. | LeJEPA: Provable and Scalable Self-Supervised Learning Without the Heuristics | 2025 | arXiv:2511.08544 (preprint) | https://arxiv.org/abs/2511.08544 |
| [7] | Assran, M.; Bardes, A.; Fan, D.; et al. | V-JEPA 2: Self-Supervised Video Models Enable Understanding, Prediction and Planning | 2025 | arXiv:2506.09985 (preprint) | https://arxiv.org/abs/2506.09985 |
| [8] | Zhang, Y.; Zhao, J.; Fan, C.; et al. | V-JEPA Policy: Building Effective World-Action Models on Predictive Visual Latents | 2026 | arXiv:2609.37250 (preprint) | https://arxiv.org/abs/2609.37250 |
| [9] | Rozza, A.; Mambelli, D.; Taresch, J.; et al. | Closer is not always better: evaluating latent predictions for video world models | 2026 | arXiv:2612.35131 (preprint) | https://arxiv.org/abs/2612.35131 |
| [10] | Fan, Y.; Qiu, C.; Dong, R.; et al. | Do Embeddings Know the Physical States? A Benchmark for Representations of Environmental Ecosystems | 2026 | arXiv:2612.40380 (preprint) | https://arxiv.org/abs/2612.40380 |
| [11] | Das, V.; Khetan, V. | Topology Governs Steerability: Geometry and Causal Control of Physical Variables in V-JEPA 2 | 2026 | arXiv:2612.18975 (preprint) | https://arxiv.org/abs/2612.18975 |
| [12] | Lai, X.; Ding, Z.; Chen, W.; et al. | State-Readout Decoupling for Latent World Models | 2026 | arXiv:2612.36436 (preprint) | https://arxiv.org/abs/2612.36436 |
| [13] | Karmann, M.; Li, S.; Internò, C.; et al. | MotionJEPA: Preventing Temporal Feature Collapse by Capturing Visual Changes in Latent Space | 2026 | arXiv:2609.23881 (preprint) | https://arxiv.org/abs/2609.23881 |
| [14] | Modgil, M. | Readable Is Not Steerable: Pre-Registered Tests of Physical Structure in Learned Fluid Representations | 2026 | arXiv:2611.05577 (preprint) | https://arxiv.org/abs/2611.05577 |
| [15] | Kappiyath, A.; Zhu, X.; Yin, L. | Mitigating Feature Suppression in JEPA through Temporal Discrimination and Difficulty Prediction | 2026 | arXiv:2612.16728 (preprint) | https://arxiv.org/abs/2612.16728 |
| [16] | Lei, Y. | How World Models Misjudge Actions: A Case Study of LeWM | 2026 | arXiv:2612.32755 (preprint) | https://arxiv.org/abs/2612.32755 |
| [17] | Lin, C.; Wang, H.; Tu, Y.; et al. | When World Models Stall: Execution-Conditioned Planning in Latent Space | 2026 | arXiv:2612.37206 (preprint) | https://arxiv.org/abs/2612.37206 |
| [18] | Yan, B.; Zhang, Q.; Kan, Z.; et al. | You Only Dream Once: Checking Where Imagination Errors Differ in World-Model Planning | 2026 | arXiv:2612.35444 (preprint) | https://arxiv.org/abs/2612.35444 |
| [19] | Dutta, M.; Vyas, R.; Roy, M. | CI-JEPA: A Counterfactual Analysis of Latent Representations in Joint-Embedding Predictive Architectures for Self-Supervised Learning | 2026 | arXiv:2610.05043 (preprint) | https://arxiv.org/abs/2610.05043 |
| [20] | Zhu, M.; Zhang, A. | MultiEcho: Paired Counterfactual Experiments for Interpreting Frozen World Models | 2026 | arXiv:2609.33347 (preprint) | https://arxiv.org/abs/2609.33347 |
| [21] | Pandya, K. | pico-WAM: Evaluating Counterfactual Prediction and Planning Error in a Compact World Action Model | 2026 | arXiv:2611.01039 (preprint) | https://arxiv.org/abs/2611.01039 |
| [22] | Garcia, L.G.R.; Moreno, S.M.; Gomez, M.E.; et al. | Rollout or Routine? A Frozen V-JEPA Predictor versus Workflow Priors for Surgical Step Anticipation | 2026 | arXiv:2612.23371 (preprint) | https://arxiv.org/abs/2612.23371 |
| [23] | Çelik, R.K.; Göloğlu, C. | Beyond Full Rank: Jacobian Volume Inversion in Gaussianized JEPAs | 2026 | arXiv:2612.41268 (preprint) | https://arxiv.org/abs/2612.41268 |
| [24] | Chen, T. | Why JEPA and LeJEPA Can Fail at Every Global Optimum: A Mathematical Impossibility Result for Predictive Representation Learning | 2026 | arXiv:2612.26987 (preprint) | https://arxiv.org/abs/2612.26987 |
| [25] | Balestriero, R.; LeCun, Y. | Proving and Improving the Platonic Representation Hypothesis with JEPAs | 2026 | arXiv:2610.39302 (preprint) | https://arxiv.org/abs/2610.39302 |
| [26] | Li, X. | Same-State Pairs Make One JEPA Proof of the Platonic Representation Hypothesis Vacuous | 2026 | arXiv:2611.16182 (preprint) | https://arxiv.org/abs/2611.16182 |
| [27] | Liu, Y.; Huang, Z.; Shi, J.Q. | I Act Therefore I Am: When Is JEPA's Action-Conditioning Enough to Learn Causal Mechanisms? | 2026 | arXiv:2609.31161 (preprint) | https://arxiv.org/abs/2609.31161 |
| [28] | Wang, C.; Gao, X. | Resolving Rotational Ambiguity in JEPA World Models with Anisotropic Predictors | 2026 | arXiv:2612.24874 (preprint) | https://arxiv.org/abs/2612.24874 |
| [29] | Wu, J.; Fan, W.; Zhang, D. | Order-Consistent Latent Geometry for Reliable Short-Horizon Planning in World Models | 2026 | arXiv:2610.18570 (preprint) | https://arxiv.org/abs/2610.18570 |
| [30] | Kim, T.; Yuceel, E.; Hong, S.; et al. | JEPA-Shield: Safe Diffusion Planning with Latent World Models via Conformal Shielding | 2026 | arXiv:2611.29609 (preprint) | https://arxiv.org/abs/2611.29609 |
| [31] | Agarwal, R.; Schwarzer, M.; Castro, P.S.; et al. | Deep Reinforcement Learning at the Edge of the Statistical Precipice | 2021 | NeurIPS 2021; arXiv:2108.13264 (preprint) | https://arxiv.org/abs/2108.13264 |
| [32] | Pineau, J.; Vincent-Lamarre, P.; Sinha, K.; et al. | Improving Reproducibility in Machine Learning Research (A Report from the NeurIPS 2019 Reproducibility Program) | 2021 | JMLR 22(164): 1–20 (2021); arXiv:2003.12206 (preprint) | https://arxiv.org/abs/2003.12206 |
| [33] | Kapoor, S.; Cantrell, E.; Peng, K.; et al. | REFORMS: Consensus-based Recommendations for Machine-learning-based Science | 2024 | Science Advances 10: eadk3452 (2024); arXiv:2308.07832 (preprint) | https://doi.org/10.1126/sciadv.adk3452 |
| [34] | Page, M.J.; McKenzie, J.E.; Bossuyt, P.M.; et al. | The PRISMA 2020 statement: an updated guideline for reporting systematic reviews | 2021 | BMJ 372: n71 (2021) | https://doi.org/10.1136/bmj.n71 |
| [35] | McNemar, Q. | Note on the Sampling Error of the Difference Between Correlated Proportions or Percentages | 1947 | Psychometrika 12(2): 153–157 (1947) | https://doi.org/10.1007/BF02295996 |
| [36] | Lakens, D. | Equivalence Tests | 2017 | Social Psychological and Personality Science 8(4): 355–362 (2017) | https://doi.org/10.1177/1948550617697177 |
| [37] | Huo, J.; Wan, Z.; Mao, Z.; et al. | One Verdict Is Not Enough: Regression Testing Learned World Models and Their Test Harnesses | 2026 | arXiv:2610.41130 (preprint) | https://arxiv.org/abs/2610.41130 |

**说明**：[31] 的 arXiv 记录标注为 NeurIPS 2021 Outstanding Paper Award（arXiv API 的 `comment` 字段，已核）；[32] 的 arXiv `comment` 为「To appear at JMLR」，故记 2021 JMLR 并附 arXiv 号；[33] 期刊版为 Science Advances 10(18): eadk3452（2024），预印本为 arXiv:2308.07832（2023，题名略异），表中按期刊版著录并附 arXiv 号。三者的年份依据均来自快照/arXiv 元数据，不是记忆。

---

## 11 附录

### 11.1 资产入口（绝对路径）

- 预注册与统一读数：`<HOME>/work/intactzero-full-20261225/round9/PREREGISTERED.json`；`.../round9/READINGS_ROUND9.json`
- 交接与收口：`<HOME>/work/intactzero-full-20261225/round9/HANDOFF_20261227_round9_close.md`
- R1：`<HOME>/work/intactzero-full-20261225/round9/R1/REPORT.md`、`recompute.json`、`recompute.py`、`tworoom_source_probe.txt`
- R2：`.../round9/R2/REPORT.md`、`verification.json`、`paired_metrics.json`
- R4：`.../round9/R4/REPORT.md`、`verification.json`、`paired_metrics.json`
- R5：`.../round9/R5/REPORT.md`、`verification.json`、`paired_metrics.json`
- R6：`.../round9/R6/REPORT.md`、`verification.json`、`paired_metrics.json`
- R7：`.../round9/R7/REPORT.md`、`verification.json`、`paired_metrics.json`
- R8：`.../round9/R8/REPORT.md`、`verification.json`、`paired_metrics.json`
- R9-0：`.../round9/R9_0/REPORT.md`、`R9_0_readings.json`、`compute_readings.py`
- R9-1：`.../round9/R9_1/REPORT.md`、`R9_1_readings.json`、`compute_readings.py`
- R9-2：`.../round9/R9_2/REPORT.md`、`verification.json`、`paired_metrics.json`、`calib_transform_stats.json`
- R9-3：`.../round9/R9_3/REPORT.md`、`verification.json`、`paired_metrics.json`、`PREREGISTERED_AMENDMENT_v2.json`
- R9-4：`.../round9/R9_4/REPORT.md`、`R9_4_readings.json`、`verification.json`、`PREREGISTERED.json`
- P5B：`<HOME>/work/intactzero-full-20261225/round9/P5B/REPORT.md`、`readings.json`、`PREREGISTERED.json`、`AMENDMENT_001.json`、`verification.json`、`samples_index.json`
- F3：`<HOME>/work/intactzero-full-20261225/round9/F3/F3_REPORT.md`、`FIDELITY_CHECK.md`、`BypassC01C02.lean`、`checker.py`
- G1：`<HOME>/work/intactzero-full-20261225/round9/G1/G1_REPORT.md`、`EVIDENCE_FULLTEXT.md`、`N1_DIFF.md`
- V1：`.../round9/V1/V1a_REPORT.md`、`V1b_REPORT.md`、`jepa_round9_progress.mp4`、`verification_v1b.json`
- P6：`<HOME>/work/intactzero-full-20261225/round9/P6/REPORT.md`、`readings.json`、`verify.py`、`verification.json`
- P9：`<HOME>/work/intactzero-full-20261225/round9/P9/REPORT.md`、`ACTOR_INPUT_AUDIT.md`、`readings.json`、`verify.py`、`verification.json`
- P10：`<HOME>/work/intactzero-full-20261225/round9/P10/REPORT.md`、`readings.json`、`verify.py`、`verification.json`
- E1：`<HOME>/work/intactzero-full-20261225/round9/E1/REPORT.md`、`readings.json`、`verify.py`、`verification.json`
- G2：`<HOME>/work/intactzero-full-20261225/round9/G2/REPORT.md`、`readings.json`、`verify.py`、`verification.json`、`CHECKPOINT_INVENTORY.md`
- E2：`<HOME>/work/intactzero-full-20261225/round9/E2/REPORT.md`、`readings.json`、`verify.py`、`verification.json`
- E3：`<HOME>/work/intactzero-full-20261225/round9/E3/E3_REPORT.md`、`two_arm_definability.md`、`bundle_inventory.json`
- E4：`<HOME>/work/intactzero-full-20261225/round9/E4/E4_REPORT.md`、`E4_RESULT.txt`、`adapter/out/probe_var.log`
- U1：`<HOME>/work/intactzero-full-20261225/round9/U1/REPORT.md`、`POSCTRL_REPORT.md`、`HYPOTHESES.md`、`RECOMPUTE` 脚本 `recompute_u1.py`/`posctl_recompute.py`、`u1_results.json`、`posctl_results.json`
- S1_SEEDS：`<HOME>/work/intactzero-full-20261225/round9/S1_SEEDS/SEED_POOL.md`、`seed_pool.json`、`verify_output.txt`
- T3/T3D：`<HOME>/work/intactzero-full-20261225/round9/T3/T3_PANEL_VERDICT.md`、`T3/T3D/REPORT.md`、`CONCLUSION.txt`、`PREREG_T3D.json`、`recompute/recompute_stdout.txt`
- V2/V3：`<HOME>/work/intactzero-full-20261225/round9/V2/REPORT.md`、`video_manifest.json`；`V3/REPORT.md`、`ACCEPTANCE_GUIDE.md`、`selftest_output.json`、`jepa_v2_player_standalone.html`
- M2：`<HOME>/work/intactzero-full-20261225/round9/M2/REPORT.md`、`readings.json`、`verify.py`、`verification.json`、`PREREG_M2_EXEC.md`、`raw/`
- 复现包（P0-4）：`<HOME>/work/intactzero-full-20261225/round9/reproduce_all.sh`（sha256 `001dc1d3f00e30a34b92e8c1356c910f14d3242f0babc31c0096beec73de7657`）、`README_REPRO.md`、`PAPER_RULES/patches/P0-4_run/summary.tsv`、`reproduce_all.log`
- 本论文补全版复算：`<HOME>/work/intactzero-full-20261225/round9/PAPER/recompute_paper_20261228.py`、`PREREG_PAPER_20261228.md`、`PAPER_CARD_20261228.json`
- 第二大脑节点：
  - `<HOME>/llm-wiki-vault/wiki/cognition-20261226-jepa-round9-tworoom-predictor-consumption.md`
  - `<HOME>/llm-wiki-vault/wiki/cognition-20261224-jepa-not-in-loop-task-definition.md`
  - `<HOME>/llm-wiki-vault/wiki/cognition-20261222-jepa-route-vs-theorem-boundary.md`
  - `<HOME>/llm-wiki-vault/wiki/cognition-20261222-jepa-route-landscape-and-dead-end-criteria.md`
  - `<HOME>/llm-wiki-vault/wiki/cognition-20261222-jepa-vs-transformer-positioning.md`
- 背景锚点：`<HOME>/work/intactzero-full-20261225/round8/PANEL_Q_J3_route_a.md`；`<HOME>/work/intactzero-full-20261225/round2/A2/RESULT.md`；`<WORK>/R6/REPORT.md`

### 11.2 复现命令

```bash
# 统一读数与校验
/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/verify_round9.py --output /tmp/verify_round9.json

# 各卡 prep 的独立复算（节选）
/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/R1/recompute.py
/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/R2/verify.py
/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/R4/verify.py
/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/R7/verify.py
/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/R8/verify.py
cd <HOME>/work/intactzero-full-20261225/round9/R9_2 && /usr/bin/python3.10 verify.py
cd <HOME>/work/intactzero-full-20261225/round9/R9_3 && /usr/bin/python3.10 verify.py
cd <HOME>/work/intactzero-full-20261225/round9/R9_4 && /usr/bin/python3.10 verify.py
cd <HOME>/work/intactzero-full-20261225/round9/V1 && env -u PYTHONPATH /usr/bin/python3.10 verify.py

# 复现包单入口（P0-4）：冒烟两步 / 全链（本版仅实测 --smoke）
cd <HOME>/work/intactzero-full-20261225/round9 && bash reproduce_all.sh --smoke
cd <HOME>/work/intactzero-full-20261225/round9 && bash reproduce_all.sh
/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/PAPER_RULES/patches/verify_p0_4.py

# 本论文数字核对（旧版）
/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/PAPER/verify_paper.py

# 补全版新增读数独立复算/比对（源文件 + 新版论文 token）
/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/PAPER/recompute_paper_20261228.py

# 新增各卡独立复算（节选；完整命令见各卡 REPORT.md）
cd <HOME>/work/intactzero-full-20261225/round9/P6 && /usr/bin/python3.10 verify.py
cd <HOME>/work/intactzero-full-20261225/round9/P9 && /usr/bin/python3.10 verify.py
cd <HOME>/work/intactzero-full-20261225/round9/P10 && /usr/bin/python3.10 verify.py
cd <HOME>/work/intactzero-full-20261225/round9/E1 && /usr/bin/python3.10 verify.py
cd <HOME>/work/intactzero-full-20261225/round9/G2 && /usr/bin/python3.10 verify.py
cd <HOME>/work/intactzero-full-20261225/round9/E2 && /usr/bin/python3.10 verify.py
cd <HOME>/work/intactzero-full-20261225/round9/M2 && /usr/bin/python3.10 verify.py
# U1 / T3D 复算（由报告记录，部分需在 <HOST> 运行）
/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/U1/recompute_u1.py
/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/U1/posctl_recompute.py
/usr/bin/python3.10 <HOME>/work/intactzero-full-20261225/round9/T3/T3D/recompute/recompute_independent.py
```

### 11.3 视频与图表资产

- 成片：`<HOME>/work/intactzero-full-20261225/round9/V1/jepa_round9_progress.mp4`（224.636 s，1280×720，30 fps，6,266,011 字节）
- 字幕：`.../V1/jepa_round9_progress.srt`
- 素材帧：`.../V1/frames/<task>/<arm>/ep<k>/`（16 局 494 帧）
- V1 报告：`.../V1/V1a_REPORT.md`、`.../V1/V1b_REPORT.md`
- V2/V3 回放资产：`<HOME>/work/intactzero-full-20261225/round9/V2/REPORT.md`、`video_manifest.json`（30 局 / 990 帧）；`<HOME>/work/intactzero-full-20261225/round9/V3/jepa_v2_player_standalone.html`（4,760,171 B，990/990 帧内嵌，离线自测 34/34）、`V3/selftest_output.json`、`V3/ACCEPTANCE_GUIDE.md`

### 11.4 复现包与复跑说明（P0-4）

单入口脚本 `round9/reproduce_all.sh` 把 §11.2 的命令串成一条链，配套 `round9/README_REPRO.md`（SHA-256 `f037d49ae970ea677dbd5d3a75b29d7e377582bec08b2a3f2d6c0de8076c8104`）与运行记录 `PAPER_RULES/patches/P0-4_run/summary.tsv`。环境与软件版本见 §4.8。

**单入口用法**

```bash
cd <HOME>/work/intactzero-full-20261225/round9

# 冒烟：只跑前两步（R1 独立复算、R2 配对消融）—— 实测 2026-12-28：R1 rc=0、R2 rc=0
bash reproduce_all.sh --smoke

# 全链：R1 → R2/R4/R5/R6/R7/R8 → R9_2/3/4 → V1 → P6/P9/P10/E1/G2/E2/M2
#       → P5B/P5C/P7/P8/P11 → U1(skip)/T3D → PAPER 核对 ×2 → verify_round9(known-drift)
bash reproduce_all.sh

# 只跑指定步 / 单步超时（默认 1800 s）
ONLY=R7_verify bash reproduce_all.sh
STEP_TIMEOUT=2400 bash reproduce_all.sh

# 独立验收本复现包（不读本 README 的数字，从源 JSON 重算）
/usr/bin/python3.10 PAPER_RULES/patches/verify_p0_4.py     # 期望 P0_4_VERIFY_RC=0
```

- 输出目录：`round9/PAPER_RULES/patches/P0-4_run/`
  - `summary.tsv`（每步 rc/expect/status/seconds/tag/note）
  - `reproduce_all.log`（完整 stdout/stderr）
  - `<step>/outputs.tar.gz`（本次重算产物，仅小 json/log）
- 每步 **rc 判据**：进程 rc == 期望值（默认 0）；不满足 → `FAIL` 并计入退出码。标 `known-drift` 的步骤（目前只有 `verify_round9`）rc≠期望时记 `KNOWN-DRIFT`，**不阻断**但原样记 rc 与原因，不当通过。
- 每步 **跳过条件**：脚本文件不存在、平台不符（U1 需 <HOST> Windows 路径）、依赖证据文件不存在（T3D）。
- 非破坏性：运行前把目标卡目录里的 `*.json/*.log` 打进临时备份，运行后收集新输出到 `$OUTDIR/<step>/outputs.tar.gz`，再把原文件按原 mtime 还原。

---

**最小复现三步**

1. **环境**：本机（VPS）`/usr/bin/python3.10`（Python 3.10.12）+ numpy 2.2.6 / scipy 1.15.3；所有 verify/recompute 只读已落盘的 `*.json` / sidecar / trace，**不需要 GPU**，不重跑 rollout。
2. **冒烟**：`cd <HOME>/work/intactzero-full-20261225/round9 && bash reproduce_all.sh --smoke`
   → 期望输出 `R1_recompute rc=0 -> PASS`、`R2_verify rc=0 -> PASS`、`RESULT: OK`、退出码 0。
3. **验收**：`/usr/bin/python3.10 PAPER_RULES/patches/verify_p0_4.py`
   → 期望 `P0_4_VERIFY_RC=0`（核对数字重算、源路径、快照 sha、环境块 token、论文主稿 sha 未变）。

---

**实测范围（本版）**：`summary.tsv` 仅有 `R1_recompute` 与 `R2_verify` 两行（均 rc=0、PASS），即 `--smoke` 覆盖的两步。完整链的其余步骤（R4–R8、R9_2–R9_4、V1、P6/P9/P10/E1/G2/E2/M2、P5B/P5C/P7/P8/P11、U1、T3D、PAPER 核对、verify_round9）**未在 smoke 中覆盖**，不得读作「全量已复现」。另：`verify_p0_4.py` 于 2026-12-28 实测 `P0_4_VERIFY_CHECKS=50 FAILED=5`、`P0_4_VERIFY_RC=1`，失败项为 `P10 Task D` 校验读数为 0/0，以及 `P0-4_repro.md`、`round9_code.tar.gz`、`round9_code.sha256` 尚未生成、README 一节引用路径不存在。

**结果表（数字 → 源文件）**

所有源文件都在 `round9/` 下（除 `../round8/`、`../round2/`）。表中的数字均由 `PAPER_RULES/patches/verify_p0_4.py` 从源 JSON 独立重算核对。

| 关键数字 | 值 | 源文件 |
|---|---|---|
| 官方线 INTACT（3 seed × 3 seed） | 739/900 = 82.11%（官方报 81.5556%） | `../round8/PANEL_Q_J3_route_a.md` |
| A2 原 goal / 错位 goal | 300/300；131/300 = 43.6667% | `../round2/A2/RESULT.md`；`R1/recompute.json` |
| R1 wrong-goal attainment / replay-floor | 158/300；23/300 | `R1/recompute.json` |
| R1 四象限 inj_only / orig_only / both / neither | 147 / 120 / 11 / 22 | `R1/recompute.json` |
| R1 swap vs replay-floor 精确 McNemar | b=135, c=0, p=4.591774807899561e-41 | `R1/recompute.json` |
| R2 TwoRoom eval seed 0 | 50/50 vs 34/50；b/c=16/0；p=3.0517578125e-05；verdict `R2_PAIRED_ABLATION_VALID` | `R2/verification.json` |
| R4 TwoRoom eval seed 1 | 50/50 vs 36/50；b/c=14/0；p=0.0001220703125 | `R4/verification.json` |
| R4 TwoRoom eval seed 42 | 50/50 vs 34/50；b/c=16/0；p=3.0517578125e-05 | `R4/verification.json` |
| R5 PushT eval seed 0 | 43/50 vs 1/50；b/c=42/0；p=4.547473508864641e-13 | `R5/verification.json` |
| R6 PushT eval seed 42 | 43/50 vs 1/50；b/c=42/0；p=4.547473508864641e-13 | `R6/verification.json` |
| R7 Reacher eval seed 0 | 43/50 vs 27/50；b/c=19/3；p=0.0008554458618164062 | `R7/verification.json` |
| R8 Cube eval seed 0 | 50/50 vs 33/50；b/c=17/0；p=1.52587890625e-05 | `R8/verification.json` |
| R9-2 / R9-3 / R9-4 | n_checks 140 / 87 / 34，failed 0；R9-3 branch `3_indistinguishable_from_bypass` | `R9_2/verification.json`、`R9_3/verification.json`、`R9_4/verification.json` |
| P9 动作头输入审计 | 1140 checks / 0 failed | `P9/verification.json` |
| P10 消费口径 | 1293 checks / 0 failed；Task B 16/16；Task D 15/16 `probe_cannot_resolve_P_dependence`，reacher j=3 `inconclusive` | `P10/verification.json`；`P10/readings.json` |
| P6 `u_5` 动作依赖 | 764 checks / 0 failed | `P6/verification.json` |
| E1 推理期用/弃预测器（四任务） | tworoom 50/50 vs 50/50；pusht 43/50 vs 9/50；reacher 43/50 vs 40/50；cube 50/50 vs 34/50；185 checks | `E1/readings.json`；`E1/verification.json` |
| G2 seed3073 | R1 future-info 16/16；两臂 tworoom 50/49、pusht 43/8、reacher 44/41、cube 50/33；355 checks | `G2/readings.json`；`G2/verification.json` |
| E2 单任务 reacher | 48/50 vs 42/50；+12pp；p=0.03125；87 checks | `E2/readings.json`；`E2/verification.json` |
| M2 分布内反事实替换 | overall `undecidable`（2/4 任务 pass）；188 checks | `M2/readings.json`；`M2/verification.json` |
| V1 视频 | 224.636 s，6,266,011 B；47 checks / 0 failed | `V1/verification_v1b.json` |
| P5B 未来真值 | 4295 checks / 0 failed | `P5B/verification.json` |
| S1_SEEDS 官方池 | 52 权重文件 / 34 唯一 sha / 5 类 / 6 重复组；H5 共 242.07 GiB（259,925,213,184 B）**未下载** | `S1_SEEDS/seed_pool.json` |
| E3 INTACT-Lite bundle | sha256 `961c0542…f615`；29,225,440 B；HF rev `d44b6a05…` | `E3/bundle_inventory.json` |
| 官方仓库 revision | `d44b6a05eeebe8e6c3440f038cb549b058c8c156`（lastModified 2026-11-21T12:42:25Z） | `S1_SEEDS/SEED_POOL.md` |

另外：各卡完整报告在 `R*/REPORT.md`、`P*/REPORT.md`、`E*/REPORT.md`、`V1/V1*_REPORT.md`；统一读数为 `READINGS_ROUND9.json`；预注册为 `PREREGISTERED.json`。

---

**已知限制**

1. **绝对路径依赖**：多数脚本以 `Path(__file__).parent` 解析，但 `verify_round9.py`、`V1/verify.py`、`PAPER/verify_paper.py`、`PAPER/recompute_paper_20261228.py`、`R1/recompute.py` 的默认路径等硬编码 `<HOME>/work/intactzero-full-20261225/round9`（PAPER 核对还引用 `../round8/...`、`../round2/...`）。换机器需改这些常量或建立同路径；本包未改既有脚本（只引用）。
2. **<HOST> 依赖**：本包不重跑闭环 rollout，所有 verify 都从已落盘的 sidecar/trace/JSON 重算。U1 两个脚本硬编码 `<WINHOME>\...`（bundle/权重/H5），本机自动 skip（tag `<HOST>-required`）；要端到端重跑需 <HOST> + Windows 11 + `SADL_env`（Python 3.13.0 / torch 2.6.0+cu124 / dm_control 1.0.40 / mujoco 3.8.1）+ `E:\jepa-work` 数据。
3. **未下载的 242.07 GiB 数据集**：4 个 H5 共 259,925,213,184 B（242.07 GiB，`S1_SEEDS/seed_pool.json`），本包不下载、不含；权重 `.pt` 也不随快照。需要从 HF `DavidSunok/SADL` rev `d44b6a05…` 下载并按 §4.1 sha256 校验。
4. **`verify_round9.py` 已知漂移（rc=1，不写「通过」）**：2026-12-28 实测 rc=1，输出 287 条 errors：235 missing、23 个 `__pycache__` 文件非普通文件、23 条 manifest 域外路径、5 条大小/sha 不一致（如 `HANDOFF_20261228_round9_v2.md` manifest 7285 vs disk 13855）。原因是 `ASSETS_ROUND9.json` 清单生成后资产又有新增/更新；本包不改清单、不改 verify_round9，原样记录 rc=1 并标 known-drift。
5. **V1 需 `env -u PYTHONPATH`**：本机默认 `PYTHONPATH` 指向 Hermes 的 python3.14 site-packages，会让 `PIL` 导入失败（`ImportError: cannot import name '_imaging'`）；`reproduce_all.sh` 已对该步显式 `env -u PYTHONPATH`。
6. **P9/P10 较慢**：本机（8 vCPU、load 10–20 共享）实测 P10 verify 约 517.5 s；P9 verify 也是几百秒量级（见 summary.tsv）。请给足 `STEP_TIMEOUT`（默认 1800 s）。
7. **本机无 GPU**：`nvidia-smi` 报无驱动可通信（虚拟显示卡 Cirrus Logic GD 5446）；torch 2.12.1+cu130 只能 CPU。所有重算均为 CPU 上读 JSON 的确定性计算。
8. **结果只覆盖已冻结的读数**：本包复现的是数字核对（`verify*.py` / `recompute*.py`），**不是**重跑实验；不能把复算 rc=0 读成「重新实验得到相同结果」。

---

---

### 11.5 引用证据表（37 条外引的原文坐标与摘句）

> 坐标写法：`N3/fulltext/<id>.txt 行 N` 为本地全文（相对 `round9/`）；「arXiv 摘要（p0_2_meta_snapshot.json）」为 arXiv API 返回的摘要原文；「PubMed 摘要」「OpenAlex 摘要」为对应接口返回的摘要记录。摘句为逐字摘录（只去换行、不 paraphrase）。

|---|---|---|---|
| [1] | arXiv 摘要（p0_2_meta_snapshot.json） | 「In Joint-Embedding Predictive Architectures (JEPAs), a well-constrained projector output does not by itself prevent representation collapse.」 | 已核（摘要级） |
| [2] | N3/fulltext/2610.07540.txt 行 209 | 「In fact, the objective combining next-step prediction and anti-collapse regularization, the standard recipe for JEPAs, can be minimized while the encoder discards every unstable mode」 | 已核（全文级·正文） |
| [3] | N3/fulltext/2612.37438.txt 行 1830 | 「At inference, we discard the latent predictor and use approximately 20M parameters.」 | 已核（全文级·正文） |
| [4] | N3/fulltext/2612.31136.txt 行 40 | 「However, their suitability for control depends on the geometry of the learned coordinates and the structure of the induced dynamics.」 | 已核（全文级·摘要段） |
| [5] | arXiv 摘要（p0_2_meta_snapshot.json） | 「During execution, the forward predictor estimates the robot's current state from executed actions, as in dead reckoning.」 | 已核（摘要级） |
| [6] | arXiv 摘要（p0_2_meta_snapshot.json） | 「First, we identify the isotropic Gaussian as the optimal distribution that JEPAs' embeddings should follow to minimize downstream prediction risk.」 | 已核（摘要级） |
| [7] | arXiv 摘要（p0_2_meta_snapshot.json） | 「We first pre-train an action-free joint-embedding-predictive architecture, V-JEPA 2, on a video and image dataset comprising over 1 million hours of internet video.」 | 已核（摘要级） |
| [8] | N3/fulltext/2609.37250.txt 行 71 | 「a simple framework that builds a WAM on the latent space of a frozen V-JEPA 2.1 encoder」 | 已核（全文级·摘要段） |
| [9] | arXiv 摘要（p0_2_meta_snapshot.json） | 「On Something-Something v2, a constant shared by all videos and V-JEPA 2 have nearly the same relative error under the training loss (0.77 and 0.76).」 | 已核（摘要级） |
| [10] | arXiv 摘要（p0_2_meta_snapshot.json） | 「Yet, whether these embeddings actually preserve the information needed to characterize that state remains largely untested.」 | 已核（摘要级） |
| [11] | arXiv 摘要（p0_2_meta_snapshot.json） | 「Video world models learn rich motion representations, yet linear decodability does not guarantee causal control.」 | 已核（摘要级） |
| [12] | arXiv 摘要（p0_2_meta_snapshot.json） | 「Because the same latent serves as both a predictor readout and the input to the next transition, prediction errors are directly returned to later dynamics.」 | 已核（摘要级） |
| [13] | N3/fulltext/2609.23881.txt 行 48 | 「standard JEPA training exhibits a strong inductive bias towards slow features, causing feature suppression and the collapse of latent representation.」 | 已核（全文级·摘要段） |
| [14] | arXiv 摘要（p0_2_meta_snapshot.json） | 「In Study 1, a joint-embedding predictive architecture (JEPA) trained to predict the flow fails the pre-registered criteria for organizing its latent around fluid quantities better than an untrained network of the same architecture (not supported)」 | 已核（摘要级） |
| [15] | arXiv 摘要（p0_2_meta_snapshot.json） | 「Joint Embedding Predictive Architectures (JEPAs) learn representations through latent-space prediction, but can favor easy-to-predict features while suppressing other task-relevant information.」 | 已核（摘要级） |
| [16] | arXiv 摘要（p0_2_meta_snapshot.json） | 「Across all four tasks, realized-endpoint scoring ranks candidates better than predicted-endpoint scoring, and interventions reveal mismatches in both directions.」 | 已核（摘要级） |
| [17] | arXiv 摘要（p0_2_meta_snapshot.json） | 「replanning from nearly the same state minimizes the same cost and reproduces the failed actions, trapping the active controller in a closed-loop limit cycle we call a stall.」 | 已核（摘要级） |
| [18] | arXiv 摘要（p0_2_meta_snapshot.json） | 「However, imagination is imperfect, and near contact a small imagination error can make the leader fail when executed.」 | 已核（摘要级） |
| [19] | arXiv 摘要（p0_2_meta_snapshot.json） | 「its objective does not explicitly model responses to specified visual interventions.」 | 已核（摘要级） |
| [20] | arXiv 摘要（p0_2_meta_snapshot.json） | 「Claims about what world models represent about physics often rest on single probes, plausibility scores, or scene-averaged responses, leaving open what regularity a frozen model's own intervention map obeys.」 | 已核（摘要级） |
| [21] | arXiv 摘要（p0_2_meta_snapshot.json） | 「Component diagnostics and a separate door-opening study show why better ranking need not yield better control or outperform imitation.」 | 已核（摘要级） |
| [22] | arXiv 摘要（p0_2_meta_snapshot.json） | 「future predictor tokens change macro-F1 by less than one point at every horizon, as does the token-matched control.」 | 已核（摘要级） |
| [23] | N3/fulltext/2612.41268.txt 行 71 | 「Rank, covariance, and probe accuracy do not certify a Jacobian-based OOD score, so its ranking should be tested directly before use.」 | 已核（全文级·摘要段） |
| [24] | N3/fulltext/2612.26987.txt 行 27 | 「Lean 4 verifies these finite counterexamples, the interior accuracy grid and the risk endpoints.」 | 已核（全文级·摘要段） |
| [25] | N3/fulltext/2610.39302.txt 行 38 | 「Joint-Embedding Predictive Architectures (JEPAs) trained separately on any number of modalities learn the same representation up to one rotation」 | 已核（全文级·摘要段） |
| [26] | N3/fulltext/2611.16182.txt 行 160 | 「At the state level, same-state positive pairs make the induced world kernel the identity, and every centered whitened state function is a global minimizer.」 | 已核（全文级·正文） |
| [27] | N3/fulltext/2609.31161.txt 行 35 | 「However, accurate prediction does not, in general, necessarily imply recovery of underlying causal states that give rise to the observed dynamics.」 | 已核（全文级·摘要段） |
| [28] | arXiv 摘要（p0_2_meta_snapshot.json） | 「Recovering one factor per coordinate therefore requires both the right subspace and basis.」 | 已核（摘要级） |
| [29] | N3/fulltext/2610.18570.txt 行 30 | 「We show that this pathwise no-reversal requirement is precisely the classical self-approaching condition.」 | 已核（全文级·摘要段） |
| [30] | N3/fulltext/2611.29609.txt 行 48 | 「Under the stated exchangeability and initial-backup assumptions, we establish probabilistic constraint satisfaction at action-block boundaries for a returned plan executed without replanning.」 | 已核（全文级·摘要段） |
| [31] | arXiv 摘要（p0_2_meta_snapshot.json） | 「Most published results on deep RL benchmarks compare point estimates of aggregate performance such as mean and median scores across tasks, ignoring the statistical uncertainty implied by the use of a finite number of training runs.」 | 已核（摘要级） |
| [32] | arXiv 摘要（p0_2_meta_snapshot.json） | 「The program contained three components: a code submission policy, a community-wide reproducibility challenge, and the inclusion of the Machine Learning Reproducibility checklist as part of the paper submission process.」 | 已核（摘要级） |
| [33] | arXiv 摘要（p0_2_meta_snapshot.json） | 「It consists of 32 questions and a paired set of guidelines.」 | 已核（摘要级） |
| [34] | PubMed 摘要 | 「In this article, we present the PRISMA 2020 27-item checklist, an expanded checklist that details reporting recommendations for each item, the PRISMA 2020 abstract checklist, and the revised flow diagrams for original and updated reviews.」 | 已核（摘要级） |
| [35] | OpenAlex 摘要 | 「Two formulas are presented for judging the significance of the difference between correlated proportions.」 | 已核（摘要级） |
| [36] | OpenAlex 摘要 | 「In equivalence tests, such as the two one-sided tests (TOST) procedure discussed in this article, an upper and lower equivalence bound is specified based on the smallest effect size of interest.」 | 已核（摘要级） |
| [37] | arXiv 摘要（p0_2_meta_snapshot.json） | 「Two problems remain: a test can pass under one configuration and fail under another, and a harness fault can produce erroneous scores and wrong verdicts without a crash.」 | 已核（摘要级） |

全文级·正文 3 条（[2][3][26]）；全文级·摘要段 9 条（[4][8][13][23][24][25][27][29][30]）；仅摘要 25 条（其余；其中 [34] 为 PubMed 摘要、[35][36] 为 OpenAlex 摘要记录）。**未核实 0 条**。边界：25 条只核到「摘要原文」层，未做其正文命题的二次核对；表中引用只支撑摘要所写的那一句，不外推。

---

### 11.6 待修订占位（两条）

> **待修订占位（PENDING）**：E4 预测器重建未对齐的定位结果、中介分析（M2）结果出来后，论文相应段落可能修订。本版（2026-12-28）写作时两项已有结果落盘，按如下状态如实记录，不预判后续：

| 待决项 | 当前状态（2026-12-28 补全版） | 可能受影响的本版段落 |
|---|---|---|
| E4 预测器重建未对齐的定位 | **未定位**：U1 排除 8 类假设 + 30 余个组装候选，卡在官方无 Lite 定义（encoder 1728=3×576 组装、z 空间/head 语义）；正控通过（官方 ViT 0.029963 vs 0.650237，115/115）只把问题指向 Lite 权重/接口，不是 E4 已修好 | §5.17；§6.1–§6.2；§7 第 15/20 条；§9 |
| 中介分析（M2） | **整体判死/不可判定**：翻转率饱和无分辨力；tworoom 落噪声底、pusht 噪声底且剂量不单调（判死）；reacher/cube 仅限定子集通过；MDE 偏大、seed-1 次要复现不稳，**未扩样** | §5.21；§6.1–§6.2；§7 第 19 条；§9 |

修订纪律：若后续取得官方 INTACT-Lite 模型类/config/加载器，或 M2 扩样/新卡结果落盘，修订时必须保持每条读数可回指源文件、重跑 `recompute_paper_20261228.py`、禁语只在否定语境；不得把在途结果预写成支持或否证。

---

*本论文全部关键数字均来自上述源文件（`REPORT.md` / `verification.json` / `paired_metrics.json` / `READINGS_ROUND9.json` / 各 `*_readings.json`），并由同目录 `verify_paper.py` 逐项核对；结论按「已证实／未获支持／未决」三层标注。*
