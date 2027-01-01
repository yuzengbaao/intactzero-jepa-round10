#!/usr/bin/env python3
"""Read-only independent verification for Z3 round9 structured assets.

No experiment module is imported. Asset hashes are recomputed from disk. R2/R4/R5
paired outcomes, exact McNemar statistics, action-block statistics and first
divergence are recomputed from paired_metrics.json; R1 is independently
recomputed from the frozen 300 paired records. The JSON report is deterministic
so its own hash can safely appear in ASSETS_ROUND9.json.
"""
import argparse
import hashlib
import json
import math
import os
import re
import statistics
import sys
import traceback
from pathlib import Path

ROOT = Path(".")
MANIFEST = ROOT / "ASSETS_ROUND9.json"
READINGS = ROOT / "READINGS_ROUND9.json"
OLD_MANIFEST = Path("upstream/round7/ASSETS_ROUND8.json")
DEFAULT_OUTPUT = ROOT / "VERIFY_ROUND9.json"
TASK_ID = "t_86c4809f"
PREVIOUS_TASK_ID = "t_4a37bc9d"
ARMS = ("intact", "bypass")


def load_json(path):
    with open(path, "r", encoding="utf-8") as handle:
        return json.load(handle)


def sha256_and_bytes(path):
    digest = hashlib.sha256()
    size = 0
    with open(path, "rb") as handle:
        while True:
            block = handle.read(4 * 1024 * 1024)
            if not block:
                break
            size += len(block)
            digest.update(block)
    return size, digest.hexdigest()


def regular_files(root):
    result = set()
    for directory, dirnames, filenames in os.walk(root, followlinks=False):
        dirnames[:] = [name for name in dirnames if not os.path.islink(os.path.join(directory, name))]
        for name in filenames:
            path = os.path.join(directory, name)
            if os.path.isfile(path) and not os.path.islink(path):
                result.add(path)
    return result


def normalized(text):
    return text.replace("**", "").replace("`", "")


def exact_mcnemar(b, c):
    discordant = b + c
    if discordant == 0:
        return 1.0
    tail = sum(math.comb(discordant, k) for k in range(min(b, c) + 1))
    return min(1.0, 2.0 * tail / float(2 ** discordant))


