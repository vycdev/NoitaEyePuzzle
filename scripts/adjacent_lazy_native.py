"""Optional C++ fixed-Q baseline calibration; stdlib archive replay by default.

The native process receives only a minimal ASCII public instance. Compilation
and timing are explicit modes; archived SAT keys are checked by literal Python
deck replay without a compiler. No Eye search is available.
"""
from __future__ import annotations

from itertools import permutations
from pathlib import Path
import argparse
import hashlib
import json
import random
import subprocess
import time

import adjacent_lazy_decoder as base
import adjacent_nogood_search as fixtures
import adjacent_rotation_bv as registry

ROOT = Path(__file__).resolve().parents[1]
SOURCE = Path(__file__).with_suffix(".cpp")
BUILD = ROOT / "scratch" / "adjacent_cpp_probe"
EXECUTABLE = BUILD / "adjacent_lazy_native.exe"
COMPILER = Path("C:/Program Files/LLVM/bin/clang++.exe")
ARCHIVE = ROOT / "results" / "adjacent_lazy_native_attempts.json"
STATS = tuple(base.LazySearch({"a": [0]}, [], 2).stats)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def public_instance(cipher, specs, n, allowed, normalize=False, node_limit=100000,
                    solution_limit=1):
    """Explicit allowlist: no fixture key, plaintext, seed, or truth metadata."""
    return {"size": n, "allowed_ranks": sorted(set(allowed)),
            "ciphertext": {name: list(seq) for name, seq in cipher.items()},
            "windows": [{"reference": list(s["reference"]), "other": list(s["other"]),
                         "length": s["length"]} for s in specs],
            "normalize_common_first": normalize, "node_limit": node_limit,
            "solution_limit": solution_limit}


def ascii_input(instance):
    assert set(instance) == {"size", "allowed_ranks", "ciphertext", "windows",
                             "normalize_common_first", "node_limit", "solution_limit"}
    names = list(instance["ciphertext"])
    indices = {name: i for i, name in enumerate(names)}
    assert all(name.isascii() and not any(c.isspace() for c in name) for name in names)
    n, allowed = instance["size"], instance["allowed_ranks"]
    assert 2 <= n <= 83 and allowed == sorted(set(allowed))
    assert all(0 <= p < n for p in allowed)
    lines = [f"N {n}", "Q " + " ".join(map(str, [len(allowed)] + allowed)),
             f"H {int(instance['normalize_common_first'])}",
             f"L {instance['node_limit']} {instance['solution_limit'] if instance['solution_limit'] is not None else -1}",
             f"M {len(names)}"]
    for name, seq in instance["ciphertext"].items():
        assert all(0 <= c < n for c in seq)
        lines.append(name + " " + " ".join(map(str, [len(seq)] + seq)))
    lines.append(f"W {len(instance['windows'])}")
    for spec in instance["windows"]:
        (a, ai), (b, bi) = spec["reference"], spec["other"]
        lines.append(" ".join(map(str, [indices[a], ai, indices[b], bi, spec["length"]])))
    lines.append("END")
    return ("\n".join(lines) + "\n").encode("ascii")


