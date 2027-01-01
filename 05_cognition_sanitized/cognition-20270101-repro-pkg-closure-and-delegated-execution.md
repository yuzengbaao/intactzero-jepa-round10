---
id: cognition-20270101-repro-pkg-closure-and-delegated-execution
type: cognition
title: "复现包收口与委托执行——五校验留痕、归因如实记、换路选路与计算下沉"
date: 2027-01-01
created: 2027-01-01
status: active
tags: [复现包, 五校验, 匿名化, 失败归因, 委托执行, 路由换路, 选路, 计算下沉, JEPA, round10]
source: <OWNER> 2026-01-01 00:20 指令（复现包收口与委托执行认知落档 + 技能化）
relations:
  - {type: 依赖, target: "[[cognition-task-rule-以后一律在任何模型调用前冻结判据与-fixtures-并将不可用模型标记为-20261231]]", note: "新节点的委托执行与计算下沉本质是外部/模型调用，…"}
  - {type: 相关, target: "[[cognition-task-rule-以后一律先在-pre_reg_v5-md-冻结判据与-fixtures-的-20261230]]", note: "同属先冻结判据与fixtures再执行复现验证的纪律，…"}
  - {type: 相关, target: "[[cognition-20261230-foreign-submission-channels-tmlr-rescience]]", note: "ReScience渠道以可复现性投稿为核心，…"}
  - {type: 相关, target: "[[cognition-task-rule-验证吸收项能否再次触发时-一律用回滚制造真实变化来触发-不要用重复注入相同内-20261230]]", note: "同属用真实变化与留痕做如实校验、反对表面化假验证的方法论，与五校验留痕、…"}
  - type: 属于
    target: "[[hub-net-202612]]"
    note: "收尾事件发生在 2026-12-31，归十二月月度网"
  - type: 属于
    target: "[[hub-net-202701]]"
    note: "落档于 2027-01-01，归一月月度网"
  - type: 同轴
    target: "[[cognition-20261227-jepa-round9-engineering-25]]"
    note: "N3 25 条工程化实例清单；round10 REWRITE 复现包即其落地收口"
  - type: 相关
    target: "[[methodology-20261227-jepa-round9-pulsed-orchestration]]"
    note: "脉动式编排方法论；委托换路与新派卡纪律是其在路由连死下的延伸"
---

# 复现包收口与委托执行

> 证据根目录：`<WORK>/REWRITE_20261230`。
> 纪律：先取证后写，每个读数带【来源文件 + 时点】，拿不到的标「未取证」，不补编。

## §0 检索锚点

```
同义变体:
  复现包收口 五项校验 匿名化词边界
  脚本失败 六类归因 可修0条如实记
  移出非论文复现脚本 四条判据 留档不删
  委托路由 连死 换路 配额台账 必须新派卡
  大件传输 三通道速率 选路 计算下沉
问句变体:
  复现包怎么才算收口  匿名化为什么要改词边界
  <HOST> U1 跑了多久 结果多大  三条通道实测速率是多少
  可修0条为什么还要记  路由连死怎么换
```

## §0b 真实问法锚点

- 这个复现包最后的文件数、体积、tar 哈希是多少？
- 匿名化为什么从旧口径降到 0 命中？
- 哪 10 个脚本被移出了、移到哪、怎么证明没删？
- 三通道连死时换了哪条路，为什么旧卡不能续用？
- 11GiB 的 U1 数据为什么没搬回 VPS？

## 一句话

**复现包收口 = 五项校验全 PASS 并锁定 tar 与 manifest 哈希锚，失败按六类如实归因（可修 0 条也逐条记），非论文脚本裁决移档不删；委托执行 = 路由连死时按配额台账换到健康通道且必须新派卡，大件按方向与实测速率选路，三判据同时成立才计算下沉。**

## §2 五维

