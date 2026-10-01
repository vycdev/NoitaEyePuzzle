"""Finite algebra for unknown affine label coordinates; never a plaintext.

Two independent necessary-condition routes are implemented: balanced-word
commutators give linear translation equations, and a single moved edge gives
a finite multiplier enumeration with exact two-point coefficient propagation.
No optional solver or arbitrary fitted plaintext assignment is used here.
"""
from __future__ import annotations

from collections import Counter
from itertools import combinations
from pathlib import Path
import hashlib
import json
import random

import affine_action_probe as source

ROOT = Path(__file__).resolve().parents[1]


def normalize(values, anchors, q):
    first, second = anchors
    scale = pow((values[second] - values[first]) % q, -1, q)
    return [(scale * (x - values[first])) % q for x in values]


def coefficients(mapping, values, q):
    pairs = sorted(mapping.items())
    u, v = pairs[0]
    w, z = pairs[1]
    a = (values[z] - values[v]) * pow((values[w] - values[u]) % q, -1, q) % q
    b = (values[v] - a * values[u]) % q
    assert a and all((a * values[x] + b - values[y]) % q == 0 for x, y in pairs)
    return [a, b]


def word_path(maps, word, start):
    """Signed actions are applied from left to right."""
    path = [start]
    for action in word:
        mapping = maps[abs(action) - 1]
        if action < 0:
            mapping = {v: u for u, v in mapping.items()}
        if path[-1] not in mapping:
            return None
        path.append(mapping[path[-1]])
    return path


def commutator_rows(maps):
    """Every f,g,f^-1,g^-1 has multiplier one in AGL(1,Fq).

    For any two known paths its coordinate displacements must agree. Rows
    eliminate the nuisance translation displacement, retaining signed paths.
    """
    operators = [sign * (i + 1) for i, m in enumerate(maps)
                 if any(u != v for u, v in m.items()) for sign in [1, -1]]
    unique, records, nonempty, multi = set(), [], 0, 0
    for f in operators:
        for g in operators:
            if abs(f) == abs(g):
                continue
            word = [f, g, -f, -g]
            paths = [p for x in range(83) if (p := word_path(maps, word, x)) is not None]
            nonempty += bool(paths)
            multi += len(paths) >= 2
            if len(paths) < 2:
                continue
            anchor = paths[0]
            for path in paths[1:]:
                row = [0] * 83
                row[path[-1]] += 1
                row[path[0]] -= 1
                row[anchor[-1]] -= 1
                row[anchor[0]] += 1
                signature = tuple(row)
                if any(row) and signature not in unique:
                    unique.add(signature)
                    records.append({"row": row, "word": word,
                                    "paths": [anchor, path]})
    return records, {"signed_commutator_words": len(operators) * max(0, len(operators) - 2),
                     "nonempty_words": nonempty, "words_with_two_known_paths": multi,
                     "distinct_nonzero_translation_rows": len(records)}


def rref(rows, q):
    matrix = [[x % q for x in row] for row in rows]
    pivots, at = [], 0
    columns = len(matrix[0]) if matrix else 83
    for column in range(columns):
        choice = next((i for i in range(at, len(matrix)) if matrix[i][column]), None)
        if choice is None:
            continue
        matrix[at], matrix[choice] = matrix[choice], matrix[at]
        inverse = pow(matrix[at][column], -1, q)
        matrix[at] = [x * inverse % q for x in matrix[at]]
        for i in range(len(matrix)):
            if i != at and matrix[i][column]:
                factor = matrix[i][column]
                matrix[i] = [(x - factor * y) % q for x, y in zip(matrix[i], matrix[at])]
        pivots.append(column)
        at += 1
        if at == len(matrix):
            break
    return matrix[:at], pivots


