# 04_verify_portable INDEX

> 本表 `副本字节 / 副本 sha256` 可在本仓库直接复算（`verify_published_index.py` 逐行核）。
> `原件字节 / 原件 sha256` 对应交付方原件（DELIVERY_20270101 下同名文件），**原件不在本仓库**。
> `替换处数` 为脱敏替换的标识 token 次数（规则与占位符含义见根目录 `PATH_MAP.md`）。

> 本目录为 `04_verify/` 的可移植版：路径默认值改为仓库相对或环境变量，
> 检测词表里的被禁 token 以 unicode 转义保留（运行期值不变）。
> 阴性对照夹具 `pkg_neg` 因本身携带测试向量未随库发布，改用 `make_neg_fixture.py` 生成。

| # | 相对路径 | 副本字节 | 副本 sha256 | 原件字节 | 原件 sha256 | 替换处数 | 用途 |
|---|---|---|---|---|---|---|---|
| 1 | `POS_CONTROL.json` | 2999 | `44d642c8fa40ddbfbbf3cb59e499fe2df3204f6f0b00fd8d4926eed322b8fc6c` | 3131 | `db35bde4a46399bfab449abe06dda0a4211e0d83bce6e0732865e32089d8e304` | 8 | 阳性对照结果（正例包应五项 PASS） |
| 2 | `POS_CONTROL.md` | 628 | `92bf320feee751b771eedb325362fb8c20e99ffb99ce00125d31fb50a698ad1c` | 628 | `92bf320feee751b771eedb325362fb8c20e99ffb99ce00125d31fb50a698ad1c` | 0 | 阳性对照说明 |
| 3 | `baseline/PAPER_JEPA_ROUND9_20261230.sanitized.md` | 170218 | `c24ab71806cd0bfcd6060c08631bc13ba0fe3cc10e38c7c917ce3c30729d65fe` | — | — | 新增 | 新增件（可移植化/可复验化） |
| 4 | `baseline/PREREG_20261230.sanitized.md` | 3600 | `bb187e65b2e0a5363e476932875e0d9ad075da56f2772cb3479970a9c4e4b345` | — | — | 新增 | 新增件（可移植化/可复验化） |
| 5 | `baseline/README.md` | 1070 | `28090b6487ec67e9f36aa7028590cd22690f432eeee694dbbc291fdabc4b276b` | — | — | 新增 | 新增件（可移植化/可复验化） |
| 6 | `check_v2.py` | 4747 | `48dd50602b3a3b697f6643574464e9c7d26c6a5598101a6bf722d45c11534b01` | 4547 | `0a22526f0d9705e6063166eccbec7e6a57ee2b335aa04cb0e2dc014655f0c370` | 1 | PDF v2 自检脚本（历史） |
| 7 | `check_v3.py` | 4747 | `d2031ebfe1261227e9fe9420d5e24e618d64b69961bccd57920f274c8018af28` | 4547 | `0a668b244d55a1da9d1836e3804d1792ce5e858094f67ec7935529deb0a4089b` | 1 | PDF v3 自检脚本（页数/每页解码/CJK 字体与覆盖/图片/末页参考） |
| 8 | `make_fig1.py` | 8364 | `c417333a229ada092264dd5a6c74e59e9dd560e1ffeef92306cfe68d445ee66b` | 8319 | `fc59ced6f8ded70ac4b4760d181abbbadf33eaf335851f92063de0dd456320d1` | 0 | 生成主线图 fig1_main_result.png |
| 9 | `make_neg_fixture.py` | 7738 | `56e4e597b59cd2071d0d1299f67f1e1140bd2e63a27589a06c3e8ba819ca1ee8` | — | — | 新增 | 新增件（可移植化/可复验化） |
| 10 | `merge_parts.py` | 5246 | `42bd4aad51eaf26fd350f1434de34bc933aca6bcfa8b5e51da1ac621f2e289e8` | 5314 | `26f23b33d2a44fc87f490d1b3df6ee0de458da0f0b8265677ec861cf966fb033` | 6 | 分节 markdown 合并脚本 |
| 11 | `pick_path.py` | 6858 | `151df38d1105cb3e404fc74302cb822b1dc67da795c6c6152e8f5c9f4973fe76` | 6784 | `3f8e3813fa2344a0e2dcd839a5ae5cfa0e695532168895e16a2fb27debf764cd` | 37 | 三通道速率实测与选路查询（path_bench.json） |
| 12 | `pkg_pos/FAILURES.md` | 373 | `7e89c8c8835070c4d553afadc8fff3b11ed98d834ce56d4ec0cd98e234bcbf8b` | 373 | `7e89c8c8835070c4d553afadc8fff3b11ed98d834ce56d4ec0cd98e234bcbf8b` | 0 | 阳性对照样例包文件（FAILURES.md） |
| 13 | `pkg_pos/README.md` | 984 | `04c0e93a12c3429c9e90dbf8ad7bbdbabf2f606facb21ea5efe97ac5ed51168d` | 984 | `04c0e93a12c3429c9e90dbf8ad7bbdbabf2f606facb21ea5efe97ac5ed51168d` | 0 | 阳性对照样例包文件（README.md） |
| 14 | `pkg_pos/data/measurements.json` | 160 | `1b9b3af525520575b2d73adfd14bcde1e680ed37b9230e3f77dfe251df9e61a7` | 160 | `1b9b3af525520575b2d73adfd14bcde1e680ed37b9230e3f77dfe251df9e61a7` | 0 | 阳性对照样例包文件（data/measurements.json） |
| 15 | `pkg_pos/figures/fig1.png` | 73 | `c83cc580664e5cc073419771a026afc5a1cc00846a57480e874c690b9b6cfbab` | 73 | `c83cc580664e5cc073419771a026afc5a1cc00846a57480e874c690b9b6cfbab` | 0 | 阳性对照样例包文件（figures/fig1.png） |
| 16 | `pkg_pos/manifest.json` | 901 | `0f22e5620286ba8f46e833d0cccacda2e98b02a601b1b8cb6af8da1d8ff5ce50` | 901 | `0f22e5620286ba8f46e833d0cccacda2e98b02a601b1b8cb6af8da1d8ff5ce50` | 0 | 阳性对照样例包文件（manifest.json） |
| 17 | `pkg_pos/run.py` | 782 | `9fb163c86bfbd869bd3bad4bdb4ccfa48c810c077c9591b386b85516f4510bad` | 782 | `9fb163c86bfbd869bd3bad4bdb4ccfa48c810c077c9591b386b85516f4510bad` | 0 | 阳性对照样例包文件（run.py） |
| 18 | `pkg_pos.json` | 2774 | `9d895621d6092b587f503174893ffaf0f230d91d072bd281fb945aa60571d5a6` | 2860 | `b47894b04b31b2ede3bc22b820a6810586d6791975cb8413c565e9a4a526f595` | 2 | 阳性对照样例包校验输出 |
| 19 | `pkg_pos.tar.gz` | 1687 | `d6a1037cb053b66cc3500aac56282cdd3e0f2c773e18f96076d4b0bbdcaef0e7` | 1687 | `d6a1037cb053b66cc3500aac56282cdd3e0f2c773e18f96076d4b0bbdcaef0e7` | 0 | 阳性对照样例包归档（校验用） |
| 20 | `recompute_structure.py` | 11403 | `a7224dbe79631e46ff4a9107d7b36490b80b949c0bdd0b3b113d9bb85699f124` | 11325 | `fce3b88856a06c46ff09d0bac52abfe08d841bfc32dc72bdd9bd13325dec483e` | 10 | 论文六项结构机械量复算（结果子节/表格行/正文比/图/摘要/泄露） |
| 21 | `render_v2.py` | 3879 | `659bea28f3354cb1ff412bc156d10c88edeb844c15acc6f41b1331e7b8be8349` | 3876 | `ec9fb451c87c7e780ffb1549bf76cd30f94b6bd1bd71f54f043d38583e6d070f` | 3 | 渲染链 v2（历史） |
| 22 | `render_v3.py` | 3879 | `ab9b139ccfd8016b7d72453222d3ae0a272386899ef1025a50e534f2061c7b33` | 3876 | `03bb8583b0aa8aa9a12d19adcdde62b8fd2372dd3ee74a4ca2d184cf2872740a` | 3 | md→html→pdf 渲染链 v3 |
| 23 | `rewrite_v2.py` | 5229 | `adb28a16416bafb843fe485d8d661e6e6d2db0d76365feeae30daf683207d637` | 5272 | `4cf5d091216c26c5c000391c2ab16716868d7a3e469760d958d34c1f52c98678` | 1 | v2 重写执行脚本（历史） |
| 24 | `run_matrix_v7_delivery.py` | 7482 | `96baca0f6858b1838fb5522c8e7686ef04b45e0bb92f15641c11425153c796f4` | 7195 | `1e7a01288543c199f6d7acfdf7ba9c8cfa883667749788e54068be05f1267a54` | 8 | 43 脚本矩阵复跑器（干净副本；输出落 scratch/script_run_matrix_rerun.json；与 evidence/run_matrix_v7.py 同源、仅改输出与工作目录） |
| 25 | `verify_asset_index.py` | 988 | `faf4969aa2ba5e109c17d8c95689082abfb605d995d5bd1fe4815b97debf1337` | 968 | `19602b697a40e0842c2653c86701898d188a13340e2fde3daefa0fc84977183c` | 1 | 交付根自校验：逐行解析五个 INDEX.md 的 路径/字节/sha256 并与磁盘实算比对，rc=0 为全一致 |
| 26 | `verify_package.py` | 27824 | `f9c4e8ef808a95a3a1b5dfe800226078253c8611c59882bbbabffffb65d4c67b` | 27773 | `26995d31ec0cc01208dd313b3e67df9a760b46281954a1e80d0eef98cd4317d9` | 6 | 复现包五项校验脚本（P1 完整性/P2 可跑性/P3 匿名化/P4 校验/P5 诚实），rc=0 为全过 |
| 27 | `verify_published_index.py` | 4958 | `8cc066d9f18e6ac62db6131578777d517b47348290a9c930d339b3828a4ec8ae` | — | — | 新增 | 新增件（可移植化/可复验化） |

## 自校验

```bash
cd <repo> && /usr/bin/python3.10 04_verify_portable/verify_published_index.py
```
