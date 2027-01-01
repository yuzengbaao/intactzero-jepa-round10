#!/usr/bin/env python3
"""从 repro_inventory.json 生成人读版 MD。"""
import json

E = "<WORK>/REWRITE_20261230/evidence"
d = json.load(open(E + "/repro_inventory.json", encoding="utf-8"))
R9 = d["root"]

def mb(b):
    return f"{b:,} B ({b/1024/1024:.2f} MiB)"

L = []
A = L.append
A("# 复现包资产只读盘点（round9）")
A("")
A(f"- 根路径：`{R9}`")
A(f"- 生成：{d['generated_at']}；**只读**（未修改/移动/删除 round9 任何文件，未打包）")
A("- 机器可读版：`repro_inventory.json`；生成脚本：`build_repro_inventory.py`")
A("")
A("## 0 结论速览")
A("")
A("| 项 | 找到 | 文件数 | 字节 |")
A("|---|---|---|---|")
for k, label in [("C1_readings_discriminative", "1 判别性读数（readings/verification/status/rc/聚合）"),
                 ("C2_episode_sidecars_txt_json", "2 逐局 sidecar（`*.txt.json`）"),
                 ("C3_verify_recompute_scripts", "3 独立复算脚本（verify*/recompute*.py）"),
                 ("C4_single_entry", "4 单入口（reproduce_all.sh + README_REPRO.md）"),
                 ("C5_verify_p0_4", "5 verify_p0_4.py")]:
    v = d["categories"][k]
    A(f"| {label} | 是 | {v['file_count']} | {mb(v['bytes'])} |")
A("")
s = d["categories"]["C2_episode_sidecars_txt_json"]
A(f"- **sidecar 真实个数 = {s['file_count']}**（与论文「88 个」一致），分布 {len(d['sidecar_dirs'])} 个目录；合计 {mb(s['bytes'])}。")
A(f"- 单入口共 **{d['single_entry']['step_count']} 步**；其中 2 步为 `<HOST>-required`（U1_recompute / U1_posctl），1 步 `known-drift`（verify_round9）。")
A(f"- `verify_p0_4.py` 实测 **rc={d['verify_p0_4']['rc']}，FAILED={d['verify_p0_4']['failed']}**。")
A(f"- 打包预估（272 文件口径）：未压缩 **{mb(d['package_bytes_uncompressed'])}**；gzip 逐文件估计 **{mb(d['package_bytes_gzip_estimate'])}**；round9 全树 {mb(d['round9_total_bytes'])}（不含 242 GiB H5）。")
A("")
A("## 1 判别性读数")
A("")
v = d["categories"]["C1_readings_discriminative"]
A(f"路径：`{R9}` 下按文件名收集（readings.json / verification*.json / run_status.json / evaluate.rc / READINGS_ROUND9.json / VERIFY_ROUND9.json）。合计 **{v['file_count']} 文件 / {mb(v['bytes'])}**。")
A("")
A("| 文件名 | 个数 | 字节 |")
A("|---|---|---|")
for n, x in v["by_name"].items():
    A(f"| `{n}` | {x['count']} | {x['bytes']:,} |")
A("")
A("各卡 `n_checks` / failed / verify_rc（读自已落盘 verification.json，**未重跑**）：")
A("")
A("| 文件 | n_checks | failed | verify_rc |")
A("|---|---|---|---|")
for k, x in sorted(d["n_checks_readings"].items()):
    A(f"| `{k}` | {x['n_checks']} | {x['failed']} | {x['verify_rc']} |")
A("")
A("> 论文称 R9-2 140 / R9-3 87 / R9-4 34 / V1b 47 均 rc=0 —— 以上四个 n_checks 与 failed=0 均对上；rc 字段在源件里为 `verify_rc`（见上表）。本轮只读，未重跑这些 verify 脚本。")
A("")
A("## 2 逐局 sidecar")
A("")
A(f"- 模式：`*.txt.json`；**{s['file_count']} 个 / {mb(s['bytes'])}**（论文承诺 88 个）")
A("- 其中官方 `evaluation.txt.json` 84 个，另 4 个为 `*_evaluation.txt.json`（cube / pusht / reacher / tworoom）")
A("- 目录分布（按目录计数）：")
A("")
for k, x in sorted(d["sidecar_dirs"].items(), key=lambda kv: -kv[1]["count"])[:12]:
    A(f"  - `{k}`：{x['count']} 个 / {x['bytes']:,} B")