def translation_audit(maps, q, known_coordinates=None):
    records, statistics = commutator_rows(maps)
    matrix, pivots = rref([r["row"] for r in records], q)
    free = [i for i in range(83) if i not in pivots]
    expressions = [[0] * len(free) for _ in range(83)]
    for i, column in enumerate(free):
        expressions[column][i] = 1
    for row, column in zip(matrix, pivots):
        expressions[column] = [(-row[i]) % q for i in free]
    collisions = [[i, j] for i, j in combinations(range(83), 2)
                  if expressions[i] == expressions[j]]
    if known_coordinates is not None:
        assert all(sum(a * x for a, x in zip(record["row"], known_coordinates)) % q == 0
                   for record in records)
    candidate = None
    if len(free) == 2 and not collisions:
        # One nullspace direction is constant; subtract label0 and scale
        # the other using label1, leaving exactly the valid affine gauge.
        basis = [expression[0] for expression in expressions]
        if basis[0] == basis[1]:
            basis = [expression[1] for expression in expressions]
        candidate = normalize(basis, [0, 1], q)
        assert len(set(candidate)) == 83
        try:
            actions = [coefficients(m, candidate, q) for m in maps]
        except AssertionError:
            actions = None
        candidate = {"coordinates": candidate, "all_original_maps_verified": actions is not None,
                     "affine_coefficients": actions}
    return statistics | {"modulus": q, "translation_matrix_rank": len(pivots),
                         "coordinate_nullity": len(free), "forced_equal_label_pairs": collisions,
                         "conditional_exclusion": bool(collisions),
                         "candidate": candidate,
                         "planted_coordinates_satisfy_all_rows": known_coordinates is not None,
                         "rows_with_signed_path_provenance": records}


def propagate(maps, q, reference, multiplier, anchors):
    """Deterministic proof-producing necessary propagation for one multiplier.

    Normalize one moved reference edge u->v as X[u]=0, X[v]=1. Then that
    reference action is A*x+1. Once any two source/target pairs are known,
    derive the other action's nonzero coefficients. Every assigned value is
    forced, in both forward and inverse directions; no free coordinate is
    guessed. A stalled branch is unknown, not satisfiable or excluded.
    """
    values, trace, actions = {}, [], {reference: [multiplier, 1]}
    owners = {}
    def assign(label, value, reason):
        value %= q
        if label in values:
            if values[label] != value:
                return {"type": "coordinate_inconsistency", "label": label,
                        "old_value": values[label], "forced_value": value, "reason": reason}
            return None
        if value in owners:
            return {"type": "injectivity_collision", "labels": [owners[value], label],
                    "coordinate": value, "reason": reason}
        values[label], owners[value] = value, label
        trace.append({"type": "coordinate", "label": label, "value": value, "reason": reason})
        return None
    for label, value in zip(anchors, [0, 1]):
        assert assign(label, value, {"type": "gauge"}) is None
    trace.append({"type": "action", "map": reference, "a": multiplier, "b": 1,
                  "reason": {"type": "enumerated_reference", "anchors": anchors}})
    contradiction = None
    progress = True
    while progress and contradiction is None:
        progress = False
        for index, mapping in enumerate(maps):
            if index not in actions:
                known = [(u, v) for u, v in sorted(mapping.items()) if u in values and v in values]
                if len(known) >= 2:
                    (u, v), (w, z) = known[:2]
                    a = (values[z] - values[v]) * pow((values[w] - values[u]) % q, -1, q) % q
                    b = (values[v] - a * values[u]) % q
                    if not a:
                        contradiction = {"type": "zero_affine_multiplier", "map": index,
                                         "pairs": [[u, v], [w, z]]}
                        break
                    actions[index] = [a, b]
                    trace.append({"type": "action", "map": index, "a": a, "b": b,
                                  "reason": {"type": "two_known_pairs", "pairs": [[u, v], [w, z]]}})
                    progress = True
            if index not in actions:
                continue
            a, b = actions[index]
            inverse = pow(a, -1, q)
            for u, v in sorted(mapping.items()):
                if u in values:
                    before = len(values)
                    contradiction = assign(v, a * values[u] + b,
                                           {"type": "edge", "map": index, "from": u, "to": v, "inverse": False})
                    progress |= len(values) > before
                elif v in values:
                    before = len(values)
                    contradiction = assign(u, inverse * (values[v] - b),
                                           {"type": "edge", "map": index, "from": v, "to": u, "inverse": True})
                    progress |= len(values) > before
                if contradiction is not None:
                    break
            if contradiction is not None:
                break
    active_maps = sum(bool(mapping) for mapping in maps)
    status = "rejected" if contradiction else "recovered" if len(values) == 83 and len(actions) == active_maps else "underdetermined"
    if status == "recovered":
        vector = [values[i] for i in range(83)]
        assert all(coefficients(mapping, vector, q) == actions[i]
                   for i, mapping in enumerate(maps) if mapping)
    return {"multiplier": multiplier, "status": status,
            "known_coordinates": len(values), "known_affine_maps": len(actions),
            "coordinates": {str(k): v for k, v in sorted(values.items())},
            "affine_coefficients": {str(k): v for k, v in sorted(actions.items())},
            "trace": trace, "contradiction": contradiction}