def close(actual, expected):
    if isinstance(actual, bool) or isinstance(expected, bool):
        return actual is expected
    if isinstance(actual, (int, float)) and isinstance(expected, (int, float)):
        return math.isclose(float(actual), float(expected), rel_tol=1e-12, abs_tol=1e-12)
    return actual == expected


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    args = parser.parse_args()
    errors = []
    checks = {"assets": True, "asset_refresh": True, "asset_comparison": True, "readings": True}

    def fail(group, message):
        errors.append({"group": group, "error": message})
        checks[group] = False

    # Asset manifest: entry integrity, complete declared disk universe, old/new reconciliation.
    try:
        manifest = load_json(MANIFEST)
        entries = manifest["entries"]
        paths = [entry["path"] for entry in entries]
        if len(paths) != len(set(paths)):
            fail("assets", "duplicate paths in ASSETS_ROUND9.json")
        exclusions = {str((ROOT / name).resolve()) for name in manifest.get("scan_exclusions", [])}
        if str(MANIFEST) not in exclusions:
            fail("assets", "manifest must explicitly exclude itself from recursive self-hashing")
        for entry in entries:
            path = entry.get("path", "")
            try:
                if not os.path.isfile(path) or os.path.islink(path):
                    fail("assets", "not a regular file: " + path)
                    continue
                size, digest = sha256_and_bytes(path)
                if entry.get("bytes") != size:
                    fail("assets", "bytes mismatch: %s manifest=%r disk=%r" % (path, entry.get("bytes"), size))
                if entry.get("sha256") != digest:
                    fail("assets", "sha256 mismatch: " + path)
            except OSError as exc:
                fail("assets", "cannot hash %s: %s" % (path, exc))
        disk_paths = regular_files(ROOT) - exclusions
        for path in sorted(disk_paths - set(paths)):
            fail("assets", "regular file missing from manifest: " + path)
        for path in sorted(set(paths) - disk_paths):
            fail("assets", "manifest path outside declared live disk universe: " + path)
        summary = manifest.get("summary", {})
        if summary.get("entries_total") != len(entries):
            fail("assets", "summary.entries_total mismatch")
        if summary.get("matched_bytes") != sum(entry.get("bytes", -1) for entry in entries):
            fail("assets", "summary.matched_bytes mismatch")

        old = load_json(OLD_MANIFEST)
        old_paths = {entry["path"] for entry in old["entries"]}
        for entry in entries:
            expected_status = "unchanged" if entry["path"] in old_paths else "new"
            if entry.get("comparison_status") != expected_status:
                fail("asset_comparison", "comparison_status mismatch: " + entry["path"])
        expected_new = sorted(set(paths) - old_paths)
        expected_disappeared = sorted(old_paths - set(paths))
        comparison = manifest["comparison_to_ASSETS_ROUND8"]
        if sorted(comparison["new_paths"]) != expected_new:
            fail("asset_comparison", "new_paths does not equal current-minus-old absolute paths")
        disappeared = comparison["disappeared"]
        if sorted(item["path"] for item in disappeared) != expected_disappeared:
            fail("asset_comparison", "disappeared paths do not equal old-minus-current absolute paths")
        for item in disappeared:
            if not item.get("reason"):
                fail("asset_comparison", "disappeared entry lacks reason: " + item["path"])
            observed = "present_on_disk" if os.path.isfile(item["path"]) else "missing_on_disk"
            if item.get("old_path_status") != observed:
                fail("asset_comparison", "old path status mismatch: " + item["path"])
        if comparison.get("new_count") != len(expected_new):
            fail("asset_comparison", "new_count mismatch")
        if comparison.get("disappeared_count") != len(expected_disappeared):
            fail("asset_comparison", "disappeared_count mismatch")
        physically_deleted = [item for item in disappeared if not os.path.isfile(item["path"])]
        if comparison.get("physically_deleted_count") != len(physically_deleted):
            fail("asset_comparison", "physically_deleted_count mismatch")
    except Exception as exc:
        fail("assets", "manifest verification exception: %s: %s" % (type(exc).__name__, exc))

    # Z8 refresh: compare current manifest against the preserved previous round9
    # manifest snapshot (Z3's ASSETS_ROUND9.json), recomputing new/changed/
    # unchanged/disappeared sets from disk-hash entries on both sides.
    try:
        refresh = manifest["comparison_to_previous_round9_manifest"]
        prev_path = Path(refresh["previous_manifest_snapshot"])
        if not prev_path.is_file():
            fail("asset_refresh", "previous manifest snapshot missing: " + str(prev_path))
        else:
            prev_size, prev_digest = sha256_and_bytes(str(prev_path))
            if refresh.get("previous_manifest_sha256") != prev_digest:
                fail("asset_refresh", "previous manifest snapshot sha256 mismatch")
            prev = load_json(prev_path)
            prev_map = {entry["path"]: entry for entry in prev["entries"]}
            cur_map = {entry["path"]: entry for entry in entries}
            expected_new = sorted(set(cur_map) - set(prev_map))
            both = set(cur_map) & set(prev_map)
            expected_changed = sorted(p for p in both
                                      if cur_map[p].get("sha256") != prev_map[p].get("sha256")
                                      or cur_map[p].get("bytes") != prev_map[p].get("bytes"))
            expected_unchanged = sorted(p for p in both
                                        if cur_map[p].get("sha256") == prev_map[p].get("sha256")
                                        and cur_map[p].get("bytes") == prev_map[p].get("bytes"))
            expected_disappeared = sorted(set(prev_map) - set(cur_map))
            for entry in entries:
                p = entry["path"]
                expected_status = ("new" if p in expected_new else
                                   ("changed" if p in expected_changed else "unchanged"))
                if entry.get("prev_round9_status") != expected_status:
                    fail("asset_refresh", "prev_round9_status mismatch: " + p)
                if expected_status == "changed":
                    if entry.get("prev_round9_bytes") != prev_map[p].get("bytes") or entry.get("prev_round9_sha256") != prev_map[p].get("sha256"):
                        fail("asset_refresh", "changed entry lacks previous fingerprint: " + p)
            if sorted(item["path"] for item in refresh["new"]) != expected_new:
                fail("asset_refresh", "new list does not equal current-minus-previous paths")
            for item in refresh["new"]:
                cur = cur_map[item["path"]]
                if item.get("bytes") != cur.get("bytes") or item.get("sha256") != cur.get("sha256"):
                    fail("asset_refresh", "new entry fingerprint mismatch: " + item["path"])
            if sorted(item["path"] for item in refresh["changed"]) != expected_changed:
                fail("asset_refresh", "changed list does not equal fingerprint-changed paths")
            for item in refresh["changed"]:
                p = item["path"]
                if item.get("old_sha256") != prev_map[p].get("sha256") or item.get("old_bytes") != prev_map[p].get("bytes"):
                    fail("asset_refresh", "changed entry old fingerprint mismatch: " + p)
                if item.get("new_sha256") != cur_map[p].get("sha256") or item.get("new_bytes") != cur_map[p].get("bytes"):
                    fail("asset_refresh", "changed entry new fingerprint mismatch: " + p)
            if sorted(refresh["unchanged_paths"]) != expected_unchanged:
                fail("asset_refresh", "unchanged_paths does not equal unchanged path set")
            if sorted(item["path"] for item in refresh["disappeared"]) != expected_disappeared:
                fail("asset_refresh", "disappeared list does not equal previous-minus-current paths")
            for item in refresh["disappeared"]:
                if not item.get("reason"):
                    fail("asset_refresh", "disappeared entry lacks reason: " + item["path"])
                observed = "present_on_disk" if os.path.isfile(item["path"]) else "missing_on_disk"
                if item.get("old_path_status") != observed:
                    fail("asset_refresh", "disappeared old path status mismatch: " + item["path"])
            expected_counts = {"new": len(expected_new), "changed": len(expected_changed),
                               "unchanged": len(expected_unchanged),
                               "disappeared": len(expected_disappeared)}
            if refresh.get("counts") != expected_counts:
                fail("asset_refresh", "refresh counts mismatch actual=%r expected=%r" % (refresh.get("counts"), expected_counts))
            if refresh.get("current_entries_total") != len(entries) or refresh.get("previous_entries_total") != len(prev_map):
                fail("asset_refresh", "refresh entries_total mismatch")
            if manifest.get("summary", {}).get("refresh_counts") != expected_counts:
                fail("asset_refresh", "summary.refresh_counts mismatch")
    except Exception as exc:
        fail("asset_refresh", "refresh verification exception: %s: %s" % (type(exc).__name__, exc))

    # Structured readings: independently derive expected values from source artifacts.
    try:
        readings_doc = load_json(READINGS)
        rows = readings_doc["entries"]
        row_map = {}
        for row in rows:
            key = (row["card"], row.get("eval_seed"), row["arm"])
            if key in row_map:
                fail("readings", "duplicate reading key: %r" % (key,))
            row_map[key] = row

        def expect(row, field, expected, label):
            actual = row.get(field)
            if isinstance(expected, dict):
                if not isinstance(actual, dict):
                    fail("readings", "%s expected object" % label)
                    return
                for subfield, subexpected in expected.items():
                    if subfield not in actual or not close(actual[subfield], subexpected):
                        fail("readings", "%s.%s actual=%r expected=%r" % (label, subfield, actual.get(subfield), subexpected))
            elif not close(actual, expected):
                fail("readings", "%s actual=%r expected=%r" % (label, actual, expected))

        def common_pair_row(row, card, seed, arm, verification, paired, prereg, report_path):
            outcomes = paired["outcomes"]
            n = len(outcomes)
            successes = {a: sum(bool(item[a + "_success"]) for item in outcomes) for a in ARMS}
            b = sum(bool(item["intact_success"]) and not bool(item["bypass_success"]) for item in outcomes)
            c = sum((not bool(item["intact_success"])) and bool(item["bypass_success"]) for item in outcomes)
            p = exact_mcnemar(b, c)
            expect(row, "n", n, "%s seed=%s arm=%s n" % (card, seed, arm))
            expect(row, "success", successes[arm], "%s seed=%s arm=%s success" % (card, seed, arm))
            expect(row, "success_rate", successes[arm] / n, "%s seed=%s arm=%s success_rate" % (card, seed, arm))
            expect(row, "train_seed", verification["pairing"]["train_seed"], "%s seed=%s arm=%s train_seed" % (card, seed, arm))
            expect(row, "mcnemar", {"b": b, "c": c, "p_two_sided_exact": p}, "%s seed=%s arm=%s McNemar" % (card, seed, arm))
            source_m = verification["mcnemar"]
            if not close(source_m["b"], b) or not close(source_m["c"], c) or not close(source_m["p"], p):
                fail("readings", "%s seed=%s verification.json disagrees with paired outcomes" % (card, seed))
            summary = verification
            per_solve = summary["per_solve"][arm]
            real_per_solve = [item["real_predictor_calls"] for item in per_solve]
            official_key = "official_forward_calls_total" if card == "R2" else "official_forward_calls_total_diagnostic_only"
            expect(row, "real_predictor_calls", {
                "total": sum(real_per_solve),
                "per_solve": real_per_solve,
                "official_forward_calls_total_diagnostic_only": summary[official_key][arm],
            }, "%s seed=%s arm=%s real counts" % (card, seed, arm))
            if summary["real_predictor_calls_total"][arm] != sum(real_per_solve):
                fail("readings", "%s seed=%s arm=%s source total != per-solve sum" % (card, seed, arm))
            blocks = paired["paired_action_blocks"]
            l2s = [float(item["action_block_l2"]) for item in blocks]
            metric = summary["action_metric"]
            expected_l2 = {
                "paired_blocks": len(l2s),
                "mean": sum(l2s) / len(l2s),
                "median": statistics.median(l2s),
                "min": min(l2s),
                "max": max(l2s),
                "space": metric["space"],
            }
            expect(row, "action_block_l2", expected_l2, "%s seed=%s arm=%s action L2" % (card, seed, arm))
            for field, values in (("mean", expected_l2["mean"]), ("median", expected_l2["median"]),
                                  ("min", expected_l2["min"]), ("max", expected_l2["max"])):
                if not close(metric["l2_" + field], values):
                    fail("readings", "%s seed=%s source L2 %s disagrees with blocks" % (card, seed, field))
            div_values = [item["first_divergence"]["first_div_step"] for item in outcomes]
            primitive_values = [item["first_divergence"]["first_div_primitive_step"] for item in outcomes]
            if len(set(div_values)) != 1 or len(set(primitive_values)) != 1:
                fail("readings", "%s seed=%s non-constant first divergence requires distribution schema" % (card, seed))
            expect(row, "first_div_step", {
                "value": div_values[0], "matched_pairs": len(div_values),
                "primitive_value": primitive_values[0], "primitive_matched_pairs": len(primitive_values),
                "definition": metric["first_div_step_definition"],
            }, "%s seed=%s arm=%s first_div_step" % (card, seed, arm))
            if not close(metric["first_div_step_all"], div_values[0]) or not close(metric["first_div_primitive_step_all"], primitive_values[0]):
                fail("readings", "%s seed=%s verification first-div summary mismatch" % (card, seed))
            if row["criterion"].get("mcnemar_b") != verification["definition_b"] or row["criterion"].get("mcnemar_c") != verification["definition_c"]:
                fail("readings", "%s seed=%s arm=%s McNemar definitions mismatch" % (card, seed, arm))
            for source_type, source in row["sources"].items():
                if source is not None and not os.path.isfile(source):
                    fail("readings", "%s source missing (%s): %s" % (card, source_type, source))
            for excerpt in row.get("source_excerpts", []):
                text = Path(excerpt["path"]).read_text(encoding="utf-8")
                if normalized(excerpt["text"]) not in normalized(text):
                    fail("readings", "%s source excerpt not found in %s" % (card, excerpt["path"]))

        # R1 from raw frozen records, not from R1/recompute.json's aggregate claims.
        r1_row = row_map.get(("R1", None, "B_swap"))
        if r1_row is None:
            fail("readings", "missing R1 row")
        else:
            r1_source = load_json(ROOT / "R1/recompute.json")
            radius = r1_source["readouts"]["success_radius"]["official_radius"]
            records_path = Path(r1_source["inputs"]["paired_records"])
            records = [json.loads(line) for line in records_path.read_text(encoding="utf-8").splitlines() if line.strip()]
            by_index = {item["global_index"]: item for item in records}
            injected_flags, original_flags, replay_flags = [], [], []
            original_distances, a_original_flags = [], []
            for item in records:
                if item["source_global_index"] != (item["global_index"] + 1) % len(records):
                    fail("readings", "R1 goal mapping mismatch at global_index=%s" % item["global_index"])
                source_goal = by_index[item["source_global_index"]]["original_goal_proprio"]
                if item["b_planner_goal_proprio"] != source_goal:
                    fail("readings", "R1 injected goal mismatch at global_index=%s" % item["global_index"])
                dist = lambda left, right: math.hypot(float(left[0]) - float(right[0]), float(left[1]) - float(right[1]))
                injected_flags.append(dist(item["b_final_proprio"], item["b_planner_goal_proprio"]) < radius)
                original_distance = dist(item["b_final_proprio"], item["original_goal_proprio"])
                original_distances.append(original_distance)
                original_flags.append(original_distance < radius)
                replay_flags.append(dist(item["a_final_proprio"], item["b_planner_goal_proprio"]) < radius)
                a_original_flags.append(dist(item["a_final_proprio"], item["original_goal_proprio"]) < radius)
            n = len(records)
            success = sum(bool(item["b_success"]) for item in records)
            b = sum(injected and not replay for injected, replay in zip(injected_flags, replay_flags))
            c = sum(replay and not injected for injected, replay in zip(injected_flags, replay_flags))
            expect(r1_row, "n", n, "R1 n")
            expect(r1_row, "success", success, "R1 success")
            expect(r1_row, "success_rate", success / n, "R1 success_rate")
            expect(r1_row, "mcnemar", {"b": b, "c": c, "p_two_sided_exact": exact_mcnemar(b, c)}, "R1 McNemar")
            expect(r1_row, "additional_readouts", {
                "wrong_goal_attainment": sum(injected_flags),
                "orig_goal_attainment_under_swap": sum(original_flags),
                "replay_floor": sum(replay_flags),
                "quadrants": {
                    "inj_only": sum(i and not o for i, o in zip(injected_flags, original_flags)),
                    "orig_only": sum(o and not i for i, o in zip(injected_flags, original_flags)),
                    "both": sum(i and o for i, o in zip(injected_flags, original_flags)),
                    "neither": sum((not i) and (not o) for i, o in zip(injected_flags, original_flags)),
                },
            }, "R1 additional readouts")
            success_distances = [distance for distance, item in zip(original_distances, records) if bool(item["b_success"])]
            failure_distances = [distance for distance, item in zip(original_distances, records) if not bool(item["b_success"])]
            reverse_radius = max(success_distances)
            expected_radius = {
                "official_radius": radius,
                "comparison": r1_source["readouts"]["success_radius"]["comparison"],
                "reverse_engineered_max_success_distance": reverse_radius,
                "min_failure_distance": min(failure_distances),
                "max_success_strictly_below_min_failure": reverse_radius < min(failure_distances),
                "b_success_predicate_matches": sum(bool(item["b_success"]) == flag for item, flag in zip(records, original_flags)),
                "a_success_predicate_matches": sum(bool(item["a_success"]) == flag for item, flag in zip(records, a_original_flags)),
                "proxy_radius_leq_matches": sum(bool(item["b_success"]) == (distance <= reverse_radius) for item, distance in zip(records, original_distances)),
            }
            expect(r1_row["additional_readouts"], "success_radius", expected_radius, "R1 success radius")
            if r1_row["task_id"] != r1_source["task_id"]:
                fail("readings", "R1 task_id mismatch")
            for source_type, source in r1_row["sources"].items():
                if source is not None and not os.path.isfile(source):
                    fail("readings", "R1 source missing (%s): %s" % (source_type, source))
            for excerpt_item in r1_row.get("source_excerpts", []):
                source_text = Path(excerpt_item["path"]).read_text(encoding="utf-8")
                if normalized(excerpt_item["text"]) not in normalized(source_text):
                    fail("readings", "R1 source excerpt not found in %s" % excerpt_item["path"])
            probe = (ROOT / "R1/tworoom_source_probe.txt").read_text(encoding="utf-8")
            predicate = re.search(r"terminated\s*=\s*dist\s*<\s*([0-9.]+)", probe)
            if predicate is None or float(predicate.group(1)) != radius:
                fail("readings", "R1 official source probe does not confirm recomputation radius")
            if r1_row["criterion"]["success"] != r1_source["official_criterion"]["predicate"]:
                fail("readings", "R1 success criterion mismatch")
            if r1_row["real_predictor_calls"]["status"] != "not_measured_not_applicable" or r1_row["action_block_l2"] is not None or r1_row["first_div_step"] is not None:
                fail("readings", "R1 non-applicable fields must remain explicit null/status, not zero")

        # R2 eval seed and task metadata come from its verification source.
        r2v = load_json(ROOT / "R2/verification.json")
        r2p = load_json(ROOT / "R2/paired_metrics.json")
        r2seed = r2v["pairing"]["eval_seed"]
        for arm in ARMS:
            row = row_map.get(("R2", r2seed, arm))
            if row is None:
                fail("readings", "missing R2 %s row" % arm)
            else:
                common_pair_row(row, "R2", r2seed, arm, r2v, r2p, None, ROOT / "R2/REPORT.md")
                r2_report = (ROOT / "R2/REPORT.md").read_text(encoding="utf-8")
                expected_criterion = re.search(r"官方判据 `([^`]+)` 一致", r2_report).group(1)
                expected_task_id = re.search(r"task id：`([^`]+)`", r2_report).group(1)
                if row["criterion"]["success"] != expected_criterion or row["task_id"] != expected_task_id:
                    fail("readings", "R2 arm=%s criterion or task_id mismatch" % arm)
                if row["task"] != "tworoom" or row["planner"] != "direct":
                    fail("readings", "R2 arm=%s task/planner mismatch" % arm)
                action_lines = [(line[2:] if line.startswith("- ") else line) for line in r2_report.splitlines() if line.startswith("口径：Direct solver") or line.startswith("- 块级 `L2 =")]
                if row["action_block_l2"]["definition"] != normalized(" ".join(action_lines)).strip():
                    fail("readings", "R2 arm=%s action L2 definition mismatch" % arm)

        # R4 only newly measured seeds; seed zero remains R2, not a fake R4 rerun.
        r4v = load_json(ROOT / "R4/verification.json")
        r4p = load_json(ROOT / "R4/paired_metrics.json")
        r4pre = load_json(ROOT / "R4/PREREGISTERED.json")
        for seed in r4pre["design"]["eval_seeds"]:
            verification = r4v["seeds"][str(seed)]
            paired = r4p["seeds"][str(seed)]
            for arm in ARMS:
                row = row_map.get(("R4", seed, arm))
                if row is None:
                    fail("readings", "missing R4 seed=%s %s row" % (seed, arm))
                else:
                    common_pair_row(row, "R4", seed, arm, verification, paired, r4pre, ROOT / "R4/REPORT.md")
                    if row["criterion"]["success"] != r4pre["design"]["success_criterion"]:
                        fail("readings", "R4 seed=%s arm=%s criterion != preregistered criterion" % (seed, arm))
                    if row["boundary"] != r4v["scope"]:
                        fail("readings", "R4 seed=%s arm=%s boundary mismatch" % (seed, arm))
                    if row["task_id"] != r4pre["task_id"] or row["task"] != r4pre["fixed_assets"]["task"] or row["planner"] != r4pre["fixed_assets"]["planner"]:
                        fail("readings", "R4 seed=%s arm=%s task metadata mismatch" % (seed, arm))
                    if row["action_block_l2"]["definition"] != r4p["action_l2_definition"]:
                        fail("readings", "R4 seed=%s arm=%s action L2 definition mismatch" % (seed, arm))
        if ("R4", 0, "intact") in row_map or ("R4", 0, "bypass") in row_map:
            fail("readings", "R4 seed 0 must not be duplicated as a new R4 run")

        # R5 paired outcomes and preregistered Pusht criterion.
        r5v = load_json(ROOT / "R5/verification.json")
        r5p = load_json(ROOT / "R5/paired_metrics.json")
        r5pre = load_json(ROOT / "R5/PREREGISTERED.json")
        r5seed = r5pre["fixed_protocol"]["eval_seed"]
        for arm in ARMS:
            row = row_map.get(("R5", r5seed, arm))
            if row is None:
                fail("readings", "missing R5 %s row" % arm)
            else:
                common_pair_row(row, "R5", r5seed, arm, r5v["summary"], r5p, r5pre, ROOT / "R5/REPORT.md")
                if row["criterion"]["success"] != r5pre["success_criterion"]["body"]:
                    fail("readings", "R5 arm=%s criterion != preregistered body" % arm)
                if row["boundary"] != r5v["scope"]:
                    fail("readings", "R5 arm=%s boundary mismatch" % arm)
                if row["task_id"] != r5pre["card_id"] or row["task"] != r5pre["selected_task"] or row["planner"] != r5pre["fixed_protocol"]["planner"]:
                    fail("readings", "R5 arm=%s task metadata mismatch" % arm)
                if row["action_block_l2"]["definition"] != r5p["action_l2_definition"]:
                    fail("readings", "R5 arm=%s action L2 definition mismatch" % arm)

        expected_keys = {("R1", None, "B_swap"), ("R2", r2seed, "intact"), ("R2", r2seed, "bypass"),
                         ("R5", r5seed, "intact"), ("R5", r5seed, "bypass")}
        expected_keys |= {("R4", seed, arm) for seed in r4pre["design"]["eval_seeds"] for arm in ARMS}
        if set(row_map) != expected_keys:
            fail("readings", "reading key universe mismatch actual=%r expected=%r" % (sorted(set(row_map)), sorted(expected_keys)))
        required_fields = set(readings_doc["schema_fields"])
        for row in rows:
            if set(row) != required_fields:
                fail("readings", "schema fields mismatch for %s/%s/%s" % (row["card"], row.get("eval_seed"), row["arm"]))
    except Exception as exc:
        fail("readings", "reading verification exception: %s: %s\n%s" % (type(exc).__name__, exc, traceback.format_exc()))

    result = {
        "schema": "round9-z8-independent-verification-v2",
        "task_id": TASK_ID,
        "previous_task_id": PREVIOUS_TASK_ID,
        "rc": 0 if not errors else 1,
        "errors": errors,
        "checks": checks,
        "readings_total": len(rows) if 'rows' in locals() else None,
        "method": "all manifest path/bytes/sha256 recomputed; disk universe reconciled; previous-round9-manifest new/changed/unchanged/disappeared sets recomputed; R1 raw-record recomputation; R2/R4/R5 paired-outcome, exact McNemar, L2 and first-divergence recomputation",
    }
    args.output.write_text(json.dumps(result, ensure_ascii=False, indent=2, sort_keys=True) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, sort_keys=True))
    return result["rc"]


if __name__ == "__main__":
    sys.exit(main())
