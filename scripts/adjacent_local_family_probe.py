"""Replay frozen local map/context evidence; optionally recount its SAME source.

Default is stdlib-only and never executes archived generators or reads game
files. --verify-local regenerates only the frozen pools/maps/contexts, read-only.
No text/rankword exports, key inference, source or policy extensions.
"""
from __future__ import annotations
import argparse
import ast
from collections import Counter
import csv
import hashlib
import importlib.util
import io
import json
from pathlib import Path
import random
import re
import sys

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results/adjacent_local_family_attempt.json"
ARCHIVE_SHA = "2f39f517d0bd3746a59cbc06cfcd04aa0bdf6f9050ff4a4345eafe702101b820"
POLICIES = ("uppercase_ascii_letters_only", "uppercase_ascii_nonletter_runs_space")
META_KEYS = ("normalization", "english_records", "normalized_characters", "eligible_record_count",
             "all_eight_character_offset_occurrences", "distinct_exact_eight_grams",
             "all_normalized_record_metadata_sha256", "ordered_offset_pool_sha256")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return sha(json.dumps(value, sort_keys=True, separators=(",", ":")).encode("utf-8"))


def is_hash(value):
    return isinstance(value, str) and re.fullmatch("[0-9a-f]{64}", value) is not None


def canonical(values):
    labels = {}
    return [labels.setdefault(c, len(labels)) for c in values]


def maps():
    return [{"map_id": ("plus" if s == 1 else "minus") + f"_b{b:02}", "sign": s, "offset": b}
            for s in (1, -1) for b in range(83)
            if len(set([0] + [(b + s*j) % 83 for j in range(26)])) == 27]


def ranks(units, model):
    return [0 if c == " " else (model["offset"] + model["sign"]*(ord(c)-65)) % 83 for c in units]


def absolute_pattern(tail, initial, first):
    slots, pointer, emitted = list(initial), 0, []
    for p in [first] + list(tail):
        at = (pointer+p) % 83
        emitted.append(slots[at])
        successor = (at+1) % 83
        slots[at], slots[successor] = slots[successor], slots[at]
        pointer = at
    return canonical(emitted)


def match_result(actual, expected):
    assert len(actual) == len(expected)
    for i, (a, b) in enumerate(zip(actual, expected)):
        if a != b:
            return {"match": False, "first_failure_local_output": i,
                    "observed_canonical_class": a, "required_canonical_class": b,
                    "local_outputs_checked": i+1}
    return {"match": True, "first_failure_local_output": None, "local_outputs_checked": len(expected)}


def plans(n, o, full):
    size = len(full)
    l, u = max(1, 40-o), min(size, 41+n-o)
    declarations = [("right_one_character", o+9 <= n, (o, o+9), (40, 50),
                     "No immediate right character in the same normalized record"),
                    ("left_one_character", o >= 1, (o-1, o+8), (39, 49),
                     "No immediate left character in the same normalized record"),
                    ("fixed_maximal_bidirectional", True, (o+l-40, o+u-41), (l, u), None)]
    result = []
    for kind, available, (sl, sr), (a, b), missing in declarations:
        plan = {"kind": kind, "available": available, "source_interval": [sl, sr] if available else None,
                "target_full_interval": [a, b], "missing_reason": None if available else missing}
        if kind == "fixed_maximal_bidirectional":
            plan.update(additional_left_source_characters=o-sl, additional_right_source_characters=sr-(o+8),
                        source_left_boundary_reached=sl == 0, source_right_boundary_reached=sr == n,
                        eye_first_body_output_boundary_reached=a == 1, eye_last_body_output_boundary_reached=b == size,
                        source_characters_clipped_on_left_by_eye_body=sl, source_characters_clipped_on_right_by_eye_body=n-sr,
                        eye_outputs_clipped_on_left_by_source_record=a-1, eye_outputs_clipped_on_right_by_source_record=size-b,
                        core_only_no_additional_context=sr-sl == 8)
        plan.update(target_body_interval=[a-1, b-1], target_canonical_cipher_pattern=canonical(full[a:b]),
                    target_numeric_window_sha256=digest(full[a:b]))
        if available:
            assert 0 <= sl <= sr <= n and sr-sl == b-a-1
            plan["source_context_length"] = sr-sl
        else:
            plan.update(source_context_length=None, source_context_sha256=None)
        result.append(plan)
    return result


