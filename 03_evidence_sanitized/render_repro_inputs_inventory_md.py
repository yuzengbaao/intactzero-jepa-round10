#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""把 repro_inputs_inventory.json 渲染成人读版 .md（只读源 JSON）。"""
import json
from pathlib import Path

EV = Path("<WORK>/REWRITE_20261230/evidence")
J = EV / "repro_inputs_inventory.json"
M = EV / "repro_inputs_inventory.md"
R9 = "<HOME>/work/intactzero-full-20261225/round9"
PKG = "<WORK>/REWRITE_20261230/REPRO_PKG"

d = json.loads(J.read_text(encoding="utf-8"))
s = d["summary"]

L = []
A = L.append


def short(p):
    return p.replace(R9 + "/", "round9/").replace(PKG + "/", "REPRO_PKG/")


A("# 复算脚本输入盘点（只读）— round10/REWRITE_20261230")
A("")
A("范围：`REPRO_PKG` 内 53 个 `verify*` / `recompute*` 脚本。只读静态解析，未改动 round9 / REPRO_PKG，未打包。")
A("")
A("产物：`evidence/repro_inputs_inventory.json`（逐脚本明细）+ 本文件。生成器：`evidence/build_repro_inputs_inventory.py`。")
A("")
A("## 1. 结论数字")
A("")
A("| 指标 | 值 |")
A("|---|---|")
A(f"| 脚本数 | {s['n_scripts']} |")
A(f"| 去重后输入文件数 | {s['n_inputs_unique']} |")
A(f"| 输入总字节 | {s['input_bytes_total']} B = {s['input_mib_total']} MiB |")
A(f"| 其中已在包内 | {s['n_inputs_already_in_pkg']} |")
A(f"| 需补进包 | {s['n_inputs_to_add']} 文件 / {s['input_mib_to_add']} MiB |")
A(f"| 单文件 < 50 MiB 且总量 < 500 MiB（可直接进包） | {s['buckets']['direct']['n']} 文件 / {s['buckets']['direct']['bytes']} B |")
A(f"| 50–500 MiB（需评估） | {s['buckets']['review']['n']} |")
A(f"| > 500 MiB（不可进包） | {s['buckets']['blocked']['n']} |")
A(f"| 含敏感串文件数（分词判据） | {s['sensitive_files']} |")
A(f"| 含敏感串文件数（纯子串判据） | {s['sensitive_files_substring_count']} |")
A(f"| 分类：可跑 | {s['classification']['可跑']} |")
A(f"| 分类：需GPU | {s['classification']['需GPU']} |")
A(f"| 分类：需外部资产 | {s['classification']['需外部资产']} |")
A(f"| 补齐后包体（现 276 文件 / 67.07 MiB + 待补 {s['input_mib_to_add']} MiB） | ≈ {67.08 + s['input_mib_to_add']:.1f} MiB |")
A("")
A("分档判据（卡面）：单文件 < 50 MiB 且总量 < 500 MiB = 可直接进包；50–500 MiB = 需评估；> 500 MiB 或属 242 GiB 级数据集与权重 = 不可进包。")
A(f"实测：最大单文件 {max(v['bytes'] or 0 for v in d['unique_inputs'].values())/2**20:.2f} MiB；总量 {s['input_mib_total']} MiB（< 500），全部落在“可直接进包”档。")
A("")
A("## 2. 解析方法（可复算）")
A("")
A("1. 对每个脚本做 AST 扫描：取 `import` 名、全部字符串常量中像路径的那些；再用正则抽取源码里的 `A / 'x' / 'y'` 路径链。")
A("2. 按候选逐个解析：依次试 `round9/<脚本所属目录>` → `round9/` → `round10/REWRITE_20261230/` → workdir → `REPRO_PKG`（精确）；未命中再试后缀匹配、`%s/%d` 模板 glob、后缀正则。")
A("3. 脚本里写入的文件（`write_text` / `json.dump` / `open(...,'w')` / `savez` 邻近字面量）记为 output，不计入输入。")
A("4. 三个非字面量脚本手工补：`T3/T3D/recompute/recompute_independent.py`（argv）、`U1/recompute_u1.py`（Windows 常量 BUNDLE/H5）、`D2/raw/verify_probe.py`（Windows 盘符扫描）。`VIZ/verify.py` 的 `P` 字典按 `ROOT='upstream'`（指含 round9/round2/round7 的目录）逐项展开。")
A("")
A("已知局限：纯静态解析，模板路径（`%s`）按 round9 现存文件枚举展开；若脚本在运行期另有分支路径，可能未覆盖。")
A("")
A("## 3. 53 个脚本一览")
A("")
A("| 脚本 | 输入数 | 未找到 | 分类 | 额外依赖 |")
A("|---|---:|---:|---|---|")
for rel, r in d["scripts"].items():
    extra = ",".join(r["extra_imports"]) or "—"
    A(f"| `{rel}` | {len(r['inputs'])} | {len(r['missing_inputs'])} | {r['classification']} | {extra} |")
