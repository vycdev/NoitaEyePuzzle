"""Optional frozen-plant prefix-state search and compiler-free archive replay.

Native inference receives only the first-trio projected suffix instance. Public
second-stage filtering uses the original first eight streams and their equality
windows. The ninth stream and all truth are inspected only afterward. No Eye
input or adjustable prior/traversal is exposed by this script.
"""
from __future__ import annotations

from itertools import permutations
from pathlib import Path
import argparse
import json
import random

import adjacent_lazy_decoder as base
import adjacent_lazy_native as native
import adjacent_prefix_state as producer
import adjacent_rotation_bv as registry

ROOT = Path(__file__).resolve().parents[1]
ARCHIVE = ROOT / "results" / "adjacent_prefix_state_attempts.json"


def public_filter(solution, ciphertext_prefix, original_training_cipher,
                  original_training_specs, allowed):
    """Filter all unobserved identities without key/plaintext/heldout arguments."""
    allowed = tuple(sorted(set(allowed)))
    missing = solution["unobserved_cards_at_completion"]
    order = solution["initial_token_order"]
    slots = [i for i, c in enumerate(order) if c in missing]
    assert len(slots) == len(missing) and len(set(missing)) == len(missing)
    survivors, completion_count, prefix_pass, heads_tested = [], 0, 0, 0
    for tail in permutations(missing):
        completion_count += 1
        cycle = list(order)
        for at, c in zip(slots, tail):
            cycle[at] = c
        post = list(cycle)
        post[0], post[1] = post[1], post[0]
        restored = producer.reverse_prefix(post, ciphertext_prefix)
        if any(p not in allowed for p in restored["prefix_ranks_after_first"]):
            continue
        prefix_pass += 1
        initial_cycle = restored["relative_initial_order"]
        for first in allowed:
            heads_tested += 1
            head = (-first) % len(cycle)
            key = initial_cycle[head:] + initial_cycle[:head]
            plain = {name: registry.decode(seq, key) for name, seq in original_training_cipher.items()}
            if not registry.satisfies(plain, original_training_specs, None, allowed):
                continue
            assert all(registry.encode(plain[name], key) == seq for name, seq in original_training_cipher.items())
            survivors.append(key)
    return {"candidate_initial_orders": survivors,
            "unobserved_identity_completions_checked": completion_count,
            "prefix_prior_completions_passed": prefix_pass,
            "original_training_heads_tested": heads_tested,
            "first_candidate_completion_cyclic_keys": len({tuple(registry.canonical_cycle(k)) for k in survivors}),
            "wholly_withheld_stream_not_used_for_filtering": True,
            "global_suffix_state_uniqueness_not_established": True}


def fixed_fixture():
    return registry.load_case("plant", codebook_prior="ascii32-upper-space", match_prefixes=True)


def fixed_projection(plant, node_limit):
    projection = producer.projected_input(plant["ciphertext"], plant["specs"], 83,
                                          base.FROZEN_ASCII, node_limit=node_limit)
    projected = projection["public_instance"]
    instance = native.public_instance(projected["ciphertext"], projected["windows"],
                                      83, base.FROZEN_ASCII, True, node_limit, 1)
    assert instance == projected
    assert projection["cut"] == 23 and projection["observed_card_labels"] == 79
    assert projection["retained_equality_columns"] == 40
    assert projection["retained_suffix_events_including_virtual_anchor"] == 248
    return projection, instance


def validation_after_inference(run, projection, plant):
    train, specs, heldout = registry.select_training(plant["ciphertext"], plant["specs"])
    assert len(train) == 8 and heldout == ["east5"]
    assert sum(map(len, train.values())) == 914 and sum(s["length"] for s in specs) == 122
    observed = {c for seq in projection["public_instance"]["ciphertext"].values() for c in seq}
    rows = []
    for solution in run["solutions"]:
        assert solution["unobserved_cards_at_completion"] == [c for c in range(83) if c not in observed]
        filtered = public_filter(solution, projection["original_shared_ciphertext_prefix"],
                                 train, specs, base.FROZEN_ASCII)
        assert filtered["unobserved_identity_completions_checked"] == 24
        # Only after public filters finish are truth and the ninth stream read.
        keys = filtered["candidate_initial_orders"]
        true_cycle = registry.canonical_cycle(plant["initial_order"])
        comparisons = []
        for key in keys:
            held_predictions = {name: registry.decode(plant["ciphertext"][name], key) for name in heldout}
            comparisons.append({"true_cyclic_initial_order_recovered": registry.canonical_cycle(key) == true_cycle,
                                "true_physical_head_recovered": key == plant["initial_order"],
                                "wholly_withheld": [{"name": name, "events": len(seq),
                                                     "tail_correct": seq[1:] == plant["plaintext_positions"][name][1:],
                                                     "full_sequence_correct": seq == plant["plaintext_positions"][name],
                                                     "predicted_first_rank": seq[0]}
                                                    for name, seq in held_predictions.items()]})
        rows.append({"public_training_filter": filtered,
                     "post_public_filter_truth_comparisons": comparisons,
                     "withheld_scope": base.heldout_scope(plant, train, heldout),
                     "global_solution_uniqueness_not_proved_by_first_candidate": True})
    return rows