if len(d["sidecar_dirs"]) > 12:
    A(f"  - 其余 {len(d['sidecar_dirs'])-12} 个目录各 1 个（完整清单见 JSON `sidecar_dirs`）")
A("")
A("## 3 独立复算脚本")
A("")
v = d["categories"]["C3_verify_recompute_scripts"]
A(f"`{R9}` 下 `verify*.py` + `recompute*.py`：**{v['file_count']} 文件 / {mb(v['bytes'])}**（`verify.py` 26 个，其余为各方向 verify/recompute 变体）。")
A("")
A("| 文件名 | 个数 | 字节 |")
A("|---|---|---|")
for n, x in v["by_name"].items():
    A(f"| `{n}` | {x['count']} | {x['bytes']:,} |")
A("")
A("## 4 单入口脚本")
A("")
A(f"- `{R9}/reproduce_all.sh`（10,106 B）+ `README_REPRO.md`（13,781 B）")
A(f"- 共 **{d['single_entry']['step_count']} 步**；`--smoke` 只跑前 2 步（R1_recompute、R2_verify）")
A("- 已落盘 smoke 记录 `PAPER_RULES/patches/P0-4_run/summary.tsv`：R1_recompute PASS、R2_verify PASS（2026-12-30 21:14）")
A("")
A("| # | step | 行号 | tag | 需 GPU/<HOST> 主机 |")
A("|---|---|---|---|---|")
for i, st in enumerate(d["single_entry"]["steps"], 1):
    A(f"| {i} | {st['name']} | {st['line']} | {st['tag']} | {'是' if st['has_<HOST>_dep'] else '否'} |")
A("")
A("需 <HOST> / Windows 的步骤：**U1_recompute、U1_posctl**（`<HOST>-required`，脚本硬编码 `<WINHOME>\\...`，Linux 自动 skip）；其余步骤只读已落盘 JSON/sidecar，不需 GPU。V1_verify 需 `env -u PYTHONPATH`。")
A("")
A("## 5 verify_p0_4 实测（5 项 FAILED）")
A("")
A(f"命令：`/usr/bin/python3.10 {R9}/PAPER_RULES/patches/verify_p0_4.py` → **rc={d['verify_p0_4']['rc']}**，`P0_4_VERIFY_CHECKS=50 FAILED={d['verify_p0_4']['failed']}`。")
A("")
A("| # | FAILED 项（原文） |")
A("|---|---|")
for i, f in enumerate(d["verify_p0_4"]["failed_items"], 1):
    A(f"| {i} | `{f}` |")
A("")
A("1 项为读数门槛（P10 Task D 15/16，n=0/0）；3 项为打包产物尚未生成（P0-4_repro.md / round9_code.tar.gz / round9_code.sha256）；1 项为 README 引用的源路径字符串检查（missing 7 个前缀）。")
A("")
A("## 6 匿名化命中（4 个指定词 + 主机指纹）")
A("")
A(f"扫描面：上述 C1–C5 全部 **{d['leak_scan_files']} 文件**（UTF-8 文本；二进制跳过 {len(d['leak_scan_skipped'])} 个）。")
A("")
A("| 关键词 | 命中文件数 | 命中次数 | 示例（文件:行） |")
A("|---|---|---|---|")
for k in ["<OWNER>", "<OWNER>", "<HOME>/", "<HOST>"]:
    x = d["leak_scan_exact"][k]
    ex = f"`{x['files'][0]['file']}:{x['files'][0]['examples'][0]['line']}`" if x["files"] else "—"
    A(f"| `{k}` | {x['file_count']} | {x['hits']} | {ex} |")
A("")
A("补充主机指纹（不在指定 4 词内，但匿名包同样敏感）：")
A("")
A("| 指纹 | 命中文件数 | 命中次数 | 示例（文件:行） |")
A("|---|---|---|---|")
for k in ["<DEVICE>", "<WINHOME>", "E:\\\\", "<WINUSER>"]:
    x = d["leak_scan_exact"][k]
    ex = f"`{x['files'][0]['file']}:{x['files'][0]['examples'][0]['line']}`" if x["files"] else "—"
    A(f"| `{k}` | {x['file_count']} | {x['hits']} | {ex} |")
