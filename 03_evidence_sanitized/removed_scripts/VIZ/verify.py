#!/usr/bin/env python3
"""Independently verify index.html against source files and data.json; rc=0 means pass."""
from __future__ import annotations

import datetime
import hashlib
import json
import re
import sqlite3
import sys
from collections import defaultdict
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path("upstream")
# 默认校验本目录页面；可传一个目录参数（如 old_page_R5/）复核历史页面/负对照。
OUT = Path(sys.argv[1]).resolve() if len(sys.argv) > 1 else ROOT / "round9" / "VIZ"
R678_CARDS = ("R6", "R7", "R8")
P = {
    "prereg": ROOT / "round9" / "PREREGISTERED.json",
    "r1_report": ROOT / "round9" / "R1" / "REPORT.md",
    "r1_recompute": ROOT / "round9" / "R1" / "recompute.json",
    "a2_result": ROOT / "round2" / "A2" / "RESULT.md",
    "a2_audit": ROOT / "round2" / "A2" / "audit.json",
    "pc1_report": ROOT / "round7" / "PC1" / "REPORT.md",
    "h3_verification": ROOT / "round7" / "H3" / "verification.json",
    "panel": Path("<HOME>/.hermes/state/panel_jepa_round9_route_a_J3_20261226_1949.md"),
    "kanban": Path("<HOME>/team_kanban/kanban/boards/team-jepa-20261226/kanban.db"),
    "deviations": Path("<HOME>/.hermes/state/deviations.jsonl"),
    "handoff": ROOT / "HANDOFF_20261226_round8_v2.md",
    "r2_report": ROOT / "round9" / "R2" / "REPORT.md",
    "r2_verification": ROOT / "round9" / "R2" / "verification.json",
    "r4_report": ROOT / "round9" / "R4" / "REPORT.md",
    "r4_verification": ROOT / "round9" / "R4" / "verification.json",
    "r5_report": ROOT / "round9" / "R5" / "REPORT.md",
    "r5_verification": ROOT / "round9" / "R5" / "verification.json",
    "r6_report": ROOT / "round9" / "R6" / "REPORT.md",
    "r6_verification": ROOT / "round9" / "R6" / "verification.json",
    "r6_paired": ROOT / "round9" / "R6" / "paired_metrics.json",
    "r7_report": ROOT / "round9" / "R7" / "REPORT.md",
    "r7_verification": ROOT / "round9" / "R7" / "verification.json",
    "r7_paired": ROOT / "round9" / "R7" / "paired_metrics.json",
    "r8_report": ROOT / "round9" / "R8" / "REPORT.md",
    "r8_verification": ROOT / "round9" / "R8" / "verification.json",
    "r8_paired": ROOT / "round9" / "R8" / "paired_metrics.json",
    "readings": ROOT / "round9" / "READINGS_ROUND9.json",
    "assets": ROOT / "round9" / "ASSETS_ROUND9.json",
    "z3_report": ROOT / "round9" / "Z3_REPORT.md",
    "z3_verify": ROOT / "round9" / "VERIFY_ROUND9.json",
    "z4_report": ROOT / "round9" / "Z4_REPORT.md",
    "z4_selfcheck": ROOT / "round9" / "Z4" / "selfcheck.log",
    "z1_evidence": Path("<HOME>/.hermes/state/jepa_round9_cognition_evidence_20261226.md"),
    "z1_recall": Path("<HOME>/.hermes/state/jepa_round9_recall_results_20261226.json"),
    "z2_evidence": Path("<HOME>/.hermes/state/jepa_round9_pusht_cognition_evidence_20261226.md"),
    "z5_evidence": Path("<HOME>/.hermes/state/jepa_round9_orchestration_methodology_evidence_20261227.md"),
}
STATUS_ZH = {"done": "已完成", "running": "进行中", "todo": "待办", "blocked": "阻塞", "triage": "待分诊", "pending": "待办"}