def validator_controls():
    rng = random.Random(8306603)
    cases = events = 0
    for n in (3, 4, 5, 7, 11, 83):
        for _ in range(20):
            initial = list(range(n)); rng.shuffle(initial)
            ranks = [rng.randrange(n) for _ in range(12)]
            deck, cipher = list(initial), []
            for rank in ranks:
                cipher.append(deck[rank])
                deck = deck[rank:] + deck[:rank]
                deck[0], deck[1] = deck[1], deck[0]
            restored = producer.reverse_prefix(deck, cipher)
            at = initial.index(cipher[0])
            assert restored["relative_initial_order"] == initial[at:]+initial[:at]
            assert restored["prefix_ranks_after_first"] == ranks[1:]
            cases += 1; events += len(ranks)-1
    plant = fixed_fixture()
    projection, _ = fixed_projection(plant, 100000)
    post = list(plant["initial_order"])
    for rank in plant["plaintext_positions"]["east1"][:projection["original_prefix_length"]]:
        post = producer.forward(post, rank)
    cycle = list(post); cycle[0], cycle[1] = cycle[1], cycle[0]
    observed = {c for seq in projection["public_instance"]["ciphertext"].values() for c in seq}
    solution = {"initial_token_order": cycle,
                "unobserved_cards_at_completion": [c for c in range(83) if c not in observed]}
    train, specs, heldout = registry.select_training(plant["ciphertext"], plant["specs"])
    filtered = public_filter(solution, projection["original_shared_ciphertext_prefix"], train, specs, base.FROZEN_ASCII)
    assert plant["initial_order"] in filtered["candidate_initial_orders"]
    assert filtered["first_candidate_completion_cyclic_keys"] == 1
    return {"independent_literal_reverse_cases": cases, "inverse_events": events,
            "rank1_and_consecutive_equal_ciphertext_included": True,
            "known_poststate_supplied_only_for_validator_control": True,
            "key_not_recovered_by_this_control": True,
            "public_filter_control": {k: v for k, v in filtered.items() if k != "candidate_initial_orders"},
            "training_events": sum(map(len, train.values())),
            "training_equality_columns": sum(s["length"] for s in specs), "withheld": heldout}


def verify_record(record, node_limit):
    plant = fixed_fixture()
    projection, instance = fixed_projection(plant, node_limit)
    assert record["inference_input"] == instance
    assert native.sha(native.ascii_input(instance)) == record["ascii_input_sha256"]
    raw = record["native_stdout"].encode("ascii")
    assert native.sha(raw) == record["native_stdout_sha256"]
    run = native.parse_output(raw)
    assert run == record["native_inference"]
    native.validate_keys(run, instance)
    if run["status"] == "unknown":
        assert not run["solutions"] and not run["search_exhausted"]
        assert run["stop_reason"] == "node_limit" and run["statistics"]["search_nodes"] == node_limit
    if run["status"] == "sat":
        assert len(run["solutions"]) == 1 and run["stop_reason"] == "solution_limit"
    return run, validation_after_inference(run, projection, plant)