def parse_output(raw):
    run = {"statistics": {}, "solutions": []}
    lines = raw.decode("ascii").splitlines()
    assert lines[-1] == "END"
    for line in lines[:-1]:
        words = line.split()
        if words[0] == "STATUS":
            assert len(words) == 4 and words[1] in ("sat", "unsat", "unknown")
            run.update(status=words[1], search_exhausted=bool(int(words[2])),
                       stop_reason=None if words[3] == "none" else words[3])
        elif words[0] == "META":
            assert len(words) == 5
            run.update(training_trie_edges=int(words[1]), rank_classes=int(words[2]),
                       two_gap_relations=int(words[3]),
                       normalized_common_first_card=None if words[4] == "-1" else int(words[4]))
        elif words[0] == "STAT":
            assert len(words) == 3 and words[1] in STATS and words[1] not in run["statistics"]
            run["statistics"][words[1]] = int(words[2])
        elif words[0] == "KEY":
            values = list(map(int, words[2:]))
            assert int(words[1]) == len(values)
            run["solutions"].append({"initial_token_order": values})
        elif words[0] in ("USED", "UNOBS"):
            values = list(map(int, words[2:]))
            assert int(words[1]) == len(values)
            solution = run["solutions"][-1]
            if words[0] == "USED":
                solution["used_training_ranks"] = values
            else:
                solution["unobserved_cards_at_completion"] = values
                solution["completion_fixed_by_bijection"] = len(values) <= 1
        else:
            raise AssertionError(f"Unexpected output tag: {words[0]}")
    assert set(run["statistics"]) == set(STATS)
    assert all(set(s) == {"initial_token_order", "used_training_ranks", "unobserved_cards_at_completion",
                          "completion_fixed_by_bijection"} for s in run["solutions"])
    return run


def compile_native():
    BUILD.mkdir(parents=True, exist_ok=True)
    command = [str(COMPILER), "-std=c++17", "-O2", str(SOURCE), "-o", str(EXECUTABLE)]
    started = time.perf_counter()
    process = subprocess.run(command, capture_output=True, text=True, check=True)
    version = subprocess.run([str(COMPILER), "--version"], capture_output=True, text=True, check=True).stdout
    return {"command": command, "compiler_version": version.splitlines()[0],
            "executable_sha256": sha(EXECUTABLE.read_bytes()),
            "compile_elapsed_seconds": time.perf_counter()-started,
            "compiler_stdout": process.stdout, "compiler_stderr": process.stderr}


def native_run(instance):
    public = ascii_input(instance)
    started = time.perf_counter()
    process = subprocess.run([str(EXECUTABLE)], input=public, capture_output=True, check=True)
    elapsed = time.perf_counter()-started
    assert not process.stderr
    return {"inference_input": instance, "ascii_input_sha256": sha(public),
            "native_stdout": process.stdout.decode("ascii"), "native_stdout_sha256": sha(process.stdout),
            "native_inference": parse_output(process.stdout), "native_elapsed_seconds": elapsed}


def python_run(instance):
    started = time.perf_counter()
    run = base.LazySearch(instance["ciphertext"], instance["windows"], instance["size"],
                          allowed=instance["allowed_ranks"],
                          normalize_common_first=instance["normalize_common_first"],
                          node_limit=instance["node_limit"], solution_limit=instance["solution_limit"]).run()
    return run, time.perf_counter()-started


def compare(record, python):
    native = record["native_inference"]
    for field in native:
        assert native[field] == python[field], (field, native[field], python[field])
    record["every_counter_and_solution_matches_python"] = True
    record["python_comparison"] = {field: python[field] for field in native}


def literal_survivors(instance):
    n, allowed = instance["size"], instance["allowed_ranks"]
    cipher, specs = instance["ciphertext"], instance["windows"]
    return [list(key) for key in permutations(range(n)) if registry.satisfies(
        {name: registry.decode(seq, key) for name, seq in cipher.items()}, specs, None, allowed)]


def expand_keys(run, instance):
    out = []
    for solution in run["solutions"]:
        cycle = solution["initial_token_order"]
        assert sorted(cycle) == list(range(instance["size"]))
        if not instance["normalize_common_first"]:
            out.append(cycle)
        else:
            assert cycle[0] == run["normalized_common_first_card"]
            for p in instance["allowed_ranks"]:
                head = (-p) % len(cycle)
                out.append(cycle[head:]+cycle[:head])
    return out


def validate_keys(run, instance):
    cipher, specs = instance["ciphertext"], instance["windows"]
    n, allowed = instance["size"], instance["allowed_ranks"]
    checked = 0
    for solution in run["solutions"]:
        cycle = solution["initial_token_order"]
        heads = [(-p) % n for p in allowed] if instance["normalize_common_first"] else [0]
        for h in heads:
            key = cycle[h:]+cycle[:h]
            plain = {name: registry.decode(seq, key) for name, seq in cipher.items()}
            assert registry.satisfies(plain, specs, None, allowed)
            assert all(registry.encode(plain[name], key) == seq for name, seq in cipher.items())
            used = sorted({p for seq in plain.values() for p in (seq[1:] if instance["normalize_common_first"] else seq)})
            assert used == solution["used_training_ranks"]
            checked += sum(map(len, cipher.values()))
    return checked


