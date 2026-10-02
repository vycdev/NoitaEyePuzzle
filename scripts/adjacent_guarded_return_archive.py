"""Cheap replay of captured guarded-return evidence; never run archived code.

The default reads only this archive, its frozen paired-archive dependency and
the public trigram CSV. It checks ASTs/bindings/selections/traces and two N=5
literal controls. Full-size supports and fixed points remain captured audits.
"""
from itertools import permutations, product
from pathlib import Path
import ast
import csv
import hashlib
import io
import json

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results/adjacent_guarded_return_attempt.json"
ARCHIVE_SHA = "d52fd4f8d2b67658d2bc7ee555d4f4bcb04188d11f78401db1807d0431eb4ba8"
BASE_ARCHIVE = ROOT / "results/adjacent_paired_return_attempt.json"
BASE_ARCHIVE_SHA = "4fbfa715bc4b2bfd754f7c452a904cf5d443dc37199fa9cd9fdae44a29092d03"
RAW_SHA = "2388d9ba8e62a144f12a6fd9eb3a8ca5fcb94f709a57c9256be73c3cd1d05cd4"
RECIPE = "scratch/joint_chain_return_gate/recipe.json"
RECIPE_SHA = "b78f09a067b1f865a43a94deb41d596fcc678593411989b278590574ca1070f3"
ATTEMPT = "scratch/joint_chain_return_gate/attempt.json"
BASE_RECIPE = "scratch/paired_domain_gate/recipe.json"
BASE_RECIPE_SHA = "420d76d6622b33534aef19258bb6938a7cb578d68456c9ac5d32e22426c3d90f"
BASE_ATTEMPT = "scratch/paired_domain_gate/attempt.json"
BASE_ATTEMPT_SHA = "7128067e782c50bf29000d391f434a6048d1890db15d238cb95f49f0eab14d44"
TRAINING_NAMES = ["East 1", "West 1", "East 2", "West 2", "East 3", "West 3", "East 4", "West 4"]
BOOKS = {
    "contiguous_english27": list(range(27)),
    "contiguous_finnish30": list(range(30)),
    "ASCII32_uppercase_and_space": [0] + list(range(33, 59)),
    "raw_ASCII_uppercase_and_space_mod83": sorted({32} | {ord(c) % 83 for c in "ABCDEFGHIJKLMNOPQRSTUVWXYZ"}),
    "arbitrary_unbounded_rank_alphabet": list(range(83)),
}


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def decode_members(members):
    decoded = {}
    for path, member in members.items():
        assert path.startswith(("scratch/", "scripts/")) and ".." not in Path(path).parts
        raw = member["utf8_exact_contents"].encode("utf-8")
        assert len(raw) == member["byte_length"] and sha(raw) == member["sha256"]
        if path.endswith(".py"):
            ast.parse(raw)  # Syntax only; no import/compile/exec of archived code.
        else:
            assert path.endswith(".json")
            decoded[path] = json.loads(raw)
    return decoded


def base_dependency():
    raw = BASE_ARCHIVE.read_bytes()
    assert sha(raw) == BASE_ARCHIVE_SHA and b"\r" not in raw
    archive = json.loads(raw)
    assert archive["schema"] == "adjacent_paired_return_optional_archive_v1"
    assert not archive["key_or_plaintext_recovered"] and not archive["ninth_used_for_inference"]
    members = archive["frozen_members"]
    decoded = decode_members(members)
    assert members[BASE_RECIPE]["sha256"] == BASE_RECIPE_SHA
    assert members[BASE_ATTEMPT]["sha256"] == BASE_ATTEMPT_SHA
    assert decoded[BASE_ATTEMPT]["recipe_sha256"] == BASE_RECIPE_SHA
    return archive, members, decoded


