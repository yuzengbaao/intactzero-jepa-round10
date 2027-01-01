# 04_verify INDEX

> **脱敏副本**：仅把家目录/主机名/姓名等标识 token 换成占位符（见根目录 `PATH_MAP.md`），
> 数值与表格结构未动。本表 `sha256` 列指向**交付方原件**（不在本仓库）；
> 本仓库里对应的脱敏/可移植副本及其可复算 sha256 见 `03_evidence_sanitized/INDEX.md`、`04_verify_portable/INDEX.md`、`05_cognition_sanitized/INDEX.md`。


> 可执行校验件：五项校验脚本 + 结构复算脚本 + 渲染/自检脚本 + 正负对照
>
> 全部原样复制（脚本内绝对路径指向源目录，源目录仍在同一磁盘只读保留）。

生成时点：2027-01-01T09:00:00+08:00 ｜ 本目录文件数：33 ｜ 校验：`sha256sum` 逐件比对下表

| # | 相对路径 | 字节数 | sha256 | 来源绝对路径 | 用途 |
|---|---|---|---|---|---|
| 1 | `NEG_CONTROL.json` | 3652 | `434766809785c8df7b8e066fa3bcb809d3f9a4c7eb13e219ca692bfeb8cdb49b` | `<WORK>/REWRITE_20261230/verify/NEG_CONTROL.json` | 阴性对照结果（负例包应被拦下 FAIL） |
| 2 | `NEG_CONTROL.md` | 4012 | `49511be724b3ab215efa433286fa574c9f8c38ee963c1aec54727c9a7a81c1ef` | `<WORK>/REWRITE_20261230/verify/NEG_CONTROL.md` | 阴性对照说明 |
| 3 | `POS_CONTROL.json` | 3131 | `db35bde4a46399bfab449abe06dda0a4211e0d83bce6e0732865e32089d8e304` | `<WORK>/REWRITE_20261230/verify/POS_CONTROL.json` | 阳性对照结果（正例包应五项 PASS） |
| 4 | `POS_CONTROL.md` | 628 | `92bf320feee751b771eedb325362fb8c20e99ffb99ce00125d31fb50a698ad1c` | `<WORK>/REWRITE_20261230/verify/POS_CONTROL.md` | 阳性对照说明 |
| 5 | `check_v2.py` | 4547 | `0a22526f0d9705e6063166eccbec7e6a57ee2b335aa04cb0e2dc014655f0c370` | `<WORK>/REWRITE_20261230/verify/check_v2.py` | PDF v2 自检脚本（历史） |
| 6 | `check_v3.py` | 4547 | `0a668b244d55a1da9d1836e3804d1792ce5e858094f67ec7935529deb0a4089b` | `<WORK>/REWRITE_20261230/verify/check_v3.py` | PDF v3 自检脚本（页数/每页解码/CJK 字体与覆盖/图片/末页参考） |
| 7 | `make_fig1.py` | 8319 | `fc59ced6f8ded70ac4b4760d181abbbadf33eaf335851f92063de0dd456320d1` | `<WORK>/REWRITE_20261230/verify/make_fig1.py` | 生成主线图 fig1_main_result.png |
| 8 | `merge_parts.py` | 5314 | `26f23b33d2a44fc87f490d1b3df6ee0de458da0f0b8265677ec861cf966fb033` | `<WORK>/REWRITE_20261230/verify/merge_parts.py` | 分节 markdown 合并脚本 |
| 9 | `pick_path.py` | 6784 | `3f8e3813fa2344a0e2dcd839a5ae5cfa0e695532168895e16a2fb27debf764cd` | `<WORK>/REWRITE_20261230/verify/pick_path.py` | 三通道速率实测与选路查询（path_bench.json） |
| 10 | `pkg_neg/FAILURES.md` | 312 | `5f502aff39cec14bc5b2e8ca53695f0f0bdcc9e8498565f88830c4dc0d3aea36` | `<WORK>/REWRITE_20261230/verify/pkg_neg/FAILURES.md` | 阴性对照样例包文件（FAILURES.md） |
| 11 | `pkg_neg/README.md` | 984 | `04c0e93a12c3429c9e90dbf8ad7bbdbabf2f606facb21ea5efe97ac5ed51168d` | `<WORK>/REWRITE_20261230/verify/pkg_neg/README.md` | 阴性对照样例包文件（README.md） |
| 12 | `pkg_neg/data/measurements.json` | 160 | `1b9b3af525520575b2d73adfd14bcde1e680ed37b9230e3f77dfe251df9e61a7` | `<WORK>/REWRITE_20261230/verify/pkg_neg/data/measurements.json` | 阴性对照样例包文件（data/measurements.json） |
| 13 | `pkg_neg/figures/fig1.png` | 73 | `c83cc580664e5cc073419771a026afc5a1cc00846a57480e874c690b9b6cfbab` | `<WORK>/REWRITE_20261230/verify/pkg_neg/figures/fig1.png` | 阴性对照样例包文件（figures/fig1.png） |
| 14 | `pkg_neg/manifest.json` | 891 | `b06ff83dadba726c0750337b4b3ac1c3f2c56d911fc8c430976a85a35af32b27` | `<WORK>/REWRITE_20261230/verify/pkg_neg/manifest.json` | 阴性对照样例包文件（manifest.json） |
| 15 | `pkg_neg/notes/leak.md` | 64 | `b53690c8c8d0e53fa41067801594520ee0ff02174e03264261e462da226905fb` | `<WORK>/REWRITE_20261230/verify/pkg_neg/notes/leak.md` | 阴性对照样例包文件（notes/leak.md） |
| 16 | `pkg_neg/run.py` | 782 | `9fb163c86bfbd869bd3bad4bdb4ccfa48c810c077c9591b386b85516f4510bad` | `<WORK>/REWRITE_20261230/verify/pkg_neg/run.py` | 阴性对照样例包文件（run.py） |
| 17 | `pkg_neg.json` | 3304 | `6ad802f29ca6fc25b1fd7a1e041943b87ca0965451a15325e87e0055bf166952` | `<WORK>/REWRITE_20261230/verify/pkg_neg.json` | 阴性对照样例包校验输出 |
| 18 | `pkg_neg.tar.gz` | 1785 | `de0420e720d91a8fc7178fe1f904b7e4a2141c94f0279af840de47d4785c0fee` | `<WORK>/REWRITE_20261230/verify/pkg_neg.tar.gz` | 阴性对照样例包归档（校验用） |
| 19 | `pkg_pos/FAILURES.md` | 373 | `7e89c8c8835070c4d553afadc8fff3b11ed98d834ce56d4ec0cd98e234bcbf8b` | `<WORK>/REWRITE_20261230/verify/pkg_pos/FAILURES.md` | 阳性对照样例包文件（FAILURES.md） |
| 20 | `pkg_pos/README.md` | 984 | `04c0e93a12c3429c9e90dbf8ad7bbdbabf2f606facb21ea5efe97ac5ed51168d` | `<WORK>/REWRITE_20261230/verify/pkg_pos/README.md` | 阳性对照样例包文件（README.md） |
| 21 | `pkg_pos/data/measurements.json` | 160 | `1b9b3af525520575b2d73adfd14bcde1e680ed37b9230e3f77dfe251df9e61a7` | `<WORK>/REWRITE_20261230/verify/pkg_pos/data/measurements.json` | 阳性对照样例包文件（data/measurements.json） |
| 22 | `pkg_pos/figures/fig1.png` | 73 | `c83cc580664e5cc073419771a026afc5a1cc00846a57480e874c690b9b6cfbab` | `<WORK>/REWRITE_20261230/verify/pkg_pos/figures/fig1.png` | 阳性对照样例包文件（figures/fig1.png） |
| 23 | `pkg_pos/manifest.json` | 901 | `0f22e5620286ba8f46e833d0cccacda2e98b02a601b1b8cb6af8da1d8ff5ce50` | `<WORK>/REWRITE_20261230/verify/pkg_pos/manifest.json` | 阳性对照样例包文件（manifest.json） |
| 24 | `pkg_pos/run.py` | 782 | `9fb163c86bfbd869bd3bad4bdb4ccfa48c810c077c9591b386b85516f4510bad` | `<WORK>/REWRITE_20261230/verify/pkg_pos/run.py` | 阳性对照样例包文件（run.py） |
| 25 | `pkg_pos.json` | 2860 | `b47894b04b31b2ede3bc22b820a6810586d6791975cb8413c565e9a4a526f595` | `<WORK>/REWRITE_20261230/verify/pkg_pos.json` | 阳性对照样例包校验输出 |
| 26 | `pkg_pos.tar.gz` | 1687 | `d6a1037cb053b66cc3500aac56282cdd3e0f2c773e18f96076d4b0bbdcaef0e7` | `<WORK>/REWRITE_20261230/verify/pkg_pos.tar.gz` | 阳性对照样例包归档（校验用） |
| 27 | `recompute_structure.py` | 11325 | `fce3b88856a06c46ff09d0bac52abfe08d841bfc32dc72bdd9bd13325dec483e` | `<WORK>/REWRITE_20261230/verify/recompute_structure.py` | 论文六项结构机械量复算（结果子节/表格行/正文比/图/摘要/泄露） |
| 28 | `render_v2.py` | 3876 | `ec9fb451c87c7e780ffb1549bf76cd30f94b6bd1bd71f54f043d38583e6d070f` | `<WORK>/REWRITE_20261230/verify/render_v2.py` | 渲染链 v2（历史） |
| 29 | `render_v3.py` | 3876 | `03bb8583b0aa8aa9a12d19adcdde62b8fd2372dd3ee74a4ca2d184cf2872740a` | `<WORK>/REWRITE_20261230/verify/render_v3.py` | md→html→pdf 渲染链 v3 |
| 30 | `rewrite_v2.py` | 5272 | `4cf5d091216c26c5c000391c2ab16716868d7a3e469760d958d34c1f52c98678` | `<WORK>/REWRITE_20261230/verify/rewrite_v2.py` | v2 重写执行脚本（历史） |
| 31 | `run_matrix_v7_delivery.py` | 7195 | `1e7a01288543c199f6d7acfdf7ba9c8cfa883667749788e54068be05f1267a54` | `<WORK>/REWRITE_20261230/verify/run_matrix_v7_delivery.py` | 43 脚本矩阵复跑器（干净副本；输出落 scratch/script_run_matrix_rerun.json；与 evidence/run_matrix_v7.py 同源、仅改输出与工作目录） |
| 32 | `verify_asset_index.py` | 968 | `19602b697a40e0842c2653c86701898d188a13340e2fde3daefa0fc84977183c` | `<WORK>/REWRITE_20261230/verify/verify_asset_index.py` | 交付根自校验：逐行解析五个 INDEX.md 的 路径/字节/sha256 并与磁盘实算比对，rc=0 为全一致 |
| 33 | `verify_package.py` | 27773 | `26995d31ec0cc01208dd313b3e67df9a760b46281954a1e80d0eef98cd4317d9` | `<WORK>/REWRITE_20261230/verify/verify_package.py` | 复现包五项校验脚本（P1 完整性/P2 可跑性/P3 匿名化/P4 校验/P5 诚实），rc=0 为全过 |

## 自校验命令

```bash
cd <WORK>/DELIVERY_20270101/04_verify
# 逐件 sha256 复算（与上表逐行比对）
find . -type f ! -name INDEX.md -print0 | sort -z | xargs -0 sha256sum
```