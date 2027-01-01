# ASSET_INDEX —— DELIVERY_20270101 全资产清单


> **脱敏副本**：仅替换家目录绝对路径与主机名等标识 token（见 `PATH_MAP.md`）；读数、阈值未动。
> 本仓库的可运行指南见根目录 `VERIFY_GUIDE_sanitized.md`（命令与真实输出按仓库布局重跑）。


- 生成时点：2027-01-01T09:00:00+08:00
- 重算时点：2027-01-01T11:10:40+08:00（按第四版论文 v4 重算 01_paper 三件指纹；其余条目未改）
- 资产根：`<WORK>/DELIVERY_20270101/`
- 源目录（只读保留，未改）：`<WORK>/REWRITE_20261230/`
- 全量文件数：148（不含各 INDEX.md 与根级两份说明）
- 独立验证入口：`VERIFY_GUIDE.md`（每条命令已实跑，真实输出贴在文内）

## 结构

```
DELIVERY_20270101/
├── ASSET_INDEX.md       本文件（全资产清单）
├── VERIFY_GUIDE.md      独立验证的可复制命令与判据（输出已实跑贴入）
├── 01_paper/            终版论文（md/pdf/html + fig1）
├── 02_repro_pkg/        manifest.json + REPRO_PKG.tar.gz（硬链接）
├── 03_evidence/         证据件全量（105 件）
├── 04_verify/           可执行校验件（31 件）
└── 05_cognition/        认知节点/技能/hub 快照（4 件）
```

## 不复制的大件

| 件 | 处理方式 | 说明 |
|---|---|---|
| `REPRO_PKG.tar.gz`（881,923,879 B） | 硬链接（同 inode，链接数 2） | `ln -f`，不占额外磁盘；sha256 与源件相同 |
| `REPRO_PKG/` 目录（约 1.0 GB，4000 文件） | 只写路径 + 指纹（manifest.json） | 逐文件 sha256 在 manifest.json；路径见 VERIFY_GUIDE §5 |

## 汇总

| 目录 | 文件数 | 说明 |
|---|---|---|
| `01_paper/` | 4 | 终版论文：源稿 v4 + 渲染 PDF + 渲染中间件 + 主线图 |
| `02_repro_pkg/` | 2 | 复现包：仅描述符 manifest.json + 归档 tar.gz（硬链接） |
| `03_evidence/` | 105 | 证据件：复算/校验/矩阵/核对/清理/移出留档全量（105 件） |
| `04_verify/` | 33 | 可执行校验件：五项校验脚本 + 结构复算脚本 + 渲染/自检脚本 + 正负对照 |
| `05_cognition/` | 4 | 认知快照：新落认知节点快照 + 技能 + 两个 hub 节点（只读快照） |

## 全资产清单（逐件：相对路径 / 字节数 / sha256）

### 01_paper（4 件）

| # | 相对路径 | 字节数 | sha256 | 用途 |
|---|---|---|---|---|
| 1 | `01_paper/PAPER_ROUND10_REWRITE_v4.html` | 72214 | `1b66d5ffd7cd6610b7c57918ab548611ee364ea428ce26fbb05bff21bd4b898b` | v4 渲染中间件（md→html→pdf 链的中间产物） |
| 2 | `01_paper/PAPER_ROUND10_REWRITE_v4.md` | 59097 | `1aadbb635b7a101a3433c073fc1e6944cfa16abd7311892f062dfa66a0d742c7` | 终版论文源稿（v4），sha256 前半 1aadbb635b7a101a；六项结构复算对象 |
| 3 | `01_paper/PAPER_ROUND10_REWRITE_v4.pdf` | 1663881 | `d35e4faa94d9984d742e3511e8661785d8943360d4c8011e7efb22aedae18d9f` | 终版论文渲染件（18 页 A4），字节 1,663,881 |
| 4 | `01_paper/figures/fig1_main_result.png` | 136582 | `7111e0f549990c4a5d64cdc6a7db1e87c9ed3b41c5e32d074a017a0c71edfa7c` | 论文图 1（主线图）图像源文件 |

### 02_repro_pkg（2 件）

| # | 相对路径 | 字节数 | sha256 | 用途 |
|---|---|---|---|---|
| 1 | `02_repro_pkg/REPRO_PKG.tar.gz` | 881923879 | `0703c770f43a12f2a300344272a1e0b59d08fd5f0e1f03e0809b87ac74af0d2e` | 复现包归档（881,923,879 B，sha256 前半 0703c770f43a12f2）；硬链接（inode 与源件相同，未占用额外磁盘） |
| 2 | `02_repro_pkg/manifest.json` | 659203 | `20db8d296ec5c681941d7ffb1b6ff91e95e1c14e7106a7929d4b465a18ec8e1a` | 复现包描述符（4000 文件登记 + entry + tar sha256）；与 REPRO_PKG/manifest.json 同源 |

### 03_evidence（105 件）

