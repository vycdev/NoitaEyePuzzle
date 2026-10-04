"""Calibrated language scoring for cumulative cube-orientation streams.

This driver has calibration and actual modes. Actual mode freezes a complete
STARTED record before it reads or hashes the pinned first-eight projection.
Language scores are exploratory; they are not plaintext identification.
"""
import argparse
from collections import Counter, deque
import hashlib
import itertools
import json
import math
from pathlib import Path
import random
import subprocess
import sys

import homophonic_language_search as base
import latin_homophonic_search as latin
import prefix_language_search as prefix


LENGTHS = (98, 102, 117, 101, 136, 123, 118, 119)
FIT_BODIES, HOLDOUT_BODIES = 6, 2
ALPHABET_STATE_COUNT = 24
RESTARTS, PROPOSALS = 12, 200000
TEMPERATURE_START, TEMPERATURE_END, SWAP_PROBABILITY = 20.0, 0.05, 0.2
NATIVE_TIMEOUT_SECONDS = 60
CALIBRATION_BASE_SEED = 860500
CALIBRATION_LANGUAGE_SEED_STEP = 1000
CALIBRATION_PLANT_REPLICATES = 3
ACTUAL_BASE_SEED = 1860500
ACTUAL_LANGUAGE_SEED_STEP = 10000
ACTUAL_REPRESENTATIVE_SEED_STEP = 100
OPTIMIZER_SEED_OFFSET = 2000000
SHUFFLE_SEED_OFFSET = 1000000
INPUT_RELATIVE_PATH = "results/breadth_first_eight_v1.json"
INPUT_SHA256 = "f4a6ab935b5b2265ff66f834e94deba57128d28c5719e953d5bd51a333a077b3"
EXPECTED_LATIN_XML_SHA256 = latin.EXPECTED_XML_SHA
EXPECTED_NATIVE_SOURCE_SHA256 = latin.EXPECTED_NATIVE_SOURCE_SHA

IDENTITY = (1, 0, 0, 0, 1, 0, 0, 0, 1)
RX_PLUS = (1, 0, 0, 0, 0, -1, 0, 1, 0)
RX_MINUS = (1, 0, 0, 0, 0, 1, 0, -1, 0)
RY_PLUS = (0, 0, 1, 0, 1, 0, -1, 0, 0)
RY_MINUS = (0, 0, -1, 0, 1, 0, 1, 0, 0)
COMMANDS = (IDENTITY, RX_PLUS, RX_MINUS, RY_PLUS, RY_MINUS)
COMMAND_INDEX = {m: i for i, m in enumerate(COMMANDS)}


def matrix_multiply(a, b):
    return tuple(sum(a[3*r+k] * b[3*k+c] for k in range(3))
                 for r in range(3) for c in range(3))


def matrix_transpose(a):
    return tuple(a[3*c+r] for r in range(3) for c in range(3))


def determinant(a):
    return (a[0]*(a[4]*a[8]-a[5]*a[7]) - a[1]*(a[3]*a[8]-a[5]*a[6])
            + a[2]*(a[3]*a[7]-a[4]*a[6]))


def cube_rotation_group():
    group = set()
    for permutation in itertools.permutations(range(3)):
        for signs in itertools.product((-1, 1), repeat=3):
            rows = [[0, 0, 0] for _ in range(3)]
            for row, col in enumerate(permutation):
                rows[row][col] = signs[row]
            rotation = tuple(value for row in rows for value in row)
            if determinant(rotation) == 1:
                group.add(rotation)
    return tuple(sorted(group))


ROTATIONS = cube_rotation_group()
STATE_INDEX = {rotation: index for index, rotation in enumerate(ROTATIONS)}


def conjugate(q, g):
    return matrix_multiply(matrix_multiply(q, g), matrix_transpose(q))


def command_normalizer():
    menu = set(COMMANDS)
    return tuple(q for q in ROTATIONS if {conjugate(q, g) for g in menu} == menu)


NORMALIZER = command_normalizer()


def assignment_representatives():
    assignments = tuple(itertools.permutations(range(len(COMMANDS))))
    unseen = set(assignments)
    representatives = []
    orbit_sizes = []
    while unseen:
        seed = min(unseen)
        orbit = {tuple(COMMAND_INDEX[conjugate(q, COMMANDS[command_index])]
                       for command_index in seed) for q in NORMALIZER}
        if not orbit <= unseen:
            raise RuntimeError("cube conjugation did not partition command assignments")
        unseen -= orbit
        orbit_sizes.append(len(orbit))
        representatives.append(min(orbit))
    representatives.sort()
    if len(assignments) != 120 or len(NORMALIZER) != 8 or len(representatives) != 15 or set(orbit_sizes) != {8}:
        raise RuntimeError("unexpected cumulative-cube assignment quotient")
    return tuple(representatives), tuple(sorted(orbit_sizes))


REPRESENTATIVES, ORBIT_SIZES = assignment_representatives()