def replay_archive(path):
    archive = json.loads(path.read_text(encoding="utf-8"))
    if archive.get("format_version") != 2:
        # Preserve/replay the original 100k telemetry before a new optional run.
        assert archive["maximum_node_cap"] == 100000 and not archive["eye_attempted"]
        run, validation = verify_record(archive["attempt"], 100000)
        assert run["status"] == "unknown" and validation == []
        return {"original_unknown_100k_checked": True, "compiler_required": False, "search_not_reexecuted": True}
    assert archive["source_sha256"] == native.sha(Path(__file__).read_bytes())
    old = archive["original_100k_archive"]
    old_bytes = (json.dumps(old, indent=2)+"\n").encode("utf-8")
    assert native.sha(old_bytes) == archive["original_100k_archive_sha256"]
    original_run, original_validation = verify_record(old["attempt"], 100000)
    assert original_run["status"] == "unknown" and original_validation == []
    assert old["post_inference_validation"] == []
    assert old["attempt"]["python_comparison"] == original_run
    assert archive["validator_controls"] == validator_controls()
    statuses = []
    for attempt in archive["additional_attempts"]:
        assert attempt["node_cap"] == 10000000 and not attempt["python_long_search_reexecuted"]
        run, validation = verify_record(attempt["record"], 10000000)
        assert validation == attempt["post_inference_validation"]
        statuses.append(run["status"])
    assert not archive["eye_attempted"] and len(statuses) == 1
    return {"original_100k_unknown_checked": True, "additional_10m_statuses": statuses,
            "public_training_filters_replayed": True, "compiler_required": False,
            "archived_search_not_reexecuted": True, "no_eye_attempt": True}


def search_once(path):
    old_bytes = path.read_bytes()
    old = json.loads(old_bytes)
    assert old.get("format_version") != 2, "The authorized one-shot archive already exists"
    assert old["maximum_node_cap"] == 100000 and old["post_inference_validation"] == []
    assert old["attempt"]["native_inference"]["status"] == "unknown"
    controls = validator_controls()
    plant = fixed_fixture()
    projection, instance = fixed_projection(plant, 10000000)
    assert native.sha(native.SOURCE.read_bytes()) == old["native_source_sha256"]
    assert native.sha(Path(native.__file__).read_bytes()) == old["native_wrapper_sha256"]
    assert native.sha(native.EXECUTABLE.read_bytes()) == old["executable_sha256"]
    # One predeclared native run; no long Python rerun and no adaptive budgets.
    record = native.native_run(instance)
    validation = validation_after_inference(record["native_inference"], projection, plant)
    attempt = {"node_cap": 10000000, "solution_limit": 1, "record": record,
               "post_inference_validation": validation, "python_long_search_reexecuted": False,
               "native_source_sha256": native.sha(native.SOURCE.read_bytes()),
               "native_wrapper_sha256": native.sha(Path(native.__file__).read_bytes()),
               "projection_source_sha256": native.sha(Path(producer.__file__).read_bytes()),
               "executable_sha256": native.sha(native.EXECUTABLE.read_bytes()),
               "recipe": "Frozen plant8305102 / Q0,33..58 / first-trio suffixcut23 / baseline MRV+two-gap+ready/Hall / 10m nodes / firstcandidate"}
    original = ROOT/"scratch"/"adjacent_cpp_probe"/"prefix_state_10m_original.json"
    base.save_json(original, attempt)
    result = {"format_version": 2, "source_sha256": native.sha(Path(__file__).read_bytes()),
              "original_100k_archive": old, "original_100k_archive_sha256": native.sha(old_bytes),
              "original_100k_unused_validator_limitation": "The original scratch recipe would have used all nine observations in its unused candidate evaluator. It returned no candidates, so that evaluator never ran. The public first-eight filter here supersedes it without changing the original record or recipe hash.",
              "validator_controls": controls, "additional_attempts": [attempt],
              "original_10m_record": {"path": str(original.relative_to(ROOT)), "sha256": native.sha(original.read_bytes())},
              "eye_attempted": False, "maximum_node_cap": 10000000,
              "postprefix_key_or_numeric_plaintext_supplied_to_native": False,
              "ninth_stream_supplied_to_native_or_public_filters": False,
              "global_suffix_state_uniqueness_not_established_by_first_candidate": True,
              "scope": "Optional one-shot calibration. Unknown is not negative; public-filter SAT is capacity unless planted key/heldout recovery also succeeds, and no Eye gate is opened automatically."}
    base.save_json(path, result)
    print(json.dumps({"status": record["native_inference"]["status"],
                      "native_seconds": record["native_elapsed_seconds"],
                      "statistics": record["native_inference"]["statistics"],
                      "public_filtered_candidates": sum(len(r["public_training_filter"]["candidate_initial_orders"]) for r in validation),
                      "output": str(path)}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("replay", "controls", "search-once"), default="replay")
    parser.add_argument("--archive", type=Path, default=ARCHIVE)
    args = parser.parse_args()
    if args.mode == "search-once":
        search_once(args.archive)
    elif args.mode == "controls":
        print(json.dumps(validator_controls()))
    else:
        print(json.dumps(replay_archive(args.archive)))


if __name__ == "__main__":
    main()