A("")
A("按类别（命中文件数）：")
A("")
A("| 类别 | <OWNER> | <OWNER> | <HOME>/ | <HOST> | <DEVICE> | <WINHOME> | E:\\ | <WINUSER> |")
A("|---|---|---|---|---|---|---|---|---|")
for k, x in d["leak_by_category"].items():
    cu = x.get("<WINHOME>", 0)
    ee = x.get("E:\\\\", 0)
    A(f"| {k} | {x['<OWNER>']} | {x['<OWNER>']} | {x['<HOME>/']} | {x['<HOST>']} | {x['<DEVICE>']} | {cu} | {ee} | {x['<WINUSER>']} |")
A("")
A("说明：")
A("- `<HOST>` 用词边界正则统计（`(?<![0-9.])<HOST>(?![0-9.])`），排除了 sidecar 浮点数里的数字串噪声；若按裸子串统计为 101 文件 / 2430 次（见 JSON `leak_scan`）。")
A("- `<OWNER>` 唯一命中在 `ORG/recompute_orch_acceptance.py` 的校验关键词列表字面量（1 处），属人名泄露。")
A("- `<OWNER>` 0 命中。")
A("- sidecar 的 `" + 'hostname' + "` 字段为 `<DEVICE>`（90 个文件），并含 `<WINHOME>\\\\...` 与 `E:\\\\...` 路径、`gpu_name: NVIDIA GeForce RTX <HOST>` —— **这是匿名化主要缺口**（88 个 sidecar 全部命中 <WINHOME> / <WINUSER> / <HOST> / 主机名）。")
A("- 脚本与读数中的 `<HOME>/...` 绝对路径同为匿名化需处理项（37 文件 / 415 次）。")
A("")
A("## 7 打包体积预估")
A("")
A(f"- 口径：C1+C2+C3+C4+C5 去重后 **{d['package_files']} 文件**")
A(f"- 未压缩：**{mb(d['package_bytes_uncompressed'])}**")
A(f"- gzip(level 6) 逐文件估计：**{mb(d['package_bytes_gzip_estimate'])}**（未生成 tar，仅估算）")
A(f"- round9 全树：{mb(d['round9_total_bytes'])}（其中 R4 3.5G / R8 779M 等大数据与权重不入包；242.07 GiB H5 未下载亦不入包）")
A("- 包内不含：H5 数据集、checkpoint 权重（`.pt`）、视频/帧 PNG、npz 大件、`ASSETS_ROUND9.json`（4.2 MB 索引）等非承诺项。")
A("")
A("## 8 未找到项")
A("")
A("| 预期产物 | 状态 | 已检索面 |")
A("|---|---|---|")
for it in d["missing_or_absent"]["items"]:
    A(f"| `{it['path']}` | {'存在' if it['exists'] else '**未找到**'} | round9 顶层 ls、PAPER_RULES/patches/ ls、find round9 -name 'round9_code*' |")
A("")
A("（这三件是 verify_p0_4 5 项 FAILED 中的 3 项，属「尚未生成的打包产物」，不是历史资产丢失。）")
A("")
A("边界：round9 内有 " + str(len(d["round9_broken_symlinks"])) + " 条断链符号链接（示例见 JSON `round9_broken_symlinks`，如 P8 的 result_seed0/cache/checkpoints/model/action_stats.json）；打包时需注意不跟随断链。")
A("")
A("## 9 复算本盘点")
A("")
A("```bash")
A(f"cd {E}")
A("/usr/bin/python3.10 build_repro_inventory.py")
A("/usr/bin/python3.10 build_repro_inventory_md.py")
A("```")
A("")
A("预检门：`preflight_gate.py --task ... --track B` 已通过（2026-12-30 23:31，台账 `<HOME>/.hermes/state/preflight_gate/runs.jsonl`）。")
A("")

open(E + "/repro_inventory.md", "w", encoding="utf-8").write("\n".join(L) + "\n")
print("wrote", E + "/repro_inventory.md", len("\n".join(L)))