A("")
A("## 4. 未找到的输入（逐条 + 已检索的面）")
A("")
if not s["scripts_with_missing_inputs"]:
    A("（无）")
for rel, r in d["scripts"].items():
    if not r["missing_inputs"]:
        continue
    A(f"### {rel}")
    for m in r["missing_inputs"]:
        A(f"- `{m['literal']}` — **未找到**；已检索：{'；'.join(m['searched'])}")
    A("")
A("## 5. 敏感串命中")
A("")
A(f"判据：`<OWNER>` / `<OWNER>` / `<HOME>/` / `<HOST>`（分词，排除浮点子串）/ `<DEVICE>` / `<WINHOME>`。")
A("")
A("按模式的文件数：")
for k, v in s["sensitive_by_pattern"].items():
    A(f"- `{k}`：{v}")
A("")
A("命中最多的 15 个输入文件：")
top = sorted(d["sensitive_hits"].items(), key=lambda kv: -sum(kv[1].values()))[:15]
A("")
A("| 文件 | 命中 |")
A("|---|---|")
for p, h in top:
    A(f"| `{short(p)}` | " + ", ".join(f"{k}×{v}" for k, v in h.items()) + " |")
A("")
A("完整清单见 JSON 的 `sensitive_hits`（分词判据）与 `sensitive_hits_substring`（子串判据）。")
A("")
A("## 6. 可跑性分类依据（只取脚本实际 import 与文件读取）")
A("")
A("- **可跑**：import 仅 stdlib + numpy/scipy，且所有输入均在本机可定位（补齐进包即可）。")
A("- **需GPU**：import torch 且硬性 CUDA（无 cpu 回退）。实测 0 个。`U1/recompute_u1.py` 有 `torch.cuda.is_available()` 回退，故归“需外部资产”而非“需GPU”。")
A("- **需外部资产**：有 stdlib+numpy/scipy 之外的依赖（torch / sklearn / PIL / h5py / einops / torchvision），或输入在本机找不到（数据集、权重、`.hermes` 运行态、Windows 盘）。")
A("")
for rel, r in d["scripts"].items():
    if r["classification"] != "可跑":
        A(f"- `{rel}` — {r['classification']}：{r['classification_reason']}")
A("")
A("## 7. 逐脚本输入明细")
A("")
for rel, r in d["scripts"].items():
    A(f"### {rel}")
    A(f"- 分类：{r['classification']}（{r['classification_reason']}）")
    A(f"- import：{', '.join(r['imports'])}")
    if r["inputs"]:
        A("- 输入：")
        for it in r["inputs"]:
            sz = it["bytes"]
            A(f"  - `{short(it['path'])}` — {sz} B — {it['how']}")
    else:
        A("- 输入：无（脚本无文件读取）")
    if r["missing_inputs"]:
        A("- 未找到：" + "、".join(f"`{m['literal']}`" for m in r["missing_inputs"]))
    if r["output_literals"]:
        A("- 写出（不计输入）：" + "、".join(f"`{x}`" for x in r["output_literals"]))
    A("")

M.write_text("\n".join(L) + "\n", encoding="utf-8")
print("wrote", M, M.stat().st_size, "lines", len(L))