def digits_from_labels(labels):
    digits = []
    for value in labels:
        if type(value) is not int or not 0 <= value < 83:
            raise ValueError("canonical trigram labels must be integers 0..82")
        digits.extend((value // 25, (value // 5) % 5, value % 5))
    return digits


def orientations_for_body(labels, assignment, direction):
    digits = digits_from_labels(labels)
    if direction == "reverse_full_digit_stream":
        digits.reverse()
    elif direction != "forward":
        raise ValueError("unsupported direction")
    orientation, output = IDENTITY, []
    for i, digit in enumerate(digits, 1):
        command = COMMANDS[assignment[digit]]
        orientation = matrix_multiply(orientation, command)
        if i % 3 == 0:
            output.append(STATE_INDEX[orientation])
    return output


def equality_signature(values):
    assigned, signature, next_id = {}, [], 0
    for value in values:
        if value not in assigned:
            assigned[value] = next_id
            next_id += 1
        signature.append(assigned[value])
    return signature


def synthetic_controls():
    if len(ROTATIONS) != 24 or IDENTITY not in ROTATIONS:
        raise RuntimeError("cube rotation group order control failed")
    for a in ROTATIONS:
        if matrix_multiply(a, matrix_transpose(a)) != IDENTITY:
            raise RuntimeError("rotation inverse control failed")
        for b in ROTATIONS:
            if matrix_multiply(a, b) not in STATE_INDEX:
                raise RuntimeError("rotation closure control failed")
    generated, queue = {IDENTITY}, deque([IDENTITY])
    while queue:
        state = queue.popleft()
        for generator in (RX_PLUS, RY_PLUS):
            candidate = matrix_multiply(state, generator)
            if candidate not in generated:
                generated.add(candidate)
                queue.append(candidate)
    center = {q for q in ROTATIONS if all(conjugate(q, g) == g for g in ROTATIONS)}
    if generated != set(ROTATIONS) or center != {IDENTITY}:
        raise RuntimeError("generator/center control failed")
    if matrix_multiply(RX_PLUS, RY_PLUS) == matrix_multiply(RY_PLUS, RX_PLUS):
        raise RuntimeError("noncommutativity control failed")

    # The complete assignment quotient is checked at module initialization.
    rng = random.Random(20261006)
    synthetic_bodies = [[rng.randrange(83) for _ in range(13)] for _ in range(4)]
    trace_checks = equality_checks = reversal_checks = inverse_checks = 0
    for assignment in REPRESENTATIVES:
        for body in synthetic_bodies:
            digits = digits_from_labels(body)
            forward_states = orientations_for_body(body, assignment, "forward")
            reverse_states = orientations_for_body(body, assignment, "reverse_full_digit_stream")
            if len(forward_states) != len(body) or len(reverse_states) != len(body):
                raise RuntimeError("synthetic trigram emission length control failed")
            reversed_digits = list(reversed(digits))
            reversed_groups = [reversed_digits[i:i+3] for i in range(0, len(reversed_digits), 3)]
            if [d for group in reversed_groups for d in group] != reversed_digits:
                raise RuntimeError("full physical-digit reversal roundtrip failed")
            twice = list(reversed(reversed_digits))
            if twice != digits:
                raise RuntimeError("double full-stream reversal did not restore labels")
            token_only_digits = digits_from_labels(list(reversed(body)))
            if token_only_digits == reversed_digits:
                raise RuntimeError("synthetic control failed to distinguish token reversal from full digit reversal")
            reversal_checks += 2
            # Right-multiplication forward followed by reverse-order inverse
            # commands must return exactly to identity.
            commands = [COMMANDS[assignment[d]] for d in digits]
            inverse_word = [matrix_transpose(x) for x in reversed(commands)]
            state = IDENTITY
            for command in commands + inverse_word:
                state = matrix_multiply(state, command)
            if state != IDENTITY:
                raise RuntimeError("forward/inverse sequence roundtrip failed")
            inverse_checks += 1
            for q in NORMALIZER:
                conjugate_assignment = tuple(COMMAND_INDEX[conjugate(q, COMMANDS[k])]
                                             for k in assignment)
                transformed = orientations_for_body(body, conjugate_assignment, "forward")
                expected = [STATE_INDEX[conjugate(q, ROTATIONS[s])] for s in forward_states]
                if transformed != expected:
                    raise RuntimeError("whole-sequence conjugacy control failed")
                trace_checks += len(body)
            # Exercise the exact assignment-index argument shape used by the
            # actual menu builder for both fixed reading directions.
            actual_menu_states = {direction: orientations_for_body(body, assignment, direction)
                                  for direction in ("forward", "reverse_full_digit_stream")}
            if any(len(stream) != len(body) or any(not 0 <= x < 24 for x in stream)
                   for stream in actual_menu_states.values()):
                raise RuntimeError("actual-menu state transform control failed")
    for assignment in REPRESENTATIVES:
        pooled = []
        for body in synthetic_bodies:
            pooled.extend(orientations_for_body(body, assignment, "forward"))
        baseline = equality_signature(pooled)
        for q in NORMALIZER:
            conjugate_assignment = tuple(COMMAND_INDEX[conjugate(q, COMMANDS[k])]
                                         for k in assignment)
            mapped = []
            for body in synthetic_bodies:
                mapped.extend(orientations_for_body(body, conjugate_assignment, "forward"))
            if equality_signature(mapped) != baseline:
                raise RuntimeError("pooled cross-message equality changed under conjugation")
            equality_checks += len(pooled)
    return {"status": "PASS", "rotation_group_order": len(ROTATIONS),
            "generators_rxplus_ryplus_order": len(generated), "center_order": len(center),
            "command_assignments": 120, "normalizer_order": len(NORMALIZER),
            "conjugacy_classes": len(REPRESENTATIVES), "orbit_sizes": list(ORBIT_SIZES),
            "representative_command_index_tuples": [list(x) for x in REPRESENTATIVES],
            "synthetic_whole_trajectory_state_checks": trace_checks,
            "synthetic_pooled_equality_checks": equality_checks,
            "synthetic_reversal_roundtrips": reversal_checks,
            "synthetic_inverse_sequence_roundtrips": inverse_checks,
            "seed": 20261006}


def identity(path):
    path = Path(path).resolve()
    blob = path.read_bytes()
    return {"path": str(path), "sha256": hashlib.sha256(blob).hexdigest(), "size_bytes": len(blob)}


def exclusive_json(path, value):
    path = Path(path)
    with path.open("x", encoding="utf-8", newline="\n") as stream:
        json.dump(value, stream, ensure_ascii=False, indent=2)
        stream.write("\n")


def source_authorities(reference_xml, native_source, kernel):
    base_dir = Path(base.__file__).resolve().parent
    paths = [Path(__file__), Path(prefix.__file__), Path(base.__file__),
             base_dir / "homophonic_source_screen.py", Path(latin.__file__),
             Path(native_source), Path(kernel), Path(reference_xml)]
    ref_entries = []
    for row in base.REFERENCES:
        path = prefix.ROOT / row[2]
        ref = identity(path)
        if ref["sha256"] != row[3] or ref["size_bytes"] != row[4]:
            raise ValueError("English/Finnish fixed public reference identity mismatch")
        ref_entries.append(ref)
    identities = [identity(path) for path in paths] + ref_entries
    by_resolved_path = {item["path"]: item for item in identities}
    if len(by_resolved_path) != len(identities):
        raise ValueError("duplicate authority path")
    current = {item["path"]: item for item in identities}
    if current[str(Path(reference_xml).resolve())]["sha256"] != EXPECTED_LATIN_XML_SHA256:
        raise ValueError("Latin XML differs from latin_homophonic_search pinned hash")
    if current[str(Path(native_source).resolve())]["sha256"] != EXPECTED_NATIVE_SOURCE_SHA256:
        raise ValueError("native C++ source differs from calibrated source")
    return identities


def get_language_models(reference_xml):
    models = []
    for lang_index, reference in enumerate(base.REFERENCES):
        model = prefix.model(reference)
        plain = prefix.passages(model, LENGTHS)
        split = dict(model["split"])
        split["passages"] = []
        for part, lengths, partition in zip(model["plant_partitions"],
                                             (LENGTHS[:6], LENGTHS[6:]), ("fit", "holdout")):
            at = 0
            for length in lengths:
                if at + length > len(part):
                    raise ValueError(f"fixed {partition} passage length exceeds {model['language']} partition")
                split["passages"].append({"partition": partition, "offset_in_partition": at, "length": length})
                at += length
        models.append({"language": model["language"], "lang_index": lang_index,
                       "alphabet": model["alphabet"], "weights": model["weights"],
                       "plaintexts": plain, "reference": model["reference"],
                       "model_split": split})
    books = latin.read_books(reference_xml)
    weights, frequencies, quad_count = latin.make_model(books)
    plain, at = [], 0
    for length in LENGTHS[:6]:
        plain.append(books[7][at:at + length]); at += length
    at = 0
    for length in LENGTHS[6:]:
        plain.append(books[8][at:at + length]); at += length
    models.append({"language": "Latin", "lang_index": 2, "alphabet": latin.ALPHABET,
                   "weights": weights, "plaintexts": plain, "reference": {
                       "path": str(Path(reference_xml).resolve()),
                       "sha256": EXPECTED_LATIN_XML_SHA256},
                   "model_split": {"model_books": [1,2,3,4,5,6],
                                   "fit_book": 7, "fit_offset": 0,
                                   "holdout_book": 8, "holdout_offset": 0,
                                   "passages": ([{"partition": "fit", "offset_in_partition": sum(LENGTHS[:i]), "length": n}
                                                 for i, n in enumerate(LENGTHS[:6])] +
                                                [{"partition": "holdout", "offset_in_partition": sum(LENGTHS[6:6+i]), "length": n}
                                                 for i, n in enumerate(LENGTHS[6:])]),
                                   "distinct_observed_quads": quad_count}})
    for model in models:
        if [len(x) for x in model["plaintexts"]] != list(LENGTHS):
            raise ValueError(f"fixed eight passage lengths unavailable for {model['language']}")
        if len(model["weights"]) != len(model["alphabet"]) ** 4:
            raise ValueError("language tetragram table size mismatch")
    return models


def plant_states(plaintexts, alphabet, seed):
    counts = Counter("".join(plaintexts[:FIT_BODIES]))
    fit_chars = sorted(counts)
    held_chars = set("".join(plaintexts[FIT_BODIES:]))
    if len(fit_chars) > ALPHABET_STATE_COUNT or not held_chars <= set(fit_chars):
        raise ValueError("plant requires at most 24 fitting characters and no holdout-only character")
    sizes = {c: 1 for c in fit_chars}
    while sum(sizes.values()) < ALPHABET_STATE_COUNT:
        eligible = [c for c in fit_chars if sizes[c] < counts[c]]
        if not eligible:
            raise ValueError("cannot allocate all 24 states while keeping every state observed in fit")
        c = max(eligible, key=lambda char: (counts[char] / (sizes[char] + 1), -ord(char)))
        sizes[c] += 1
    rng = random.Random(seed)
    labels = list(range(ALPHABET_STATE_COUNT))
    rng.shuffle(labels)
    key = [None] * ALPHABET_STATE_COUNT
    pools, at = {}, 0
    for c in fit_chars:
        pools[c] = labels[at:at + sizes[c]]
        at += sizes[c]
        for state in pools[c]:
            key[state] = alphabet.index(c)
    if at != ALPHABET_STATE_COUNT or any(x is None for x in key):
        raise ValueError("balanced 24-state plant did not use every state")
    used, bodies = Counter(), []
    for text in plaintexts:
        body = []
        for char in text:
            least = min(used[state] for state in pools[char])
            state = rng.choice([x for x in pools[char] if used[x] == least])
            body.append(state)
            used[state] += 1
        bodies.append(body)
    fit_seen = {x for body in bodies[:FIT_BODIES] for x in body}
    if fit_seen != set(range(ALPHABET_STATE_COUNT)):
        raise ValueError("plant failed to expose all 24 states in fitting bodies")
    decoded = ["".join(alphabet[key[state]] for state in body) for body in bodies]
    if decoded != plaintexts:
        raise ValueError("planted state map does not recover all full source bodies")
    return bodies, key, sizes


def state_count_shuffle(bodies, seed):
    rng, output = random.Random(seed), []
    for body in bodies:
        shuffled = list(body)
        rng.shuffle(shuffled)
        if Counter(shuffled) != Counter(body):
            raise ValueError("state-count shuffle changed body counts")
        output.append(shuffled)
    return output


def search(kernel, model, bodies, seed):
    alphabet, weights = model["alphabet"], model["weights"]
    size = len(alphabet)
    wire = (f"HOMOPHONIC_ANNEAL_V1\n{size}\n{seed} {RESTARTS} {PROPOSALS}\n"
            f"{TEMPERATURE_START} {TEMPERATURE_END} {SWAP_PROBABILITY}\n")
    wire += " ".join(format(w, ".17g") for w in weights) + "\n6 2\n"
    wire += "\n".join(str(len(b)) + " " + " ".join(map(str, b)) for b in bodies) + "\n"
    proc = subprocess.run([str(kernel)], input=wire, text=True, capture_output=True,
                          check=True, timeout=NATIVE_TIMEOUT_SECONDS)
    found = json.loads(proc.stdout)
    key = found["map"]
    if len(key) != 83 or any(type(x) is not int or not 0 <= x < size for x in key):
        raise ValueError("native output did not contain a complete 83-label map")
    base.check_snapshot(found, key, bodies[:FIT_BODIES], weights, size, "train_")
    base.check_snapshot(found, key, bodies[FIT_BODIES:], weights, size, "holdout_")
    if len(found["restart_results"]) != RESTARTS:
        raise ValueError("native restart count mismatch")
    for row in found["restart_results"]:
        base.check_snapshot(row, row["map"], bodies[:FIT_BODIES], weights, size, "train_")
    if max(found["restart_results"], key=lambda x: x["train_score"])["map"] != key:
        raise ValueError("native map is not the best fitting-score restart")
    return found


def recovery_metrics(model, bodies, found, true_key):
    alphabet, found_key = model["alphabet"], found["map"]
    decoded = ["".join(alphabet[found_key[state]] for state in body) for body in bodies]
    fit_states = sorted({x for body in bodies[:FIT_BODIES] for x in body})
    held_plain = model["plaintexts"][FIT_BODIES:]
    held_chars = sum(map(len, held_plain))
    correct = sum(a == b for p, q in zip(held_plain, decoded[FIT_BODIES:])
                  for a, b in zip(p, q))
    key_accuracy = sum(found_key[state] == true_key[state] for state in fit_states) / len(fit_states)
    return {"fit_observed_states": len(fit_states), "fit_seen_key_accuracy": key_accuracy,
            "held_character_accuracy": correct / held_chars,
            "exact_heldout_bodies": decoded[FIT_BODIES:] == held_plain,
            "decoded_full_bodies": decoded}


def actual_metrics(model, bodies, found):
    alphabet, key = model["alphabet"], found["map"]
    decoded = ["".join(alphabet[key[state]] for state in body) for body in bodies]
    fit_states = sorted({x for body in bodies[:FIT_BODIES] for x in body})
    held_states = sorted({x for body in bodies[FIT_BODIES:] for x in body})
    return {"decoded_full_bodies": decoded,
            "state_coverage": {"fit": fit_states, "fit_distinct": len(fit_states),
                               "fit_missing": sorted(set(range(24)) - set(fit_states)),
                               "holdout": held_states, "holdout_distinct": len(held_states),
                               "holdout_missing": sorted(set(range(24)) - set(held_states))},
            "fit_independent_score": base.full_score(bodies[:FIT_BODIES], key,
                                                       model["weights"], len(alphabet)),
            "holdout_independent_score": base.full_score(bodies[FIT_BODIES:], key,
                                                           model["weights"], len(alphabet)),
            "plaintext_claim": "none; mapped text and score do not identify a language"}


def input_rows(path):
    blob = Path(path).read_bytes()
    digest = hashlib.sha256(blob).hexdigest()
    if digest != INPUT_SHA256:
        raise ValueError("pinned first-eight projection SHA-256 mismatch")
    value = json.loads(blob)
    rows = value.get("body_rows")
    if not isinstance(rows, list) or len(rows) != 8:
        raise ValueError("expected eight body_rows")
    names, labels = [], []
    for row in rows:
        if not isinstance(row, list) or len(row) != 2:
            raise ValueError("invalid body_rows pair")
        name, body = row
        if not isinstance(name, str) or not isinstance(body, list) or not body:
            raise ValueError("invalid input body")
        if any(type(n) is not int or not 0 <= n < 83 for n in body):
            raise ValueError("input body label outside 0..82")
        names.append(name); labels.append(body)
    if len(set(names)) != 8 or sum(map(len, labels)) != 914:
        raise ValueError("pinned projection must contain eight bodies and 914 labels")
    return names, labels, {"path": str(Path(path).resolve()), "sha256": digest, "size_bytes": len(blob)}


def calibration_settings():
    return {"lengths": list(LENGTHS), "fit_bodies": FIT_BODIES, "holdout_bodies": HOLDOUT_BODIES,
            "languages": ["English", "Finnish", "Latin"], "replicates_per_language": 3,
            "models": {"English/Finnish": "prefix_language_search.model(base.REFERENCES) and prefix.passages with the fixed requested lengths",
                       "Latin": "latin_homophonic_search.read_books/make_model; books 1-6 model, book 7 fit passages offset 0, book 8 holdout passages offset 0",
                       "tetragrams": "reuse each existing helper's exact pinned normalization, partition, and log(count+1) table"},
            "calibration_seed": CALIBRATION_BASE_SEED, "language_seed_step": CALIBRATION_LANGUAGE_SEED_STEP,
            "plant_seed_rule": "860500 + 1000*language_index + replicate_index",
            "alphabet_states": 24, "minimum_states_per_fit_character": 1,
            "state_pool_allocation": "remaining states greedily maximize count/(pool_size+1), ties by codepoint ascending",
            "balanced_plant": "choose least-used state within the true-character pool, random tie-break",
            "state_shuffle": "one independent uniform within-body count-preserving shuffle per plant",
            "ordinary_homophones": True, "copy_constraint": False,
            "shuffle_seed_offset": SHUFFLE_SEED_OFFSET, "optimizer_seed_offset": OPTIMIZER_SEED_OFFSET,
            "native": {"restarts": RESTARTS, "proposals_per_restart": PROPOSALS,
                       "temperature_start": TEMPERATURE_START, "temperature_end": TEMPERATURE_END,
                       "swap_probability": SWAP_PROBABILITY, "timeout_seconds": NATIVE_TIMEOUT_SECONDS},
            "pass_criterion": "all 9 planted cases: held character accuracy >=0.95 and fit-seen state-key accuracy >=0.95",
            "interpretation": "conditional latent-state optimizer calibration only; not proof of the physical encoder or a 90-setting selection error rate"}


def actual_settings():
    return {"assignment_representatives": [list(x) for x in REPRESENTATIVES],
            "directions": ["forward", "reverse_full_digit_stream"],
            "languages": ["English", "Finnish", "Latin"], "language_indices": {"English": 0, "Finnish": 1, "Latin": 2},
            "models": {"English/Finnish": "existing prefix language-model helpers and public references",
                       "Latin": "existing Latin helper; books 1-6 model; no text passages used in actual scoring"},
            "menu_settings": 90, "native_runs_including_state_count_controls": 180,
            "actual_seed_rule": "1860500 + 10000*language_index + 100*representative_index + direction_index",
            "shuffle_seed_offset": SHUFFLE_SEED_OFFSET, "optimizer_seed_offset": OPTIMIZER_SEED_OFFSET,
            "body_policy": "expand canonical trigram labels to three base-five digits; forward or reverse each full physical digit stream; reset identity per body; emit after each group of three",
            "mapping_policy": "one unrestricted global orientation-state-to-letter map per language/representative/direction fit; no COPY",
            "ordinary_homophones": True, "copy_constraint": False,
            "fit_holdout": "first six bodies fit; last two holdout",
            "state_count_shuffle": "one count-preserving within-body shuffle for each setting",
            "actual_score_is_candidate_gate": False,
            "candidate_gate": "requires coherent complete bodies and a reproducible mechanism; language score alone is insufficient"}


def calibration_gate(completion_path, authorities, settings):
    completion_path = Path(completion_path)
    completion = json.loads(completion_path.read_text(encoding="utf-8"))
    if completion.get("schema") != "cumulative-cube-language-completion-v1" or completion.get("status") != "COMPLETED":
        raise ValueError("valid calibration completion receipt required")
    result_path = completion_path.parent / "result.json"
    recorded_result = completion.get("result", {})
    if not result_path.is_file() or identity(result_path)["sha256"] != recorded_result.get("sha256"):
        raise ValueError("calibration result is absent beside its receipt or hash differs")
    started_path = completion_path.parent / "STARTED.json"
    if identity(result_path)["sha256"] != completion["result"]["sha256"]:
        raise ValueError("calibration result hash mismatch")
    if identity(started_path)["sha256"] != completion["started_sha256"]:
        raise ValueError("calibration STARTED hash mismatch")
    result = json.loads(result_path.read_text(encoding="utf-8"))
    started = json.loads(started_path.read_text(encoding="utf-8"))
    if result.get("status") != "RECOVERY_THRESHOLD_MET" or len(result.get("positive_summaries", [])) != 9:
        raise ValueError("same-setting calibration has not passed all nine positives")
    if (started.get("authorities") != authorities or started.get("calibration_settings") != settings or
            result.get("authorities") != authorities or result.get("settings") != settings):
        raise ValueError("calibration sources or settings differ from actual design")
    for row in result["positive_summaries"]:
        if row["held_character_accuracy"] < 0.95 or row["fit_seen_key_accuracy"] < 0.95:
            raise ValueError("calibration positive below required threshold")
    return {"completion": identity(completion_path), "result": identity(result_path),
            "started": identity(started_path), "status": result["status"]}


def build_models(reference_xml):
    return get_language_models(reference_xml)


def save_call(path, payload, kernel, model, state_bodies, native, actual=False,
              planted_plain=None, planted_key=None):
    key = native["map"]
    decoded = ["".join(model["alphabet"][key[state]] for state in body) for body in state_bodies]
    record = {**payload, "state_bodies": state_bodies, "native_map_83": key,
              "state_to_letter_map_24": key[:24], "native": native,
              "decoded_full_bodies": decoded,
              "coverage": {"distinct_fit_states": len({x for b in state_bodies[:6] for x in b}),
                           "distinct_holdout_states": len({x for b in state_bodies[6:] for x in b})},
              "score_checks": {"fit": base.full_score(state_bodies[:6], key, model["weights"], len(model["alphabet"])),
                               "holdout": base.full_score(state_bodies[6:], key, model["weights"], len(model["alphabet"]))}}
    if planted_plain is not None:
        metrics = recovery_metrics(model, state_bodies, native, planted_key)
        record["planted_plaintext_bodies"] = planted_plain
        record["planted_state_key_24"] = planted_key
        record["recovery"] = metrics
    if actual:
        record["plaintext_claim"] = "none"
    exclusive_json(path, record)
    return record


def run_calibration(args, outdir, settings, authorities, controls, binary_check, driver_id):
    models = build_models(args.latin_reference)
    positive_summaries, case_paths, language_meta = [], [], []
    for model in models:
        lang_index = model["lang_index"]
        plaintexts, alphabet = model["plaintexts"], model["alphabet"]
        for char in "".join(plaintexts):
            if char not in alphabet:
                raise ValueError(f"plaintext character outside {model['language']} model alphabet")
        for replicate in range(CALIBRATION_PLANT_REPLICATES):
            seed = CALIBRATION_BASE_SEED + CALIBRATION_LANGUAGE_SEED_STEP * lang_index + replicate
            planted, true_key, pools = plant_states(plaintexts, alphabet, seed)
            optimizer_seed = seed + OPTIMIZER_SEED_OFFSET
            positive_native = search(args.kernel, model, planted, optimizer_seed)
            positive_path = outdir / f"cal_{lang_index}_{replicate}_positive.json"
            positive_record = save_call(positive_path,
                {"language": model["language"], "language_index": lang_index, "replicate": replicate,
                 "seed": seed, "optimizer_seed": optimizer_seed, "case": "planted_positive",
                 "plant_pool_sizes": pools, "direction": "forward"},
                args.kernel, model, planted, positive_native,
                planted_plain=plaintexts, planted_key=true_key)
            recovery = positive_record["recovery"]
            positive_summaries.append({"language": model["language"], "language_index": lang_index,
                "replicate": replicate, "fit_seen_key_accuracy": recovery["fit_seen_key_accuracy"],
                "held_character_accuracy": recovery["held_character_accuracy"],
                "exact_heldout_bodies": recovery["exact_heldout_bodies"],
                "fit_alphabet_size": len(set("".join(plaintexts[:6]))),
                "all_24_states_seen_in_fit": recovery["fit_observed_states"] == 24,
                "artifact": positive_path.name})
            case_paths.append(positive_path.name)
            shuffle_seed = seed + SHUFFLE_SEED_OFFSET
            shuffled = prefix.shuffle(planted, shuffle_seed)
            null_native = search(args.kernel, model, shuffled, optimizer_seed)
            null_path = outdir / f"cal_{lang_index}_{replicate}_state_shuffle.json"
            save_call(null_path,
                {"language": model["language"], "language_index": lang_index, "replicate": replicate,
                 "seed": seed, "optimizer_seed": optimizer_seed, "shuffle_seed": shuffle_seed,
                 "case": "within_body_state_count_shuffle", "direction": "forward"},
                args.kernel, model, shuffled, null_native)
            case_paths.append(null_path.name)
        language_meta.append({"language": model["language"], "reference": model["reference"],
                              "alphabet": model["alphabet"], "model_split": model["model_split"]})
    met = (len(positive_summaries) == 9 and all(x["held_character_accuracy"] >= 0.95 and
           x["fit_seen_key_accuracy"] >= 0.95 and x["all_24_states_seen_in_fit"] for x in positive_summaries))
    result = {"schema": "cumulative-cube-language-calibration-v1",
              "status": "RECOVERY_THRESHOLD_MET" if met else "RECOVERY_THRESHOLD_NOT_MET",
              "scope": {"synthetic_plants_only": True, "eye_input_used": False,
                        "ninth_accessed": False, "interpretation": settings["interpretation"]},
              "settings": settings, "authorities": authorities, "driver": driver_id,
              "synthetic_controls": controls, "native_incremental_check": binary_check,
              "languages": language_meta,
              "positive_summaries": positive_summaries, "case_artifacts": case_paths,
              "all_nine_exact_heldout": all(x["exact_heldout_bodies"] for x in positive_summaries),
              "multiple_selection_caveat": "three plants per language assess conditional per-configuration recovery, not the false-positive rate across 90 actual settings"}
    exclusive_json(outdir / "result.json", result)
    return result


def run_actual(args, outdir, settings, authorities, controls, binary_check, driver_id):
    # This is the first point that reads or hashes the Eye projection. The
    # caller has already exclusively written STARTED.json with the full design.
    names, original_labels, input_identity = input_rows(args.input)
    models = build_models(args.latin_reference)
    assignment_count = len(REPRESENTATIVES)
    cases, case_paths = [], []
    for model in models:
        language, lang_index = model["language"], model["lang_index"]
        for rep_index, assignment in enumerate(REPRESENTATIVES):
            for direction_index, direction in enumerate(settings["directions"]):
                seed = (ACTUAL_BASE_SEED + ACTUAL_LANGUAGE_SEED_STEP * lang_index +
                        ACTUAL_REPRESENTATIVE_SEED_STEP * rep_index + direction_index)
                state_bodies = [orientations_for_body(body, assignment, direction)
                                for body in original_labels]
                optimizer_seed = seed + OPTIMIZER_SEED_OFFSET
                real_native = search(args.kernel, model, state_bodies, optimizer_seed)
                real_path = outdir / f"actual_{lang_index}_{rep_index}_{direction_index}_real.json"
                real_record = save_call(real_path,
                    {"language": language, "language_index": lang_index, "representative_index": rep_index,
                     "digit_to_command_index": list(assignment), "direction": direction,
                     "direction_index": direction_index, "base_seed": seed,
                     "optimizer_seed": optimizer_seed, "case": "actual_state_stream",
                     "input_body_names": names, "input_trigram_bodies": original_labels},
                    args.kernel, model, state_bodies, real_native, actual=True)
                case_paths.append(real_path.name)
                shuffle_seed = seed + SHUFFLE_SEED_OFFSET
                shuffled = prefix.shuffle(state_bodies, shuffle_seed)
                shuffle_native = search(args.kernel, model, shuffled, optimizer_seed)
                shuffle_path = outdir / f"actual_{lang_index}_{rep_index}_{direction_index}_state_shuffle.json"
                save_call(shuffle_path,
                    {"language": language, "language_index": lang_index, "representative_index": rep_index,
                     "digit_to_command_index": list(assignment), "direction": direction,
                     "direction_index": direction_index, "base_seed": seed,
                     "optimizer_seed": optimizer_seed, "shuffle_seed": shuffle_seed,
                     "case": "actual_state_count_shuffle", "input_body_names": names,
                     "input_trigram_bodies": original_labels},
                    args.kernel, model, shuffled, shuffle_native, actual=True)
                case_paths.append(shuffle_path.name)
                cases.append({"language": language, "language_index": lang_index,
                              "representative_index": rep_index,
                              "digit_to_command_index": list(assignment), "direction": direction,
                              "direction_index": direction_index, "seed": seed,
                              "optimizer_seed": optimizer_seed, "shuffle_seed": shuffle_seed,
                              "real_artifact": real_path.name, "shuffle_artifact": shuffle_path.name,
                              "real_fit_score": real_native["train_score"],
                              "real_holdout_score": real_native["holdout_score"],
                              "shuffle_fit_score": shuffle_native["train_score"],
                              "shuffle_holdout_score": shuffle_native["holdout_score"],
                              "plaintext_claim": "none"})
    result = {"schema": "cumulative-cube-language-actual-v1",
              "status": "COMPLETED_EXPLORATORY_NO_PLAINTEXT_CLAIM",
              "scope": {"input": input_identity, "body_count": 8,
                        "trigram_count": sum(map(len, original_labels)),
                        "ninth_accessed": False, "private_fixture_used": False,
                        "plaintext_identified": False},
              "settings": settings, "authorities": authorities, "driver": driver_id,
              "synthetic_controls": controls, "native_incremental_check": binary_check,
              "languages": [x["language"] for x in models],
              "menu_settings_completed": len(cases), "expected_menu_settings": assignment_count * 2 * len(models),
              "native_cases_including_shuffles": len(case_paths), "case_summaries": cases,
              "case_artifacts": case_paths,
              "interpretation": "scores rank a finite model menu only; no candidate is accepted without coherent complete bodies and a reproducible mechanism"}
    exclusive_json(outdir / "result.json", result)
    return result


def main():
    if sys.argv[1:] == ["--self-test"]:
        print(json.dumps(synthetic_controls(), sort_keys=True))
        return
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mode", choices=("calibrate", "actual"), required=True)
    parser.add_argument("--latin-reference", type=Path, required=True)
    parser.add_argument("--native-source", type=Path, required=True)
    parser.add_argument("--kernel", type=Path, required=True)
    parser.add_argument("--output-dir", type=Path, required=True)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--calibration", type=Path)
    args = parser.parse_args()
    if sys.flags.optimize:
        raise RuntimeError("run Python without optimization")
    if args.mode == "actual" and (args.input is None or args.calibration is None):
        parser.error("actual mode requires --input and a passing --calibration COMPLETION.json")
    if args.mode == "calibrate" and (args.input is not None or args.calibration is not None):
        parser.error("calibrate mode does not accept --input or --calibration")
    args.latin_reference = args.latin_reference.resolve()
    args.native_source = args.native_source.resolve()
    args.kernel = args.kernel.resolve()
    args.output_dir = args.output_dir.resolve()
    if args.input is not None:
        args.input = args.input.resolve()

    controls = synthetic_controls()
    cal_settings = calibration_settings()
    act_settings = actual_settings()
    authorities = source_authorities(args.latin_reference, args.native_source, args.kernel)
    calibration_info = None
    if args.mode == "actual":
        calibration_info = calibration_gate(args.calibration, authorities, cal_settings)
    binary_check = latin.incremental_check(args.kernel)
    if binary_check.get("status") != "INDEPENDENT_FULL_SCORE_PASS":
        raise ValueError("native incremental-score control failed")
    args.output_dir.mkdir(parents=True, exist_ok=False)
    driver_id = identity(__file__)
    started = {"schema": "cumulative-cube-language-started-v1", "status": "STARTED",
      "mode": args.mode, "hypothesis": "Canonical base-five digits drive a cumulative cube orientation, with one shared state-to-letter map across messages.",
      "scope": {"Eye_input_read": False, "ninth_accessed": False, "private_fixture_used": False},
      "model": {"rotation_group": "24 proper signed permutation matrices", "commands": ["I", "Rx+90", "Rx-90", "Ry+90", "Ry-90"],
                "multiplication": "right multiplication; reset identity per body; emit after each triple"},
      "quotient": {"global_digit_assignments": 120, "normalizer_order": 8,
                   "representatives_lexicographically_sorted": [list(x) for x in REPRESENTATIVES],
                   "orbit_sizes": list(ORBIT_SIZES)},
      "actual_settings": act_settings, "calibration_settings": cal_settings,
      "authorities": authorities, "driver": driver_id,
      "synthetic_controls": controls, "native_incremental_check": binary_check,
      "calibration_receipt": calibration_info,
      "input_expected": {"path": str(args.input) if args.input else None,
                         "sha256": INPUT_SHA256 if args.mode == "actual" else None,
                         "body_count": 8 if args.mode == "actual" else None,
                         "trigram_count": 914 if args.mode == "actual" else None}}
    exclusive_json(args.output_dir / "STARTED.json", started)

    try:
        if args.mode == "calibrate":
            result = run_calibration(args, args.output_dir, cal_settings, authorities, controls,
                                     binary_check, driver_id)
        else:
            result = run_actual(args, args.output_dir, act_settings, authorities, controls,
                                binary_check, driver_id)
        completion = {"schema": "cumulative-cube-language-completion-v1", "status": "COMPLETED",
                      "started_sha256": identity(args.output_dir / "STARTED.json")["sha256"],
                      "result": identity(args.output_dir / "result.json"), "mode": args.mode}
        exclusive_json(args.output_dir / "COMPLETION.json", completion)
        print(json.dumps({"status": result["status"], "result": completion["result"],
                          "output_dir": str(args.output_dir)}, sort_keys=True))
    except Exception as exc:
        unknown = {"schema": "cumulative-cube-language-completion-v1", "status": "UNKNOWN",
                   "started_sha256": identity(args.output_dir / "STARTED.json")["sha256"],
                   "mode": args.mode, "exception_type": type(exc).__name__, "message": str(exc),
                   "completed_case_artifacts": sorted(p.name for p in args.output_dir.glob("*.json")
                                                      if p.name not in ("STARTED.json", "COMPLETION.json"))}
        exclusive_json(args.output_dir / "COMPLETION.json", unknown)
        raise


if __name__ == "__main__":
    main()
