#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_paper.py — 逐项核对 PAPER_JEPA_ROUND9_20261228.md 的关键数字与源文件一致。

核对三类：
  A. 数字字面量核对：每个关键字面量必须同时出现在论文正文与指定源文件（REPORT.md /
     verification.json / paired_metrics.json / *_readings.json）中。
  B. 结构化核对：直接读 JSON 字段，断言与论文所用值一致（带容差）。
  C. 形式核对：章节齐全、中文语言、三层标注在场、文中引用的源文件路径真实存在。

输出：核对项数 / 失败项 / errors / rc（0 = 全过）。用法：
  /usr/bin/python3.10 verify_paper.py
"""

import json
import os
import re
import sys

ROOT = "."
PAPER = os.path.join(ROOT, "PAPER", "PAPER_JEPA_ROUND9_20261228.md")

S = {
    "R1": f"{ROOT}/R1/REPORT.md",
    "R1J": f"{ROOT}/R1/recompute.json",
    "R2": f"{ROOT}/R2/REPORT.md",
    "R2J": f"{ROOT}/R2/verification.json",
    "R4": f"{ROOT}/R4/REPORT.md",
    "R4J": f"{ROOT}/R4/verification.json",
    "R5": f"{ROOT}/R5/REPORT.md",
    "R5J": f"{ROOT}/R5/verification.json",
    "R6": f"{ROOT}/R6/REPORT.md",
    "R6J": f"{ROOT}/R6/verification.json",
    "R7": f"{ROOT}/R7/REPORT.md",
    "R7J": f"{ROOT}/R7/verification.json",
    "R8": f"{ROOT}/R8/REPORT.md",
    "R8J": f"{ROOT}/R8/verification.json",
    "R90": f"{ROOT}/R9_0/REPORT.md",
    "R90J": f"{ROOT}/R9_0/R9_0_readings.json",
    "R91": f"{ROOT}/R9_1/REPORT.md",
    "R91J": f"{ROOT}/R9_1/R9_1_readings.json",
    "R92": f"{ROOT}/R9_2/REPORT.md",
    "R92J": f"{ROOT}/R9_2/verification.json",
    "R93": f"{ROOT}/R9_3/REPORT.md",
    "R93J": f"{ROOT}/R9_3/verification.json",
    "R94": f"{ROOT}/R9_4/REPORT.md",
    "R94J": f"{ROOT}/R9_4/R9_4_readings.json",
    "V1A": f"{ROOT}/V1/V1a_REPORT.md",
    "V1B": f"{ROOT}/V1/V1b_REPORT.md",
    "V1BJ": f"{ROOT}/V1/verification_v1b.json",
    "READ": f"{ROOT}/READINGS_ROUND9.json",
    "PRE": f"{ROOT}/PREREGISTERED.json",
    "PANEL": "upstream/round8/PANEL_Q_J3_route_a.md",
    "A2": "upstream/round2/A2/RESULT.md",
}

_text_cache = {}


def text_of(key):
    p = S[key]
    if p not in _text_cache:
        with open(p, "r", encoding="utf-8") as f:
            _text_cache[p] = f.read().replace("\u2212", "-")
    return _text_cache[p]


def load_json(path):
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def g(path, dotted, default=KeyError):
    cur = path
    parts = dotted.split(".")
    i = 0
    while i < len(parts):
        if isinstance(cur, dict):
            joined = ".".join(parts[i:])
            if joined in cur:
                return cur[joined]
            # key 自身含点（如 "0.1"）：找作为剩余路径前缀的键
            hit = None
            for k in cur:
                if isinstance(k, str) and joined.startswith(k + "."):
                    if hit is None or len(k) > len(hit):
                        hit = k
            if hit is not None:
                cur = cur[hit]
                i += hit.count(".") + 1
                continue
            if parts[i] in cur:
                cur = cur[parts[i]]
                i += 1
                continue
        elif isinstance(cur, list) and parts[i].isdigit() and int(parts[i]) < len(cur):
            cur = cur[int(parts[i])]
            i += 1
            continue
        if default is KeyError:
            raise KeyError(dotted)
        return default
    return cur


errors = []
checks = []


def add_check(name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": detail})
    if not ok:
        errors.append({"check": name, "detail": detail})


with open(PAPER, "r", encoding="utf-8") as f:
    PAPER_TXT = f.read()
PAPER_NORM = PAPER_TXT.replace("\u2212", "-")

# ---------------------------------------------------------------- C1 章节齐全
REQUIRED_SECTIONS = [
    "## 0 摘要", "## 1 引言与问题", "## 2 判据", "## 3 材料与方法", "## 4 结果",
    "## 5 讨论", "## 6 局限", "## 7 距离", "## 8 结论", "## 9 附录",
    "### 4.1 ", "### 4.2 ", "### 4.3 ", "### 4.4 ", "### 4.5 ", "### 4.6 ", "### 4.7 ",
    "### 7.1 ", "### 7.2 ", "### 7.3 ",
]
for s in REQUIRED_SECTIONS:
    add_check(f"section:{s.strip()}", s in PAPER_TXT, s)

# ---------------------------------------------------------------- C2 语言与标注
cjk = len(re.findall(r"[\u4e00-\u9fff]", PAPER_TXT))
add_check("language:chinese_cjk_ge_5000", cjk >= 5000, f"cjk={cjk}")
for lab in ["已证实", "未获支持", "未决"]:
    add_check(f"label:{lab}", lab in PAPER_TXT, lab)
add_check("claim_boundary:no_intact_zero_repro", "不宣称复现 INTACT-Zero" in PAPER_TXT)
add_check("claim_boundary:no_jepa_solved", "不宣称解决 JEPA" in PAPER_TXT)
add_check("claim_boundary:no_real_robot_zeroshot", "不宣称真机零样本" in PAPER_TXT)
for bad in ["复现了 INTACT-Zero", "解决了 JEPA", "已实现真机零样本", "已证明潜在空间预测参与决策"]:
    add_check(f"claim_boundary:forbid[{bad}]", bad not in PAPER_TXT, bad)

# ---------------------------------------------------------------- C3 引用源路径存在
path_tokens = set()
# backticked tokens
for tok in re.findall(r"`([^`\n]+)`", PAPER_TXT):
    tok = tok.strip()
    if tok.startswith("<HOME>/") or tok.startswith(".../"):
        path_tokens.add(tok)
# raw absolute paths outside backticks
for tok in re.findall(r"<HOME>/[^\s`）)；;，、,]+", PAPER_TXT):
    path_tokens.add(tok.rstrip("。.；;"))
resolved = 0
for tok in sorted(path_tokens):
    if tok.startswith(".../"):
        cands = [os.path.join(ROOT, tok[4:]), os.path.join(os.path.dirname(ROOT), tok[4:])]
    else:
        cands = [tok]
    if any(any(ch in c for ch in ["<", ">", "*", "（", "）", " ", "，", ";", "；", "{", "}"]) for c in cands):
        continue
    cands = [c.rstrip("/") if c.endswith("/") else c for c in cands]
    exists = any(os.path.exists(c) for c in cands)
    resolved += 1
    add_check(f"source_path_exists:{tok[:90]}", exists, cands[0] if len(cands) == 1 else " | ".join(cands))
add_check("source_paths:count_ge_30", resolved >= 30, f"resolved={resolved}")

# ---------------------------------------------------------------- A 数字字面量核对
# (label, literal, [source keys]) — literal must appear in paper AND in >=1 listed source.
NUM = [
    # R1 / 官方线锚点
    ("R1:env_success_131", "131/300", ["R1"]),
    ("R1:wga_158", "158/300", ["R1"]),
    ("R1:replay_floor_23", "23/300", ["R1"]),
    ("R1:quadrants", "147 / 120 / 11 / 22", ["R1"]),
    ("R1:mcnemar_p", "4.591774807899561e-41", ["R1"]),
    ("R1:mcnemar_b135_c0", "b=135, c=0", ["R1"]),
    ("R1:max_success_distance", "15.981467596257747", ["R1"]),
    ("R1:min_failure_distance", "16.536736220124546", ["R1"]),
    ("R1:success_pct", "43.6666666667%", ["R1"]),
    ("R1:wga_pct", "52.6666666667%", ["R1"]),
    ("R1:floor_pct", "7.6666666667%", ["R1"]),
    ("A2:anchor_300_300", "300/300", ["A2"]),
    ("A2:swap_131_300", "131/300", ["A2"]),
    ("A2:swap_pct", "43.6667%", ["A2"]),
    ("PANEL:official_739_900", "739/900", ["PANEL"]),
    ("PANEL:official_pct", "82.11%", ["PANEL"]),
    ("PANEL:official_reported", "81.5556%", ["PANEL"]),
    # R2
    ("R2:intact_50", "50/50", ["R2"]),
    ("R2:bypass_34", "34/50", ["R2"]),
    ("R2:p_exact", "1/32768", ["R2"]),
    ("R2:p_float", "0.000030517578125", ["R2"]),
    ("R2:l2_mean", "3.0474994183", ["R4"]),
    # R4
    ("R4:bypass_36", "36/50", ["R4"]),
    ("R4:p_exact_seed1", "1/8192", ["R4"]),
    ("R4:p_float_seed1", "0.0001220703125", ["R4"]),
    ("R4:l2_mean_seed1", "3.1575372810", ["R4"]),
    ("R4:l2_mean_seed42", "3.0485030194", ["R4"]),
    # R5 / R6
    ("R5:intact_43", "43/50", ["R5"]),
    ("R5:bypass_1", "1/50", ["R5"]),
    ("R5:p_exact", "1/2199023255552", ["R5"]),
    ("R5:p_float", "4.547473508864641e-13", ["R5"]),
    ("R5:l2_mean", "5.576754154445569", ["R5"]),
    ("R6:l2_mean", "5.38639061500008", ["R6"]),
    ("R5:archive_bytes", "13,136,247,974", ["R5"]),
    ("R5:zip_sha", "7cfbd6d90fa2f27876379a5ff169715a36ed82edbda64f9e5b5bfa34d212f318", ["R5"]),
    ("R5:h5_bytes", "46,300,921,856", ["R5"]),
    ("R5:h5_sha", "b6ebd9ac94bbe9e383f6e7a9cd92d74e9aa665ea57b758ed3717b0ee7df8d4fb", ["R5"]),
    ("ckpt_bytes", "36,091,315", ["R5"]),
    ("ckpt_sha", "f380f5493d0ec06f75c6c74f95e02c21ee93ca6d2ff2cc8df28d015ee0b3f2d8", ["R5"]),
    # R7
    ("R7:bypass_27", "27/50", ["R7"]),
    ("R7:p_exact", "897/1048576", ["R7"]),
    ("R7:p_float", "0.0008554458618164062", ["R7"]),
    ("R7:l2_mean", "2.5202795065527197", ["R7"]),
    ("R7:archive_bytes", "23,750,614,946", ["R7"]),
    ("R7:h5_bytes", "98,905,882,624", ["R7"]),
    ("R7:h5_sha", "85a7dddfa1801302abcb175a80a23bb69c78291dd977ce40d69aedcb9123da06", ["R7"]),
    # R8
    ("R8:bypass_33", "33/50", ["R8"]),
    ("R8:p_exact", "1/65536", ["R8"]),
    ("R8:p_float", "1.52587890625e-05", ["R8"]),
    ("R8:l2_mean", "10.2420722127777", ["R8"]),
    ("R8:step0_19", "19/50", ["R8"]),
    ("R8:cube_le", "<= 0.04", ["R8"]),
    ("R8:archive_bytes", "46,184,624,478", ["R8"]),
    ("R8:h5_bytes", "101,942,558,720", ["R8"]),
    # R9-0
    ("R90:cos_intent_tworoom", "-0.006", ["R90"]),
    ("R90:cos_intent_reacher", "0.030", ["R90"]),
    ("R90:cos_intent_cube", "-0.185", ["R90"]),
    ("R90:cos_goal_tworoom", "0.969", ["R90"]),
    ("R90:cos_goal_reacher", "0.992", ["R90"]),
    ("R90:cos_goal_cube", "0.597", ["R90"]),
    ("R90:l2_tworoom", "0.593", ["R90"]),
    ("R90:l2_reacher", "0.723", ["R90"]),
    ("R90:l2_cube", "0.829", ["R90"]),
    ("R90:norm_out_tworoom", "34.7%", ["R90"]),
    ("R90:norm_out_reacher", "56.7%", ["R90"]),
    ("R90:norm_out_cube", "46.7%", ["R90"]),
    ("R90:shuffle_tworoom_px", "44.74 px", ["R90"]),
    ("R90:room_change", "21.5%", ["R90"]),
    ("R90:entropy", "0.529 bit", ["R90"]),
    ("R90:shuffle_reacher", "3.4825", ["R90"]),
    ("R90:shuffle_cube_pos", "0.22485 m", ["R90"]),
    ("R90:shuffle_cube_quat", "1.5993 rad", ["R90"]),
    ("R90:retention_tworoom", "65.22%", ["R90"]),
    ("R90:retention_reacher", "54.76%", ["R90"]),
    ("R90:retention_reacher_subset", "53.06%", ["R90"]),
    ("R90:retention_cube", "45.16%", ["R90"]),
    ("R90:cube_preaction", "46.88%", ["R90"]),
    ("R90:reacher_preaction", "55.81%", ["R90"]),
    # R9-1
    ("R91:goal_r2_median_tworoom", ".9393", ["R91"]),
    ("R91:goal_r2_median_reacher", ".9837", ["R91"]),
    ("R91:goal_r2_median_cube", ".3564", ["R91"]),
    ("R91:goal_r2_aggregate_tworoom", ".5920", ["R91"]),
    ("R91:goal_r2_aggregate_reacher", ".7935", ["R91"]),
    ("R91:goal_r2_aggregate_cube", ".4269", ["R91"]),
    ("R91:goal_r2_pooled_tworoom", ".4009", ["R91"]),
    ("R91:goal_r2_pooled_reacher", ".7235", ["R91"]),
    ("R91:goal_r2_pooled_cube", ".2831", ["R91"]),
    ("R91:current_r2_tworoom", ".8538", ["R91"]),
    ("R91:current_r2_reacher", ".9442", ["R91"]),
    ("R91:current_r2_cube", ".6290", ["R91"]),
    ("R91:joint_r2_tworoom", ".9898", ["R91"]),
    ("R91:joint_r2_reacher", ".9946", ["R91"]),
    ("R91:joint_r2_cube", ".8505", ["R91"]),
    ("R91:partial_gc_tworoom", ".4345", ["R91"]),
    ("R91:partial_gc_reacher", ".6905", ["R91"]),
    ("R91:partial_gc_cube", ".3228", ["R91"]),
    ("R91:centered_cos_tworoom", ".923", ["R91"]),
    ("R91:centered_cos_reacher", ".978", ["R91"]),
    ("R91:centered_cos_cube", ".563", ["R91"]),
    ("R91:md_ratio_tworoom", "3.76×", ["R91"]),
    ("R91:md_ratio_reacher", "3.25×", ["R91"]),
    ("R91:md_ratio_cube", "2.61×", ["R91"]),
    ("R91:md_inj_tworoom", "14.27", ["R91"]),
    ("R91:md_ref_tworoom", "3.80", ["R91"]),
    ("R91:ln1024", "LayerNorm(1024)", ["R91"]),
    # R9-2
    ("R92:calib_21", "21/50", ["R92"]),
    ("R92:noise04_45", "45/50", ["R92"]),
    ("R92:noise08_33", "33/50", ["R92"]),
    ("R92:swap_20", "20/50", ["R92"]),
    ("R92:random_6", "6/50", ["R92"]),
    ("R92:calib_p_intact", "1.0490417e-05", ["R92"]),
    ("R92:calib_p_bypass", "0.21011353", ["R92"]),
    ("R92:noise04_p_intact", "0.6875", ["R92"]),
    ("R92:noise04_p_bypass", "0.00012111664", ["R92"]),
    ("R92:noise08_p_intact", "0.021270752", ["R92"]),
    ("R92:noise08_p_bypass", "0.17956543", ["R92"]),
    ("R92:swap_p_intact", "2.3841858e-07", ["R92"]),
    ("R92:swap_p_bypass", "0.16706848", ["R92"]),
    ("R92:random_p_intact", "7.8398443e-10", ["R92"]),
    ("R92:random_p_bypass", "5.7220459e-06", ["R92"]),
    ("R92:swap_goal_dist", "3.96838", ["R92"]),
    ("R92:swap_own_dist", "0.28799", ["R92"]),
    ("R92:calib_subspace_var", "99.45%", ["R92"]),
    # R9-3
    ("R93:heldout_r2", "0.39788", ["R93"]),
    ("R93:insample_r2", "0.96293", ["R93"]),
    ("R93:surrogate_25", "25/50", ["R93"]),
    ("R93:v2_p_intact", "1.211166e-4", ["R93"]),
    ("R93:v2_p_bypass", "0.80361938", ["R93"]),
    ("R93:ci_intact", "[-0.4896, -0.2304]", ["R93"]),
    ("R93:ci_bypass", "[-0.1713, +0.0913]", ["R93"]),
    ("R93:branch", "3_indistinguishable_from_bypass", ["R93"]),
    # R9-4
    ("R94:temporal_tworoom", "0.8444", ["R94"]),
    ("R94:temporal_reacher", "0.9559", ["R94"]),
    ("R94:temporal_cube", "0.7944", ["R94"]),
    ("R94:cross_tworoom", "0.0233", ["R94"]),
    ("R94:cross_reacher", "−0.0084", ["R94"]),
    ("R94:cross_cube", "−0.0612", ["R94"]),
    ("R94:noise05_tworoom", "0.9746", ["R94"]),
    ("R94:noise05_reacher", "0.9793", ["R94"]),
    ("R94:noise05_cube", "0.9819", ["R94"]),
    ("R94:noise10_tworoom", "0.8520", ["R94"]),
    ("R94:noise10_reacher", "0.8889", ["R94"]),
    ("R94:noise10_cube", "0.9106", ["R94"]),
    ("R94:goal_swap_action_tworoom", "1.1123", ["R94"]),
    ("R94:goal_swap_action_reacher", "0.8718", ["R94"]),
    ("R94:goal_swap_action_cube", "1.2681", ["R94"]),
    ("R94:branch", "state_dependent_strong", ["R94"]),
    # V1
    ("V1:duration", "224.636", ["V1B"]),
    ("V1:size", "6,266,011", ["V1B"]),
    ("V1:frames", "6735", ["V1B"]),
    ("V1:frames_494", "494 帧", ["V1A"]),
    ("V1:checks", "VERIFY_CHECKS=47", ["V1B"]),
]

for label, lit, keys in NUM:
    lit_n = lit.replace("\u2212", "-")
    in_paper = lit_n in PAPER_NORM
    src_hits = [k for k in keys if lit_n in text_of(k)]
    add_check(
        f"num:{label}[{lit}]",
        in_paper and len(src_hits) > 0,
        f"in_paper={in_paper}; src_hits={src_hits}; keys={keys}",
    )

# ---------------------------------------------------------------- B 结构化核对
def expect(name, actual, expected, tol=None):
    if tol is None:
        ok = actual == expected
    else:
        ok = abs(float(actual) - float(expected)) <= tol
    add_check(name, ok, f"actual={actual!r} expected={expected!r}")


# R1 recompute
r1 = load_json(S["R1J"])
expect("struct:R1.b_env_success", g(r1, "readouts.b_env_success.count"), 131)
expect("struct:R1.b_env_success.n", g(r1, "readouts.b_env_success.denominator"), 300)
expect("struct:R1.wga", g(r1, "readouts.wrong_goal_attainment.count"), 158)
expect("struct:R1.orig", g(r1, "readouts.orig_goal_attainment_under_swap.count"), 131)
expect("struct:R1.floor", g(r1, "readouts.replay_floor.count"), 23)
expect("struct:R1.quad.inj", g(r1, "readouts.quadrants.inj_only"), 147)
expect("struct:R1.quad.orig", g(r1, "readouts.quadrants.orig_only"), 120)
expect("struct:R1.quad.both", g(r1, "readouts.quadrants.both"), 11)
expect("struct:R1.quad.neither", g(r1, "readouts.quadrants.neither"), 22)
expect("struct:R1.mcnemar.b", g(r1, "readouts.mcnemar_swap_vs_replay_floor.b_swap_only"), 135)
expect("struct:R1.mcnemar.c", g(r1, "readouts.mcnemar_swap_vs_replay_floor.c_replay_only"), 0)
expect("struct:R1.mcnemar.p", g(r1, "readouts.mcnemar_swap_vs_replay_floor.p_two_sided_exact"), 4.591774807899561e-41)
expect("struct:R1.radius", g(r1, "readouts.success_radius.official_radius"), 16.0)
expect("struct:R1.max_success_dist", g(r1, "readouts.success_radius.reverse_engineered_max_success_distance"), 15.981467596257747)
expect("struct:R1.min_fail_dist", g(r1, "readouts.success_radius.min_failure_distance"), 16.536736220124546)

# R2 / R4 / R5 / R6 / R7 / R8 verification
for key, path, exp in [
    ("R2", S["R2J"], (50, 34, 16, 0, "1/32768")),
    ("R5", S["R5J"], (43, 1, 42, 0, "1/2199023255552")),
    ("R6", S["R6J"], (43, 1, 42, 0, "1/2199023255552")),
    ("R7", S["R7J"], (43, 27, 19, 3, "897/1048576")),
    ("R8", S["R8J"], (50, 33, 17, 0, "1/65536")),
]:
    d = load_json(path)
    sm = d.get("summary", d)
    expect(f"struct:{key}.valid", bool(d.get("verdict")), True)
    expect(f"struct:{key}.intact", g(sm, "intact_success"), exp[0])
    expect(f"struct:{key}.bypass", g(sm, "bypass_success"), exp[1])
    expect(f"struct:{key}.b", g(sm, "mcnemar.b"), exp[2])
    expect(f"struct:{key}.c", g(sm, "mcnemar.c"), exp[3])
    expect(f"struct:{key}.p_exact", g(sm, "mcnemar.p_exact"), exp[4])
    expect(f"struct:{key}.n", g(sm, "n"), 50)

r4 = load_json(S["R4J"])
expect("struct:R4.seed1.intact", g(r4, "seeds.1.intact_success"), 50)
expect("struct:R4.seed1.bypass", g(r4, "seeds.1.bypass_success"), 36)
expect("struct:R4.seed1.b", g(r4, "seeds.1.mcnemar.b"), 14)
expect("struct:R4.seed1.c", g(r4, "seeds.1.mcnemar.c"), 0)
expect("struct:R4.seed1.p", g(r4, "seeds.1.mcnemar.p_exact"), "1/8192")
expect("struct:R4.seed42.intact", g(r4, "seeds.42.intact_success"), 50)
expect("struct:R4.seed42.bypass", g(r4, "seeds.42.bypass_success"), 34)
expect("struct:R4.seed42.b", g(r4, "seeds.42.mcnemar.b"), 16)
expect("struct:R4.seed42.c", g(r4, "seeds.42.mcnemar.c"), 0)
expect("struct:R4.seed42.p", g(r4, "seeds.42.mcnemar.p_exact"), "1/32768")

# READINGS_ROUND9
rd = load_json(S["READ"])
expect("struct:READ.entries_total", g(rd, "entries_total"), 9)
expect("struct:READ.entries_len", len(g(rd, "entries")), 9)

# R9-0
r90 = load_json(S["R90J"])
c2 = g(r90, "check2_step0_gimme_retention")
expect("struct:R90.tworoom.step0", g(c2, "tworoom.primary.step0_satisfied"), 4)
expect("struct:R90.tworoom.rate", g(c2, "tworoom.primary.bypass_success_rate_non_step0"), 0.6521739130434783, 1e-12)
expect("struct:R90.reacher.step0", g(c2, "reacher.primary.step0_satisfied"), 1)
expect("struct:R90.reacher.retention", g(c2, "reacher.primary.paired_retention_on_intact_success_non_step0"), 23 / 42, 1e-9)
expect("struct:R90.cube.step0", g(c2, "cube.primary.step0_satisfied"), 19)
expect("struct:R90.cube.rate", g(c2, "cube.primary.bypass_success_rate_non_step0"), 0.45161290322580644, 1e-12)
pr = g(r90, "check3_representation_mismatch.probe_runs.tworoom")
expect("struct:R90.cos_intent_tw", g(pr, "intact.cos_predictor_output_vs_intent_paired.median"), -0.006140839239842593, 1e-9)
expect("struct:R90.cos_goal_tw", g(pr, "intact.cos_predictor_output_vs_goal_paired.median"), 0.9691507126576462, 1e-9)
expect("struct:R90.norm_out_tw", g(pr, "bypass.oddfit_injected_intent_vs_intact_predictor_output.frac_norm_outside_ref_minmax"), 0.3466666666666667, 1e-9)
expect("struct:R90.mean_rel_l2_tw", g(pr, "bypass.oddfit_injected_intent_vs_intact_predictor_output.mean_rel_l2_diff"), 0.5927177892800657, 1e-9)

# R9-1
r91 = load_json(S["R91J"])
expect("struct:R91.goalR2.tw", g(r91, "check1_variance_decomposition.tasks.tworoom.per_variable.goal_emb.R2_direction_projection_per_sample.median"), 0.939253, 1e-6)
expect("struct:R91.goalR2.reacher", g(r91, "check1_variance_decomposition.tasks.reacher.per_variable.goal_emb.R2_direction_projection_per_sample.median"), 0.9837, 1e-3)
expect("struct:R91.goalR2.cube", g(r91, "check1_variance_decomposition.tasks.cube.per_variable.goal_emb.R2_direction_projection_per_sample.median"), 0.3564, 1e-3)
expect("struct:R91.goalR2agg.tw", g(r91, "check1_variance_decomposition.tasks.tworoom.per_variable.goal_emb.R2_aggregate_energy_weighted"), 0.592009, 1e-6)
expect("struct:R91.centered_cos.tw", g(r91, "check2_centered_cosine.tasks.tworoom.pairs.goal_emb.centered_per_batch_event.median"), 0.922628, 1e-5)
expect("struct:R91.centered_cos.reacher", g(r91, "check2_centered_cosine.tasks.reacher.pairs.goal_emb.centered_per_batch_event.median"), 0.9776, 5e-4)
expect("struct:R91.centered_cos.cube", g(r91, "check2_centered_cosine.tasks.cube.pairs.goal_emb.centered_per_batch_event.median"), 0.5634, 5e-4)
expect("struct:R91.md_inj.tw", g(r91, "check3_out_of_distribution.tasks.tworoom.mahalanobis.0.1.bypass_injected_MD.median"), 14.27, 0.01)
expect("struct:R91.md_ref.tw", g(r91, "check3_out_of_distribution.tasks.tworoom.mahalanobis.0.1.intact_predictor_MD_in_sample.median"), 3.80, 0.01)

# R9-2
r92v = load_json(S["R92J"])
expect("struct:R92.n_checks", g(r92v, "n_checks"), 140)
expect("struct:R92.n_failed", g(r92v, "n_failed"), 0)
arms = g(r92v, "readings.arms")
expect("struct:R92.calib.success", g(arms, "calib.successes"), 21)
expect("struct:R92.noise04.success", g(arms, "noise04.successes"), 45)
expect("struct:R92.noise08.success", g(arms, "noise08.successes"), 33)
expect("struct:R92.swap.success", g(arms, "swap.successes"), 20)
expect("struct:R92.random.success", g(arms, "random.successes"), 6)
expect("struct:R92.calib.p_intact", g(arms, "calib.paired_mcnemar.vs_intact.p_two_sided_exact"), 1.049041748046875e-05)
expect("struct:R92.calib.p_bypass", g(arms, "calib.paired_mcnemar.vs_raw_bypass.p_two_sided_exact"), 0.210113525390625)
expect("struct:R92.noise04.p_intact", g(arms, "noise04.paired_mcnemar.vs_intact.p_two_sided_exact"), 0.6875)
expect("struct:R92.noise04.p_bypass", g(arms, "noise04.paired_mcnemar.vs_raw_bypass.p_two_sided_exact"), 0.00012111663818359375)
expect("struct:R92.noise08.p_intact", g(arms, "noise08.paired_mcnemar.vs_intact.p_two_sided_exact"), 0.021270751953125)
expect("struct:R92.noise08.p_bypass", g(arms, "noise08.paired_mcnemar.vs_raw_bypass.p_two_sided_exact"), 0.1795654296875)
expect("struct:R92.swap.p_intact", g(arms, "swap.paired_mcnemar.vs_intact.p_two_sided_exact"), 2.384185791015625e-07)
expect("struct:R92.swap.p_bypass", g(arms, "swap.paired_mcnemar.vs_raw_bypass.p_two_sided_exact"), 0.1670684814453125)
expect("struct:R92.random.p_intact", g(arms, "random.paired_mcnemar.vs_intact.p_two_sided_exact"), 7.839844329282641e-10)
expect("struct:R92.random.p_bypass", g(arms, "random.paired_mcnemar.vs_raw_bypass.p_two_sided_exact"), 5.7220458984375e-06)

# R9-3
r93v = load_json(S["R93J"])
expect("struct:R93.n_checks", g(r93v, "n_checks"), 87)
expect("struct:R93.n_failed", g(r93v, "n_failed"), 0)
expect("struct:R93.heldout_r2", g(r93v, "readings.surrogate.heldout_r2_overall"), 0.39787750219071916, 1e-12)
expect("struct:R93.v2.success", g(r93v, "readings.runs.v2.successes"), 25)
expect("struct:R93.v2.p_intact", g(r93v, "readings.runs.v2.paired_mcnemar.vs_intact.p_two_sided_exact"), 0.00012111663818359375)
expect("struct:R93.v2.p_bypass", g(r93v, "readings.runs.v2.paired_mcnemar.vs_raw_bypass.p_two_sided_exact"), 0.803619384765625)
expect("struct:R93.v2.tost_intact_pass", g(r93v, "readings.runs.v2.tost_vs_intact.pass_equivalence"), False)
expect("struct:R93.v2.tost_bypass_pass", g(r93v, "readings.runs.v2.tost_vs_raw_bypass.pass_equivalence"), False)
expect("struct:R93.branch", g(r93v, "readings.decision_branch"), "3_indistinguishable_from_bypass")

# R9-4
r94 = load_json(S["R94J"])
dec = g(r94, "decisions")
expect("struct:R94.temporal.tw", g(dec, "tworoom.temporal_k1_median_cos"), 0.84438031, 1e-8)
expect("struct:R94.cross.tw", g(dec, "tworoom.cross_episode_median_cos"), 0.02332934, 1e-8)
expect("struct:R94.temporal.reacher", g(dec, "reacher.temporal_k1_median_cos"), 0.95590504, 1e-8)
expect("struct:R94.cross.reacher", g(dec, "reacher.cross_episode_median_cos"), -0.00839996, 1e-8)
expect("struct:R94.temporal.cube", g(dec, "cube.temporal_k1_median_cos"), 0.79435771, 1e-8)
expect("struct:R94.cross.cube", g(dec, "cube.cross_episode_median_cos"), -0.06119044, 1e-8)
expect("struct:R94.branch.tw", g(dec, "tworoom.branch"), "state_dependent_strong")
expect("struct:R94.branch.reacher", g(dec, "reacher.branch"), "state_dependent_strong")
expect("struct:R94.branch.cube", g(dec, "cube.branch"), "state_dependent_strong")
expect("struct:R94.goal_swap_action.tw", g(dec, "tworoom.goal_swap_median_action_l2"), 1.11226912, 1e-8)
expect("struct:R94.goal_swap_action.reacher", g(dec, "reacher.goal_swap_median_action_l2"), 0.87184821, 1e-8)
expect("struct:R94.goal_swap_action.cube", g(dec, "cube.goal_swap_median_action_l2"), 1.2680513, 1e-8)
expect("struct:R94.verification.n_checks", g(load_json(S["R94"].replace("/REPORT.md", "/verification.json")), "n_checks"), 34)

# V1b
v1 = load_json(S["V1BJ"])
expect("struct:V1B.duration", g(v1, "duration"), 224.636)
expect("struct:V1B.size", g(v1, "size"), 6266011)
expect("struct:V1B.n_checks", g(v1, "n_checks"), 47)
expect("struct:V1B.failed", g(v1, "failed"), 0)

# ---------------------------------------------------------------- 汇总
n_checks = len(checks)
n_failed = sum(1 for c in checks if not c["ok"])
result = {
    "paper": PAPER,
    "n_checks": n_checks,
    "n_failed": n_failed,
    "errors": errors,
    "rc": 0 if n_failed == 0 else 1,
    "cjk_chars": cjk,
    "source_paths_checked": resolved,
}
out_path = os.path.join(os.path.dirname(PAPER), "verify_paper_20261228.json")
with open(out_path, "w", encoding="utf-8") as f:
    json.dump(result, f, ensure_ascii=False, indent=2)

print(f"paper={PAPER}")
print(f"n_checks={n_checks} n_failed={n_failed} cjk={cjk} source_paths={resolved}")
if errors:
    for e in errors:
        print(f"FAIL {e['check']}: {e['detail']}")
print(f"rc={result['rc']} errors={errors if errors else []}")
sys.exit(result["rc"])