def raw_selection():
    raw = (ROOT / "data/raw/ngraham_trigrams.csv").read_bytes()
    assert sha(raw) == RAW_SHA
    rows = list(csv.reader(io.StringIO(raw.decode("utf-8"))))
    assert rows[0][:2] == ["#", "Pos"]
    cipher = {row[1]: [int(c) for c in row[2:] if c][1:] for row in rows[1:9]}
    assert list(cipher) == TRAINING_NAMES and sum(map(len, cipher.values())) == 914
    assert all(a != b for seq in cipher.values() for a, b in zip(seq, seq[1:]))
    events = sorted((name, at) for name, seq in cipher.items() for at in range(len(seq)))
    ids = {event: at for at, event in enumerate(events)}
    factors, returns, pairs = [], [], []
    for name, seq in cipher.items():
        intervals = []
        # Direct prior-occurrence search rather than the producer's last-card map.
        for end, card in enumerate(seq):
            earlier = [start for start in range(end) if seq[start] == card]
            start = max(earlier) if earlier else None
            if end >= 2:
                factors.append({"kind": "two_gap", "constraint": len(factors),
                    "message": name, "indices": [end - 1, end],
                    "variables": [ids[name, end - 1], ids[name, end]],
                    "descriptor": seq[end] == seq[end - 2]})
            if start is not None:
                intervals.append((start, end, card))
                if end - start >= 3:
                    record = {"kind": "guarded_return", "constraint": len(factors),
                        "message": name, "indices": [start, end], "card": card,
                        "variables": [ids[name, at] for at in range(start + 1, end + 1)],
                        "descriptor": [seq[at] == seq[at + 2] for at in range(start, end - 1)]}
                    factors.append(record)
                    returns.append(record)
        for start, end, card in sorted(intervals):
            for second, second_end, second_card in sorted(intervals):
                if card != second_card and start < second < end < second_end and second_end - start <= 12:
                    pairs.append({"message": name, "indices": [start, second, end, second_end],
                        "tracked_cards": [card, second_card], "span": second_end - start,
                        "categories": "".join("A" if c == card else "B" if c == second_card else "."
                                              for c in seq[start:second_end + 1])})
    assert len(factors) == 1312 and len(returns) == 414 and len(pairs) == 34
    assert sum(len(r["variables"]) for r in returns) == 12861
    assert sum(len(r["descriptor"]) for r in returns) == 12447
    for index, pair in enumerate(pairs):
        start, _, _, end = pair["indices"]
        factors.append({"kind": "paired", "constraint": index,
            "message": pair["message"], "indices": pair["indices"],
            "variables": [ids[pair["message"], at] for at in range(start + 1, end + 1)],
            "descriptor": pair["categories"]})
    return cipher, events, returns, pairs, factors


def guarded_selection_digest(returns):
    records = [{"message": row["message"], "endpoints": row["indices"],
                "variables": row["variables"],
                "guard_event_pairs": [[at - 1, at] for at in range(row["indices"][0] + 2, row["indices"][1] + 1)],
                "guard_equalities": row["descriptor"]} for row in returns]
    return sha(json.dumps(records, separators=(",", ":")).encode())


def emitted(deck, ranks):
    deck, output = list(deck), []
    for rank in ranks:
        output.append(deck[rank])
        deck = deck[rank:] + deck[:rank]
        deck[0], deck[1] = deck[1], deck[0]
    return output


def literal_single(domains):
    supports = [set() for _ in domains]
    accepted = []
    for ranks in product(*domains):
        output = emitted([1, 0, 2, 3, 4], ranks)
        if output[-1] == 0 and 0 not in output[:-1]:
            accepted.append(ranks)
            for at, rank in enumerate(ranks):
                supports[at].add(rank)
    return supports, accepted


def literal_binary(left, right, repeat):
    accepted = [(p, q) for p, q in product(left, right)
                if (emitted([1, 0, 2, 3, 4], (p, q))[-1] == 0) == repeat]
    return [set(p for p, _ in accepted), set(q for _, q in accepted)], accepted