def verify_trace(maps, q, reference, anchors, branch):
    """Independent event replay: never calls the propagation implementation."""
    values, actions = {}, {}
    assert maps[reference].get(anchors[0]) == anchors[1] and anchors[0] != anchors[1]
    for event in branch["trace"]:
        reason = event["reason"]
        if event["type"] == "action":
            i, a, b = event["map"], event["a"], event["b"]
            assert 0 < a < q and 0 <= b < q and i not in actions
            if reason["type"] == "enumerated_reference":
                assert i == reference and a == branch["multiplier"] and b == 1
                assert reason["anchors"] == anchors and [values[x] for x in anchors] == [0, 1]
            else:
                assert reason["type"] == "two_known_pairs"
                (u, v), (w, z) = reason["pairs"]
                assert u != w and maps[i][u] == v and maps[i][w] == z
                assert (a * values[u] + b - values[v]) % q == 0
                assert (a * values[w] + b - values[z]) % q == 0
            actions[i] = [a, b]
        else:
            label, value = event["label"], event["value"]
            assert label not in values and value not in values.values() and 0 <= value < q
            if reason["type"] == "gauge":
                assert label in anchors and value == anchors.index(label)
            else:
                i, start, end = reason["map"], reason["from"], reason["to"]
                assert end == label and start in values
                a, b = actions[i]
                if reason["inverse"]:
                    assert maps[i][end] == start
                    expected = pow(a, -1, q) * (values[start] - b) % q
                else:
                    assert maps[i][start] == end
                    expected = (a * values[start] + b) % q
                assert value == expected
            values[label] = value
    assert {str(k): v for k, v in sorted(values.items())} == branch["coordinates"]
    assert {str(k): v for k, v in sorted(actions.items())} == branch["affine_coefficients"]
    failure = branch["contradiction"]
    if failure:
        if failure["type"] == "zero_affine_multiplier":
            (u, v), (w, z) = failure["pairs"]
            assert maps[failure["map"]][u] == v and maps[failure["map"]][w] == z
            assert u != w and values[v] == values[z]
        else:
            reason = failure["reason"]
            i, start, end = reason["map"], reason["from"], reason["to"]
            a, b = actions[i]
            if reason["inverse"]:
                assert maps[i][end] == start
                forced = pow(a, -1, q) * (values[start] - b) % q
            else:
                assert maps[i][start] == end
                forced = (a * values[start] + b) % q
            if failure["type"] == "coordinate_inconsistency":
                assert end == failure["label"]
                assert values[end] == failure["old_value"] != forced == failure["forced_value"]
            else:
                first, second = failure["labels"]
                assert second == end and first != second
                assert values[first] == forced == failure["coordinate"] and second not in values
    elif branch["status"] == "recovered":
        vector = [values[i] for i in range(83)]
        assert len(set(vector)) == 83
        assert all(coefficients(m, vector, q) == actions[i] for i, m in enumerate(maps) if m)
    assert (branch["status"] == "rejected") == (failure is not None)
    return True


