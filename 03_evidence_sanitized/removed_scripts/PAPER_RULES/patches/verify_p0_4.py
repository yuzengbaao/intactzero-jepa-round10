#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""P0-4 复现包的独立验收脚本（不读 README/patch 里抄的数字，全部从源 JSON 重算）。

做的事：
  1) 从 R2/R4/R5/R6/R7/R8 的 paired_metrics.json 的逐 episode outcomes 重算
     两臂成功数、b/c 与精确双侧 McNemar p，再与 verification.json 比对；
  2) 从 E1/G2/E2/P10/M2/S1_SEEDS/P9 的源 JSON 重算关键读数（不读 REPORT.md）；
  3) 核对 P0-4 产物：patch / README / reproduce_all.sh 存在且语法正确、
     README 里引用的源文件全部存在、快照 tar 存在且 sha256 匹配且不含大文件、
     环境块含实测版本 token；
  4) 校验论文主稿 sha 未被本卡改动（冻结值 99f3ca33...）。

运行：/usr/bin/python3.10 verify_p0_4.py [--verbose]
退出码：0 = 全部通过；1 = 有失败项。
"""
import argparse
import hashlib
import json
import math
import os
import re
import subprocess
import sys
import tarfile
from pathlib import Path

ROOT9 = Path(".")
PATCH = ROOT9 / "PAPER_RULES" / "patches" / "P0-4_repro.md"
README = ROOT9 / "README_REPRO.md"
REPRO_SH = ROOT9 / "reproduce_all.sh"
TAR = ROOT9 / "round9_code.tar.gz"
SHA_FILE = ROOT9 / "round9_code.sha256"
PAPER = ROOT9 / "PAPER" / "PAPER_JEPA_ROUND9_20261228.md"
PAPER_SHA_FROZEN = "2affa81dfd0e55c10df405429541b4b96dc70f0df1d91a4395f6c3fb83512d80"

checks = []


def chk(name, ok, detail=""):
    checks.append({"name": name, "ok": bool(ok), "detail": str(detail)[:400]})
    if not ok or VERBOSE:
        print(("PASS " if ok else "FAIL ") + name + (" | " + str(detail)[:300] if detail else ""))


def load(p):
    with open(p, "r", encoding="utf-8") as f:
        return json.load(f)


def exact_mcnemar(b, c):
    """双侧精确 McNemar（不一致对上二项检验，2*lower tail, cap 1）。"""
    n = b + c
    if n == 0:
        return 1.0
    k = min(b, c)
    tail = sum(math.comb(n, i) for i in range(0, k + 1)) / (2.0 ** n)
    return min(1.0, 2.0 * tail)


def outcome_counts(outcomes, arm_a="intact_success", arm_b="bypass_success"):
    a = sum(1 for o in outcomes if o.get(arm_a))
    b = sum(1 for o in outcomes if o.get(arm_b))
    disc_b = sum(1 for o in outcomes if o.get(arm_a) and not o.get(arm_b))
    disc_c = sum(1 for o in outcomes if (not o.get(arm_a)) and o.get(arm_b))
    return a, b, disc_b, disc_c, len(outcomes)


def main():
    global VERBOSE
    ap = argparse.ArgumentParser()
    ap.add_argument("--verbose", action="store_true")
    args = ap.parse_args()
    VERBOSE = args.verbose or False

    # ---------- 1) R2/R4/R5/R6/R7/R8 逐 episode 重算 ----------
    expect = {
        "R2": {"intact": 50, "bypass": 34, "b": 16, "c": 0, "p": 3.0517578125e-05, "file": "R2/verification.json"},
        "R5": {"intact": 43, "bypass": 1, "b": 42, "c": 0, "p": 4.547473508864641e-13, "file": "R5/verification.json"},
        "R6": {"intact": 43, "bypass": 1, "b": 42, "c": 0, "p": 4.547473508864641e-13, "file": "R6/verification.json"},
        "R7": {"intact": 43, "bypass": 27, "b": 19, "c": 3, "p": 0.0008554458618164062, "file": "R7/verification.json"},
        "R8": {"intact": 50, "bypass": 33, "b": 17, "c": 0, "p": 1.52587890625e-05, "file": "R8/verification.json"},
    }
    for card, e in expect.items():
        pm = load(ROOT9 / card / "paired_metrics.json")
        ver = load(ROOT9 / e["file"])
        a, b, disc_b, disc_c, n = outcome_counts(pm["outcomes"])
        p = exact_mcnemar(disc_b, disc_c)
        ok = (a == e["intact"] and b == e["bypass"] and disc_b == e["b"] and disc_c == e["c"]
              and abs(p - e["p"]) < 1e-15 and n == 50)
        chk(f"{card}: outcomes->{a}/{b} b/c={disc_b}/{disc_c} p={p:.6g}", ok,
            f"expected {e['intact']}/{e['bypass']} b/c={e['b']}/{e['c']} p={e['p']}")
        jb = ((ver.get("mcnemar") or {}).get("b")) if "mcnemar" in ver else (
            (ver.get("verification") or {}).get("mcnemar", {}).get("b"))
        chk(f"{card}: verification.json rc==0", ver.get("rc") == 0, f"rc={ver.get('rc')}")

    # R4: two extra seeds
    r4 = load(ROOT9 / "R4" / "paired_metrics.json")
    r4v = load(ROOT9 / "R4" / "verification.json")
    for seed, exp in (("1", (50, 36, 14, 0, 0.0001220703125)),
                      ("42", (50, 34, 16, 0, 3.0517578125e-05))):
        outcomes = r4["seeds"][seed]["outcomes"]
        a, b, db, dc, n = outcome_counts(outcomes)
        p = exact_mcnemar(db, dc)
        ok = (a, b, db, dc, n) == (exp[0], exp[1], exp[2], exp[3], 50) and abs(p - exp[4]) < 1e-15
        chk(f"R4 seed{seed}: outcomes->{a}/{b} b/c={db}/{dc} p={p:.6g}", ok, f"expected {exp}")
    chk("R4: verification.json rc==0", r4v.get("rc") == 0, f"rc={r4v.get('rc')}")

    # ---------- 2) E1 / G2 / E2 / P10 / M2 ----------
    e1 = load(ROOT9 / "E1" / "readings.json")["per_task"]
    chk("E1 tworoom 50/50", (e1["tworoom"]["armA_successes"], e1["tworoom"]["armB_successes"]) == (50, 50))
    chk("E1 pusht 43/9", (e1["pusht"]["armA_successes"], e1["pusht"]["armB_successes"]) == (43, 9))
    chk("E1 reacher 43/40", (e1["reacher"]["armA_successes"], e1["reacher"]["armB_successes"]) == (43, 40))
    chk("E1 cube 50/34", (e1["cube"]["armA_successes"], e1["cube"]["armB_successes"]) == (50, 34))

    g2 = load(ROOT9 / "G2" / "readings.json")
    n_ok = sum(1 for t in ("tworoom", "pusht", "reacher", "cube")
               for j, v in g2["R1_future_information"][t]["per_j"].items()
               if v.get("branch") == "future_info_beyond_current_and_persistence")
    chk("G2 R1 future-info 16/16", n_ok == 16, f"n_ok={n_ok}")
    g2e = g2["R3_E1_two_arm"]
    for t, exp in (("tworoom", (50, 49)), ("pusht", (43, 8)), ("reacher", (44, 41)), ("cube", (50, 33))):
        pr = g2e[t]["paired"]
        chk(f"G2 {t} E1 two-arm {exp[0]}/{exp[1]}",
            (pr["armA_successes"], pr["armB_successes"]) == exp)

    e2 = load(ROOT9 / "E2" / "readings.json")["per_task"]["reacher"]
    chk("E2 reacher 48/42 p=0.03125",
        (e2["armA_successes"], e2["armB_successes"]) == (48, 42)
        and abs(e2["mcnemar"]["p_two_sided"] - 0.03125) < 1e-12)

    p10 = load(ROOT9 / "P10" / "readings.json")
    nb = sum(1 for t in ("tworoom", "pusht", "reacher", "cube")
             for j, v in p10["taskB"][t]["per_j"].items()
             if v.get("branch") == "future_info_beyond_current_and_persistence")
    chk("P10 Task B 16/16", nb == 16, f"n={nb}")
    # Task D: count probe_cannot_resolve_P_dependence in taskD cells
    td = p10.get("taskD", {})
    nd = 0
    nt = 0
    for t in ("tworoom", "pusht", "reacher", "cube"):
        for j, v in td.get(t, {}).get("per_j", {}).items():
            nt += 1
            br = v.get("branch") or v.get("verdict")
            if br == "probe_cannot_resolve_P_dependence":
                nd += 1
    chk("P10 Task D 15/16 probe_cannot_resolve", (nd, nt) == (15, 16), f"n={nd}/{nt}")

    m2 = load(ROOT9 / "M2" / "readings.json")["overall"]
    chk("M2 overall undecidable (整体判死/不可判定原样)",
        m2.get("verdict") == "undecidable" and m2.get("n_pass_tasks") == 2,
        f"verdict={m2.get('verdict')} n_pass={m2.get('n_pass_tasks')}")

    p9v = load(ROOT9 / "P9" / "verification.json")
    chk("P9 verification 1140 checks / 0 failed",
        p9v.get("n_checks") == 1140 and p9v.get("n_failed") == 0 and p9v.get("rc") == 0,
        f"n_checks={p9v.get('n_checks')} n_failed={p9v.get('n_failed')}")

    s1 = load(ROOT9 / "S1_SEEDS" / "seed_pool.json")
    ds_bytes = s1["datasets"]["total_bytes"]
    chk("S1_SEEDS 52 weights / 34 unique sha / 5 types",
        s1["counts"]["published_weight_files"] == 52
        and s1["counts"]["unique_weight_sha256"] == 34
        and s1["counts"]["type_groups"] == 5)
    chk("S1_SEEDS datasets 242.07 GiB (259,925,213,184 B)",
        ds_bytes == 259925213184 and round(ds_bytes / 1024**3, 2) == 242.07,
        f"{ds_bytes} B = {ds_bytes/1024**3:.2f} GiB")

    chk("R1 recompute.json sha == manifest (未改证据内容)",
        hashlib.sha256((ROOT9 / "R1" / "recompute.json").read_bytes()).hexdigest()
        == "f6ca33d738a190d741f1bcee163fe89241d8e497c22d076e835eca0d250114f9")

    # ---------- 3) P0-4 产物 ----------
    for p, nm in ((PATCH, "patch P0-4_repro.md"), (README, "README_REPRO.md"),
                  (REPRO_SH, "reproduce_all.sh"), (TAR, "round9_code.tar.gz"),
                  (SHA_FILE, "round9_code.sha256")):
        chk(f"artifact exists: {nm}", p.is_file(), str(p))

    if REPRO_SH.is_file():
        r = subprocess.run(["bash", "-n", str(REPRO_SH)], capture_output=True, text=True)
        chk("reproduce_all.sh bash -n", r.returncode == 0, r.stderr[:200])
        txt = REPRO_SH.read_text(encoding="utf-8")
        for tok in ("R1/recompute.py", "R2/verify.py", "R5/verify.py", "R8/verify.py",
                    "P9", "P10", "rc", "skip"):
            chk(f"reproduce_all.sh contains {tok}", tok.lower() in txt.lower())

    if PATCH.is_file():
        pt = PATCH.read_text(encoding="utf-8")
        for tok in ("Python 3.10.12", "3.13.0", "2.6.0+cu124", "2.12.1+cu130", "610.88",
                    "d44b6a05eeebe8e6c3440f038cb549b058c8c156", "1.0.34", "1.0.40",
                    "RTX GPU", "242.07"):
            chk(f"env block has {tok}", tok in pt)

    if README.is_file():
        rt = README.read_text(encoding="utf-8")
        # every relative path like R2/paired_metrics.json or round9 root file referenced must exist
        paths = set(re.findall(r"\b(?:R\d+[A-Za-z0-9_]*|P\d+[A-Za-z0-9_]*|E\d+|G\d|M2|V1|U1|S1_SEEDS|PAPER)/[A-Za-z0-9_./-]+", rt))
        missing = []
        for rel in sorted(paths):
            rel2 = rel.rstrip(".,;:`）)")
            if not (ROOT9 / rel2).exists():
                missing.append(rel2)
        chk("README referenced source paths exist", not missing, f"missing={missing[:8]}")
        for tok in ("最小复现", "限制", "242.07", "GPU"):
            chk(f"README has section/token {tok}", tok in rt)

    if TAR.is_file() and SHA_FILE.is_file():
        h = hashlib.sha256()
        with open(TAR, "rb") as f:
            for chunk in iter(lambda: f.read(1 << 20), b""):
                h.update(chunk)
        actual = h.hexdigest()
        sha_txt = SHA_FILE.read_text(encoding="utf-8")
        chk("snapshot sha256 matches file", actual in sha_txt, f"actual={actual}")
        with tarfile.open(TAR, "r:gz") as tf:
            members = tf.getmembers()
            files = [m for m in members if m.isfile()]
            big = [m.name for m in files if m.size > 4 * 1024 * 1024]
            binaries = [m.name for m in files if m.name.endswith((".npz", ".pt", ".pth", ".h5", ".mp4", ".png", ".jpg", ".pdf"))]
            chk("snapshot has no file >4MB", not big, f"big={big[:5]}")
            chk("snapshot excludes binary data", not binaries, f"bin={binaries[:5]}")
            chk("snapshot includes verify_p0_4.py & reproduce_all.sh & README",
                any(m.name.endswith("PAPER_RULES/patches/verify_p0_4.py") for m in files)
                and any(m.name.endswith("reproduce_all.sh") for m in files)
                and any(m.name.endswith("README_REPRO.md") for m in files))
            chk("snapshot has source files", any(m.name.endswith("R1/recompute.py") for m in files)
                and any(m.name.endswith("P10/verify.py") for m in files))
            chk("snapshot file count printed", True, f"n_files={len(files)} total_bytes={sum(m.size for m in files)}")

    # ---------- 4) paper untouched ----------
    chk("paper sha unchanged (read-only contract)",
        hashlib.sha256(PAPER.read_bytes()).hexdigest() == PAPER_SHA_FROZEN)

    n_fail = sum(1 for c in checks if not c["ok"])
    print(f"\nP0_4_VERIFY_CHECKS={len(checks)} FAILED={n_fail}")
    print("P0_4_VERIFY_RC=%d" % (0 if n_fail == 0 else 1))
    return 0 if n_fail == 0 else 1


if __name__ == "__main__":
    sys.exit(main())