def tiny_literal_proofs():
    examples, complete_words = [], 0
    cases = [([0, 1, 2, 3, 0], [{0}, {2, 3}, {3, 4}, {4}]),
             ([0, 1, 2, 1, 0], [{0}, {2, 4}, {2, 4}, {0}])]
    for pattern, initial in cases:
        flags = [pattern[at] == pattern[at + 2] for at in range(3)]
        domains = [set(d) for d in initial]
        # Independent old factor fixed point, using materialized deck predicates.
        while True:
            before = [set(d) for d in domains]
            for at, flag in enumerate(flags):
                supported, _ = literal_binary(domains[at], domains[at + 1], flag)
                domains[at] &= supported[0]
                domains[at + 1] &= supported[1]
            supported, _ = literal_single(domains)
            domains = [d & s for d, s in zip(domains, supported)]
            if before == domains:
                break
        assert domains == initial
        _, single_words = literal_single(domains)
        middle_single = sorted({(word[1], word[2]) for word in single_words})
        _, middle_binary = literal_binary(domains[1], domains[2], flags[1])
        assert set(middle_single).isdisjoint(middle_binary)
        guarded_words = []
        for ranks in product(*domains):
            output = [0] + emitted([1, 0, 2, 3, 4], ranks)
            if output[-1] == 0 and 0 not in output[1:-1] and \
                    [output[at] == output[at + 2] for at in range(3)] == flags:
                guarded_words.append(ranks)
        assert not guarded_words
        keys = solutions = 0
        for tail in permutations(range(1, 5)):
            start = list(tail)
            start.insert(1, 0)
            keys += 1
            for ranks in product(*domains):
                complete_words += 1
                solutions += [0] + emitted(start, ranks) == pattern
        assert keys == 24 and solutions == 0
        intervals = [(a, b, pattern[a]) for a in range(5) for b in range(a + 1, 5)
                     if pattern[a] == pattern[b] and pattern[a] not in pattern[a + 1:b]]
        pairs = [(a, b, ap, bp) for a, ap, A in intervals for b, bp, B in intervals
                 if A != B and a < b < ap < bp]
        assert not pairs
        examples.append({"N": 5, "pattern": pattern, "domains": [sorted(d) for d in initial],
            "old_plus_existing_paired_fixedpoint": [sorted(d) for d in domains],
            "existing_paired_windows": 0, "normalized_fullkeys_enumerated": keys,
            "complete_key_solutions": solutions, "guarded_single_empty": True,
            "A_return_middle_binary_pairs": [list(p) for p in middle_single],
            "internal_two_gap_middle_binary_pairs": [list(p) for p in sorted(middle_binary)]})
    assert complete_words == 192
    return {"examples": examples, "materialized_complete_key_rank_words": complete_words,
            "large_tiny_census_regenerated": False, "full_size_propagation_regenerated": False}


def check_recipe(recipe, members, base_members, base_decoded, pairs):
    assert recipe["source_sha256"] == RAW_SHA
    assert recipe["base_recipe_sha256"] == BASE_RECIPE_SHA and recipe["base_attempt_sha256"] == BASE_ATTEMPT_SHA
    assert recipe["initial_baselines"] == base_decoded[BASE_ATTEMPT]["results"]
    assert recipe["paired_window_selection"] == pairs == base_decoded[BASE_RECIPE]["paired_window_selection"]
    assert recipe["books"] == BOOKS and list(recipe["books"]) == list(BOOKS)
    assert recipe["size"] == 83 and recipe["events"] == 914
    assert recipe["training_names"] == TRAINING_NAMES
    for field in ("ninth_used_for_inference", "common_reset_assumed", "literal_prefix_ranks_linked", "motif_or_source_crib_assumed"):
        assert recipe[field] is False
    assert recipe["guarded_factors"] == 414 and recipe["internal_guard_occurrences"] == 12447
    assert recipe["total_return_rank_occurrences"] == 12861
    for path, digest in recipe["owner_hashes"].items():
        item = members[path] if path in members else base_members[path]
        assert item["sha256"] == digest
    control = recipe["controls"]["whole_N83_plant"]
    assert control["fixture_sha256"] == base_members["scratch/adjacent_matched_crib/private_fixture.json"]["sha256"]
    assert control["training_events"] == 914 and control["true_ranks_all_retained"]
    assert not control["private_key_seed_truth_ninth_supplied_to_filter"]
    assert not recipe["controls"]["actual_eye_inference_executed"]


def field_at(value, field):
    for name in field.split("."):
        value = value[name]
    return value