def finite_enumeration(maps, q, reference=12, anchors=None, known_coordinates=None, subset=None):
    if anchors is None:
        anchors = list(next((u, v) for u, v in maps[reference].items() if u != v))
    if subset is None:
        subset = list(range(len(maps)))
    assert reference in subset
    working = [mapping if i in subset else {} for i, mapping in enumerate(maps)]
    branches = [propagate(working, q, reference, a, anchors) for a in range(1, q)]
    assert all(verify_trace(maps, q, reference, anchors, b) for b in branches)
    survivors = [b for b in branches if b["status"] != "rejected"]
    true_multiplier = None
    true_correct = None
    if known_coordinates is not None:
        normalized = normalize(known_coordinates, anchors, q)
        true_multiplier = coefficients(maps[reference], normalized, q)[0]
        branch = branches[true_multiplier - 1]
        assert branch["status"] != "rejected"
        assert all(normalized[int(k)] == value for k, value in branch["coordinates"].items())
        assert all(coefficients(maps[int(k)], normalized, q) == value
                   for k, value in branch["affine_coefficients"].items())
        true_correct = True
    return {"modulus": q, "reference_map": reference, "gauge_labels": anchors,
            "original_map_subset": subset,
            "complete_nonzero_multiplier_enumeration": True,
            "branch_status_counts": dict(sorted(Counter(b["status"] for b in branches).items())),
            "surviving_multipliers": [b["multiplier"] for b in survivors],
            "survivor_coordinate_counts": [b["known_coordinates"] for b in survivors],
            "conditional_exclusion": not survivors,
            "every_trace_independently_replayed": True,
            "planted_true_multiplier": true_multiplier,
            "planted_forced_values_match_true_map": true_correct,
            "branches": branches}


def dense_recovery_control(q, seed):
    """Shuffled 83-label noncommuting affine maps exercise exact recovery.

    For q83 a full translation orbit is available. For q101 maps contain
    only pairs whose two physical coordinates lie in the observed83 subset.
    This has stronger sampling than the Eye windows and is kept separate
    from matched controls; the fourth affine map is wholly withheld.
    """
    rng = random.Random(seed)
    values = rng.sample(range(q), 83)
    inverse = {x: i for i, x in enumerate(values)}
    maps = [{i: inverse[(a * x + b) % q] for i, x in enumerate(values)
             if (a * x + b) % q in inverse}
            for a, b in [[2, 0], [1, 1], [3, 7]]]
    linear = translation_audit(maps, q, values)
    assert linear["coordinate_nullity"] == 2 and not linear["conditional_exclusion"]
    assert linear["candidate"]["coordinates"] == normalize(values, [0, 1], q)
    assert linear["candidate"]["all_original_maps_verified"]
    finite = finite_enumeration(maps, q, reference=1, known_coordinates=values)
    assert finite["branch_status_counts"] == {"recovered": 1, "rejected": q - 2}
    branch = next(b for b in finite["branches"] if b["status"] == "recovered")
    recovered = [branch["coordinates"][str(i)] for i in range(83)]
    assert recovered == normalize(values, finite["gauge_labels"], q)
    heldout = {i: inverse[(5 * x + 11) % q] for i, x in enumerate(values)
               if (5 * x + 11) % q in inverse}
    heldout_action = coefficients(heldout, recovered, q)
    assert heldout_action[0] == 5
    return {"seed": seed, "modulus": q, "scope": "dense noncommuting affine maps, stronger than Eye sampling",
            "training_partial_map_sizes": [len(m) for m in maps],
            "injective_observed_labels": 83,
            "unknown_shuffled_coordinates_recovered": True,
            "translation_rank": linear["translation_matrix_rank"],
            "translation_nullity": linear["coordinate_nullity"],
            "finite_unique_true_key_recovery": True,
            "withheld_affine_map_size": len(heldout),
            "withheld_affine_map_verified": True,
            "withheld_map_never_used_for_recovery": True,
            "heldout_coefficients_in_recovered_gauge": heldout_action,
            "recovered_coordinates_in_translation_gauge": linear["candidate"]["coordinates"],
            "recovered_coordinates_in_reference_edge_gauge": recovered,
            "truth_used_only_for_post_recovery_assertions": True}


