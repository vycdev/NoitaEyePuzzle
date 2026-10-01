"""One frozen100m-node original-first8 native calibration, replay by default.

This script never compiles or changes the verified native port. Preparation
freezes the complete public ASCII recipe; execution has a persistent one-shot
guard. Candidate training validation precedes all key/ninth comparisons.
"""
from __future__ import annotations

from pathlib import Path
import argparse
import hashlib
import json
import subprocess

import adjacent_lazy_decoder as base
import adjacent_lazy_native as native
import adjacent_rotation_bv as registry

ROOT = Path(__file__).resolve().parents[1]
NODE_LIMIT = 100000000
ARCHIVE = ROOT/"results"/"adjacent_native_long_attempts.json"
RECIPE = ROOT/"results"/"adjacent_native_long_recipe.json"
SCRATCH = ROOT/"scratch"/"adjacent_native_long"
PUBLIC_ASCII = SCRATCH/"public_input.txt"
STARTED = SCRATCH/"started_once.json"
NATIVE_STDOUT = SCRATCH/"native_stdout.txt"


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def json_bytes(value):
    return (json.dumps(value, indent=2)+"\n").encode("utf-8")


def same_or_new(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    if path.exists():
        assert path.read_bytes() == data, f"Frozen file differs: {path}"
    else:
        with path.open("xb") as handle:
            handle.write(data)


def verified_bindings(require_executable):
    prior = json.loads(native.ARCHIVE.read_text(encoding="utf-8"))
    bindings = {"native_source_sha256": sha(native.SOURCE),
                "native_wrapper_sha256": sha(Path(native.__file__)),
                "python_baseline_sha256": sha(Path(base.__file__)),
                "original_verified_native_archive_sha256": sha(native.ARCHIVE),
                "verified_executable_sha256": prior["compiler"]["executable_sha256"],
                "native_source_path": str(native.SOURCE.relative_to(ROOT)).replace("\\", "/"),
                "native_wrapper_path": str(Path(native.__file__).relative_to(ROOT)).replace("\\", "/"),
                "verified_executable_path": str(native.EXECUTABLE.relative_to(ROOT)).replace("\\", "/")}
    assert bindings["native_source_sha256"] == prior["source_sha256"]
    assert bindings["native_wrapper_sha256"] == prior["wrapper_sha256"]
    assert bindings["python_baseline_sha256"] == prior["baseline_source_sha256"]
    if require_executable:
        assert sha(native.EXECUTABLE) == bindings["verified_executable_sha256"]
    return bindings


def public_case():
    plant = registry.load_case("plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
    cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
    assert list(cipher) == ["east1", "west1", "east2", "west2", "east3", "west3", "east4", "west4"]
    assert withheld == ["east5"]
    instance = native.public_instance(cipher, specs, 83, base.FROZEN_ASCII,
                                      normalize=True, node_limit=NODE_LIMIT, solution_limit=1)
    assert set(instance) == {"size", "allowed_ranks", "ciphertext", "windows",
                             "normalize_common_first", "node_limit", "solution_limit"}
    assert instance["allowed_ranks"] == [0]+list(range(33, 59))
    assert sum(map(len, cipher.values())) == 914
    assert sum(s["length"] for s in specs) == 122
    nodes, _ = registry.make_trie(cipher)
    assert len(nodes)-1 == 825
    assert len({c for seq in cipher.values() for c in seq}) == 83
    assert {seq[0] for seq in cipher.values()} == {69}
    return instance, plant, withheld


def frozen_recipe(require_executable=False):
    instance, _, _ = public_case()
    raw = native.ascii_input(instance)
    assert raw.isascii() and b"\r" not in raw
    assert raw.startswith(b"N 83\nQ 27 0 33 ")
    assert b"\nH 1\nL 100000000 1\nM 8\n" in raw
    assert b"east5" not in raw
    return {"long_wrapper_sha256": sha(Path(__file__)),
            "bindings": verified_bindings(require_executable),
            "case": "Frozen seed8305102 prefix-matched original first8, full streams",
            "public_inference_input": instance,
            "ascii_input": raw.decode("ascii"),
            "ascii_input_sha256": hashlib.sha256(raw).hexdigest(),
            "public_dimensions": {"size": 83, "events": 914, "trie_edges": 825,
                                  "conditional_paired_columns": 122, "observed_labels": 83},
            "node_cap": NODE_LIMIT, "complete_candidate_cap": 1,
            "native_input_allowlist": ["size", "allowed_ranks", "ciphertext", "windows",
                                       "normalize_common_first", "node_limit", "solution_limit"],
            "inference_scope": "Original unchanged native baseline and traversal; no key, ranks, source clips, or ninth in native input",
            "head_scope": "Common first ciphertext anchor; physical first selector remains any value in frozen Q",
            "candidate_validation_order": "Every original first8/Q/window/literal-encode head, then true cycle and wholly withheld ninth tail",
            "execution_contract": "One100m-node attempt or first complete candidate; persistent started/output guards; no retry/adaptation/pilot",
            "compilation_or_installation": False,
            "python_key_search": False, "baseline_rerun": False,
            "native_engine_or_wrapper_changed": False, "eye_attempted": False,
            "measurement_scope": "Nonisolated optional telemetry while other work may run; no isolated speed ratio"}


def prepare():
    recipe = frozen_recipe(require_executable=True)
    assert not ARCHIVE.exists() and not STARTED.exists() and not NATIVE_STDOUT.exists()
    same_or_new(RECIPE, json_bytes(recipe))
    same_or_new(PUBLIC_ASCII, recipe["ascii_input"].encode("ascii"))
    print(json.dumps({"recipe": str(RECIPE), "recipe_sha256": sha(RECIPE),
                      "public_ascii": str(PUBLIC_ASCII),
                      "ascii_input_sha256": recipe["ascii_input_sha256"],
                      "node_cap": NODE_LIMIT, "execution_not_started": True}), flush=True)


def public_validation(run, instance):
    """This function cannot access a plant key, plaintext, or ninth stream."""
    assert run["training_trie_edges"] == 825
    assert run["normalized_common_first_card"] == 69
    assert run["statistics"]["search_nodes"] <= NODE_LIMIT
    assert len(run["solutions"]) <= 1
    event_checks = native.validate_keys(run, instance)
    rows = []
    for solution in run["solutions"]:
        cycle = solution["initial_token_order"]
        assert sorted(cycle) == list(range(83)) and cycle[0] == 69
        assert solution["unobserved_cards_at_completion"] == []
        # All83 labels occur in public training. No unobserved identity
        # completion or private choice is needed for this candidate.
        keys = []
        for first in instance["allowed_ranks"]:
            head = (-first) % 83
            key = cycle[head:]+cycle[:head]
            plain = {name: registry.decode(seq, key) for name, seq in instance["ciphertext"].items()}
            assert all(seq[0] == first for seq in plain.values())
            assert registry.satisfies(plain, instance["windows"], None, instance["allowed_ranks"])
            assert all(registry.encode(plain[name], key) == seq for name, seq in instance["ciphertext"].items())
            keys.append(key)
        rows.append({"candidate_cycle": cycle, "compatible_first_selectors": instance["allowed_ranks"],
                     "compatible_physical_keys": keys, "all27_public_heads_training_valid": True,
                     "all83_card_identities_observed_in_training": True,
                     "training_prior_equalities_and_literal_encoding_pass": True,
                     "first_candidate_global_uniqueness_not_established": True})
    return {"candidate_public_validations": rows, "literal_training_event_replays": event_checks,
            "private_or_ninth_access": False}


def private_after_public(public, plant, withheld):
    rows = []
    for candidate in public["candidate_public_validations"]:
        assert candidate["training_prior_equalities_and_literal_encoding_pass"]
        cycle, keys = candidate["candidate_cycle"], candidate["compatible_physical_keys"]
        rows.append({"true_initial_cycle_recovered": registry.canonical_cycle(cycle) == registry.canonical_cycle(plant["initial_order"]),
                     "true_physical_head_among_public_alternatives": plant["initial_order"] in keys,
                     "first_head_remains_ambiguous": True,
                     "wholly_withheld": [{"name": name, "events": len(plant["ciphertext"][name]),
                       "all_public_heads_predict_tail_correctly": all(registry.decode(plant["ciphertext"][name], key)[1:] == plant["plaintext_positions"][name][1:] for key in keys),
                       "at_least_one_public_head_predicts_full_sequence_correctly": any(registry.decode(plant["ciphertext"][name], key) == plant["plaintext_positions"][name] for key in keys)} for name in withheld]})
    return rows


def run_once():
    # Both guards survive a process failure: no automatic retry can silently
    # turn this pre-frozen one-shot attempt into a budget search.
    assert not ARCHIVE.exists() and not STARTED.exists() and not NATIVE_STDOUT.exists()
    recipe = frozen_recipe(require_executable=True)
    assert RECIPE.read_bytes() == json_bytes(recipe)
    assert PUBLIC_ASCII.read_bytes() == recipe["ascii_input"].encode("ascii")
    SCRATCH.mkdir(parents=True, exist_ok=True)
    with STARTED.open("xb") as handle:
        handle.write(json_bytes({"recipe_sha256": sha(RECIPE), "node_limit": NODE_LIMIT,
                                 "complete_candidate_limit": 1, "attempt_started_once": True}))
    print(json.dumps({"attempt_started": True, "node_cap": NODE_LIMIT,
                      "recipe_sha256": sha(RECIPE),
                      "verified_executable_sha256": recipe["bindings"]["verified_executable_sha256"]}), flush=True)
    instance, plant, withheld = public_case()
    try:
        record = native.native_run(instance)
    except subprocess.CalledProcessError as error:
        failure = {"recipe": recipe, "recipe_sha256": sha(RECIPE),
                   "native_process_failed": True, "returncode": error.returncode,
                   "stdout": (error.stdout or b"").decode("ascii", errors="replace"),
                   "stderr": (error.stderr or b"").decode("ascii", errors="replace"),
                   "attempt_count": 1, "no_retry": True, "eye_attempted": False}
        with ARCHIVE.open("xb") as handle:
            handle.write(json_bytes(failure))
        raise
    raw = record["native_stdout"].encode("ascii")
    with NATIVE_STDOUT.open("xb") as handle:
        handle.write(raw)
    run = record["native_inference"]
    public = public_validation(run, instance)
    private = private_after_public(public, plant, withheld)
    if run["status"] == "unknown":
        assert not run["solutions"] and not run["search_exhausted"]
        assert run["stop_reason"] == "node_limit" and run["statistics"]["search_nodes"] == NODE_LIMIT
    elif run["status"] == "sat":
        assert len(run["solutions"]) == 1 and run["stop_reason"] == "solution_limit"
    else:
        assert run["status"] == "unsat" and run["search_exhausted"]
    archived = {"recipe": recipe, "recipe_sha256": sha(RECIPE),
                "native_record": record,
                "public_training_validation": public,
                "truth_and_ninth_validation_after_public": private,
                "attempt_count": 1, "native_process_failed": False,
                "original_native_stdout_sha256": sha(NATIVE_STDOUT),
                "compilation_or_installation": False, "python_key_search": False,
                "baseline_rerun": False, "budget_adapted_or_extended": False,
                "engine_or_wrapper_changed": False, "eye_attempted": False,
                "timing_scope": "Optional nonisolated native telemetry; no isolated speed-ratio comparison",
                "scope": "A limit is unknown; first candidate capacity alone is not unique key or Eye plaintext"}
    with ARCHIVE.open("xb") as handle:
        handle.write(json_bytes(archived))
    print(json.dumps({"status": run["status"], "statistics": run["statistics"],
                      "optional_seconds": record["native_elapsed_seconds"],
                      "candidate_cycles": len(run["solutions"]), "archive": str(ARCHIVE)}), flush=True)


def replay():
    recipe = frozen_recipe(require_executable=False)
    assert RECIPE.read_bytes() == json_bytes(recipe)
    archived = json.loads(ARCHIVE.read_text(encoding="utf-8"))
    assert archived["recipe"] == recipe and archived["recipe_sha256"] == sha(RECIPE)
    assert archived["attempt_count"] == 1 and not archived["eye_attempted"]
    if archived["native_process_failed"]:
        assert archived["no_retry"] and archived["returncode"] != 0
        return {"failed_archived_attempts": 1, "search_not_reexecuted": True,
                "current_executable_required": False, "compiler_required": False}
    assert not any(archived[key] for key in ("compilation_or_installation", "python_key_search",
                   "baseline_rerun", "budget_adapted_or_extended", "engine_or_wrapper_changed"))
    record = archived["native_record"]
    instance, plant, withheld = public_case()
    assert record["inference_input"] == instance
    raw = record["native_stdout"].encode("ascii")
    assert hashlib.sha256(raw).hexdigest() == record["native_stdout_sha256"] == archived["original_native_stdout_sha256"]
    assert record["ascii_input_sha256"] == recipe["ascii_input_sha256"]
    run = native.parse_output(raw)
    assert run == record["native_inference"]
    public = public_validation(run, instance)
    assert public == archived["public_training_validation"]
    assert private_after_public(public, plant, withheld) == archived["truth_and_ninth_validation_after_public"]
    if run["status"] == "unknown":
        assert not run["solutions"] and not run["search_exhausted"]
        assert run["stop_reason"] == "node_limit" and run["statistics"]["search_nodes"] == NODE_LIMIT
    elif run["status"] == "sat":
        assert len(run["solutions"]) == 1 and run["stop_reason"] == "solution_limit"
    else:
        assert run["status"] == "unsat" and run["search_exhausted"]
    return {"archived_attempts": 1, "status": run["status"],
            "public_candidate_cycles_replayed": len(run["solutions"]),
            "search_not_reexecuted": True, "current_executable_required": False,
            "compiler_or_solver_required": False, "recipe_and_source_bindings_match": True,
            "eye_attempted": False}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("prepare", "run", "replay"), default="replay")
    args = parser.parse_args()
    if args.mode == "prepare":
        prepare()
    elif args.mode == "run":
        run_once()
    else:
        print(json.dumps(replay()))


if __name__ == "__main__":
    main()