def tiny_instances():
    rng = random.Random(8306501)
    rows = []
    for n in (3, 4, 5, 6):
        for serial in range(8):
            # Includes priors omitting0, first rank1, and ordinary/free heads.
            allowed = tuple(q for q in range(n) if q != (0 if serial % 3 == 0 else 1))
            later = [q for q in allowed if q != 1]
            key = list(range(n)); rng.shuffle(key)
            normalize = bool(serial % 2)
            first = 1 if 1 in allowed and serial % 2 else rng.choice(allowed)
            plain = {name: [first if normalize else rng.choice(allowed)] +
                     [rng.choice(later) for _ in range(9)] for name in ("a", "b", "c")}
            plain["b"][5:7] = plain["a"][3:5]
            cipher = {name: registry.encode(seq, key) for name, seq in plain.items()}
            specs = [{"reference": ["a", 3], "other": ["b", 5], "length": 2}]
            rows.append(public_instance(cipher, specs, n, allowed, normalize, 100000, None))
    # Limits, terminal completions, empty prior, and first-rank1 boundary.
    rows += [public_instance({"a": [2]}, [], 4, [0, 1, 2, 3], False, 0, None),
             public_instance({"a": [2]}, [], 4, [], False, 100000, None),
             public_instance({"a": [2]}, [], 4, [1], True, 100000, None),
             public_instance({"a": [2]}, [], 4, [0, 2], False, 5, None),
             public_instance({"a": [2, 2]}, [], 4, [0, 1, 2], False, 100000, None)]
    return rows


def controls():
    records = []
    for instance in tiny_instances():
        record = native_run(instance)
        python, elapsed = python_run(instance)
        compare(record, python)
        if record["native_inference"]["search_exhausted"]:
            assert sorted(expand_keys(record["native_inference"], instance)) == sorted(literal_survivors(instance))
            record["complete_literal_permutation_sets_match"] = True
        record["literal_training_event_replays"] = validate_keys(record["native_inference"], instance)
        record["python_elapsed_seconds"] = elapsed
        records.append(record)
    return records


def plant_record(case):
    if case == "small":
        plant = fixtures.frozen_small()
        allowed, normalize, limit = fixtures.N11_FROZEN_Q, False, None
    else:
        plant = registry.load_case("plant", codebook_prior="ascii32-upper-space", match_prefixes=True)
        allowed, normalize, limit = base.FROZEN_ASCII, True, 1
    cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
    instance = public_instance(cipher, specs, plant["size"], allowed, normalize, 100000, limit)
    # Isolated sequential measurements: Python finishes before native starts.
    python, elapsed = python_run(instance)
    record = native_run(instance)
    record.update(case=case, fixture_seed=plant["seed"], python_elapsed_seconds=elapsed,
                  measurement_order="isolated Python then native, sequential in one process",
                  node_cap=100000, no_eye_attempt=True, no_larger_budget=True)
    compare(record, python)
    # These truth fields are read after inference and absent from native ASCII.
    run = dict(python)
    record["post_inference_plant_validation"] = base.evaluate_plant(run, plant, cipher, specs, withheld)
    record["heldout_scope"] = base.heldout_scope(plant, cipher, withheld)
    record["literal_training_event_replays"] = validate_keys(record["native_inference"], instance)
    return record