def impossible_translation_control(q):
    maps = [{0: 1, 1: 0, 2: 2, 3: 3}, {0: 0, 1: 2, 2: 1, 3: 3}]
    linear = translation_audit(maps, q)
    assert linear["forced_equal_label_pairs"] == [[0, 1], [0, 2], [1, 2]]
    assert linear["conditional_exclusion"]
    return {"modulus": q, "partial_maps": maps,
            "commutator_forces_equal_distinct_labels": True,
            "translation_matrix_rank": linear["translation_matrix_rank"],
            "forced_equal_label_pairs": linear["forced_equal_label_pairs"],
            "rows_with_signed_path_provenance": linear["rows_with_signed_path_provenance"]}


def main():
    seqs, specs = source.load_contexts()
    maps = [entry["mapping"] for entry in source.partial_maps(seqs, specs)]
    eye, plants = [], []
    for q in [83, 101]:
        plant = source.action_plant(seqs, specs, q, 8310100 + q)
        planted = [entry["mapping"] for entry in source.partial_maps(plant["ciphertext"], specs)]
        coordinates = plant["true_normalized_coordinates"]
        plants.append({"modulus": q, "seed": plant["seed"],
                       "observed_label_count": plant["observed_label_count"],
                       "matches_all_nine_lengths_and_registered_plaintext_equalities": True,
                       "action_scope": plant["action_scope"],
                       "translation_algebra": translation_audit(planted, q, coordinates),
                       "multiplier_propagation": finite_enumeration(planted, q, known_coordinates=coordinates)})
        eye.append({"modulus": q,
                    "translation_algebra": translation_audit(maps, q),
                    "multiplier_propagation": finite_enumeration(maps, q, subset=[6, 12, 13])})
    controls = [dense_recovery_control(q, 8310283 + q) for q in [83, 101]]
    result = {"status": "CONDITIONAL FINITE AFFINE ALGEBRA; no plaintext",
              "model": "Injective X[0..82] in Fq; each registered aligned window has X[target]=a_j*X[source]+b_j, a_j nonzero.",
              "assumptions": ["Registered windows are conditional equal-plaintext statements.",
                              "A common affine physical-action group gives affine relations between equal words.",
                              "Only global affine coordinate normalization is used; initial top stays arbitrary.",
                              "Reference map12 has a moved edge; under any injective X it can be normalized to0->1.",
                              "A stalled propagation branch proves neither affine extendability nor a decoder."],
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "affine_action_probe_sha256": hashlib.sha256((ROOT / "results/affine_action_probe.json").read_bytes()).hexdigest(),
              "conditional_specs": specs,
              "partial_map_sizes": [len(m) for m in maps],
              "matched_hidden_coordinate_controls": plants,
              "stronger_recovery_controls": controls,
              "impossible_translation_controls": [impossible_translation_control(q) for q in [83, 101]],
              "eye": eye,
              "limits": ["No Eye plaintext or action codebook is recovered.",
                         "Field101 matched plant lies in a multiplicative square subgroup; it cannot calibrate general noncommuting translations.",
                         "Conditional exclusions do not establish that the registered windows really contain equal plaintext.",
                         "The affine-window model is necessary only; surviving coordinates alone would not decode the messages."]}
    output = ROOT / "results/affine_algebra_probe.json"
    output.write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8", newline="\n")
    print(json.dumps({"eye": [{"q": r["modulus"], "linear_rank": r["translation_algebra"]["translation_matrix_rank"],
                               "branch_counts": r["multiplier_propagation"]["branch_status_counts"]} for r in eye],
                      "plants": [{"q": r["modulus"], "linear_rank": r["translation_algebra"]["translation_matrix_rank"],
                                  "branch_counts": r["multiplier_propagation"]["branch_status_counts"],
                                  "survivor_coordinate_count_range": [min(r["multiplier_propagation"]["survivor_coordinate_counts"]),
                                                                       max(r["multiplier_propagation"]["survivor_coordinate_counts"])]} for r in plants],
                      "dense_recovery": [{"q": r["modulus"], "rank": r["translation_rank"],
                                          "heldout_size": r["withheld_affine_map_size"]} for r in controls]}, indent=2))


if __name__ == "__main__":
    main()