【事实】
- 包体演进：清理前 4677 个文件、1,160,983,155 B（1161.0 MB），到清理后 4010 个文件、1,044,634,616 B（1044.6 MB），净减 667 个文件、116,348,539 B（116.3 MB），整包清点非抽样；剔除内容全部是 round9 过程与中间产物，包内无 .hermes、llm-wiki-vault、work、字面 ~。 [src: <WORK>/REWRITE_20261230/evidence/pkg_cleanup_report.md §1, 2026-12-31]
- 移出 10 个非论文复现脚本（类①缺输入 8 个 + 类⑤需 GPU 或外部大资产 2 个），pkg 文件 4011 → 4001；保留相对路径移入 evidence/removed_scripts/，逐条 sha256 移出前后一致、未删除。 [src: evidence/removed_scripts_v20261231.json, 2026-12-31 14:15 与 14:17 裁决]
- 五项校验（P1 完整性、P2 可跑性、P3 匿名化、P4 校验、P5 诚实）v5 全 PASS，exit 0；tar 881,920,965 B，sha256 为 b922d25de023cff1f3cca9a32df7448da9da9d8d5219c42c3017ae41124f0b86，P4 判定 manifest.tar.sha256 等于 tar 实测值，tar_checked 为 true；manifest 登记 4000 文件、逐条通过 4000。 [src: evidence/verify_pkg_result_v5.json P1 至 P5, 生成时点 2026-12-31T16:29:54+08:00；sha 于 2027-01-01 本地复测一致]
- 脚本 rc 分布（复算脚本 43 个）：v5 为 rc0=38、rc1=5、超时 0；v6 修复 4 个脚本后为 rc0=39、rc1=3、rc=NONE 1 个（P7/verify.py 900s 超时）。历史 v4 的 16 条 rc 非 0 归六类：①缺输入 8、②哈希不匹配 1、③硬编码绝对路径 1、④依赖版本 1、⑤需 GPU 或外部大资产 2、⑥脚本自身缺陷 3；n_v4_total=53、rc0=37、rc1=16，n_fixable=0，无其他类。 [src: evidence/script_run_matrix_v5.json 16:05:51 与 evidence/script_run_matrix_v6.json 22:50:13、evidence/failure_taxonomy.json]
- 匿名化 P3：词边界口径扫描 1231 个文本文件、命中 0 个；对比朴素子串口径的 2314 处、63 个文件残余命中（=57 个 sidecar + 6 个 readings.json），逐处 2318 次全为浮点或十六进制位串、标识字段 0 次。 [src: evidence/verify_pkg_result_v5.json P3 与 REPRO_PKG/FAILURES.md §5 行77 至 90, 2026-12-31 16:17:48]
- <HOST> U1（单次完整运行，n=1）：status=success、rc=0、耗时 122.3 s（Win11 RTX <HOST>，Python 3.13.0 加 torch 2.6.0+cu124）；唯一缺依赖 hdf5plugin 7.1.0 装上即用，因 REPRO_PKG 全只读硬约束未写入 requirements.txt，note 暂存于 JSON；输入 h5 为 12,775,849,984 B（约 11.86 GiB）留在 <HOST> 从未回拉，只推脚本与 bundle，回传结果 u1_results.json 26,511 B，取回后逐字节一致、sha256 前后相等；前两次 schtasks 启动失败（缺必选 /SC、误加 2 与 1 折行），第三次 /SC ONCE、/ST 00:00 加 /Run 成功，确认无半截产物。 [src: evidence/u1_HOST_result.json, generated_at 2026-12-31T23:06:57+08:00]
- 三通道实测速率（12 MiB 样本、n 为 3、30 秒上限）：fast<HOST> 为 2.249 MB/s（VPS 到 <HOST>）、3.744 MB/s（<HOST> 到 VPS）；netdisk 百度中转两跳为 1.255 MB/s（VPS 到 <HOST>）、<HOST> 到 VPS 不可用（上传取 UK 失败）；tailscale  DERP 为 0.276 MB/s 与 0.126 MB/s。 [src: evidence/path_bench.json, 2026-12-31T09:56]
- 计算下沉判据（三条同时成立才下沉）：①单件 100 MB 以上且该链路实测 1 MB/s 以下或反复断，②对端有运行时、scp 一个脚本比搬 GB 数据便宜一个数量级，③结果可压到 10 MB 以下。 [src: evidence/compute_offload_rule.md, 2026-12-31 09:57]
- 委托换路（三通道连死）：11:05:20 由 deepseek/deepseek-flash 换到 zai/glm-5.3-flash（deepseek HTTP 402 子代理中途死）→ 11:06:15 由 zai 换到 minimax-cn/MiniMax-M4（zai HTTP 429 达 5 小时上限、12:23 重置，子代理 15 秒即败）→ 11:10:38 新增 providers.siliconflow，路由落到 siliconflow/Qwen3.8-27B（<OWNER>告知额度充裕，Qwen3.8-27B 与 DeepSeek-V4-Pro 探针均 http 200、finish stop）；凭证只经 key_env 引用、未打印、未落盘。 [src: <HOME>/.hermes/state/deviations.jsonl routing 条目, 2026-12-31 11:05 至 11:10]

【动机】
- 直接触发：<OWNER> 2026-01-01 00:20 指令，要求把本轮完整落档进第二大脑并结构化成资产与技能。 [src: 本次任务指令]
- 深层动机：复现收口不等于 run_all.py 一次 rc=0，而是向第三方证明缺口被如实记录、判据未被放松；委托执行在通道连死时不能失序，路由只换不崩、大件不乱搬、数据不无故回拉。 [noanchor: 方法论动机推断，非单次实测读数]