def check_saved_audits(archive, members, decoded, base_members, recipe, attempt):
    roles = archive["saved_independent_audits"]
    assert len(roles) >= 2 and {row["phase"] for row in roles} >= {"pre", "post"}
    for role in roles:
        audit = decoded[role["result_path"]]
        assert field_at(audit, role["status_field"]).startswith("PASS")
        for field, path in role["binding_fields"].items():
            member = members[path] if path in members else base_members[path]
            assert field_at(audit, field) == member["sha256"]
        for field, expected in role["scope_fields"].items():
            assert field_at(audit, field) == expected
        for field in ("source_bindings", "owner_hashes"):
            for path, digest in audit.get(field, {}).items():
                member = members[path] if path in members else base_members[path]
                assert member["sha256"] == digest
        if "owner_hashes" in audit:
            assert audit["owner_hashes"] == recipe["owner_hashes"]
        if role["phase"] == "post":
            assert [row["book"] for row in audit["audits"]] == list(BOOKS)
            for saved, actual, baseline in zip(audit["audits"], attempt["results"], recipe["initial_baselines"]):
                if not actual["actual_guarded_filter_executed"]:
                    assert saved["old_rejection_exact"]
                    continue
                result = actual["result"]
                before = sum(mask.bit_count() for mask in baseline["result"]["final_domain_masks"])
                after = sum(mask.bit_count() for mask in result["final_domain_masks"])
                assert saved["outcome"] == result["outcome"] and saved["sweeps"] == result["sweeps"]
                assert saved["reduction_entries"] == len(result["reductions"])
                assert saved["additional_domain_values_removed"] == before - after
                assert saved["new_exclusion"] == (result["outcome"] == "contradiction")
                assert saved["all_applications_including_unchanged_exact"] == len(result["applications"])
                for label, values in (("applications", result["applications"]), ("final_masks", result["final_domain_masks"])):
                    assert saved[label + "_sha256"] == sha(json.dumps(values, separators=(",", ":")).encode())


def summary_and_trace(recipe, attempt, factors):
    assert attempt["recipe_sha256"] == RECIPE_SHA and attempt["single_frozen_attempt"]
    assert not attempt["key_or_plaintext_recovered"] and attempt["no_rank_word_or_key_search"]
    assert [row["book"] for row in attempt["results"]] == list(BOOKS)
    schedule = [(factor["kind"], factor["constraint"]) for factor in factors]
    by_factor = {key: factor for key, factor in zip(schedule, factors)}
    summary = []
    for prior, row in zip(recipe["initial_baselines"], attempt["results"]):
        name = row["book"]
        assert name == prior["book"]
        assert row["actual_guarded_filter_executed"] == prior["actual_paired_filter_executed"]
        if not row["actual_guarded_filter_executed"]:
            assert name == "contiguous_english27" and row["outcome"] == "already_rejected_by_old_baseline"
            summary.append({"book": name, "guarded_filter_executed": False, "outcome": row["outcome"],
                            "new_necessary_condition_exclusion": False})
            continue
        result = row["result"]
        masks = list(prior["result"]["final_domain_masks"])
        assert len(masks) == 914 and all(masks)
        before = sum(mask.bit_count() for mask in masks)
        apps = result["applications"]
        assert apps and result["sweeps"] == apps[-1]["sweep"]
        app_order = {}
        for serial, app in enumerate(apps):
            sweep, at = divmod(serial, len(schedule))
            assert app["sweep"] == sweep + 1
            assert (app["kind"], app["constraint"]) == schedule[at]
            digest = app["supports_sha256"]
            assert len(digest) == 64 and all(c in "0123456789abcdef" for c in digest)
            app_order[app["sweep"], app["kind"], app["constraint"]] = serial
        previous_order = (-1, -1)
        for change in result["reductions"]:
            factor = by_factor[change["kind"], change["constraint"]]
            occurrence, variable = change["occurrence"], change["variable"]
            assert factor["variables"][occurrence] == variable
            order = (app_order[change["sweep"], change["kind"], change["constraint"]], occurrence)
            assert previous_order < order
            previous_order = order
            ranks = change["removed"]
            assert ranks and ranks == sorted(set(ranks)) and all(0 <= rank < 83 for rank in ranks)
            removed = sum(1 << rank for rank in ranks)
            assert masks[variable] & removed == removed
            masks[variable] &= ~removed
        assert masks == result["final_domain_masks"] and all(0 <= mask < 1 << 83 for mask in masks)
        after = sum(mask.bit_count() for mask in masks)
        outcome = result["outcome"]
        assert outcome in ("contradiction", "incomplete_nonempty_domains")
        if outcome == "contradiction":
            assert not masks[result["empty_variable"]]
            assert result["reductions"][-1]["variable"] == result["empty_variable"]
            assert previous_order[0] == len(apps) - 1
        else:
            assert all(masks) and len(apps) == result["sweeps"] * len(schedule)
            assert not any(change["sweep"] == result["sweeps"] for change in result["reductions"])
        summary.append({"book": name, "guarded_filter_executed": True,
            "baseline_domain_values": before, "final_domain_values": after,
            "additional_domain_values_removed": before - after,
            "additional_reductions": len(result["reductions"]), "sweeps": result["sweeps"],
            "applications": len(apps), "outcome": outcome,
            "new_necessary_condition_exclusion": outcome == "contradiction"})
    return summary