class ArtifactParser(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.metrics = defaultdict(list)
        self._metric_stack = []
        self.sections = []
        self.external = []
        self.svg_count = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        if tag == "section" and attrs.get("id"):
            self.sections.append(attrs["id"])
        if tag == "svg":
            self.svg_count += 1
        for key in ("src", "href", "xlink:href", "poster"):
            if key in attrs and not attrs[key].startswith("#"):
                self.external.append((tag, key, attrs[key]))
        if "data-metric" in attrs:
            self._metric_stack.append([attrs["data-metric"], []])
        else:
            self._metric_stack.append(None)

    def handle_startendtag(self, tag, attrs):
        attrs = dict(attrs)
        for key in ("src", "href", "xlink:href", "poster"):
            if key in attrs and not attrs[key].startswith("#"):
                self.external.append((tag, key, attrs[key]))
        if tag == "svg":
            self.svg_count += 1

    def handle_endtag(self, tag):
        if not self._metric_stack:
            return
        item = self._metric_stack.pop()
        if item is not None:
            key, chunks = item
            text = re.sub(r"\s+", " ", "".join(chunks)).strip()
            self.metrics[key].append(text)

    def handle_data(self, data):
        for item in self._metric_stack:
            if item is not None:
                item[1].append(data)


def load_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def sha256(path):
    h = hashlib.sha256()
    with path.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def ratio(readout):
    return f"{readout['count']}/{readout['denominator']} = {readout['percent']:.2f}%"


def completed_md(path: Path, task_id: str) -> str:
    """看板完成时间 → 'M-D'（本地时区），用于时间流事件日期。"""
    con = sqlite3.connect(f"file:{path}?mode=ro", uri=True)
    try:
        row = con.execute("SELECT completed_at FROM tasks WHERE id=?", (task_id,)).fetchone()
    finally:
        con.close()
    if not row or row[0] is None:
        raise ValueError(f"task {task_id} has no completed_at")
    return datetime.datetime.fromtimestamp(row[0]).strftime("%-m-%-d")


def read_board():
    con = sqlite3.connect(f"file:{P['kanban']}?mode=ro", uri=True)
    con.row_factory = sqlite3.Row
    try:
        return [dict(r) for r in con.execute("SELECT id,title,status,assignee FROM tasks ORDER BY rowid")]
    finally:
        con.close()


def pc1_readings(text):
    a = re.search(r"臂 A（免搜索.*?real_get_cost_calls=(\d+).*?real_scored_candidate_steps=(\d+)", text, re.S)
    b = re.search(r"臂 B（打开搜索.*?real_get_cost_calls=(\d+).*?real_scored_candidate_steps=(\d+)", text, re.S)
    stats = re.search(r"把 `get_cost_calls`、`candidate_action_steps`、`configured_rollout_budget` 写成 `([0-9.]+)`", text)
    num_eval = re.search(r"`eval.num_eval` \| \*\*(\d+)\*\*", text)
    if not all((a, b, stats, num_eval)):
        raise ValueError("PC1 extraction failed")
    return {
        "prior_calls": int(a.group(1)), "prior_steps": int(a.group(2)),
        "cem_calls": int(b.group(1)), "cem_steps": int(b.group(2)),
        "official_stats_hardcoded": stats.group(1), "num_eval": int(num_eval.group(1)),
    }


def panel_readings(text):
    head = re.search(r"实得家数：(\d+)/(\d+)（缺席：([^）]+)）", text)
    stamp = re.search(r"时间：(\d{4}-\d{2}-\d{2}) (\d{2}:\d{2}:\d{2})", text)
    members = [{"name": m.group(1), "status": m.group(2), "seconds": float(m.group(3))}
               for m in re.finditer(r"^## ([^\n·]+?) · (OK|FAIL) · ([0-9.]+)s\s*$", text, re.M)]
    if not head or not stamp:
        raise ValueError("Panel extraction failed")
    return {"date": stamp.group(1), "time": stamp.group(2), "received": int(head.group(1)),
            "expected": int(head.group(2)), "absence": head.group(3), "members": members}


def paired_readings(readings):
    cards = {}
    for entry in readings["entries"]:
        card = entry["card"]
        if card not in ("R2", "R4", "R5"):
            continue
        seed = str(entry["eval_seed"])
        per_card = cards.setdefault(card, {})
        group = per_card.setdefault(seed, {
            "card": card,
            "task": entry["task"],
            "planner": entry["planner"],
            "train_seed": entry["train_seed"],
            "eval_seed": entry["eval_seed"],
            "n": entry["n"],
            "mcnemar": entry["mcnemar"],
            "arms": {},
            "real_calls": {},
            "l2": entry["action_block_l2"],
            "first_div": entry["first_div_step"],
        })
        group["arms"][entry["arm"]] = {
            "success": entry["success"],
            "n": entry["n"],
            "rate": entry["success_rate"],
        }
        group["real_calls"][entry["arm"]] = {
            "total": entry["real_predictor_calls"]["total"],
            "per_solve": entry["real_predictor_calls"]["per_solve"],
            "official_diag_total": entry["real_predictor_calls"]["official_forward_calls_total_diagnostic_only"],
        }
    return {card: [cards[card][k] for k in sorted(cards[card], key=int)] for card in ("R2", "R4", "R5")}


TASK_DISPLAY = {"tworoom": "TwoRoom", "pusht": "Pusht", "reacher": "reacher", "cube": "cube"}
TASK_ORDER = ("tworoom", "pusht", "reacher", "cube")


def count_protocol_deviations(report: str) -> int:
    """数 REPORT.md 里「协议偏离」小节下的编号条目。"""
    count = 0
    in_section = False
    for line in report.splitlines():
        if line.startswith("## "):
            in_section = "协议偏离" in line
            continue
        if in_section and re.match(r"^\d+\.\s", line):
            count += 1
    if count == 0:
        raise ValueError("protocol deviation section has no numbered items")
    return count


def r678_readings():
    """从 R6/R7/R8 的 paired_metrics.json / verification.json / REPORT.md 独立回读。"""
    out = {}
    for card in R678_CARDS:
        key = card.lower()
        pm = load_json(P[f"{key}_paired"])
        ver = load_json(P[f"{key}_verification"])
        report = P[f"{key}_report"].read_text(encoding="utf-8")
        s = pm["summary"]
        if s != ver["summary"]:
            raise ValueError(f"{card}: paired_metrics summary differs from verification summary")
        if ver["rc"] != 0 or s["valid"] is not True:
            raise ValueError(f"{card}: verification rc/valid not clean")
        outcomes = pm["outcomes"]
        b = sum(1 for o in outcomes if o["intact_success"] and not o["bypass_success"])
        c = sum(1 for o in outcomes if (not o["intact_success"]) and o["bypass_success"])
        intact = sum(1 for o in outcomes if o["intact_success"])
        bypass = sum(1 for o in outcomes if o["bypass_success"])
        blocks = [x["action_block_l2"] for x in pm["paired_action_blocks"]]
        if len(outcomes) != s["n"] or len(blocks) != s["action_metric"]["paired_blocks"]:
            raise ValueError(f"{card}: outcome/block counts disagree with summary")
        if (b, c, intact, bypass) != (s["mcnemar"]["b"], s["mcnemar"]["c"], s["intact_success"], s["bypass_success"]):
            raise ValueError(f"{card}: outcomes do not reproduce summary counts")
        if abs(sum(blocks) / len(blocks) - s["action_metric"]["l2_mean"]) > 1e-9:
            raise ValueError(f"{card}: paired blocks do not reproduce l2_mean")
        arms = {arm: {"success": s[f"{arm}_success"], "n": s["n"]} for arm in ("intact", "bypass")}
        calls = {}
        for arm in ("intact", "bypass"):
            per = [int(x["real_predictor_calls"]) for x in s["per_solve"][arm]]
            total = int(s["real_predictor_calls_total"][arm])
            if sum(per) != total:
                raise ValueError(f"{card}/{arm}: per-solve calls do not sum to total")
            calls[arm] = {"per_solve": per, "total": total,
                          "official_diag_total": s["official_forward_calls_total_diagnostic_only"][arm]}
        am = s["action_metric"]
        group = {
            "card": card,
            "task": s.get("task") or ver["scope"].split("/", 1)[0],
            "eval_seed": s["eval_seed"],
            "train_seed": s["pairing"]["train_seed"],
            "n": s["n"],
            "verdict": ver["verdict"],
            "verify_rc": ver["rc"],
            "valid": s["valid"],
            "arms": arms,
            "mcnemar": {"b": s["mcnemar"]["b"], "c": s["mcnemar"]["c"],
                        "p_exact": s["mcnemar"]["p_exact"], "p_two_sided_exact": s["mcnemar"]["p"]},
            "real_calls": calls,
            "l2": {"mean": am["l2_mean"], "paired_blocks": am["paired_blocks"]},
            "first_div": {"value": am["first_div_step_all"], "matched_pairs": len(outcomes)},
            "deviations": count_protocol_deviations(report),
        }
        if card == "R7":
            crit = re.search(r"所有关节逐分量 `\|qpos - target_qpos\| ([<>]=?) 0\.05`", report)
            if not crit:
                raise ValueError("R7: criterion comparator not found in report")
            thresholds = {v["qpos_threshold"] for v in s["criterion_audit"].values()}
            if len(thresholds) != 1:
                raise ValueError("R7: qpos_threshold not single-valued")
            group["criterion"] = f"{crit.group(1)} {thresholds.pop()}"
        if card == "R8":
            audit = s["criterion_audit"]
            comps = {str(v["comparator"]).split()[0] for v in audit.values()}
            thr = {v["distance_threshold"] for v in audit.values()}
            if len(comps) != 1 or len(thr) != 1 or comps != {"<="}:
                raise ValueError("R8: comparator/threshold not as recorded in source")
            line = re.search(r"行 (\d+)：`if np\.linalg\.norm\(obj_pos - tar_pos\) <= 0\.04:`", report)
            if not line:
                raise ValueError("R8: criterion source line not found in report")
            step0 = re.search(r"\|\s*step 0 即满足判据的 episodes\s*\|\s*(\d+)\s*\|\s*(\d+)\s*\|", report)
            if not step0 or step0.group(1) != step0.group(2):
                raise ValueError("R8: step-0 count not found or arms differ")
            group["criterion"] = f"{comps.pop()} {thr.pop()}"
            group["criterion_line"] = f"cube_env.py:{line.group(1)}"
            group["step0"] = f"{step0.group(1)}/{s['n']}"
        out[card] = group
    return out


def derive_current(board):
    """看板快照 → 当前卡；R6 取 pusht eval seed 42 卡（另一张 tworoom 换训练种子卡无实验读数）。"""
    current = {}
    for t in board:
        m = re.match(r"^(R\d+(?:-\d+)?|Z\d+|VIZ2)\s*·", t["title"])
        if not m:
            continue
        key = m.group(1)
        if key == "R6" and "pusht" not in t["title"]:
            continue
        current[key] = t
    return current


def board_snapshot_problems(snap, live):
    """已完成卡逐项相等；快照时为进行中的卡只允许向 done 前进；快照后新增卡 = 漂移。"""
    problems = []
    live_by = {t["id"]: t for t in live}
    snap_ids = {t["id"] for t in snap}
    for t in snap:
        l = live_by.get(t["id"])
        if l is None:
            problems.append(f"snapshot card missing on live board: {t['id']}")
            continue
        if l["title"] != t["title"]:
            problems.append(f"title changed: {t['id']}")
        if t["status"] == "running":
            if l["status"] not in ("running", "done"):
                problems.append(f"in-flight card moved backwards: {t['id']} -> {l['status']}")
        else:
            if l["status"] != t["status"] or (l.get("assignee") or None) != (t.get("assignee") or None):
                problems.append(f"done card drifted: {t['id']}")
    for l in live:
        if l["id"] not in snap_ids:
            problems.append(f"card added after snapshot: {l['id']}")
    return problems


def concl_metrics(paired, r678):
    """结论边界段的数字：任务数、种子清单、train seed、reacher 弱依赖、协议偏离条数。"""
    seed_sets = {
        "tworoom": {g["eval_seed"] for card in ("R2", "R4") for g in paired[card]},
        "pusht": {g["eval_seed"] for g in paired["R5"]} | {r678["R6"]["eval_seed"]},
        "reacher": {r678["R7"]["eval_seed"]},
        "cube": {r678["R8"]["eval_seed"]},
    }
    tasks = [t for t in TASK_ORDER if t in seed_sets]
    trains = {g["train_seed"] for card in paired for g in paired[card]} | {r678[c]["train_seed"] for c in R678_CARDS}
    r7 = r678["R7"]
    tworoom_bp = sorted({g["arms"]["bypass"]["success"] for card in ("R2", "R4") for g in paired[card]})
    pusht_bp = sorted({g["arms"]["bypass"]["success"] for g in paired["R5"]} | {r678["R6"]["arms"]["bypass"]["success"]})

    def span(vals, n):
        return f"{vals[0]}/{n}" if len(vals) == 1 else f"{vals[0]}–{vals[-1]}/{n}"

    return {
        "concl_task_count": str(len(tasks)),
        "concl_tasks": " / ".join(TASK_DISPLAY[t] for t in tasks),
        "concl_train_seed": "/".join(str(x) for x in sorted(trains)),
        "concl_seed_list": "；".join(f"{TASK_DISPLAY[t]} {'/'.join(str(x) for x in sorted(seed_sets[t]))}" for t in tasks),
        "concl_reacher_dep": f"{r7['arms']['bypass']['success']}/{r7['n']}（{100 * r7['arms']['bypass']['success'] / r7['n']:.1f}%）",
        "concl_tworoom_bypass": span(tworoom_bp, paired["R2"][0]["n"]),
        "concl_pusht_bypass": span(pusht_bp, r678["R6"]["n"]),
        "concl_protocol_r6": str(r678["R6"]["deviations"]),
        "concl_protocol_r7": str(r7["deviations"]),
        "concl_protocol_r8": str(r678["R8"]["deviations"]),
        "concl_limit": "表征被消费",
    }


def z_readings():
    def need(pattern, text, label):
        match = re.search(pattern, text)
        if not match:
            raise ValueError(f"{label}: pattern not found")
        return match

    z1_text = P["z1_evidence"].read_text(encoding="utf-8")
    z2_text = P["z2_evidence"].read_text(encoding="utf-8")
    z5_text = P["z5_evidence"].read_text(encoding="utf-8")
    z4_log = P["z4_selfcheck"].read_text(encoding="utf-8")
    z4_report = P["z4_report"].read_text(encoding="utf-8")
    recall = load_json(P["z1_recall"])
    assets = load_json(P["assets"])
    z3v = load_json(P["z3_verify"])

    pairs = need(r"共 `(\d+) 对 / (\d+) 条有向边`", z1_text, "Z1 links")
    total = need(r"全库总数 `(\d+)` 条", z1_text, "Z1 map")
    index = need(r"为 `(\d+)` 节点、`(\d+)` 段", z1_text, "Z1 index")
    a = recall["summary"]["A_registered"]
    b = recall["summary"]["B_unregistered_colloquial"]
    c = recall["summary"]["C_negative"]
    z1 = {
        "links_pairs": int(pairs.group(1)), "links_edges": int(pairs.group(2)),
        "map_total": int(total.group(1)),
        "index_nodes": int(index.group(1)), "index_segments": int(index.group(2)),
        "recall_registered": f"{a['target_hits_top5']}/{a['queries']}",
        "recall_control": f"{b['target_hits_top5']}/{b['queries']}",
        "recall_negative": f"{c['target_hits_top5']}/{c['queries']}",
        "different_shell": recall["summary"]["D_different_shell"]["status"],
    }

    z2_map = need(r"映射总数由本卡写前 (\d+) 变为 (\d+)", z2_text, "Z2 map")
    z2_links = need(r"(\d+) 对双向互链、(\d+) 条有向边", z2_text, "Z2 links")
    z2_ar = need(r"登记臂命中 (\d+)/(\d+)，名次全为 1", z2_text, "Z2 assoc reg")
    z2_ac = need(r"控制臂命中 (\d+)/(\d+)，仅 C4", z2_text, "Z2 assoc ctl")
    z2_sem = need(
        r"语义登记臂 top3 命中 (\d+)/(\d+)，其中 top1 为 (\d+)/(\d+).*?控制臂 top3 命中 (\d+)/(\d+)，其中 top1 为 (\d+)/(\d+)",
        z2_text, "Z2 semantic")
    z2 = {
        "map_before": int(z2_map.group(1)), "map_after": int(z2_map.group(2)),
        "links_pairs": int(z2_links.group(1)), "links_edges": int(z2_links.group(2)),
        "assoc_registered": f"{z2_ar.group(1)}/{z2_ar.group(2)}",
        "assoc_control": f"{z2_ac.group(1)}/{z2_ac.group(2)}",
        "sem_registered_top3": f"{z2_sem.group(1)}/{z2_sem.group(2)}",
        "sem_registered_top1": f"{z2_sem.group(3)}/{z2_sem.group(4)}",
        "sem_control_top3": f"{z2_sem.group(5)}/{z2_sem.group(6)}",
        "sem_control_top1": f"{z2_sem.group(7)}/{z2_sem.group(8)}",
    }

    entries = assets["entries"]
    z3 = {
        "assets_total": len(entries),
        "assets_bytes": sum(int(item["bytes"]) for item in entries),
        "readings_total": int(z3v["readings_total"]),
        "verify_rc": int(z3v["rc"]),
        "checks_total": len(z3v["checks"]),
        "checks_true": sum(1 for v in z3v["checks"].values() if v),
        "errors": len(z3v["errors"]),
    }

    z4_sum = need(r"SUMMARY positive_fail=(\d+) source_fail=(\d+) negative_fail=(\d+) negative_cases=(\d+)",
                  z4_log, "Z4 summary")
    z4_skill_rc = need(r"Z4_SKILLIZATION_RC=(\d+)", z4_log, "Z4 skill rc")
    z4_proc_rc = need(r"SELF_CHECK_PROCESS_RC=(\d+)", z4_log, "Z4 process rc")
    z4_ver = need(r"version: ([\d.]+) → ([\d.]+)", z4_report, "Z4 version")
    z4 = {
        "positive_fail": int(z4_sum.group(1)), "source_fail": int(z4_sum.group(2)),
        "negative_fail": int(z4_sum.group(3)), "negative_cases": int(z4_sum.group(4)),
        "negative_ok": len(re.findall(r"^NEGATIVE_OK\b", z4_log, re.M)),
        "skillization_rc": int(z4_skill_rc.group(1)), "process_rc": int(z4_proc_rc.group(1)),
        "version_before": z4_ver.group(1), "version_after": z4_ver.group(2),
        "files_changed": len(re.findall(r"^### 2\.\d+ ", z4_report, re.M)),
    }

    z5_map = need(r"目标节点当前映射 (\d+) 条", z5_text, "Z5 map count")
    z5_total = need(r"手工写入前总数 (\d+)，写后 (\d+)", z5_text, "Z5 map total")
    z5_links = need(r"合计 (\d+) 对双向互链、(\d+) 条有向边", z5_text, "Z5 links")
    z5_index = need(r"(\d+) 向量条、(\d+) 节点", z5_text, "Z5 index")
    z5_reg = need(
        r"登记臂汇总：联想 top3=(\d+)/(\d+)、top1=(\d+)/(\d+)；语义 top3=(\d+)/(\d+)、top1=(\d+)/(\d+)",
        z5_text, "Z5 reg")
    z5_ctl = need(
        r"控制臂汇总：联想 top3=(\d+)/(\d+)、top1=(\d+)/(\d+)；语义 top3=(\d+)/(\d+)、top1=(\d+)/(\d+)",
        z5_text, "Z5 ctl")
    z5 = {
        "map_count": int(z5_map.group(1)),
        "map_before": int(z5_total.group(1)), "map_after": int(z5_total.group(2)),
        "links_pairs": int(z5_links.group(1)), "links_edges": int(z5_links.group(2)),
        "index_vectors": int(z5_index.group(1)), "index_nodes": int(z5_index.group(2)),
        "assoc_registered_top3": f"{z5_reg.group(1)}/{z5_reg.group(2)}",
        "assoc_registered_top1": f"{z5_reg.group(3)}/{z5_reg.group(4)}",
        "sem_registered_top3": f"{z5_reg.group(5)}/{z5_reg.group(6)}",
        "sem_registered_top1": f"{z5_reg.group(7)}/{z5_reg.group(8)}",
        "assoc_control_top3": f"{z5_ctl.group(1)}/{z5_ctl.group(2)}",
        "assoc_control_top1": f"{z5_ctl.group(3)}/{z5_ctl.group(4)}",
        "sem_control_top3": f"{z5_ctl.group(5)}/{z5_ctl.group(6)}",
        "sem_control_top1": f"{z5_ctl.group(7)}/{z5_ctl.group(8)}",
    }
    return {"Z1": z1, "Z2": z2, "Z3": z3, "Z4": z4, "Z5": z5}


def calls_text(callinfo):
    return f"{callinfo['per_solve']}，总 {callinfo['total']}"


def p_text(mcn):
    return f"{mcn['p_exact']}（{mcn['p_two_sided_exact']}）"


def main():
    failures = []
    passes = []

    def check(condition, label):
        (passes if condition else failures).append(label)

    for name, path in {**P, "index": OUT / "index.html", "data": OUT / "data.json"}.items():
        check(path.is_absolute() and (path.exists() or name == "h3_verification"), f"absolute existing path: {name}")
    if failures:
        for item in failures:
            print("FAIL", item)
        return 1

    html_text = (OUT / "index.html").read_text(encoding="utf-8")
    data = load_json(OUT / "data.json")
    prereg = load_json(P["prereg"])
    recompute = load_json(P["r1_recompute"])
    audit = load_json(P["a2_audit"])
    h3 = load_json(P["h3_verification"]) if P["h3_verification"].exists() else None
    board = read_board()
    pc1 = pc1_readings(P["pc1_report"].read_text(encoding="utf-8"))
    panel = panel_readings(P["panel"].read_text(encoding="utf-8"))
    readings = load_json(P["readings"])
    paired = paired_readings(readings)
    r678 = r678_readings()
    z_values = z_readings()
    r2v = load_json(P["r2_verification"])
    r4v = load_json(P["r4_verification"])
    r5v = load_json(P["r5_verification"])

    parser = ArtifactParser()
    parser.feed(html_text)
    parser.close()

    check(not re.search(r"https?://", html_text, re.I), "no HTTP(S) resource string")
    check(not parser.external, "no external src/href/poster references")
    check(parser.sections == ["purpose", "orchestration", "timeline", "results", "cognition", "conclusion"], "six sections in required order")
    check(parser.svg_count >= 2, "at least two charts")
    check("@@" not in html_text, "no unreplaced template token")
    check("<html lang=\"zh-CN\">" in html_text, "Chinese document language")
    check("data.json" not in parser.external and "build_html.py" not in parser.external, "single-file HTML does not load sibling artifacts")

    for key, entry in data["static_source_manifest"].items():
        path = Path(entry["path"])
        check(path == P[key], f"manifest path identity: {key}")
        check(path.stat().st_size == entry["bytes"], f"manifest bytes: {key}")
        check(sha256(path) == entry["sha256"], f"manifest sha256: {key}")

    check(data["sources"] == {k: str(v) for k, v in P.items()}, "data.json source map")
    check(data["prereg"] == prereg, "data.json preregistered content")
    check(data["r1"]["readouts"] == recompute["readouts"], "data.json R1 readouts")
    check(data["r1"]["status"] == recompute["status"], "data.json R1 status")
    check(data["pc1"] == pc1, "data.json PC1 readings")
    check(data["panel"] == panel, "data.json panel readings")
    check(data["h3"] == h3, "data.json H3 verification")
    check(data["paired"] == paired, "data.json paired readings recomputed from READINGS_ROUND9.json")
    check(data.get("paired678") == r678, "data.json R6/R7/R8 paired readings recomputed from R6/R7/R8 paired_metrics.json")
    for card in R678_CARDS:
        check(r678[card]["valid"] is True and r678[card]["verify_rc"] == 0,
              f"{card} verification.json rc=0 and valid (source)")
        check(r678[card]["verdict"].startswith(card + "_"), f"{card} verdict prefix (source)")
    check(data["z"] == z_values, "data.json Z1-Z5 readings recomputed from sources")
    snap = data.get("board", {}).get("tasks", [])
    snapshot_problems = board_snapshot_problems(snap, board)
    check(not snapshot_problems, "data.json board snapshot consistent with live board (done cards exact; in-flight cards forward-only)")
    for item in snapshot_problems:
        check(False, "board snapshot: " + item)
    check(data["snapshot_date"] == panel["date"], "snapshot date from panel")

    r = recompute["readouts"]
    current = derive_current(snap)
    live_current = derive_current(board)
    check({"R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "Z1", "Z2", "Z3", "Z4", "Z5"} <= set(current),
          "board snapshot has R1-R8 and Z1-Z5")
    check({"R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "Z1", "Z2", "Z3", "Z4", "Z5"} <= set(live_current),
          "live board has R1-R8 and Z1-Z5")
    check(data["board"].get("current") == current, "data.json board current snapshot")
    check(all((current.get(c) or {}).get("status") == "done" for c in R678_CARDS), "R6/R7/R8 board status is done")
    check(any(t["id"] == "t_fa6a7d42" for t in snap), "board snapshot includes VIZ2 card")
    completed_live = {}
    for card in R678_CARDS:
        tid = (current.get(card) or {}).get("id")
        if tid:
            completed_live[card] = completed_md(P["kanban"], tid)
    check(bool(completed_live) and data["board"].get("completed_dates") == completed_live,
          "data.json board R6/R7/R8 completion dates match kanban.db")
    r2_zh = STATUS_ZH.get(current["R2"]["status"], current["R2"]["status"])
    r1_zh = STATUS_ZH.get(current["R1"]["status"], current["R1"]["status"])
    r4_zh = STATUS_ZH.get(current["R4"]["status"], current["R4"]["status"])
    r5_zh = STATUS_ZH.get(current["R5"]["status"], current["R5"]["status"])
    r6_zh = STATUS_ZH.get((current.get("R6") or {}).get("status"), (current.get("R6") or {}).get("status") or "缺失")
    r7_zh = STATUS_ZH.get((current.get("R7") or {}).get("status"), (current.get("R7") or {}).get("status") or "缺失")
    r8_zh = STATUS_ZH.get((current.get("R8") or {}).get("status"), (current.get("R8") or {}).get("status") or "缺失")
    check(r2_zh != "进行中", "R2 board status is not running")
    comparison = r["success_radius"]["comparison"].replace("strict", "").strip()
    radius = r["success_radius"]["official_radius"]
    q = r["quadrants"]
    mcn = r["mcnemar_swap_vs_replay_floor"]

    expected = {
        "r1_status": recompute["status"],
        "r2_status_header": r2_zh,
        "r2_status": r2_zh,
        "r2_status_result": r2_zh,
        "r1_board_status": r1_zh,
        "r4_board_status": r4_zh,
        "r5_board_status": r5_zh,
        "r4_status_header": r4_zh,
        "r5_status_header": r5_zh,
        "r6_status_header": r6_zh,
        "r7_status_header": r7_zh,
        "r8_status_header": r8_zh,
        "r6_board_status": r6_zh,
        "r7_board_status": r7_zh,
        "r8_board_status": r8_zh,
        "official_radius": f"{comparison} {radius:.1f}",
        "goal_binding": "原 goal" if "original dataset goal" in recompute["official_criterion"]["goal_binding"] else "未定位",
        "a2_anchor": f"{audit['anchor_a_successes']}/{audit['n']}",
        "a2_b_env_success": f"{r['b_env_success']['count']}/{r['b_env_success']['denominator']}",
        "wga": ratio(r["wrong_goal_attainment"]),
        "wrong_goal_attainment": ratio(r["wrong_goal_attainment"]),
        "replay_floor": ratio(r["replay_floor"]),
        "quadrants": " / ".join(str(q[k]) for k in ("inj_only", "orig_only", "both", "neither")),
        "mcnemar_b": str(mcn["b_swap_only"]),
        "mcnemar_c": str(mcn["c_replay_only"]),
        "mcnemar_p": str(mcn["p_two_sided_exact"]),
        "pc1_prior_calls": str(pc1["prior_calls"]),
        "pc1_prior_steps": str(pc1["prior_steps"]),
        "pc1_cem_calls": str(pc1["cem_calls"]),
        "pc1_cem_steps": str(pc1["cem_steps"]),
        "pc1_stats_zero": pc1["official_stats_hardcoded"],
        "pc1_num_eval": str(pc1["num_eval"]),
        "watchdog_minutes": str(prereg["cost_guard"]["single_arm_timeout_minutes"]),
        "panel_received": f"{panel['received']}/{panel['expected']}",
        "board_total": str(len(board)),
    }
    if h3 is not None:
        expected["h3_stable_count"] = str(h3["insert_stable_segment_count"])
    for key in ("inj_only", "orig_only", "both", "neither"):
        expected[f"quad_{key}"] = str(q[key])
    for member in panel["members"]:
        expected[f"panel_status_{member['name']}"] = member["status"]
    if h3 is not None:
        for pair_name, pair in h3["pairs"].items():
            expected[f"h3_{pair_name}_base"] = f"{pair['baseline']['wins']}/{pair['baseline']['n']}"
            expected[f"h3_{pair_name}_mask"] = f"{pair['candidate']['wins']}/{pair['candidate']['n']}"
            expected[f"h3_{pair_name}_p"] = str(pair["paired_mcnemar"]["p_value"])

    r2g = paired["R2"][0]
    r4by = {g["eval_seed"]: g for g in paired["R4"]}
    r5g = paired["R5"][0]

    def add_paired(prefix, group):
        mcn = group["mcnemar"]
        expected[prefix + "_intact"] = f"{group['arms']['intact']['success']}/{group['arms']['intact']['n']}"
        expected[prefix + "_bypass"] = f"{group['arms']['bypass']['success']}/{group['arms']['bypass']['n']}"
        expected[prefix + "_calls_intact"] = calls_text(group["real_calls"]["intact"])
        expected[prefix + "_calls_bypass"] = calls_text(group["real_calls"]["bypass"])
        expected[prefix + "_b"] = str(mcn["b"])
        expected[prefix + "_c"] = str(mcn["c"])
        expected[prefix + "_p"] = p_text(mcn)
        expected[prefix + "_l2"] = f"{group['l2']['mean']:.10f}"
        expected[prefix + "_firstdiv"] = str(group["first_div"]["value"])

    add_paired("r2", r2g)
    add_paired("r4_s1", r4by[1])
    add_paired("r4_s42", r4by[42])
    add_paired("r5", r5g)
    expected["r5_official_diag"] = (
        f"{r5g['real_calls']['intact']['official_diag_total']} vs "
        f"{r5g['real_calls']['bypass']['official_diag_total']}"
    )

    for card in R678_CARDS:
        g = r678[card]
        prefix = card.lower()
        add_paired(prefix, g)
        expected[prefix + "_official_diag"] = (
            f"{g['real_calls']['intact']['official_diag_total']} vs "
            f"{g['real_calls']['bypass']['official_diag_total']}"
        )
        expected[prefix + "_deviations"] = str(g["deviations"])
    expected["r7_criterion"] = r678["R7"]["criterion"]
    expected["r8_criterion"] = r678["R8"]["criterion"]
    expected["r8_criterion_line"] = r678["R8"]["criterion_line"]
    expected["r8_step0"] = r678["R8"]["step0"]
    expected["r7_bypass_rate"] = f"{100 * r678['R7']['arms']['bypass']['success'] / r678['R7']['n']:.1f}%"
    expected.update(concl_metrics(paired, r678))

    z1, z2, z3, z4, z5 = z_values["Z1"], z_values["Z2"], z_values["Z3"], z_values["Z4"], z_values["Z5"]
    expected.update({
        "z1_pairs": str(z1["links_pairs"]), "z1_edges": str(z1["links_edges"]),
        "z1_map_total": str(z1["map_total"]),
        "z1_index_nodes": str(z1["index_nodes"]), "z1_index_segments": str(z1["index_segments"]),
        "z1_recall_registered": z1["recall_registered"], "z1_recall_control": z1["recall_control"],
        "z1_recall_negative": z1["recall_negative"],
        "z2_pairs": str(z2["links_pairs"]), "z2_edges": str(z2["links_edges"]),
        "z2_map_before": str(z2["map_before"]), "z2_map_after": str(z2["map_after"]),
        "z2_assoc_registered": z2["assoc_registered"], "z2_assoc_control": z2["assoc_control"],
        "z2_sem_registered_top3": z2["sem_registered_top3"], "z2_sem_registered_top1": z2["sem_registered_top1"],
        "z2_sem_control_top3": z2["sem_control_top3"], "z2_sem_control_top1": z2["sem_control_top1"],
        "z3_assets_total": str(z3["assets_total"]), "z3_assets_bytes": str(z3["assets_bytes"]),
        "z3_readings_total": str(z3["readings_total"]), "z3_verify_rc": str(z3["verify_rc"]),
        "z3_checks_true": str(z3["checks_true"]), "z3_checks_total": str(z3["checks_total"]),
        "z3_errors": str(z3["errors"]),
        "z4_files_changed": str(z4["files_changed"]),
        "z4_version_before": z4["version_before"], "z4_version_after": z4["version_after"],
        "z4_negative_ok": str(z4["negative_ok"]), "z4_negative_cases": str(z4["negative_cases"]),
        "z4_positive_fail": str(z4["positive_fail"]), "z4_source_fail": str(z4["source_fail"]),
        "z4_negative_fail": str(z4["negative_fail"]),
        "z4_skillization_rc": str(z4["skillization_rc"]), "z4_process_rc": str(z4["process_rc"]),
        "z5_pairs": str(z5["links_pairs"]), "z5_edges": str(z5["links_edges"]),
        "z5_map_count": str(z5["map_count"]), "z5_map_before": str(z5["map_before"]),
        "z5_map_after": str(z5["map_after"]),
        "z5_index_vectors": str(z5["index_vectors"]), "z5_index_nodes": str(z5["index_nodes"]),
        "z5_assoc_registered_top1": z5["assoc_registered_top1"],
        "z5_assoc_control_top1": z5["assoc_control_top1"],
        "z5_sem_registered_top3": z5["sem_registered_top3"],
        "z5_sem_registered_top1": z5["sem_registered_top1"],
        "z5_sem_control_top3": z5["sem_control_top3"],
    })

    for key, value in expected.items():
        actual = parser.metrics.get(key, [])
        check(bool(actual), f"metric present: {key}")
        check(bool(actual) and all(x == value for x in actual), f"metric value: {key} == {value}")

    for key in ("r2_status", "r2_status_header", "r2_status_result"):
        check(all(x != "进行中" for x in parser.metrics.get(key, [])), f"{key} is not '进行中'")

    check(re.search(r"潜在空间预测[^<，。；]{0,2}参与决策", html_text) is None,
          "wording: no unnegated '潜在空间预测参与决策' claim anywhere")
    check(re.search(r"(?:cube|reacher)[^<]{0,12}未验证", html_text) is None,
          "wording: no stale 'cube/reacher 未验证' boundary anywhere")
    concl_parts = html_text.split('id="conclusion"', 1)
    concl_section = concl_parts[1] if len(concl_parts) > 1 else ""
    check(bool(concl_section), "conclusion section present")
    check("四任务" in concl_section, "conclusion states four-task verification")
    check("表征被消费" in concl_section, "conclusion limits claim to 表征被消费")
    check(len(concl_section) > 0 and "潜在空间" in concl_section, "conclusion names the J3 limit explicitly")
    check(r2v["intact_success"] == r2g["arms"]["intact"]["success"] and r2v["bypass_success"] == r2g["arms"]["bypass"]["success"],
          "R2 success agrees with R2/verification.json")
    for seed_key in ("1", "42"):
        rv = r4v["seeds"][seed_key]
        grp = r4by[int(seed_key)]
        check(rv["intact_success"] == grp["arms"]["intact"]["success"] and rv["bypass_success"] == grp["arms"]["bypass"]["success"],
              f"R4 seed {seed_key} success agrees with R4/verification.json")
        check(rv["mcnemar"]["b"] == grp["mcnemar"]["b"] and rv["mcnemar"]["c"] == grp["mcnemar"]["c"],
              f"R4 seed {seed_key} McNemar agrees with R4/verification.json")
    s5 = r5v["summary"]
    check(s5["intact_success"] == r5g["arms"]["intact"]["success"] and s5["bypass_success"] == r5g["arms"]["bypass"]["success"],
          "R5 success agrees with R5/verification.json")
    check(s5["mcnemar"]["b"] == r5g["mcnemar"]["b"] and s5["mcnemar"]["c"] == r5g["mcnemar"]["c"],
          "R5 McNemar agrees with R5/verification.json")

    check(audit["shifted_b_successes"] == r["b_env_success"]["count"], "A2 B success agrees with R1")
    check(audit["n"] == r["b_env_success"]["denominator"], "A2 denominator agrees with R1")
    check(sum(q.values()) == r["b_env_success"]["denominator"], "quadrants sum to denominator")
    check(mcn["both"] + mcn["neither"] + mcn["b_swap_only"] + mcn["c_replay_only"] == audit["n"], "McNemar cells sum to denominator")
    check(len(panel["members"]) == panel["expected"], "panel denominator equals listed members")
    check(sum(1 for m in panel["members"] if m["status"] == "OK") == panel["received"], "panel OK count equals received")
    check(h3 is None or h3["insert_stable_segment_count"] == len(h3["insert_stable_segments"]), "H3 stable count equals listed segments")

    deviation_hits = []
    with P["deviations"].open(encoding="utf-8") as f:
        for line in f:
            if panel["date"] not in line:
                continue
            try:
                item = json.loads(line)
            except json.JSONDecodeError:
                continue
            if "编排者越界写执行件" in item.get("action", "") or "R1 卡面未先列" in item.get("action", ""):
                deviation_hits.append(item)
    check(len(deviation_hits) == 2, "exactly two current-round deviations")
    check([x["action"] for x in data["deviations"]] == [x["action"] for x in deviation_hits], "data.json deviation actions match ledger")

    for label in passes:
        print("PASS", label)
    for label in failures:
        print("FAIL", label)
    print(f"SUMMARY pass={len(passes)} fail={len(failures)}")
    return 0 if not failures else 1


if __name__ == "__main__":
    sys.exit(main())