【考量】
- 五项校验取舍：宁可保留超 manifest 但被脚本实读的 1731 个文件（408.3 MB，其中 1702 个被至少 1 个当前 rc=0 脚本读取），也不删除可能把已通过脚本打回失败的输入；删除必过四条判据并留还原清单。 [src: evidence/pkg_cleanup_report.md §2 与 §5]
- 匿名化口径：判定由裸子串改为词边界加 manifest sha256 字段豁免，因朴素子串口径的 2314 处命中全是浮点位串或十六进制串，误伤会破坏已匿名数值保真；改的是量具口径，不改判据意图，数值一个未动。 [src: REPRO_PKG/FAILURES.md §5 AMENDMENT 2 A2-1]
- 计算下沉：U1 的 11.86 GiB 若搬回 VPS 耗时远大于本机跑脚本，满足三判据，遂下沉 <HOST> 现场算，只搬 26 KB 脚本、回 26 KB 结果，122.3 秒收口。 [src: evidence/compute_offload_rule.md 与 evidence/u1_HOST_result.json]

【困惑】
- 磁盘上 REPRO_PKG 的 R6、venue_panel、verify_declarations、F1、U1 等脚本在 v5 校验（16:29）之后又被改动（mtime 为 21:31、21:40、00:29，sha 与 16:29 manifest 不一致），v6 又在 scratch 干净副本上跑；verify_pkg_result_v6.json 不存在，故当前松散目录最近一次完整五项校验 JSON 未取证，已验证锚点仍为 16:29 的 tar b922d25d。
- 移出脚本后 manifest 为 4001，v5 记 4000：差 1 的口径（运行时生成件或断链）未逐一对账。
- v6 新出现 P7/verify.py 900s 超时（v5 无），其与 v6 note「无 0 到 1 回归」的口径边界（新增超时是否算回归）本轮未裁定。
- 本机 Obsidian 未运行，vault 检索协议退化为 ls 与 grep 取证，各检索引目标节点的真实检索命中名次未取证。

【细节】
- tar 的 payload 不含 manifest.json，否则 tar.sha256 自指；只拿 tar 时 run_all.py S1 自动记 SKIP，S2 与 S3 照跑、rc 仍为 0。 [src: REPRO_PKG/README.md 关于 tar 与 manifest]
- 移出 10 脚本清单：N1、ORG、PAPER 两个、PAPER_20261230、PAPER_RULES/patches、S1、VIZ 等类① 8 个，加 recompute_assets_index 与 verify_round9 类⑤ 2 个。 [src: evidence/removed_scripts_v20261231.json]
- v6 修复 4 个脚本（R6 排序污染、venue_panel glob、verify_declarations 断言、F1 路径参数化）；修复后 F1、verify_declarations、U1 仍为 rc=1。 [src: evidence/script_run_matrix_v6.json note]

## §3 关键读数汇总

| 项 | 读数 | 口径与边界 | 来源与时点 |
|---|---|---|---|
| 清理前后文件数与体积 | 4677 个文件、1161.0 MB 到 4010 个文件、1044.6 MB | 全量清点非抽样，净减 667 个文件 | pkg_cleanup_report.md、2026-12-31 |
| 移出脚本 | 10 个（类①8 个、类⑤2 个） | 移档不删，sha 前后一致 | removed_scripts_v20261231.json、14:15 与 14:17 |
| tar sha256 与体积 | b922d25de023 至 f0b86、881,920,965 B | P4 判定 manifest 等于 tar，本地复测一致 | verify_pkg_result_v5.json P4、16:29:54 |
| 五项校验 | P1 至 P5 全 PASS、exit 0 | payload 不含 manifest | verify_pkg_result_v5.json、16:29:54 |
| 匿名化 P3 | 扫描 1231 个文本、命中 0 个 | 对比朴素子串口径 2314 处、63 个文件 | [src: verify_pkg_result_v5.json P3、FAILURES.md §5, 16:17:48] |
| rc 分布（43 脚本） | v5 为 38 对 5 对 0，v6 为 39 对 3 对 1 超时 | 修复 4 脚本后 | script_run_matrix_v5 与 v6 |
| 失败六类 | 8、1、1、1、2、3，可修 0 | v4 的 16 条 rc 非 0 | failure_taxonomy.json |
| <HOST> U1 | rc 0、122.3 秒 | 数据留 <HOST>，回 26,511 B | u1_HOST_result.json、23:06:57 |
| 三通道速率 | fast<HOST> 2.249 与 3.744、netdisk 1.255 与不可用、tailscale 0.276 与 0.126 MB/s | 12 MiB 样本、n 为 3、30 秒 | path_bench.json、09:56 |

## §7 召回读数

- 本轮各读数取自工作目录 REWRITE_20261230 的 evidence 与 REPRO_PKG，除标注「未取证」处外均可回核。
- 未取证项：当前松散目录最新一次完整五项校验 JSON（v6 缺失）、manifest 4001 与 4000 差 1 的口径、v6 新增 P7 超时是否算 0 到 1 回归、vault 检索命中名次（Obsidian 未运行）。