def unchanged_prefix_projection(cipher, events, factors, recipe, attempt):
    groups = {}
    labels = [tuple(cipher[name][:at + 1]) for name, at in events]
    for variable, label in enumerate(labels):
        groups.setdefault(label, []).append(variable)
    shared = [variables for variables in groups.values() if len(variables) > 1]
    assert len(shared) == 42 and sum(map(len, shared)) == 131
    assert all(len({labels[v] for v in row["variables"]}) == len(row["variables"]) for row in factors)
    for prior, actual in zip(recipe["initial_baselines"], attempt["results"]):
        if actual["actual_guarded_filter_executed"]:
            masks = actual["result"]["final_domain_masks"]
            assert masks == prior["result"]["final_domain_masks"]
            assert all(len({masks[v] for v in variables}) == 1 for variables in shared)
    return {"scope": "Conditional unary GAC nonimprovement under literal equal-prefix rank joins, inferred from unchanged audited fixed-point masks and no within-factor alias; no joined propagation rerun or key claim.",
            "shared_literal_prefix_classes": len(shared), "joined_occurrences": 131,
            "new_guarded_factors_have_no_within_factor_join_alias": True,
            "all_shared_classes_already_have_equal_saved_domains": True,
            "joined_propagation_regenerated": False}


def replay():
    raw = ARCHIVE.read_bytes()
    assert sha(raw) == ARCHIVE_SHA and b"\r" not in raw
    archive = json.loads(raw)
    assert archive["schema"] == "adjacent_guarded_return_optional_archive_v1"
    assert archive["actual_Eye_guarded_domain_inference_executed"]
    assert not archive["actual_Eye_key_search_executed"] and not archive["key_or_plaintext_recovered"]
    assert not archive["solution_or_new_model_exclusion_claimed"]
    assert archive["independent_resets_no_motifs"] and not archive["ninth_used_for_inference"]
    assert archive["raw_corpus_sha256"] == RAW_SHA and archive["first8_training_events"] == 914
    dependency = archive["dependency"]
    assert dependency["path"] == "results/adjacent_paired_return_attempt.json" and dependency["sha256"] == BASE_ARCHIVE_SHA
    _, base_members, base_decoded = base_dependency()
    for path, digest in dependency["member_bindings"].items():
        assert base_members[path]["sha256"] == digest
    members = archive["frozen_members"]
    assert not set(members) & set(base_members)  # Preserve new bytes; reference old bytes.
    decoded = decode_members(members)
    assert len(members) == archive["frozen_member_count"]
    assert members[RECIPE]["sha256"] == archive["frozen_recipe_sha256"] == RECIPE_SHA
    assert members[ATTEMPT]["sha256"] == archive["frozen_attempt_sha256"]
    assert decoded["scratch/joint_chain_return_gate/started.json"] == {"recipe_sha256": RECIPE_SHA, "single_frozen_attempt": True}
    cipher, events, returns, pairs, factors = raw_selection()
    recipe, attempt = decoded[RECIPE], decoded[ATTEMPT]
    check_recipe(recipe, members, base_members, base_decoded, pairs)
    summary = summary_and_trace(recipe, attempt, factors)
    assert summary == archive["summary"]
    assert all(row.get("additional_reductions", 0) == 0 and not row["new_necessary_condition_exclusion"] for row in summary)
    selection_digest = guarded_selection_digest(returns)
    assert selection_digest == archive["guarded_selection_sha256"]
    check_saved_audits(archive, members, decoded, base_members, recipe, attempt)
    design = decoded["scratch/joint_rank_design_audit.json"]
    assert design["independent_raw_structure_only"]["guarded_factor_selection_sha256"] == selection_digest
    freeze = decoded["scratch/joint_rank_design_source_freeze.json"]
    assert freeze["source_review_frozen_before_recipe_read"] and freeze["no_owner_imports"]
    assert not freeze["actual_eye_guarded_propagation_executed"]
    assert freeze["auditor_source_sha256"] == members["scratch/joint_rank_design_audit.py"]["sha256"]
    assert freeze["owner_hashes"] == recipe["owner_hashes"]
    structure = decoded["scratch/joint_rank_structure.json"]
    assert structure["status"].startswith("PASS")
    assert structure["source_sha256"] == members["scratch/joint_rank_structure.py"]["sha256"]
    assert structure["raw_sha256"] == RAW_SHA and structure["recipe_sha256"] == BASE_RECIPE_SHA
    assert structure["attempt_sha256"] == BASE_ATTEMPT_SHA and structure["no_actual_Eye_rank_propagation_or_search"]
    assert not structure["producer_or_peer_imported"]
    tiny = tiny_literal_proofs()
    assert tiny["examples"] == structure["tiny_controls"]["examples"]
    for saved, recomputed in zip(recipe["controls"]["whole_procedure_separations"], tiny["examples"]):
        assert saved["pattern"] == recomputed["pattern"] and saved["domains"] == recomputed["domains"]
        assert saved["old_fixedpoint"] == recomputed["old_plus_existing_paired_fixedpoint"]
        assert saved["paired_windows"] == 0 and saved["all_24_keys_paths"] == 0 and saved["guarded_procedure"] == "contradiction"
    census = decoded["scratch/joint_chain_return_tiny.json"]
    assert census["source_sha256"] == members["scratch/joint_chain_return_tiny.py"]["sha256"]
    assert census["tiny_only"] and not census["actual_eye_inference_executed"]
    assert census["fixtures"] == 3745 and census["separation"] is None
    census = decoded["scratch/joint_chain_return_length5.json"]
    assert census["source_sha256"] == members["scratch/joint_chain_return_length5.py"]["sha256"]
    assert census["helper_sha256"] == members["scratch/joint_chain_return_tiny.py"]["sha256"]
    assert census["tiny_only"] and not census["actual_eye_inference_executed"]
    assert [(row["n"], row["ciphertext_pattern"], row["fixtures"]) for row in census["cases"]] == [
        (4, [0,1,2,3,0], 2401), (4, [0,1,2,1,0], 2401),
        (5, [0,1,2,3,0], 50625), (5, [0,1,2,1,0], 50625)]
    prefix = unchanged_prefix_projection(cipher, events, factors, recipe, attempt)
    assert prefix == archive["literal_prefix_projection_inference"]
    return {"archive_sha256": ARCHIVE_SHA, "frozen_members_verified": len(members),
        "dependency_archive_sha256": BASE_ARCHIVE_SHA, "dependency_members_verified": len(base_members),
        "raw_guarded_return_selection_verified": len(returns), "internal_guard_occurrences": 12447,
        "raw_guarded_selection_sha256": selection_digest,
        "paired_windows_verified": len(pairs), "saved_summary_verified": summary,
        "tiny_literal_proofs_recomputed": tiny, "captured_independent_audits_verified": len(archive["saved_independent_audits"]),
        "literal_prefix_projection_inference": prefix,
        "archived_python_executed": False, "producer_imported": False,
        "full_size_domain_propagation_regenerated": False, "large_tiny_census_regenerated": False,
        "saved_real_work_counters_independently_verified": False,
        "actual_Eye_key_search": False, "key_or_plaintext_recovered": False}


if __name__ == "__main__":
    print(json.dumps(replay(), indent=2))