def load_helper(reference):
    path = ROOT / reference["replay_helper_path"]
    assert sha(path.read_bytes()) == reference["replay_helper_sha256"] == "132b7e389ac16fab0c6cf7270266a145b005b5395a9095f6e329194676af8757"
    assert sha((ROOT/reference["path"]).read_bytes()) == reference["sha256"] == "ab10b81e3da358ec23eb2d90cab82db03810acd3fc55ed838b9afc19c1920407"
    sys.dont_write_bytecode = True
    spec = importlib.util.spec_from_file_location("frozen_committed_localgram_helper", path)
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)  # Reviewed committed stdlib helper, NOT archived source.
    return helper


def synthetic_controls(helper):
    rng = random.Random(83069328)
    grid_checks = body_fixtures = body_emissions = context_positives = entry_checks = 0
    models = maps()
    assert len(models) == 114
    for model in models:
        for length in (8, 11, 31):
            units = "".join(rng.choice(" ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(length))
            tail = ranks(units, model)
            required = helper.literal_pattern(tail)
            key = list(range(83)); rng.shuffle(key)
            for first in (1, 82, rng.randrange(83)):
                assert absolute_pattern(tail, key, first) == required
                grid_checks += 1
    for sign, offset in ((1, 1), (1, 33), (1, 57), (-1, 26), (-1, 58), (-1, 82)):
        model = {"sign": sign, "offset": offset}
        for o in (0, 1, 13, 39, 40, 60):
            for n in (o+8, o+9, o+27, o+80):
                body = "".join(rng.choice(" ABCDEFGHIJKLMNOPQRSTUVWXYZ") for _ in range(98))
                key = list(range(83)); rng.shuffle(key)
                slots, pointer, full = key, 0, [-1]
                for p in ranks(body, model):
                    at = (pointer+p) % 83
                    full.append(slots[at])
                    successor = (at+1) % 83
                    slots[at], slots[successor] = slots[successor], slots[at]
                    pointer = at
                    body_emissions += 1
                source = "".join(body[g-1] if 1 <= g < 99 else "Q" for g in (41+j-o for j in range(n)))
                for plan in plans(n, o, full):
                    if not plan["available"]:
                        continue
                    sl, sr = plan["source_interval"]
                    tail = ranks(source[sl:sr], model)
                    required = plan["target_canonical_cipher_pattern"]
                    assert helper.literal_pattern(tail) == required
                    context_positives += 1
                    relabeled = [(37*j+9) % 83 for j in range(83)]
                    for first in (0, 1, 82):
                        assert absolute_pattern(tail, relabeled, first) == required
                        entry_checks += 1
                    bad = list(required); bad[-1] = 100
                    assert not match_result(helper.literal_pattern(tail), bad)["match"]
                body_fixtures += 1
    assert (grid_checks, body_fixtures, body_emissions, context_positives, entry_checks) == (1026, 144, 14112, 372, 1116)
    return {"all114_map_shuffled_entry_checks": grid_checks, "independent_physical_body_fixtures": body_fixtures,
            "physical_body_emissions": body_emissions, "positive_context_timing_checks": context_positives,
            "negative_context_checks": context_positives, "arbitrary_first0_1_82_context_checks": entry_checks}


def context_data(candidates, patterns=None):
    rows, counts = [], {k: Counter() for k in ("right_one_character", "left_one_character", "fixed_maximal_bidirectional")}
    for candidate in candidates:
        row = {"candidate_id": candidate["candidate_id"], "context_results": []}
        for plan in candidate["context_plans"]:
            kind = plan["kind"]
            if not plan["available"]:
                result = {"kind": kind, "status": "missing_same_record_context", "missing_reason": plan["missing_reason"]}
                counts[kind]["missing"] += 1
            else:
                result = patterns[candidate["candidate_id"], kind].copy()
                result.update(kind=kind, status="local_capacity_pass" if result["match"] else "pattern_mismatch")
                counts[kind]["available"] += 1
                counts[kind]["match" if result["match"] else "mismatch"] += 1
                if kind == "fixed_maximal_bidirectional":
                    counts[kind]["core_only_no_additional_context"] += plan["core_only_no_additional_context"]
            row["context_results"].append(result)
        rows.append(row)
    return rows, {k: dict(v) for k, v in counts.items()}


def replay():
    raw = ARCHIVE.read_bytes()
    assert b"\r" not in raw and sha(raw) == ARCHIVE_SHA
    archive = json.loads(raw)
    assert archive["schema"] == "adjacent_local_family_optional_archive_v1"
    decoded, hashes = {}, {}
    for name, item in archive["frozen_artifacts"].items():
        data = item["utf8_lf_contents"].encode("utf-8")
        assert b"\r" not in data and data.endswith(b"\n")
        assert len(data) == item["byte_length"] and sha(data) == item["sha256"]
        hashes[name] = item["sha256"]
        if name.endswith("source"):
            ast.parse(data.decode("utf-8"))  # Parsing only. Never execute archived sources.
        else:
            decoded[name] = json.loads(data)
    helper = load_helper(archive["referenced_original_localgram_archive"])
    old_recipe, old_result, old_status = helper.replay()
    assert not old_status["local_game_read_or_scanned"] and not old_status["zero_match_counts_regenerated"]
    grid, grid_result = decoded["grid_recipe"], decoded["grid_result"]
    context, context_result = decoded["context_recipe"], decoded["context_result"]
    assert grid["assessment_source_sha256"] == hashes["grid_source"]
    assert grid_result["recipe"] == grid and grid_result["frozen_recipe_sha256"] == hashes["grid_recipe"]
    assert grid_result["all114_maps_exhaustively_completed"] and grid_result["original_plus33_archived_zero_reproduced"]
    assert grid["maps"] == maps() and grid["normalizations"] == list(POLICIES)
    for key in ("source_binding", "target_provenance", "normalizations", "normalization_units", "literal_escape_policy", "pool", "offset_multiplicity"):
        assert grid[key] == old_recipe[key]
    assert grid["original_source_sha256"] == helper.ORIGINAL_HASHES["source"]
    assert grid["original_recipe_sha256"] == helper.ORIGINAL_HASHES["recipe"]
    assert grid["original_result_sha256"] == helper.ORIGINAL_HASHES["assessment"]
    grid_audit = decoded["grid_audit_result"]
    assert grid_audit["source_sha256"] == hashes["grid_source"] and grid_audit["recipe_sha256"] == hashes["grid_recipe"]
    assert grid_audit["owner_result_sha256"] == hashes["grid_result"] and grid_audit["independent_audit_source_sha256"] == hashes["grid_audit_source"]
    assert grid_audit["all114_maps_both_policies_exact_counts_hashes_and_refs_verified"] and not grid_audit["producer_imports"]
    refs = []
    for pi, policy in enumerate(grid_result["policies"]):
        metadata = {k: policy[k] for k in META_KEYS}
        assert metadata == grid["frozen_original_pool_metadata"][pi] == {k: old_result["policies"][pi][k] for k in META_KEYS}
        assert all(grid_audit["policies"][pi][k] == v for k, v in metadata.items())
        assert len(policy["maps"]) == 114
        for mi, (row, model) in enumerate(zip(policy["maps"], maps())):
            assert all(row[k] == v for k, v in model.items())
            matches = row["all_matching_gram_hashes_and_offset_metadata"]
            assert matches == sorted(matches, key=lambda m: m["gram_sha256"])
            for match in matches:
                assert is_hash(match["gram_sha256"]) and match["offset_occurrences"] == len(match["all_source_offset_refs"]) > 0
                for ref in match["all_source_offset_refs"]:
                    assert ref["source_id"].endswith(f"@csv_record{ref['csv_record']}") and ref["csv_record"] >= 2
                    assert ref["normalized_offset"] >= 0 and ref["normalized_end_exclusive"] == ref["normalized_offset"]+8
                    assert is_hash(ref["raw_text_sha256"]) and is_hash(ref["normalized_record_sha256"])
                    refs.append((policy["normalization"], model, match["gram_sha256"], ref))
            assert row["target_matching_distinct_grams"] == len(matches)
            assert row["target_matching_offset_occurrences"] == sum(m["offset_occurrences"] for m in matches)
            assert row["matching_source_record_count"] == len({r["source_id"] for m in matches for r in m["all_source_offset_refs"]})
            audit = grid_audit["policies"][pi]["map_audits"][mi]
            assert all(audit[k] == v for k, v in model.items())
            assert (audit["distinct_candidates"], audit["offset_candidates"], audit["all_candidate_hashes_and_refs_sha256"]) == (len(matches), row["target_matching_offset_occurrences"], digest(matches))
            if model["map_id"] == "plus_b33":
                assert matches == old_result["policies"][pi]["all_matching_gram_hashes_and_offset_metadata"] == []
        assert policy["maps_with_local_capacity"] == sum(m["target_matching_distinct_grams"] > 0 for m in policy["maps"])
        assert policy["total_distinct_map_gram_candidates"] == sum(m["target_matching_distinct_grams"] for m in policy["maps"])
        assert policy["total_map_offset_candidates"] == sum(m["target_matching_offset_occurrences"] for m in policy["maps"])
    assert [(p["maps_with_local_capacity"], p["total_distinct_map_gram_candidates"], p["total_map_offset_candidates"]) for p in grid_result["policies"]] == [(3, 3, 4), (10, 11, 16)]
    assert context["assessment_source_sha256"] == hashes["context_source"]
    assert context["candidate_input_source_sha256"] == hashes["grid_source"] and context["candidate_input_recipe_sha256"] == hashes["grid_recipe"]
    assert context["candidate_input_result_sha256"] == hashes["grid_result"]
    assert context_result["recipe"] == context and context_result["frozen_recipe_sha256"] == hashes["context_recipe"]
    for key in ("source_binding", "normalizations", "normalization_units", "literal_escape_policy", "target_provenance"):
        assert context[key] == grid[key]
    with (ROOT/grid["target_provenance"]["raw_numeric_corpus_path"]).open(encoding="utf-8-sig", newline="") as handle:
        rows = list(csv.reader(handle))[1:]
    full = [int(v) for v in next(r for r in rows if int(r[0]) == 0)[2:] if v]
    assert len(full) == context["full_east1_length"] == 99 and digest(full) == context["full_east1_cipher_sha256"]
    assert context["eye_allowed_full_interval"] == [1, 99] and context["leading_marker_separate"]
    assert len(refs) == len(context["candidates"]) == context["candidate_source_offset_occurrences"] == 20
    assert context["candidate_map_gram_pairs"] == 14
    patterns = {}
    for ci, (candidate, (policy, model, gram_sha, ref)) in enumerate(zip(context["candidates"], refs)):
        assert candidate["candidate_id"] == f"candidate{ci:02}" and candidate["normalization"] == policy
        assert all(candidate[k] == v for k, v in model.items())
        assert candidate["original_gram_sha256"] == gram_sha and candidate["original_source_ref"] == ref
        o, n = ref["normalized_offset"], candidate["normalized_record_length"]
        assert o+8 <= n
        for plan, expected in zip(candidate["context_plans"], plans(n, o, full)):
            assert all(plan[k] == v for k, v in expected.items())
            if plan["available"]:
                assert is_hash(plan["source_context_sha256"])
        saved = context_result["context_results"][ci]
        assert saved["candidate_id"] == candidate["candidate_id"] and len(saved["context_results"]) == 3
        for plan, result in zip(candidate["context_plans"], saved["context_results"]):
            assert result["kind"] == plan["kind"]
            if not plan["available"]:
                assert result == {"kind": plan["kind"], "status": "missing_same_record_context", "missing_reason": plan["missing_reason"]}
                continue
            core = {k: v for k, v in result.items() if k not in ("kind", "status")}
            pattern = plan["target_canonical_cipher_pattern"]
            if result["match"]:
                assert core == match_result(pattern, pattern) and result["status"] == "local_capacity_pass"
            else:
                i = result["first_failure_local_output"]
                assert 0 < i < len(pattern) and result["local_outputs_checked"] == i+1
                assert result["required_canonical_class"] == pattern[i]
                assert 0 <= result["observed_canonical_class"] <= 1+max(pattern[:i])
                assert result["observed_canonical_class"] != pattern[i] and result["status"] == "pattern_mismatch"
            patterns[candidate["candidate_id"], plan["kind"]] = core
    saved_rows, counts = context_data(context["candidates"], patterns)
    assert saved_rows == context_result["context_results"] and counts == context_result["counts"]
    assert context_result["all_candidate_occurrences_completed"] and context_result["original_core_matches_replayed"] == 20
    post = decoded["context_post_audit"]
    assert post["owner_result_sha256"] == hashes["context_result"] and post["source_sha256"] == hashes["context_source"]
    assert post["recipe_sha256"] == hashes["context_recipe"] and post["independent_audit_source_sha256"] == hashes["context_audit_source"]
    assert post["post_count_passed"] and not post["producer_imports"] and post["all_results_and_first_mismatch_details_equal"]
    assert post["context_results"] == saved_rows and post["counts"] == counts
    survivors = [c for c, row in zip(context["candidates"], saved_rows) if row["context_results"][2]["match"]]
    assert len(survivors) == 1 and survivors[0]["candidate_id"] == "candidate19"
    survivor = survivors[0]
    assert (survivor["map_id"], survivor["normalized_record_length"], survivor["original_source_ref"]["normalized_offset"]) == ("minus_b70", 11, 0)
    maximal = survivor["context_plans"][2]
    assert maximal["source_interval"] == [0, 11] and maximal["target_full_interval"] == [40, 52]
    assert not survivor["context_plans"][1]["available"]
    assert len(set(maximal["target_canonical_cipher_pattern"])) - len(set(canonical(full[40:49]))) == 3
    for name in ("grid_pre_audit", "context_pre_audit"):
        assert decoded[name]["pre_count_review_passed" if name == "grid_pre_audit" else "pre_count_passed"]
    controls = synthetic_controls(helper)
    status = {"archive_sha256": ARCHIVE_SHA, "original_bytes_bindings_counts_refs_and_plans_verified": True,
              "english_counts_regenerated": False, "game_files_read": False, "archived_sources_executed": False,
              "synthetic_controls": controls, "grid_capacity_counts": [[3, 3, 4], [10, 11, 16]],
              "context_counts": counts, "scope": "Saved finite capacity evidence replay only; does NOT regenerate English counts or recover plaintext/key"}
    return helper, grid, grid_result, context, context_result, full, status


def make_pool(helper, records, policy):
    grams, metadata, normalized = {}, [], {}
    units = eligible = 0
    pool_hash = hashlib.sha256()
    for record in records:
        text = helper.normalize(record["text"], policy)
        text_sha = sha(text.encode("utf-8"))
        normalized[record["source_id"], record["csv_record"]] = text
        units += len(text); eligible += len(text) >= 8
        metadata.append([record["source_id"], len(text), text_sha])
        for o in range(max(0, len(text)-7)):
            gram = text[o:o+8]
            ref = {"source_id": record["source_id"], "csv_record": record["csv_record"], "normalized_offset": o,
                   "normalized_end_exclusive": o+8, "raw_text_sha256": record["raw_text_sha256"], "normalized_record_sha256": text_sha}
            grams.setdefault(gram, []).append(ref)
            pool_hash.update(json.dumps([record["source_id"], o, sha(gram.encode("utf-8"))], separators=(",", ":")).encode("utf-8"))
            pool_hash.update(b"\n")
    metadata = {"normalization": policy, "english_records": len(records), "normalized_characters": units,
                "eligible_record_count": eligible, "all_eight_character_offset_occurrences": sum(map(len, grams.values())),
                "distinct_exact_eight_grams": len(grams), "all_normalized_record_metadata_sha256": digest(metadata),
                "ordered_offset_pool_sha256": pool_hash.hexdigest()}
    return grams, normalized, metadata


def verify_local(helper, grid, grid_result, context, context_result, full):
    before = ARCHIVE.read_bytes()
    records = helper.local_records(grid["source_binding"])  # Hash-bound parser; exact CSV/version/WAK only.
    normalized = {}
    for pi, policy in enumerate(POLICIES):
        grams, texts, metadata = make_pool(helper, records, policy)
        normalized[policy] = texts
        rows = []
        encoded = [([26 if c == " " else ord(c)-65 for c in gram], sha(gram.encode("utf-8")), refs) for gram, refs in grams.items()]
        for model in maps():
            matches = []
            for private_units, gram_sha, refs in encoded:
                tail = [0 if u == 26 else (model["offset"]+model["sign"]*u) % 83 for u in private_units]
                if helper.literal_pattern(tail) == helper.TARGET:
                    matches.append({"gram_sha256": gram_sha, "offset_occurrences": len(refs), "all_source_offset_refs": refs})
            matches.sort(key=lambda m: m["gram_sha256"])
            rows.append(dict(model, target_matching_distinct_grams=len(matches),
                             target_matching_offset_occurrences=sum(m["offset_occurrences"] for m in matches),
                             matching_source_record_count=len({r["source_id"] for m in matches for r in m["all_source_offset_refs"]}),
                             all_matching_gram_hashes_and_offset_metadata=matches))
        regenerated = dict(metadata, maps=rows, maps_with_local_capacity=sum(r["target_matching_distinct_grams"] > 0 for r in rows),
                           total_distinct_map_gram_candidates=sum(r["target_matching_distinct_grams"] for r in rows),
                           total_map_offset_candidates=sum(r["target_matching_offset_occurrences"] for r in rows))
        assert regenerated == grid_result["policies"][pi]
        print(json.dumps({"fixed_local_policy_verified": policy, "all114_rows_and_refs_equal": True}), flush=True)
    patterns = {}
    for candidate in context["candidates"]:
        ref = candidate["original_source_ref"]
        text = normalized[candidate["normalization"]][ref["source_id"], ref["csv_record"]]
        o = ref["normalized_offset"]
        assert len(text) == candidate["normalized_record_length"] and sha(text.encode("utf-8")) == ref["normalized_record_sha256"]
        assert sha(text[o:o+8].encode("utf-8")) == candidate["original_gram_sha256"]
        assert helper.literal_pattern(ranks(text[o:o+8], candidate)) == helper.TARGET
        rebuilt = plans(len(text), o, full)
        for plan, saved in zip(rebuilt, candidate["context_plans"]):
            if plan["available"]:
                sl, sr = plan["source_interval"]
                units = text[sl:sr]
                plan["source_context_sha256"] = sha(units.encode("utf-8"))
                patterns[candidate["candidate_id"], plan["kind"]] = match_result(helper.literal_pattern(ranks(units, candidate)), plan["target_canonical_cipher_pattern"])
            assert plan == saved
    rows, counts = context_data(context["candidates"], patterns)
    assert rows == context_result["context_results"] and counts == context_result["counts"]
    assert ARCHIVE.read_bytes() == before
    return {"same_frozen_csv_version_wak_and_two_pools_verified": True, "all114_maps_both_policies_regenerated": True,
            "all20_cores_and60_context_results_regenerated": True, "all_fields_hashes_counts_refs_plans_and_mismatch_details_equal": True,
            "archive_modified": False, "source_excerpts_rankwords_or_keys_exported": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--verify-local", action="store_true", help="Regenerate only the frozen source/maps/contexts, never modify archives")
    args = parser.parse_args()
    helper, grid, grid_result, context, context_result, full, status = replay()
    if args.verify_local:
        status["optional_local_verification"] = verify_local(helper, grid, grid_result, context, context_result, full)
        status.update(english_counts_regenerated=True, game_files_read=True,
                      scope="Read-only SAME frozen local family regeneration plus archive replay; weak capacity only, no plaintext/key")
    print(json.dumps(status, indent=2))


if __name__ == "__main__":
    main()