def replay_archive(path):
    archive = json.loads(path.read_text(encoding="utf-8"))
    assert archive["eye_attempted"] is False and archive["maximum_N83_node_cap"] == 100000
    assert archive["source_sha256"] == sha(SOURCE.read_bytes())
    assert archive["wrapper_sha256"] == sha(Path(__file__).read_bytes())
    counts = {"public_ascii_inputs_checked": 0, "tiny_complete_literal_key_sets_checked": 0,
              "literal_training_event_replays": 0, "saved_N11_heldout_event_replays": 0,
              "unknown_N83_attempts_without_candidates": 0}
    for record in archive["controls"] + archive["attempts"]:
        instance = record["inference_input"]
        assert sha(ascii_input(instance)) == record["ascii_input_sha256"]
        raw = record["native_stdout"].encode("ascii")
        assert sha(raw) == record["native_stdout_sha256"]
        run = parse_output(raw)
        assert run == record["native_inference"] == record["python_comparison"]
        assert record["every_counter_and_solution_matches_python"]
        counts["public_ascii_inputs_checked"] += 1
        counts["literal_training_event_replays"] += validate_keys(run, instance)
        if record in archive["controls"] and run["search_exhausted"]:
            assert sorted(expand_keys(run, instance)) == sorted(literal_survivors(instance))
            counts["tiny_complete_literal_key_sets_checked"] += 1
        if record.get("case") == "small":
            plant = fixtures.frozen_small()
            cipher, specs, withheld = registry.select_training(plant["ciphertext"], plant["specs"])
            assert instance == public_instance(cipher, specs, 11, fixtures.N11_FROZEN_Q, False, 100000, None)
            full = dict(run, declared_allowed_ranks=instance["allowed_ranks"], support_bound=None)
            assert base.evaluate_plant(full, plant, cipher, specs, withheld) == record["post_inference_plant_validation"]
            counts["saved_N11_heldout_event_replays"] += sum(len(plant["ciphertext"][name]) for name in withheld)*len(run["solutions"])
        elif record.get("case") == "plant":
            assert run["status"] == "unknown" and not run["solutions"] and not run["search_exhausted"]
            assert instance["node_limit"] == run["statistics"]["search_nodes"] == 100000
            counts["unknown_N83_attempts_without_candidates"] += 1
    return dict(counts, compiler_required=False, archived_search_not_reexecuted=True,
                current_source_hashes_match=True, no_eye_attempt=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("replay", "compile", "controls", "benchmark"), default="replay")
    parser.add_argument("--replay-result", type=Path, default=ARCHIVE)
    parser.add_argument("--output", type=Path, default=ARCHIVE)
    args = parser.parse_args()
    if args.mode == "replay":
        print(json.dumps(replay_archive(args.replay_result)))
        return
    compilation = compile_native()
    if args.mode == "compile":
        print(json.dumps(compilation)); return
    rows = controls()
    attempts = [plant_record("small"), plant_record("plant")] if args.mode == "benchmark" else []
    result = {"operation": "emit selected, rotate selected to top, swap top/successor",
              "model": "Exact fixed-Q Python baseline port; no learned clauses or latent lookahead",
              "source_sha256": sha(SOURCE.read_bytes()), "wrapper_sha256": sha(Path(__file__).read_bytes()),
              "baseline_source_sha256": sha(Path(base.__file__).read_bytes()),
              "compiler": compilation, "controls": rows, "attempts": attempts,
              "eye_attempted": False, "maximum_N83_node_cap": 100000,
              "telemetry_scope": "Optional isolated sequential wall measurements, not deterministic pipeline output",
              "input_scope": "Native receives only N/Q/training ciphertext/window pairs/limits/head policy, via ASCII",
              "search_scope": "Limits are unknown; coordinate/key capacity alone does not solve Eye"}
    base.save_json(args.output, result)
    print(json.dumps({"controls": len(rows), "output": str(args.output),
                      "attempts": [{"case": r["case"], "status": r["native_inference"]["status"],
                                    "all_counters_match": r["every_counter_and_solution_matches_python"],
                                    "python_seconds": r["python_elapsed_seconds"],
                                    "native_seconds": r["native_elapsed_seconds"]} for r in attempts]}))


if __name__ == "__main__":
    main()