| # | 相对路径 | 字节数 | sha256 | 用途 |
|---|---|---|---|---|
| 1 | `03_evidence/_README_before_table_rewrite.md` | 16689 | `1e8e65f89a72e7ca4e072c364ee46b456d5e226aa7d2ca3576be3b8a331d98be` | README 脚本分类表改写前快照 |
| 2 | `03_evidence/_del_plan.json` | 101281 | `dcd4df3dcf9e005b2a3235774029ea1e0fe5aeb44b379d78bc419900fc05b093` | 过程数据/读数快照：_del_plan.json |
| 3 | `03_evidence/_del_plan2.json` | 101278 | `88791d71623b6a1d8968d208b6951aa19047b8adba40513d7455a64f0731a239` | 过程数据/读数快照：_del_plan2.json |
| 4 | `03_evidence/_final_cleanup.json` | 91856 | `2a2492b23999f529761efd6cb291ecdafbc49615786eb279a2af60f6c9093415` | 最终净剔除清单（667 个 / 116,348,539 B） |
| 5 | `03_evidence/_pkg_cleanup_backup.py` | 5162 | `2e79eeda48db440437c7560fd88e2f333108b14b77ff3af07bb79de9e906df1a` | 构建/核对脚本（过程件）：_pkg_cleanup_backup.py |
| 6 | `03_evidence/_restore_plan.json` | 57423 | `97458cc2a6e389ef68898d034a47739e7efcbfa544934404a0c2f279dd30a968` | 回滚还原清单（1183 个） |
| 7 | `03_evidence/_verify_p0_4_stdout.txt` | 631 | `ae4b299dc70eb2ee408fb7d28ddf4dc77fdac6965f239febd1f317d1fb2e000a` | verify_p0_4 脚本 stdout 快照 |
| 8 | `03_evidence/anonymize_hash_map.json` | 1129521 | `af1908026509c229a8a0613a218407d3a73283e5736494a83dd266e81a7c8dd4` | 复现包匿名化 路径/值 哈希映射表 |
| 9 | `03_evidence/baseline_old_draft.json` | 17251 | `cb69115b1ec416c9fd3ca89f60b67b29748a7fd20e6a9edf7713c009e91795ac` | round9 旧稿结构基线（正文 CJK 19723 等） |
| 10 | `03_evidence/batch_add.py` | 2432 | `e5acff2aa46260cfed22ddcd530df4d106619b4116c7e1474b84cb86b1b5772a` | 构建/核对脚本（过程件）：batch_add.py |
| 11 | `03_evidence/build_inputs.py` | 10058 | `2875fb1533efbfdfcffb37e0b7dc2b7310e631d07d4ef4c5b4f8cddc0bf3b660` | 构建/核对脚本（过程件）：build_inputs.py |
| 12 | `03_evidence/build_repro_inputs_inventory.py` | 22100 | `76360a6871b8e0075c43aa621c7411e86583dd55912dfd56a6a18df6212782b2` | 构建/核对脚本（过程件）：build_repro_inputs_inventory.py |
| 13 | `03_evidence/build_repro_inventory.py` | 11374 | `5681468388b04f1c807868bb9f24f81376265bd1165b665fa17b54b642517d83` | 构建/核对脚本（过程件）：build_repro_inventory.py |
| 14 | `03_evidence/build_repro_inventory_md.py` | 9536 | `b471c401bd50a34ad10f0d5a44c3f31e27305857cc2a20ac544c307b9226f80a` | 构建/核对脚本（过程件）：build_repro_inventory_md.py |
| 15 | `03_evidence/build_repro_pkg.py` | 12288 | `cf758811e381e1ebc50bb88f83f6ce4f0c60cd321adc77f3d31d508c5ae1c6d8` | 构建/核对脚本（过程件）：build_repro_pkg.py |
| 16 | `03_evidence/bulk_add_subtrees.py` | 4517 | `1ca3de6f052f26cd6cd69993881345b584311fe33ba6f70fda1d8d3d7d7cf110` | 构建/核对脚本（过程件）：bulk_add_subtrees.py |
| 17 | `03_evidence/compute_offload_rule.md` | 4695 | `264c7ffd2ad056119d2153f5671094177b4ddc868d5518d3b07f9998ce44de4d` | 计算下沉判据与 U1 实例读数 |
| 18 | `03_evidence/failure_taxonomy.json` | 8250 | `cb1b8517e0eac8fd4101aac51059431ca2436b1353d4c00072e225cbc008d803` | 脚本 rc≠0 六类归因 |
| 19 | `03_evidence/fig1_data.json` | 3127 | `99948f0a635bc9b838c944330bb70f11f7d4e8e9307ff03d71f38640c4d5d6e8` | 图 1 的绘图数据 |
| 20 | `03_evidence/fill_gaps.py` | 8910 | `accef983475b4023d01b0f6df85f2792ba2df5d75aa597f65de63c8ab89c171d` | 构建/核对脚本（过程件）：fill_gaps.py |
| 21 | `03_evidence/finalize_readme.py` | 11608 | `2c71d0399bdd78e5cd67437a961072c89b75411cec31d2cd6b3dc0df948f4478` | 构建/核对脚本（过程件）：finalize_readme.py |
| 22 | `03_evidence/hash_converge.py` | 3892 | `dd63105a1fd31e7ef8fdc1f5157e8d9790c7f3b743bac9e42e3011172284f571` | 构建/核对脚本（过程件）：hash_converge.py |
| 23 | `03_evidence/hash_fix.py` | 3829 | `91092be24ea73d4607040ec86e9edbbaffb4fe45a8310e5dd8b76ec02661bf1d` | 构建/核对脚本（过程件）：hash_fix.py |
| 24 | `03_evidence/input_supplements_round2.json` | 1432999 | `90118c77487cf06cf3a6e5b98f1669555badbc691ce33a2026796ae99eb25d29` | 第二轮补输入清单（3742 条） |
| 25 | `03_evidence/inputs_anonymize_check.json` | 338508 | `3aa2c97f5dae81af702c629818292129a9fcd256975f0c4d5d31c00c0e7ce6e3` | 输入件匿名化核对结果 |
| 26 | `03_evidence/make_manifest.py` | 2904 | `4ae6dc854f6de89cf1f00af7640cb4934fe628ff94556dc50b87f65b4798b2d1` | 构建/核对脚本（过程件）：make_manifest.py |
| 27 | `03_evidence/make_taxonomy.py` | 7757 | `827cd1ee93962c3398d7f946fbf11297abb84c90fcac2af77ff3309bbd7b50a0` | 构建/核对脚本（过程件）：make_taxonomy.py |
| 28 | `03_evidence/map_part1.md` | 3295 | `23c964e5b4ad692e3defe7d9b97182ec11115558c5d7104c1411226f1e2a294b` | 旧稿→新稿 行号映射（part1） |
| 29 | `03_evidence/map_part2.md` | 2812 | `b1f19854d1c0ce606a6c1f49d13814ed21aa59ce0883702252a1f5bc3a058425` | 旧稿→新稿 行号映射（part2） |
| 30 | `03_evidence/map_part3.md` | 3093 | `333eaf0ed37cff0858f5b5403ef35697762b6e2c5d6509c6d84472545ae47d54` | 旧稿→新稿 行号映射（part3） |
| 31 | `03_evidence/map_part4.md` | 6096 | `b66c4147d5c75995e1e0d290f525dc3ab124390cfc4d8021a991ef100709b36e` | 旧稿→新稿 行号映射（part4） |
| 32 | `03_evidence/map_part5.md` | 5275 | `a22be185c60dfed24fab319ccdf2b7546ffbb21bf5b497bf7c41b35d831f2c9e` | 旧稿→新稿 行号映射（part5） |
| 33 | `03_evidence/merge_report.md` | 4667 | `85400da7754a749c339b491422ec2fb654426dc1c6eb3e8cbd21ed491024f62a` | 分节合并报告 |
| 34 | `03_evidence/p3_residual_analysis.json` | 6405 | `f19573ffecb916c61232f80c96715810622026d61154bc09e841508b4b85595d` | 匿名化 P3 残余命中分类（numeric vs identifier） |
| 35 | `03_evidence/paper_pkg_consistency.md` | 8655 | `2a87a836cb05f3c7b3b3aaf215dae3805698c4bd716f4e145849c1e3f63d1edb` | 论文 v3 陈述 × 复现包实物 逐条一致性核对表 |
| 36 | `03_evidence/paper_ref_fix.py` | 4220 | `54aa2487864f747322314d9854c5808379a445950ee90081d35e42e7ab6c2e11` | 构建/核对脚本（过程件）：paper_ref_fix.py |
| 37 | `03_evidence/part5_readings.json` | 687 | `14affbfa4c693a5e8bbf7911203776f2d9ab47d413a15b3b65a991105e2ce8da` | 全文读数表抽取（part5） |
| 38 | `03_evidence/part5_structure.json` | 3156 | `7c9f93c895ea37bcd7fa8e05c59f3ea203c063c16bb80697c2d7b02a395d2e40` | 全文结构抽取（part5） |
| 39 | `03_evidence/path_bench.json` | 9891 | `37267ffca7006e1c1dd4a5ddbb5ab4ecee8763bbdf4d5a1b1ce5b23a6950ca5f` | 三通道（scp/百度中转/tailscale）传输速率实测与选路 |
| 40 | `03_evidence/path_bench_raw/bench_all.json` | 2537 | `747c7a8a2f94e0ddd3130db2acb6003c8c7a89cb0ad862f478a593e26c30b641` | 三通道测速原始输出（bench_all.json） |
| 41 | `03_evidence/path_bench_raw/bench_scp.json` | 1042 | `46c2b25249c7480b9064195f11192cfda51757b81f96bce96a4d72a1adcc3b64` | 三通道测速原始输出（bench_scp.json） |
| 42 | `03_evidence/path_bench_raw/bench_ts3.json` | 812 | `13b42e07744dc1c8c988699fd33e10f05b99a651ad544b1802d57145f2f9a782` | 三通道测速原始输出（bench_ts3.json） |
| 43 | `03_evidence/pkg_cleanup.py` | 5162 | `2e79eeda48db440437c7560fd88e2f333108b14b77ff3af07bb79de9e906df1a` | 剔除执行脚本（判据写在 docstring） |
| 44 | `03_evidence/pkg_cleanup_removed.json` | 103485 | `61a35849bf0a06b8cdbb5937fc86bf81acd567c899ef6d021891b75de92770d5` | 剔除清单（逐文件） |
| 45 | `03_evidence/pkg_cleanup_report.md` | 6156 | `31bd31537eb36c92940903e7880c7dcaa28c6d5aa9354d7f544cac7ab981d84c` | 包内误入内容剔除报告（判据、回滚、净剔除 667 文件） |
| 46 | `03_evidence/pkg_opened_files.json` | 11177128 | `d2b00412da450221afe3b926100159222b5743ccd3ecf9757fe28cbae4dc557d` | 53 脚本 strace 实跑的 opened/missing/dirs_listed 全量 |
| 47 | `03_evidence/r2_tools.py` | 3738 | `23466decf0c64f557279eaae2b15eab7d8ab5fe02b4b617a9c080da649158425` | 构建/核对脚本（过程件）：r2_tools.py |
| 48 | `03_evidence/recheck_inputs_anon.py` | 5262 | `223aaf505aaa6b8e91f7a1a1a54735a287abf1816087072615066e77c9d2067a` | 构建/核对脚本（过程件）：recheck_inputs_anon.py |
| 49 | `03_evidence/recompute_after_merge.json` | 3142 | `b6be6f8e9e45f152090c0a57e38f67acec6c14d58670b43fbbf042874be9dd1a` | 合并后结构复算读数 |
| 50 | `03_evidence/recompute_v2.json` | 3145 | `a3606c48997452ccf6f75ff0a76d8c6681412e2f6a6288f00a4606b6a738d4a7` | 论文 v2 六项结构复算结果（历史） |
| 51 | `03_evidence/recompute_v3.json` | 3145 | `2deea34e9485c94a06a5e28018db6908ad25ac7cadd3236246a1d906fe5c1340` | 论文 v3 六项结构复算结果（overall_pass=True） |
| 52 | `03_evidence/removed_scripts/N1/verify_n1.py` | 13186 | `06abb84283d740a7c54d60e267f278009fd2527a604882731f87fc533f0a007e` | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 53 | `03_evidence/removed_scripts/ORG/recompute_orch_acceptance.py` | 4225 | `63a2c14a6a9493926a1b2b8bd1b9e028c754eef0223df2d2011242795caf99ce` | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 54 | `03_evidence/removed_scripts/PAPER/verify_paper.py` | 25382 | `d9183cad2ad3542823e2e12ec1b9131a45366952a8edf98a4e22c6cf55535acf` | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 55 | `03_evidence/removed_scripts/PAPER/verify_paper_20261228.py` | 25391 | `20af14d04798f18a5759c2ae863837ea0a9340bcbc34b5b126b73a977150c9a3` | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 56 | `03_evidence/removed_scripts/PAPER_20261230/verify_paper_new_draft_derived.py` | 25357 | `ecbf0349a617047924991e2d5aa82f98bc90d57477dbb934bcdb82c90eae7691` | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 57 | `03_evidence/removed_scripts/PAPER_RULES/patches/verify_p0_4.py` | 11862 | `e6db07d5f00eda2e2f17daa17359aacd335a1de8eb75fadb30293c6483357e22` | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 58 | `03_evidence/removed_scripts/S1/verify_s1_numbers.py` | 4134 | `0fc5e63c5ad3050cd3c8d545fc6016d4a716515879f924aa0156c70b364a0ce7` | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 59 | `03_evidence/removed_scripts/VIZ/verify.py` | 39167 | `acbba2973e389ea07bf1801916feaed375dab1a0a94e1ecf987a0368b1b389e9` | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 60 | `03_evidence/removed_scripts/recompute_assets_index.py` | 5264 | `12cf53607c084ce1d494ea6727e39cd0374870e227a0276407534af228f8313d` | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 61 | `03_evidence/removed_scripts/verify_round9.py` | 29861 | `a1189da65e5657c13411ffc05ad919c4e98a332a1aa49cb5282119d9239eee52` | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 62 | `03_evidence/removed_scripts_v20261231.json` | 4912 | `f471dbf411a85c5d71a5344e02831b24804f53a42ca6a7aecb28b1d24a521aa6` | 移出 10 个脚本的账本（sha256 移出前后一致、理由） |
| 63 | `03_evidence/render_repro_inputs_inventory_md.py` | 6663 | `da7503a73889f3f9615b2887adcfef4d18a9ead261b9047ea52ce06942bb0cf6` | 构建/核对脚本（过程件）：render_repro_inputs_inventory_md.py |
| 64 | `03_evidence/render_v2_check.txt` | 11793 | `ad506d0e0c75ba1c17f6e43cb07dda3ca917d233dfc8caa4c0c3dbddb7a14075` | PDF v2 自检输出（历史） |
| 65 | `03_evidence/render_v3_check.txt` | 11851 | `94c1ecca01362b46f2a43b03e1af81abfaf159e67d3e979f5f756fc548defe11` | PDF v3 自检输出（页数/解码/CJK/图片） |
| 66 | `03_evidence/repro_inputs_inventory.json` | 296236 | `a374316a0959f37386f5ed6c6f7533d7126e91d36f31e9d81981a4fbcc693ada` | 复现输入盘点原始数据 |
| 67 | `03_evidence/repro_inputs_inventory.md` | 76743 | `30dfa7cad47d4e7239389b5280f7e2568af6183df0850e281976a2fdd7e1b852` | 复现输入盘点报告 |
| 68 | `03_evidence/repro_inventory.json` | 261425 | `f057c3a75a993134cc6f6301fee358f476169e6d17a6d6312fc28dddbc3840b6` | 复现包盘点原始数据 |
| 69 | `03_evidence/repro_inventory.md` | 12299 | `c33725e75ea37b3731198bffa1efe5527f16ac0544debecdb2e26a891a00eed3` | 复现包盘点报告 |
| 70 | `03_evidence/repro_pkg_report.md` | 3522 | `7edc9c02116844b82e29914753cf1c45dd5af40cd433aac27ea91ba2189f4461` | 复现包构建/收口总报告 |
| 71 | `03_evidence/rewrite_readme_table.py` | 8798 | `f16713ca06f8e00c4896b4c68934568ac96a1105da3d96515f1100eaaec9c082` | 构建/核对脚本（过程件）：rewrite_readme_table.py |
| 72 | `03_evidence/rollback_bulk.py` | 1077 | `90f8ef9df3e9ca9feea9b328edc01f954ce932423326cebece4d6ac7eaef3ba3` | 构建/核对脚本（过程件）：rollback_bulk.py |
| 73 | `03_evidence/run_matrix_v2.py` | 3396 | `f0d44eaf969771b394b2fbf89b08d793c052039782b6362b73adcf1360bd66a4` | 脚本矩阵运行器 _v2 |
| 74 | `03_evidence/run_matrix_v3.py` | 3552 | `1b5b29d6d82e1afe4c4ac3f8b4ef512fd71c6fa8963dabe6e6e10275c80c625b` | 脚本矩阵运行器 _v3 |
| 75 | `03_evidence/run_matrix_v4.log` | 3698 | `580ff2b3e75bf970f7a84d7aa4f7fe208fce52a71f781c3360bbb23e3491545c` | 脚本矩阵 v4 运行日志 |
| 76 | `03_evidence/run_matrix_v4.py` | 3928 | `072b67569d1a7ed2b2d6b8d0627dc8904e1465d7525eb6d224f935f75f7e900d` | 脚本矩阵运行器 _v4 |
| 77 | `03_evidence/run_matrix_v5.py` | 4359 | `46767d0e9fdb3bfac9483aaab9cd09f48b00e394f214c220b53888584d2cdbdb` | 脚本矩阵运行器 _v5 |
| 78 | `03_evidence/run_matrix_v6.py` | 5339 | `2a16248424d7a906eb8820948a17d57ff3ce517db1d85dce3ad2e00b70b79000` | 脚本矩阵运行器 _v6 |
| 79 | `03_evidence/run_matrix_v7.py` | 7161 | `853ff4dd41a08baf423ee49f1be1060ba3be3f0a4a2cb50248fac8c795732896` | 脚本矩阵运行器 _v7 |
| 80 | `03_evidence/script_run_matrix.json` | 20409 | `1aa523a434d0b146aca7d73902702ac3f0cb397fc90dcfc790a7756786474b76` | 脚本跑测矩阵 v1 结果（历史版本） |
| 81 | `03_evidence/script_run_matrix_v2.json` | 59855 | `06aba901c8bf14e9106505037dba29252f0eb4b908328d1bcf679aa6d2d2ad21` | 脚本跑测矩阵 _v2 结果（历史版本） |
| 82 | `03_evidence/script_run_matrix_v3.json` | 57514 | `63286e5d612c9322750a5fb19b1c7bea6a453023b28a2bd09164d505056811cf` | 脚本跑测矩阵 _v3 结果（历史版本） |
| 83 | `03_evidence/script_run_matrix_v4.json` | 55148 | `58a3118bca8a108ca22eb87f8161c06627ab61e51a4f0c28e8098cd428d57d0f` | 脚本跑测矩阵 _v4 结果（历史版本） |
| 84 | `03_evidence/script_run_matrix_v4.partial.json` | 54714 | `51474d2ae42b52f9792514da82ff3b77b89caa750274ce9f0874db952eddecba` | 脚本跑测矩阵 _v4.partial（中途 partial 快照） |
| 85 | `03_evidence/script_run_matrix_v5.json` | 42337 | `aefdc7e2ca8e7edcc8bbd2673d072833a8e14005fa546022b83a5f620b9ab39d` | 脚本跑测矩阵 _v5 结果（历史版本） |
| 86 | `03_evidence/script_run_matrix_v5.partial.json` | 41682 | `8afd759599137aacf6914abb99f24fcd721aabfeb026b470324a314f3f375d05` | 脚本跑测矩阵 _v5.partial（中途 partial 快照） |
| 87 | `03_evidence/script_run_matrix_v6.json` | 43264 | `57e5a1f9957355562c8b5c2158ab71df5d630d6a2e2dec061714dafb0cd37eec` | 脚本跑测矩阵 _v6 结果（历史版本） |
| 88 | `03_evidence/script_run_matrix_v6.partial.json` | 42139 | `17bc9b60806f93ddbbeb3ddd81f96e9ce926cf653bbe86988736f90814e0d1f2` | 脚本跑测矩阵 _v6.partial（中途 partial 快照） |
| 89 | `03_evidence/script_run_matrix_v7.json` | 45785 | `c655b5901388b1d109db262d95a61d38720cce2e4739ecc9f84e929ad6ca6363` | 43 个复算脚本跑测矩阵终版：42 包内 rc=0 + 1 外部资产（U1） |
| 90 | `03_evidence/script_run_matrix_v7.partial.json` | 44151 | `16345a2e39b6f62a7dba09025fa750eeaed4ead93032b0afa5422b370e3ac8fa` | 脚本跑测矩阵 _v7.partial（中途 partial 快照） |
| 91 | `03_evidence/sidecar_anonymize_check.json` | 77391 | `401aa222576a28de434f32dafcdd4661cabd029d7da8580a7ea1e5e1ca4d0fc5` | 88 sidecar 改写前后逐字段相等核对 |
| 92 | `03_evidence/trace_opened.log` | 4998 | `bf1365747fe51c6429f98a0d704ddb9e02284df211a53b5da2d267786c546ab7` | strace 采集日志 |
| 93 | `03_evidence/trace_opened.py` | 4807 | `7b3acb1babf2b9c5fedefbdf1c71c72bfe8551675a8e68faab385725eb391596` | strace 采集脚本（判断脚本是否读某文件） |
| 94 | `03_evidence/u1_<HOST>_result.json` | 29811 | `0888e03a683c4ced47abe1481981c39ad16e16a3d85d13cb115bc221bcec89cd` | U1 在 <HOST> 工作站实跑的原始结果登记 |
| 95 | `03_evidence/u1_gpu_ws_results/u1_results.json` | 26511 | `e899f37eb85f5ce7192752844709669cf09915c1e9b9fbb34f9c0e446a064852` | U1 GPU 工作站原始结果文件 |
| 96 | `03_evidence/u1_gpu_ws_results/u1_stderr.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | U1 GPU 工作站 stderr |
| 97 | `03_evidence/u1_gpu_ws_results/u1_stdout.txt` | 6850 | `f3a7aa1da3507b3664494fb153bb8df089ebef06e757be54044d86f30c182790` | U1 GPU 工作站 stdout |
| 98 | `03_evidence/u1_ws_result.json` | 29811 | `0888e03a683c4ced47abe1481981c39ad16e16a3d85d13cb115bc221bcec89cd` | U1 外部资产运行结果登记（GPU 工作站 device=cuda，rc=0，122.3s） |
| 99 | `03_evidence/verify_pkg_result.json` | 52910 | `8c3e1284ef36e7e55fb92a95dddc79aef7fd63ec2436156b62cfa3aa51cbfd18` | 五项校验 v1 结果（历史版本） |
| 100 | `03_evidence/verify_pkg_result_v2.json` | 13624 | `a751fcf2a6fc7ff057257983c27291d6a7b07803277668d17dc761e3d15515f3` | 五项校验 _v2 结果（历史版本） |
| 101 | `03_evidence/verify_pkg_result_v3.json` | 36809 | `87909259f283c2796e77a414a14a20e7fcb4d931ff94f5d0d52abcfe20de054e` | 五项校验 _v3 结果（历史版本） |
| 102 | `03_evidence/verify_pkg_result_v4.json` | 368597 | `f3ea3ed727d93369441f51804bb52feecaf02dabb80409598b42706c8d8edd32` | 五项校验 _v4 结果（历史版本） |
| 103 | `03_evidence/verify_pkg_result_v5.json` | 369508 | `eab351e2c24878d4edac3a14e5524661b29c3303b3738a630b132825b4628e3b` | 五项校验 _v5 结果（历史版本） |
| 104 | `03_evidence/verify_pkg_result_v7.json` | 369648 | `e44b11f7ac20835dccff5a1954fc3c32c151c36f18dfa90f1272e9f739db5a5d` | 复现包五项校验终版结果（P1..P5 全 PASS，overall PASS，exit 0） |
| 105 | `03_evidence/verify_v4_stdout.txt` | 644 | `a205e4b6b916f09755fd8900dccee8f18883e62f3aa97a6f6d94b9a99121d11f` | v4 校验脚本 stdout 快照 |

### 04_verify（33 件）

| # | 相对路径 | 字节数 | sha256 | 用途 |
|---|---|---|---|---|
| 1 | `04_verify/NEG_CONTROL.json` | 3652 | `434766809785c8df7b8e066fa3bcb809d3f9a4c7eb13e219ca692bfeb8cdb49b` | 阴性对照结果（负例包应被拦下 FAIL） |
| 2 | `04_verify/NEG_CONTROL.md` | 4012 | `49511be724b3ab215efa433286fa574c9f8c38ee963c1aec54727c9a7a81c1ef` | 阴性对照说明 |
| 3 | `04_verify/POS_CONTROL.json` | 3131 | `db35bde4a46399bfab449abe06dda0a4211e0d83bce6e0732865e32089d8e304` | 阳性对照结果（正例包应五项 PASS） |
| 4 | `04_verify/POS_CONTROL.md` | 628 | `92bf320feee751b771eedb325362fb8c20e99ffb99ce00125d31fb50a698ad1c` | 阳性对照说明 |
| 5 | `04_verify/check_v2.py` | 4547 | `0a22526f0d9705e6063166eccbec7e6a57ee2b335aa04cb0e2dc014655f0c370` | PDF v2 自检脚本（历史） |
| 6 | `04_verify/check_v3.py` | 4547 | `0a668b244d55a1da9d1836e3804d1792ce5e858094f67ec7935529deb0a4089b` | PDF v3 自检脚本（页数/每页解码/CJK 字体与覆盖/图片/末页参考） |
| 7 | `04_verify/make_fig1.py` | 8319 | `fc59ced6f8ded70ac4b4760d181abbbadf33eaf335851f92063de0dd456320d1` | 生成主线图 fig1_main_result.png |
| 8 | `04_verify/merge_parts.py` | 5314 | `26f23b33d2a44fc87f490d1b3df6ee0de458da0f0b8265677ec861cf966fb033` | 分节 markdown 合并脚本 |
| 9 | `04_verify/pick_path.py` | 6784 | `3f8e3813fa2344a0e2dcd839a5ae5cfa0e695532168895e16a2fb27debf764cd` | 三通道速率实测与选路查询（path_bench.json） |
| 10 | `04_verify/pkg_neg/FAILURES.md` | 312 | `5f502aff39cec14bc5b2e8ca53695f0f0bdcc9e8498565f88830c4dc0d3aea36` | 阴性对照样例包文件（FAILURES.md） |
| 11 | `04_verify/pkg_neg/README.md` | 984 | `04c0e93a12c3429c9e90dbf8ad7bbdbabf2f606facb21ea5efe97ac5ed51168d` | 阴性对照样例包文件（README.md） |
| 12 | `04_verify/pkg_neg/data/measurements.json` | 160 | `1b9b3af525520575b2d73adfd14bcde1e680ed37b9230e3f77dfe251df9e61a7` | 阴性对照样例包文件（data/measurements.json） |
| 13 | `04_verify/pkg_neg/figures/fig1.png` | 73 | `c83cc580664e5cc073419771a026afc5a1cc00846a57480e874c690b9b6cfbab` | 阴性对照样例包文件（figures/fig1.png） |
| 14 | `04_verify/pkg_neg/manifest.json` | 891 | `b06ff83dadba726c0750337b4b3ac1c3f2c56d911fc8c430976a85a35af32b27` | 阴性对照样例包文件（manifest.json） |
| 15 | `04_verify/pkg_neg/notes/leak.md` | 64 | `b53690c8c8d0e53fa41067801594520ee0ff02174e03264261e462da226905fb` | 阴性对照样例包文件（notes/leak.md） |
| 16 | `04_verify/pkg_neg/run.py` | 782 | `9fb163c86bfbd869bd3bad4bdb4ccfa48c810c077c9591b386b85516f4510bad` | 阴性对照样例包文件（run.py） |
| 17 | `04_verify/pkg_neg.json` | 3304 | `6ad802f29ca6fc25b1fd7a1e041943b87ca0965451a15325e87e0055bf166952` | 阴性对照样例包校验输出 |
| 18 | `04_verify/pkg_neg.tar.gz` | 1785 | `de0420e720d91a8fc7178fe1f904b7e4a2141c94f0279af840de47d4785c0fee` | 阴性对照样例包归档（校验用） |
| 19 | `04_verify/pkg_pos/FAILURES.md` | 373 | `7e89c8c8835070c4d553afadc8fff3b11ed98d834ce56d4ec0cd98e234bcbf8b` | 阳性对照样例包文件（FAILURES.md） |
| 20 | `04_verify/pkg_pos/README.md` | 984 | `04c0e93a12c3429c9e90dbf8ad7bbdbabf2f606facb21ea5efe97ac5ed51168d` | 阳性对照样例包文件（README.md） |
| 21 | `04_verify/pkg_pos/data/measurements.json` | 160 | `1b9b3af525520575b2d73adfd14bcde1e680ed37b9230e3f77dfe251df9e61a7` | 阳性对照样例包文件（data/measurements.json） |
| 22 | `04_verify/pkg_pos/figures/fig1.png` | 73 | `c83cc580664e5cc073419771a026afc5a1cc00846a57480e874c690b9b6cfbab` | 阳性对照样例包文件（figures/fig1.png） |
| 23 | `04_verify/pkg_pos/manifest.json` | 901 | `0f22e5620286ba8f46e833d0cccacda2e98b02a601b1b8cb6af8da1d8ff5ce50` | 阳性对照样例包文件（manifest.json） |
| 24 | `04_verify/pkg_pos/run.py` | 782 | `9fb163c86bfbd869bd3bad4bdb4ccfa48c810c077c9591b386b85516f4510bad` | 阳性对照样例包文件（run.py） |
| 25 | `04_verify/pkg_pos.json` | 2860 | `b47894b04b31b2ede3bc22b820a6810586d6791975cb8413c565e9a4a526f595` | 阳性对照样例包校验输出 |
| 26 | `04_verify/pkg_pos.tar.gz` | 1687 | `d6a1037cb053b66cc3500aac56282cdd3e0f2c773e18f96076d4b0bbdcaef0e7` | 阳性对照样例包归档（校验用） |
| 27 | `04_verify/recompute_structure.py` | 11325 | `fce3b88856a06c46ff09d0bac52abfe08d841bfc32dc72bdd9bd13325dec483e` | 论文六项结构机械量复算（结果子节/表格行/正文比/图/摘要/泄露） |
| 28 | `04_verify/render_v2.py` | 3876 | `ec9fb451c87c7e780ffb1549bf76cd30f94b6bd1bd71f54f043d38583e6d070f` | 渲染链 v2（历史） |
| 29 | `04_verify/render_v3.py` | 3876 | `03bb8583b0aa8aa9a12d19adcdde62b8fd2372dd3ee74a4ca2d184cf2872740a` | md→html→pdf 渲染链 v3 |
| 30 | `04_verify/rewrite_v2.py` | 5272 | `4cf5d091216c26c5c000391c2ab16716868d7a3e469760d958d34c1f52c98678` | v2 重写执行脚本（历史） |
| 31 | `04_verify/run_matrix_v7_delivery.py` | 7195 | `1e7a01288543c199f6d7acfdf7ba9c8cfa883667749788e54068be05f1267a54` | 43 脚本矩阵复跑器（干净副本；输出落 scratch/script_run_matrix_rerun.json；与 evidence/run_matrix_v7.py 同源、仅改输出与工作目录） |
| 32 | `04_verify/verify_asset_index.py` | 968 | `19602b697a40e0842c2653c86701898d188a13340e2fde3daefa0fc84977183c` | 交付根自校验：逐行解析五个 INDEX.md 的 路径/字节/sha256 并与磁盘实算比对，rc=0 为全一致 |
| 33 | `04_verify/verify_package.py` | 27773 | `26995d31ec0cc01208dd313b3e67df9a760b46281954a1e80d0eef98cd4317d9` | 复现包五项校验脚本（P1 完整性/P2 可跑性/P3 匿名化/P4 校验/P5 诚实），rc=0 为全过 |

### 05_cognition（4 件）

| # | 相对路径 | 字节数 | sha256 | 用途 |
|---|---|---|---|---|
| 1 | `05_cognition/SKILL_repro-pkg-closure-delegation.md` | 7476 | `d2331657de21ac738936dbd8a41fac79959a39e2ff04f7a6e42df6c8667d711b` | 技能快照：repro-pkg-closure-delegation（SKILL.md） |
| 2 | `05_cognition/cognition-20270101-repro-pkg-closure-and-delegated-execution.md` | 12136 | `00b356e9aa7a86bbe913be72ae86af97250baae634db754bedd7d850e44c0c0a` | 认知节点快照：复现包收口与委托执行（vault 节点原件在工作区，本件只读快照） |
| 3 | `05_cognition/hub-net-202612.md` | 81682 | `f8eae950ea0a3d2c6778dc7ea517d1c939035a515af0fe628178889f73f8f064` | 第二大脑拓扑 hub（2026-12 月）快照，本节点 relations 挂接目标 |
| 4 | `05_cognition/hub-net-202701.md` | 460 | `fa52a410af915dd6e71f5984d15f483e754cd36a248c613f0bf1f61f2ce77c34` | 第二大脑拓扑 hub（2027-01 月）快照，本节点 relations 挂接目标 |