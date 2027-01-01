# 03_evidence_sanitized INDEX

> 本表 `副本字节 / 副本 sha256` 可在本仓库直接复算（`verify_published_index.py` 逐行核）。
> `原件字节 / 原件 sha256` 对应交付方原件（DELIVERY_20270101 下同名文件），**原件不在本仓库**。
> `替换处数` 为脱敏替换的标识 token 次数（规则与占位符含义见根目录 `PATH_MAP.md`）。

| # | 相对路径 | 副本字节 | 副本 sha256 | 原件字节 | 原件 sha256 | 替换处数 | 用途 |
|---|---|---|---|---|---|---|---|
| 1 | `_README_before_table_rewrite.md` | 16725 | `dc5a830f4b55f7b4b1f8bae170bac0def11be973371e0010b51efe536e14f0b7` | 16689 | `1e8e65f89a72e7ca4e072c364ee46b456d5e226aa7d2ca3576be3b8a331d98be` | 9 | README 脚本分类表改写前快照 |
| 2 | `_del_plan.json` | 101281 | `dcd4df3dcf9e005b2a3235774029ea1e0fe5aeb44b379d78bc419900fc05b093` | 101281 | `dcd4df3dcf9e005b2a3235774029ea1e0fe5aeb44b379d78bc419900fc05b093` | 0 | 过程数据/读数快照：_del_plan.json |
| 3 | `_del_plan2.json` | 101278 | `88791d71623b6a1d8968d208b6951aa19047b8adba40513d7455a64f0731a239` | 101278 | `88791d71623b6a1d8968d208b6951aa19047b8adba40513d7455a64f0731a239` | 0 | 过程数据/读数快照：_del_plan2.json |
| 4 | `_final_cleanup.json` | 91856 | `2a2492b23999f529761efd6cb291ecdafbc49615786eb279a2af60f6c9093415` | 91856 | `2a2492b23999f529761efd6cb291ecdafbc49615786eb279a2af60f6c9093415` | 0 | 最终净剔除清单（667 个 / 116,348,539 B） |
| 5 | `_pkg_cleanup_backup.py` | 5119 | `de9009694467045447e80ba31823519508586d42a44737637ebb45bd34133582` | 5162 | `2e79eeda48db440437c7560fd88e2f333108b14b77ff3af07bb79de9e906df1a` | 1 | 构建/核对脚本（过程件）：_pkg_cleanup_backup.py |
| 6 | `_restore_plan.json` | 57423 | `97458cc2a6e389ef68898d034a47739e7efcbfa544934404a0c2f279dd30a968` | 57423 | `97458cc2a6e389ef68898d034a47739e7efcbfa544934404a0c2f279dd30a968` | 0 | 回滚还原清单（1183 个） |
| 7 | `_verify_p0_4_stdout.txt` | 616 | `c2673bf5355c319be92cad8e8ee1ea54fd96ed9a1c316acb685dd468ff7fcb0c` | 631 | `ae4b299dc70eb2ee408fb7d28ddf4dc77fdac6965f239febd1f317d1fb2e000a` | 3 | verify_p0_4 脚本 stdout 快照 |
| 8 | `anonymize_hash_map.json` | 1129596 | `22354f4953a1380f3ebb9238bbdaa242281f5c742ea8c7835f32f7a28f978397` | 1129521 | `af1908026509c229a8a0613a218407d3a73283e5736494a83dd266e81a7c8dd4` | 15 | 复现包匿名化 路径/值 哈希映射表 |
| 9 | `baseline_old_draft.json` | 17328 | `980edb607604819533381f88dd4523c1b48355139040be336d7b7759a0c8d318` | 17251 | `cb69115b1ec416c9fd3ca89f60b67b29748a7fd20e6a9edf7713c009e91795ac` | 151 | round9 旧稿结构基线（正文 CJK 19723 等） |
| 10 | `batch_add.py` | 2427 | `8cb29e2f928f4c5fa40713088ecb4fc6afeb4dd94af82e6ad2d5eb8060259034` | 2432 | `e5acff2aa46260cfed22ddcd530df4d106619b4116c7e1474b84cb86b1b5772a` | 1 | 构建/核对脚本（过程件）：batch_add.py |
| 11 | `build_inputs.py` | 9992 | `acee345a663291b55812fae0eced6477d941dabc16b7f153fd6fcfc268a6951e` | 10058 | `2875fb1533efbfdfcffb37e0b7dc2b7310e631d07d4ef4c5b4f8cddc0bf3b660` | 50 | 构建/核对脚本（过程件）：build_inputs.py |
| 12 | `build_repro_inputs_inventory.py` | 21921 | `4a7a526979369bcf09bb2ed33e8f89cb40ac95d59bbc8f208261a6e7fd1ee27f` | 22100 | `76360a6871b8e0075c43aa621c7411e86583dd55912dfd56a6a18df6212782b2` | 69 | 构建/核对脚本（过程件）：build_repro_inputs_inventory.py |
| 13 | `build_repro_inventory.py` | 11314 | `ac805d4430ddbf01de8e145f37344cd4b9cc4f6645e54675f7251b2e3924fa34` | 11374 | `5681468388b04f1c807868bb9f24f81376265bd1165b665fa17b54b642517d83` | 21 | 构建/核对脚本（过程件）：build_repro_inventory.py |
| 14 | `build_repro_inventory_md.py` | 9440 | `cd8dcd3d31867b8065fc85c04b7b91ec93a02f4c08f5acdf50ebff5bb0972205` | 9536 | `b471c401bd50a34ad10f0d5a44c3f31e27305857cc2a20ac544c307b9226f80a` | 40 | 构建/核对脚本（过程件）：build_repro_inventory_md.py |
| 15 | `build_repro_pkg.py` | 12193 | `e19c9626c73b7d4e36e7da3ae7fc2d22294dd9a156f158822ce239f834fe7e4e` | 12288 | `cf758811e381e1ebc50bb88f83f6ce4f0c60cd321adc77f3d31d508c5ae1c6d8` | 30 | 构建/核对脚本（过程件）：build_repro_pkg.py |
| 16 | `bulk_add_subtrees.py` | 4454 | `35a08314c9eb6213c40cb9b4dd55f6c7f41416d917198e46e9d27c814a93230a` | 4517 | `1ca3de6f052f26cd6cd69993881345b584311fe33ba6f70fda1d8d3d7d7cf110` | 5 | 构建/核对脚本（过程件）：bulk_add_subtrees.py |
| 17 | `compute_offload_rule.md` | 4741 | `abf1414588bd1aff4b0c91b427424ab26cdb4ffbdb9e30d10759dec0192f43e8` | 4695 | `264c7ffd2ad056119d2153f5671094177b4ddc868d5518d3b07f9998ce44de4d` | 23 | 计算下沉判据与 U1 实例读数 |
| 18 | `failure_taxonomy.json` | 8315 | `866d1e95a784b8291c39d4f0419ed05089f354bb33e93ae9d09e9e1316c6184f` | 8250 | `cb1b8517e0eac8fd4101aac51059431ca2436b1353d4c00072e225cbc008d803` | 14 | 脚本 rc≠0 六类归因 |
| 19 | `fig1_data.json` | 3127 | `99948f0a635bc9b838c944330bb70f11f7d4e8e9307ff03d71f38640c4d5d6e8` | 3127 | `99948f0a635bc9b838c944330bb70f11f7d4e8e9307ff03d71f38640c4d5d6e8` | 0 | 图 1 的绘图数据 |
| 20 | `fill_gaps.py` | 8837 | `d6a2706599114f4fccc398ea1ad55bb5cf2f27d266a53650ccfd540ff4c549f1` | 8910 | `accef983475b4023d01b0f6df85f2792ba2df5d75aa597f65de63c8ab89c171d` | 13 | 构建/核对脚本（过程件）：fill_gaps.py |
| 21 | `finalize_readme.py` | 11562 | `5cac22277cfe0bc3286effdc2d42498a1f04ed7319b5fdbbc11486cf39c25a9e` | 11608 | `2c71d0399bdd78e5cd67437a961072c89b75411cec31d2cd6b3dc0df948f4478` | 14 | 构建/核对脚本（过程件）：finalize_readme.py |
| 22 | `hash_converge.py` | 3849 | `2317994d6ec84a0b9688ed6541d069722316d733a2933c10aa0168d01a1669bc` | 3892 | `dd63105a1fd31e7ef8fdc1f5157e8d9790c7f3b743bac9e42e3011172284f571` | 1 | 构建/核对脚本（过程件）：hash_converge.py |
| 23 | `hash_fix.py` | 3786 | `bec275a5f41aa4e94cebe0cfbd2f6628b7961bd47f3c7e99d72c03a9a69da5d1` | 3829 | `91092be24ea73d4607040ec86e9edbbaffb4fe45a8310e5dd8b76ec02661bf1d` | 1 | 构建/核对脚本（过程件）：hash_fix.py |
| 24 | `input_supplements_round2.json` | 1451709 | `1a036c82301cb1fa5e56f80cc1e043f77eae9e5d929176ec418c5e53c4565548` | 1432999 | `90118c77487cf06cf3a6e5b98f1669555badbc691ce33a2026796ae99eb25d29` | 3742 | 第二轮补输入清单（3742 条） |
| 25 | `inputs_anonymize_check.json` | 342799 | `47ebfa95a1df51e599325f6330aa0317da166388a132d799918a3f55465abb38` | 338508 | `3aa2c97f5dae81af702c629818292129a9fcd256975f0c4d5d31c00c0e7ce6e3` | 931 | 输入件匿名化核对结果 |
| 26 | `make_manifest.py` | 2861 | `dfdd453450a992d6f1e96233690ef5c759ea4724a4cd63f12512fd986dcd6089` | 2904 | `4ae6dc854f6de89cf1f00af7640cb4934fe628ff94556dc50b87f65b4798b2d1` | 1 | 构建/核对脚本（过程件）：make_manifest.py |
| 27 | `make_taxonomy.py` | 7764 | `b507a817981020ef5e2583ca95eaefb3d4a297adb16ee203dd77522f039299f0` | 7757 | `827cd1ee93962c3398d7f946fbf11297abb84c90fcac2af77ff3309bbd7b50a0` | 12 | 构建/核对脚本（过程件）：make_taxonomy.py |
| 28 | `map_part1.md` | 3295 | `23c964e5b4ad692e3defe7d9b97182ec11115558c5d7104c1411226f1e2a294b` | 3295 | `23c964e5b4ad692e3defe7d9b97182ec11115558c5d7104c1411226f1e2a294b` | 0 | 旧稿→新稿 行号映射（part1） |
| 29 | `map_part2.md` | 2819 | `edd9a207c5c432ca26eea4af6022dc9b136e608e43b1eb4ad917b97baac5c96f` | 2812 | `b1f19854d1c0ce606a6c1f49d13814ed21aa59ce0883702252a1f5bc3a058425` | 5 | 旧稿→新稿 行号映射（part2） |
| 30 | `map_part3.md` | 3093 | `333eaf0ed37cff0858f5b5403ef35697762b6e2c5d6509c6d84472545ae47d54` | 3093 | `333eaf0ed37cff0858f5b5403ef35697762b6e2c5d6509c6d84472545ae47d54` | 0 | 旧稿→新稿 行号映射（part3） |
| 31 | `map_part4.md` | 6098 | `675226ad444d5d09b804de67ab81bf3f9bd8544c08a5e0eee7b8b43b83700125` | 6096 | `b66c4147d5c75995e1e0d290f525dc3ab124390cfc4d8021a991ef100709b36e` | 4 | 旧稿→新稿 行号映射（part4） |
| 32 | `map_part5.md` | 5282 | `321c807265a259116ef34254de3856410bced4cb0736fff6b76acd21eb7a29c7` | 5275 | `a22be185c60dfed24fab319ccdf2b7546ffbb21bf5b497bf7c41b35d831f2c9e` | 5 | 旧稿→新稿 行号映射（part5） |
| 33 | `merge_report.md` | 4667 | `85400da7754a749c339b491422ec2fb654426dc1c6eb3e8cbd21ed491024f62a` | 4667 | `85400da7754a749c339b491422ec2fb654426dc1c6eb3e8cbd21ed491024f62a` | 0 | 分节合并报告 |
| 34 | `p3_residual_analysis.json` | 6407 | `22510b041225c52998f2557363c7e774388e9efca646dd2876c4d7bfd2a4f196` | 6405 | `f19573ffecb916c61232f80c96715810622026d61154bc09e841508b4b85595d` | 1 | 匿名化 P3 残余命中分类（numeric vs identifier） |
| 35 | `paper_pkg_consistency.md` | 8655 | `2a87a836cb05f3c7b3b3aaf215dae3805698c4bd716f4e145849c1e3f63d1edb` | 8655 | `2a87a836cb05f3c7b3b3aaf215dae3805698c4bd716f4e145849c1e3f63d1edb` | 0 | 论文 v3 陈述 × 复现包实物 逐条一致性核对表 |
| 36 | `paper_ref_fix.py` | 4182 | `471cbe3efa707c84685d96b2b935f0871fcb54d4d79df6f6dab13ff801559a1d` | 4220 | `54aa2487864f747322314d9854c5808379a445950ee90081d35e42e7ab6c2e11` | 8 | 构建/核对脚本（过程件）：paper_ref_fix.py |
| 37 | `part5_readings.json` | 687 | `14affbfa4c693a5e8bbf7911203776f2d9ab47d413a15b3b65a991105e2ce8da` | 687 | `14affbfa4c693a5e8bbf7911203776f2d9ab47d413a15b3b65a991105e2ce8da` | 0 | 全文读数表抽取（part5） |
| 38 | `part5_structure.json` | 3024 | `b6f9cff753b12b0109b17cc902ef285a8dc9ee595e5bfb9ba8ec9df61270842a` | 3156 | `7c9f93c895ea37bcd7fa8e05c59f3ea203c063c16bb80697c2d7b02a395d2e40` | 8 | 全文结构抽取（part5） |
| 39 | `path_bench.json` | 9924 | `08d6afff0e04fd221d7d2236f59331c4a137270859daaedf06cb36dd1cb006cf` | 9891 | `37267ffca7006e1c1dd4a5ddbb5ab4ecee8763bbdf4d5a1b1ce5b23a6950ca5f` | 31 | 三通道（scp/百度中转/tailscale）传输速率实测与选路 |
| 40 | `path_bench_raw/bench_all.json` | 2577 | `55afc9059a861805c4e8c43c708abb10c32af8c90a1444014fbce8877ae62716` | 2537 | `747c7a8a2f94e0ddd3130db2acb6003c8c7a89cb0ad862f478a593e26c30b641` | 20 | 三通道测速原始输出（bench_all.json） |
| 41 | `path_bench_raw/bench_scp.json` | 1048 | `a053079c6dbd296f48432c9d6b2d4509974cb80859be253eed098e3f57bcf96d` | 1042 | `46c2b25249c7480b9064195f11192cfda51757b81f96bce96a4d72a1adcc3b64` | 8 | 三通道测速原始输出（bench_scp.json） |
| 42 | `path_bench_raw/bench_ts3.json` | 820 | `38b5e1777f65446aeb68e0f64d8abbcdfcba98eae93e6f231b56e1c680a62fb7` | 812 | `13b42e07744dc1c8c988699fd33e10f05b99a651ad544b1802d57145f2f9a782` | 4 | 三通道测速原始输出（bench_ts3.json） |
| 43 | `pkg_cleanup.py` | 5119 | `de9009694467045447e80ba31823519508586d42a44737637ebb45bd34133582` | 5162 | `2e79eeda48db440437c7560fd88e2f333108b14b77ff3af07bb79de9e906df1a` | 1 | 剔除执行脚本（判据写在 docstring） |
| 44 | `pkg_cleanup_removed.json` | 103485 | `61a35849bf0a06b8cdbb5937fc86bf81acd567c899ef6d021891b75de92770d5` | 103485 | `61a35849bf0a06b8cdbb5937fc86bf81acd567c899ef6d021891b75de92770d5` | 0 | 剔除清单（逐文件） |
| 45 | `pkg_cleanup_report.md` | 6171 | `6755d9b511fe1e69794b14baa87aec7ac09fc0590e274b0e06949b8cf42a2b65` | 6156 | `31bd31537eb36c92940903e7880c7dcaa28c6d5aa9354d7f544cac7ab981d84c` | 3 | 包内误入内容剔除报告（判据、回滚、净剔除 667 文件） |
| 46 | `pkg_opened_files.json` | 11178790 | `6b920534af05fe21d47563d582105f58c3760116365bbf73eecb82fa4aad0a42` | 11177128 | `d2b00412da450221afe3b926100159222b5743ccd3ecf9757fe28cbae4dc557d` | 366 | 53 脚本 strace 实跑的 opened/missing/dirs_listed 全量 |
| 47 | `r2_tools.py` | 3682 | `7f3f4dbfd1d46cd7caddd77c5191aac165ab9fd61856e74a8570b435aaa6b0b5` | 3738 | `23466decf0c64f557279eaae2b15eab7d8ab5fe02b4b617a9c080da649158425` | 26 | 构建/核对脚本（过程件）：r2_tools.py |
| 48 | `recheck_inputs_anon.py` | 5219 | `a1a5087d4d77f2e96c4179b8a0ad399b67f2ff53ba19d64698a14e10556709d4` | 5262 | `223aaf505aaa6b8e91f7a1a1a54735a287abf1816087072615066e77c9d2067a` | 8 | 构建/核对脚本（过程件）：recheck_inputs_anon.py |
| 49 | `recompute_after_merge.json` | 3010 | `ad687644aa6a125822a669a4b60eb82de2e9df8cd1bf9cd29b241decc706dcd5` | 3142 | `b6be6f8e9e45f152090c0a57e38f67acec6c14d58670b43fbbf042874be9dd1a` | 8 | 合并后结构复算读数 |
| 50 | `recompute_v2.json` | 3013 | `a9f1421214be16c78e00eb45b90610a087d5a7b2248d49c8d32887d725c6396f` | 3145 | `a3606c48997452ccf6f75ff0a76d8c6681412e2f6a6288f00a4606b6a738d4a7` | 8 | 论文 v2 六项结构复算结果（历史） |
| 51 | `recompute_v3.json` | 3013 | `d86f788a25c0d0efd53ae0e522e3fc7ab7850492f840d74faa040c37925f2a5e` | 3145 | `2deea34e9485c94a06a5e28018db6908ad25ac7cadd3236246a1d906fe5c1340` | 8 | 论文 v3 六项结构复算结果（overall_pass=True） |
| 52 | `removed_scripts/N1/verify_n1.py` | 13191 | `c39541b6904cbb37b73a5e03b1983f7c6a2eaf3c3d7ffd9ef25fc12c1692b3e8` | 13186 | `06abb84283d740a7c54d60e267f278009fd2527a604882731f87fc533f0a007e` | 1 | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 53 | `removed_scripts/ORG/recompute_orch_acceptance.py` | 4245 | `fc58804f7b40271317f2d951a0b5986f9cd2dba90ce7b2a0cffda771aca79601` | 4225 | `63a2c14a6a9493926a1b2b8bd1b9e028c754eef0223df2d2011242795caf99ce` | 4 | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 54 | `removed_scripts/PAPER/verify_paper.py` | 25392 | `fe4458eb04a0d903930a1e7c53ae4db59a5930909883be0322b953ec5627993f` | 25382 | `d9183cad2ad3542823e2e12ec1b9131a45366952a8edf98a4e22c6cf55535acf` | 2 | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 55 | `removed_scripts/PAPER/verify_paper_20261228.py` | 25401 | `af18a7088f3fe4378fe502101ac3375c5f655938b8a020192831843f73acc21e` | 25391 | `20af14d04798f18a5759c2ae863837ea0a9340bcbc34b5b126b73a977150c9a3` | 2 | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 56 | `removed_scripts/PAPER_20261230/verify_paper_new_draft_derived.py` | 25367 | `1d5162edb9b72dd31dd5e29da04bd65bb54f8d294af4a7b13c19256d9fc5c19f` | 25357 | `ecbf0349a617047924991e2d5aa82f98bc90d57477dbb934bcdb82c90eae7691` | 2 | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 57 | `removed_scripts/PAPER_RULES/patches/verify_p0_4.py` | 11862 | `e6db07d5f00eda2e2f17daa17359aacd335a1de8eb75fadb30293c6483357e22` | 11862 | `e6db07d5f00eda2e2f17daa17359aacd335a1de8eb75fadb30293c6483357e22` | 0 | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 58 | `removed_scripts/S1/verify_s1_numbers.py` | 4139 | `bdf98bafbcedb585dbc6d3e88901a51610e3f94c8ca6d1d82d235dd03f8a7fd2` | 4134 | `0fc5e63c5ad3050cd3c8d545fc6016d4a716515879f924aa0156c70b364a0ce7` | 1 | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 59 | `removed_scripts/VIZ/verify.py` | 39202 | `9769de6519f49e00a2abea342c14762ce7a4637a2bc3cbd00172f3357490bc59` | 39167 | `acbba2973e389ea07bf1801916feaed375dab1a0a94e1ecf987a0368b1b389e9` | 7 | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 60 | `removed_scripts/recompute_assets_index.py` | 5294 | `4ec2aac80496c982bfe295ba3c32d733017533c3e8933cdffcba67e1dc51eef6` | 5264 | `12cf53607c084ce1d494ea6727e39cd0374870e227a0276407534af228f8313d` | 6 | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 61 | `removed_scripts/verify_round9.py` | 29861 | `a1189da65e5657c13411ffc05ad919c4e98a332a1aa49cb5282119d9239eee52` | 29861 | `a1189da65e5657c13411ffc05ad919c4e98a332a1aa49cb5282119d9239eee52` | 0 | 移出包的脚本留档（保留原相对路径；不属论文复现；sha256 见 removed_scripts_v20261231.json） |
| 62 | `removed_scripts_v20261231.json` | 4922 | `d2eb455cf72ec1130b6526a50270fce91ba19d6503de939ee4d956731f832c64` | 4912 | `f471dbf411a85c5d71a5344e02831b24804f53a42ca6a7aecb28b1d24a521aa6` | 2 | 移出 10 个脚本的账本（sha256 移出前后一致、理由） |
| 63 | `render_repro_inputs_inventory_md.py` | 6552 | `aa3d133bd10a0342a9179728054676c4b7a69f964b78f346f50ffb4c0c651b7e` | 6663 | `da7503a73889f3f9615b2887adcfef4d18a9ead261b9047ea52ce06942bb0cf6` | 9 | 构建/核对脚本（过程件）：render_repro_inputs_inventory_md.py |
| 64 | `render_v2_check.txt` | 11750 | `bbd6774192a0895f602216ec618d893a9bd99524ae4f4b703561ddd287627dc7` | 11793 | `ad506d0e0c75ba1c17f6e43cb07dda3ca917d233dfc8caa4c0c3dbddb7a14075` | 1 | PDF v2 自检输出（历史） |
| 65 | `render_v3_check.txt` | 11808 | `384a2351e2715f84b31a0b0694cb9949504a7b5b062a0acd9bc70f29cf18ba38` | 11851 | `94c1ecca01362b46f2a43b03e1af81abfaf159e67d3e979f5f756fc548defe11` | 1 | PDF v3 自检输出（页数/解码/CJK/图片） |
| 66 | `repro_inputs_inventory.json` | 288442 | `d579795e097abf0e898b721b324b4c6448fcd0adf0c62e2a4830ac7e876ef006` | 296236 | `a374316a0959f37386f5ed6c6f7533d7126e91d36f31e9d81981a4fbcc693ada` | 2060 | 复现输入盘点原始数据 |
| 67 | `repro_inputs_inventory.md` | 76505 | `56917415896850ac967e5dfe9bc1cf2645d18a5b9be05b4c704c53df5d98bffd` | 76743 | `30dfa7cad47d4e7239389b5280f7e2568af6183df0850e281976a2fdd7e1b852` | 108 | 复现输入盘点报告 |
| 68 | `repro_inventory.json` | 251453 | `db42c0241a35372dbf09fdeb5448aba69d35a5208a4f6c009569466764404a3f` | 261425 | `f057c3a75a993134cc6f6301fee358f476169e6d17a6d6312fc28dddbc3840b6` | 906 | 复现包盘点原始数据 |
| 69 | `repro_inventory.md` | 12186 | `147943af7b15e9bc92448d9125d6cfac9ed5aa0bd8b576d6f129052b2fe86e53` | 12299 | `c33725e75ea37b3731198bffa1efe5527f16ac0544debecdb2e26a891a00eed3` | 42 | 复现包盘点报告 |
| 70 | `repro_pkg_report.md` | 3528 | `44ac178e4bf1400a239b6c5c1112fe5b67feb2cb2bb2393babb87d757c9e55ea` | 3522 | `7edc9c02116844b82e29914753cf1c45dd5af40cd433aac27ea91ba2189f4461` | 4 | 复现包构建/收口总报告 |
| 71 | `rewrite_readme_table.py` | 8790 | `d692aea9d2277a26667513778029e7c941b3619109a895af315df011a90e5fe0` | 8798 | `f16713ca06f8e00c4896b4c68934568ac96a1105da3d96515f1100eaaec9c082` | 8 | 构建/核对脚本（过程件）：rewrite_readme_table.py |
| 72 | `rollback_bulk.py` | 1034 | `d64500a07264a7f0682da3aa3c750f69c6ce662e4aa9f08b4166284ea17edda8` | 1077 | `90f8ef9df3e9ca9feea9b328edc01f954ce932423326cebece4d6ac7eaef3ba3` | 1 | 构建/核对脚本（过程件）：rollback_bulk.py |
| 73 | `run_matrix_v2.py` | 3348 | `a3c508b77369718fb8a8b0e44c4a796746eb59e6730bea2b8d4f43b687342719` | 3396 | `f0d44eaf969771b394b2fbf89b08d793c052039782b6362b73adcf1360bd66a4` | 2 | 脚本矩阵运行器 _v2 |
| 74 | `run_matrix_v3.py` | 3494 | `e29402a8db8d82fa2f5a75d621f2d4470beb21023e362bfb087234a6939ee144` | 3552 | `1b5b29d6d82e1afe4c4ac3f8b4ef512fd71c6fa8963dabe6e6e10275c80c625b` | 6 | 脚本矩阵运行器 _v3 |
| 75 | `run_matrix_v4.log` | 3698 | `580ff2b3e75bf970f7a84d7aa4f7fe208fce52a71f781c3360bbb23e3491545c` | 3698 | `580ff2b3e75bf970f7a84d7aa4f7fe208fce52a71f781c3360bbb23e3491545c` | 0 | 脚本矩阵 v4 运行日志 |
| 76 | `run_matrix_v4.py` | 3870 | `ee34c654bcfff0bb381531baea38cfd8d91d4b831a1726bcec45ce92d3f9f616` | 3928 | `072b67569d1a7ed2b2d6b8d0627dc8904e1465d7525eb6d224f935f75f7e900d` | 6 | 脚本矩阵运行器 _v4 |
| 77 | `run_matrix_v5.py` | 4296 | `49ef8b660fb6e078be008537b67963b56b5854d6716edccd5f07519674cede04` | 4359 | `46767d0e9fdb3bfac9483aaab9cd09f48b00e394f214c220b53888584d2cdbdb` | 5 | 脚本矩阵运行器 _v5 |
| 78 | `run_matrix_v6.py` | 5266 | `723e7dc495eeffb8fab44e37576c74c5f399227646c1fd34f4ecc17c11434244` | 5339 | `2a16248424d7a906eb8820948a17d57ff3ce517db1d85dce3ad2e00b70b79000` | 7 | 脚本矩阵运行器 _v6 |
| 79 | `run_matrix_v7.py` | 7088 | `ac5cd0c2f92803192fe09e701b1b16f6d800fa2dac6635368dba04f4fbbca9bf` | 7161 | `853ff4dd41a08baf423ee49f1be1060ba3be3f0a4a2cb50248fac8c795732896` | 7 | 脚本矩阵运行器 _v7 |
| 80 | `script_run_matrix.json` | 20132 | `b2ffe0df64bd19806982c965371b49760361dfc2c57b7395b2bc95278f4a5cf7` | 20409 | `1aa523a434d0b146aca7d73902702ac3f0cb397fc90dcfc790a7756786474b76` | 60 | 脚本跑测矩阵 v1 结果（历史版本） |
| 81 | `script_run_matrix_v2.json` | 59733 | `613e27143f9bf99e1ab7350375eb0c2b7e86b49b9cb09c9e2546069332dc03d0` | 59855 | `06aba901c8bf14e9106505037dba29252f0eb4b908328d1bcf679aa6d2d2ad21` | 113 | 脚本跑测矩阵 _v2 结果（历史版本） |
| 82 | `script_run_matrix_v3.json` | 57569 | `0d77948aa99a1705f4291be54657991708a75823d0b5599d93c2bf166efa3a33` | 57514 | `63286e5d612c9322750a5fb19b1c7bea6a453023b28a2bd09164d505056811cf` | 77 | 脚本跑测矩阵 _v3 结果（历史版本） |
| 83 | `script_run_matrix_v4.json` | 55218 | `c1ebb91da11696a2f3b11c60af1bdf191f6f0900884ed85f72b0be1edf6f4a46` | 55148 | `58a3118bca8a108ca22eb87f8161c06627ab61e51a4f0c28e8098cd428d57d0f` | 84 | 脚本跑测矩阵 _v4 结果（历史版本） |
| 84 | `script_run_matrix_v4.partial.json` | 54789 | `14ac7be42e856a7569b57627dc2ee36090b8cc90fb82a4674275d1b56dd66da9` | 54714 | `51474d2ae42b52f9792514da82ff3b77b89caa750274ce9f0874db952eddecba` | 83 | 脚本跑测矩阵 _v4.partial（中途 partial 快照） |
| 85 | `script_run_matrix_v5.json` | 42332 | `435c5c62b3d7c4370ff4d440236cbdaff1692ca738cd2a4b0b6c1ee224b8ea55` | 42337 | `aefdc7e2ca8e7edcc8bbd2673d072833a8e14005fa546022b83a5f620b9ab39d` | 27 | 脚本跑测矩阵 _v5 结果（历史版本） |
| 86 | `script_run_matrix_v5.partial.json` | 41682 | `27e0b11a8abe7afcac757db11f26b78606ed80efd3e8e7f408352a9e00d5f8e7` | 41682 | `8afd759599137aacf6914abb99f24fcd721aabfeb026b470324a314f3f375d05` | 26 | 脚本跑测矩阵 _v5.partial（中途 partial 快照） |
| 87 | `script_run_matrix_v6.json` | 43274 | `c0501e5b4d4710316a3cfc47258f963f43bee4db7998831b528faaa7eb9765d0` | 43264 | `57e5a1f9957355562c8b5c2158ab71df5d630d6a2e2dec061714dafb0cd37eec` | 30 | 脚本跑测矩阵 _v6 结果（历史版本） |
| 88 | `script_run_matrix_v6.partial.json` | 42164 | `59e35ef9423bf5701600dc593678f9c6e7c87395f856766d8281beefedb1902f` | 42139 | `17bc9b60806f93ddbbeb3ddd81f96e9ce926cf653bbe86988736f90814e0d1f2` | 27 | 脚本跑测矩阵 _v6.partial（中途 partial 快照） |
| 89 | `script_run_matrix_v7.json` | 45786 | `5eef88c8581296841b40b7077acbd1f613d9759306cc68dfd94f132096236e39` | 45785 | `c655b5901388b1d109db262d95a61d38720cce2e4739ecc9f84e929ad6ca6363` | 28 | 43 个复算脚本跑测矩阵终版：42 包内 rc=0 + 1 外部资产（U1） |
| 90 | `script_run_matrix_v7.partial.json` | 44167 | `4826204df5b2c760fd9f9821b5a11a68cd1e1334631eed66a95389ae72fafaa5` | 44151 | `16345a2e39b6f62a7dba09025fa750eeaed4ead93032b0afa5422b370e3ac8fa` | 25 | 脚本跑测矩阵 _v7.partial（中途 partial 快照） |
| 91 | `sidecar_anonymize_check.json` | 73951 | `758ceee1c08224ccaa42d25d532e822ec0e7c0f59f27201b9353a3d527085369` | 77391 | `401aa222576a28de434f32dafcdd4661cabd029d7da8580a7ea1e5e1ca4d0fc5` | 459 | 88 sidecar 改写前后逐字段相等核对 |
| 92 | `trace_opened.log` | 4998 | `bf1365747fe51c6429f98a0d704ddb9e02284df211a53b5da2d267786c546ab7` | 4998 | `bf1365747fe51c6429f98a0d704ddb9e02284df211a53b5da2d267786c546ab7` | 0 | strace 采集日志 |
| 93 | `trace_opened.py` | 4754 | `8c79d7b652ca5850c2202973bbfe5c999ae9bfd044b07352cc45cacd0cd2d360` | 4807 | `7b3acb1babf2b9c5fedefbdf1c71c72bfe8551675a8e68faab385725eb391596` | 3 | strace 采集脚本（判断脚本是否读某文件） |
| 94 | `u1_HOST_result.json` | 29824 | `27e3335989a407813b2cc65e5061af4ac0389122e6efffec33a5c275667f463c` | 29811 | `0888e03a683c4ced47abe1481981c39ad16e16a3d85d13cb115bc221bcec89cd` | 20 | — |
| 95 | `u1_gpu_ws_results/u1_results.json` | 26511 | `e899f37eb85f5ce7192752844709669cf09915c1e9b9fbb34f9c0e446a064852` | 26511 | `e899f37eb85f5ce7192752844709669cf09915c1e9b9fbb34f9c0e446a064852` | 0 | U1 GPU 工作站原始结果文件 |
| 96 | `u1_gpu_ws_results/u1_stderr.txt` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 | `e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855` | 0 | U1 GPU 工作站 stderr |
| 97 | `u1_gpu_ws_results/u1_stdout.txt` | 6850 | `f3a7aa1da3507b3664494fb153bb8df089ebef06e757be54044d86f30c182790` | 6850 | `f3a7aa1da3507b3664494fb153bb8df089ebef06e757be54044d86f30c182790` | 0 | U1 GPU 工作站 stdout |
| 98 | `u1_ws_result.json` | 29824 | `27e3335989a407813b2cc65e5061af4ac0389122e6efffec33a5c275667f463c` | 29811 | `0888e03a683c4ced47abe1481981c39ad16e16a3d85d13cb115bc221bcec89cd` | 20 | U1 外部资产运行结果登记（GPU 工作站 device=cuda，rc=0，122.3s） |
| 99 | `verify_pkg_result.json` | 53299 | `5b3dfde069aff28b1bf6a6c95d484f56299d15a5a0bd54ef6bec973b9c5fe011` | 52910 | `8c3e1284ef36e7e55fb92a95dddc79aef7fd63ec2436156b62cfa3aa51cbfd18` | 244 | 五项校验 v1 结果（历史版本） |
| 100 | `verify_pkg_result_v2.json` | 13533 | `d04cc44670e36993bb55be419f01f8d8b7e2a2bd1affccd716f2c872df06b1de` | 13624 | `a751fcf2a6fc7ff057257983c27291d6a7b07803277668d17dc761e3d15515f3` | 4 | 五项校验 _v2 结果（历史版本） |
| 101 | `verify_pkg_result_v3.json` | 36738 | `27718ef1d674a0d17d6dd2b085d1294c654fac376e55ef9503a202ee12847b6c` | 36809 | `87909259f283c2796e77a414a14a20e7fcb4d931ff94f5d0d52abcfe20de054e` | 7 | 五项校验 _v3 结果（历史版本） |
| 102 | `verify_pkg_result_v4.json` | 368506 | `01d8ceb2a23a65f34e43c0b8c6dbcc728d8418148d92845f47f4e13a06930c26` | 368597 | `f3ea3ed727d93369441f51804bb52feecaf02dabb80409598b42706c8d8edd32` | 3 | 五项校验 _v4 结果（历史版本） |
| 103 | `verify_pkg_result_v5.json` | 369417 | `3583dc7dd58f0cea286485ce3d0e3d39378804d58f72e04f48879bcbd1aa2381` | 369508 | `eab351e2c24878d4edac3a14e5524661b29c3303b3738a630b132825b4628e3b` | 3 | 五项校验 _v5 结果（历史版本） |
| 104 | `verify_pkg_result_v7.json` | 369557 | `18de4afdde0119385a675fccfec8dca66b012870bfa84b17e72d3f20d7a49ce4` | 369648 | `e44b11f7ac20835dccff5a1954fc3c32c151c36f18dfa90f1272e9f739db5a5d` | 3 | 复现包五项校验终版结果（P1..P5 全 PASS，overall PASS，exit 0） |
| 105 | `verify_v4_stdout.txt` | 515 | `91092d8e328af4c9d25e72c403d329657a7bdb2467acf3db0291c6d2b5ea4d9d` | 644 | `a205e4b6b916f09755fd8900dccee8f18883e62f3aa97a6f6d94b9a99121d11f` | 3 | v4 校验脚本 stdout 快照 |

## 自校验

```bash
cd <repo> && /usr/bin/python3.10 04_verify_portable/verify_published_index.py
```
