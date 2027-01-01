#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""独立复算脚本（ORG 结构件验收）：不 import orchestration_gate，独立读产物并对账。"""
import hashlib
import json
import os
import re
import subprocess
import sys

GATE = "<HOME>/.hermes/scripts/orchestration_gate.py"
SKILL = "<HOME>/.hermes/skills/governance/pulsed-orchestration/SKILL.md"
TEMPLATE = "<HOME>/.hermes/templates/HANDOFF_TEMPLATE.md"
HANDOFF = "HANDOFF_20261228_round9_v2.md"
LEDGER = "<HOME>/.hermes/state/orchestration_gate/runs.jsonl"
PY = "/usr/bin/python3.10"

fails = []


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


def ok(cond, msg):
    print(("PASS " if cond else "FAIL ") + msg)
    if not cond:
        fails.append(msg)


# R1 artifacts exist + hashes
for p in (GATE, SKILL, TEMPLATE):
    ok(os.path.exists(p) and os.path.getsize(p) > 0,
       "artifact %s bytes=%d sha256=%s" % (p, os.path.getsize(p) if os.path.exists(p) else -1,
                                           sha(p) if os.path.exists(p) else "-"))

# R2 skill spec
txt = open(SKILL, encoding="utf-8").read()
m = re.search(r"^description:\s*(.+)$", txt, re.M)
desc = m.group(1).strip() if m else ""
ok(0 < len(desc) <= 60, "skill description len=%d (<=60)" % len(desc))
trig = [k for k in ("编排", "派卡", "蜂群", "脉动", "CEO统筹") if k in desc]
ok(len(trig) == 5, "skill trigger words %d/5: %s" % (len(trig), ",".join(trig)))
for kw in ("判据先冻结", "已验证资产", "脉动式派发", "持久目录", "原样上报",
           "执行端不得做判断", "运行输出", "复算脚本", "仪器对照", "一行结论",
           "何时必须加载", "绕过要声明"):
    ok(kw in txt, "skill contains '%s'" % kw)

# R3 template spec
tt = open(TEMPLATE, encoding="utf-8").read()
heads = re.findall(r"^## §(\d+)", tt, re.M)
ok(heads == [str(i) for i in range(1, 11)], "template sections=%s" % ",".join(heads))
for kw in ("本窗口新增", "待<redacted>裁", "必填", "当前阶段", "指纹", "复跑"):
    ok(kw in tt, "template contains '%s'" % kw)

# R4 gate does not copy preflight three questions
gt = open(GATE, encoding="utf-8").read()
for bad in ("q1_converges", "_is_self_answer", "Q1 这个量", "SELF_ONLY"):
    ok(bad not in gt, "gate does not copy preflight question logic: %s absent" % bad)
for need in ("--selftest", "--handoff", "--card", "orchestration_gate/runs.jsonl"):
    ok(need in gt, "gate exposes %s" % need)

# R5 selftest real run + independent parse
r = subprocess.run([PY, GATE, "--selftest"], capture_output=True, text=True, timeout=120)
out = r.stdout or ""
mm = re.search(r"正负例 (\d+)/(\d+)（正例 (\d+)，负例 (\d+)）", out)
ok(r.returncode == 0 and bool(mm), "selftest rc=%d" % r.returncode)
if mm:
    got, total, npos, nneg = map(int, mm.groups())
    ok(got == total == npos + nneg, "selftest parsed %d/%d pos=%d neg=%d" % (got, total, npos, nneg))
    ok(npos >= 2 and nneg >= 3, "selftest pos>=2 neg>=3")
    ok(out.count("✅") >= total, "selftest checkmarks=%d >= total=%d" % (out.count("✅"), total))

# R6 ledger accounting
rows = []
if os.path.exists(LEDGER):
    for line in open(LEDGER, encoding="utf-8"):
        line = line.strip()
        if line:
            rows.append(json.loads(line))
card_rows = [x for x in rows if x.get("kind") == "card"]
ok(len(rows) >= 1, "ledger rows=%d" % len(rows))
ok(any(x.get("passed") is True for x in card_rows), "ledger has a passed card record")
ok(any(x.get("passed") is False for x in card_rows), "ledger has a rejected card record")

# R7 handoff real run + consistency
rh = subprocess.run([PY, GATE, "--handoff", HANDOFF], capture_output=True, text=True, timeout=120)
ho = rh.stdout or ""
miss_lines = [l for l in ho.splitlines() if l.strip().startswith("❌")]
mmiss = re.search(r"交接页缺 (\d+) 节/项", ho)
ok(bool(mmiss) and int(mmiss.group(1)) == len(miss_lines),
   "handoff rc=%d missing_count=%s cross_marks=%d" % (rh.returncode, mmiss.group(1) if mmiss else "-", len(miss_lines)))

print("\nRESULT: %s (%d fails)" % ("ALL CHECKS PASS" if not fails else "FAIL", len(fails)))
sys.exit(0 if not fails else 1)
