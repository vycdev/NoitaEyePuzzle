"""Finite conditional PGL(2,Fq) window coordinates, with unseen slots.

Infinity is encoded as q. Only declared projective parameters are exhaustively
enumerated, with no coordinate or plaintext guesses and no recursive search.
A stalled branch stays unknown. Signed traces replay every rejection.
"""
from __future__ import annotations

from collections import Counter
from pathlib import Path
import argparse
import hashlib
import json
import random

import affine_action_probe as source

ROOT = Path(__file__).resolve().parents[1]
SELECTED = [12, 13, 6]


def canonical(matrix, q):
    a, b, c, d = [x % q for x in matrix]
    assert (a * d - b * c) % q
    scale = pow(next(x for x in [a, b, c, d] if x), -1, q)
    return tuple(x * scale % q for x in [a, b, c, d])


def apply(matrix, point, q):
    a, b, c, d = matrix
    numerator, denominator = (a, c) if point == q else ((a * point + b) % q, (c * point + d) % q)
    return numerator * pow(denominator, -1, q) % q if denominator else q


def inverse(matrix, q):
    a, b, c, d = matrix
    return canonical([d, -b, -c, a], q)


def compose(outer, inner, q):
    a, b, c, d = outer
    e, f, g, h = inner
    return canonical([a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h], q)


def pair_normalizer(first, second, q):
    """Send first to0 and second toinfinity."""
    assert first != second
    if first == q:
        matrix = [0, 1, 1, -second]
    elif second == q:
        matrix = [1, -first, 0, 1]
    else:
        matrix = [1, -first, 1, -second]
    result = canonical(matrix, q)
    assert apply(result, first, q) == 0 and apply(result, second, q) == q
    return result


def pair_action(pairs, values, parameter, q):
    (u, v), (w, z) = pairs
    left = pair_normalizer(values[u], values[w], q)
    right = pair_normalizer(values[v], values[z], q)
    return compose(inverse(right, q), compose(canonical([parameter, 0, 0, 1], q), left, q), q)


def three_point_action(pairs, values, q):
    (u, v), (w, z), (s, t) = pairs
    left = pair_normalizer(values[u], values[w], q)
    right = pair_normalizer(values[v], values[z], q)
    x, y = apply(left, values[s], q), apply(right, values[t], q)
    assert x not in [0, q] and y not in [0, q]
    parameter = y * pow(x, -1, q) % q
    return pair_action(pairs[:2], values, parameter, q)


def triple_gauge(coordinates, anchors, q):
    first, second, third = [coordinates[i] for i in anchors]
    matrix = pair_normalizer(second, first, q)
    at_third = apply(matrix, third, q)
    assert at_third not in [0, q]
    matrix = compose(canonical([pow(at_third, -1, q), 0, 0, 1], q), matrix, q)
    values = [apply(matrix, x, q) for x in coordinates]
    assert [values[i] for i in anchors] == [q, 0, 1]
    return values, matrix


def choose_chain(mapping):
    chains = [[u, v, mapping[v]] for u, v in sorted(mapping.items())
              if v in mapping and len({u, v, mapping[v]}) == 3]
    assert chains
    return max(chains, key=lambda chain: (len(known_component(mapping, chain[0])), -chain[0]))


def known_component(mapping, start):
    inverse_map = {v: u for u, v in mapping.items()}
    seen, todo = {start}, [start]
    while todo:
        current = todo.pop()
        for peer in [mapping.get(current), inverse_map.get(current)]:
            if peer is not None and peer not in seen:
                seen.add(peer)
                todo.append(peer)
    return sorted(seen)


def validate_map(mapping, values, q):
    pairs = sorted(mapping.items())
    matrix = three_point_action(pairs[:3], values, q)
    assert all(apply(matrix, values[u], q) == values[v] for u, v in pairs)
    return matrix


def propagate(maps, q, values, actions, selected, blocked=()):
    """Mutate only forced assignments. Compact event schema documented below."""
    values, actions = dict(values), dict(actions)
    owners = {value: label for label, value in values.items()}
    trace, failure = [], None
    progress = True
    while progress and failure is None:
        progress = False
        for index in selected:
            mapping = maps[index]
            if index not in actions and index not in blocked:
                pairs = [(u, v) for u, v in sorted(mapping.items()) if u in values and v in values]
                if len(pairs) >= 3:
                    matrix = three_point_action(pairs[:3], values, q)
                    actions[index] = matrix
                    # 1,map,matrix,kind2,three original pairs
                    trace.append([1, index, list(matrix), 2, pairs[:3]])
                    progress = True
            if index not in actions:
                continue
            matrix, back = actions[index], inverse(actions[index], q)
            for u, v in sorted(mapping.items()):
                if u in values:
                    start, end, direction, force = u, v, 0, apply(matrix, values[u], q)
                elif v in values:
                    start, end, direction, force = v, u, 1, apply(back, values[v], q)
                else:
                    continue
                if end in values:
                    if values[end] != force:
                        # type0,map,start,end,direction,force,oldvalue
                        failure = [0, index, start, end, direction, force, values[end]]
                        break
                elif force in owners:
                    # type1,map,start,end,direction,force,colliding label
                    failure = [1, index, start, end, direction, force, owners[force]]
                    break
                else:
                    values[end], owners[force] = force, end
                    # 0,label,value,map,start,direction
                    trace.append([0, end, force, index, start, direction])
                    progress = True
            if failure is not None:
                break
    status = "rejected" if failure else "recovered" if len(values) == 83 and all(i in actions for i in selected) else "underdetermined"
    if status == "recovered":
        assert len(set(values.values())) == 83
        assert all(apply(actions[i], values[u], q) == values[v]
                   for i in selected for u, v in maps[i].items())
    return values, actions, trace, failure, status


def replay(maps, q, anchors, c, prefix, parameter, pair_proof, suffix, failure):
    """Check original edges and unique three-point actions, without propagation."""
    values = dict(zip(anchors, [q, 0, 1]))
    actions = {12: canonical([0, 1, c, 1], q)}
    assert maps[12][anchors[0]] == anchors[1] and maps[12][anchors[1]] == anchors[2]
    assert 0 < c < q
    def events(trace):
        for event in trace:
            if event[0] == 0:
                _, label, value, index, start, direction = event
                assert start in values and label not in values and value not in values.values()
                assert 0 <= value <= q
                matrix = actions[index]
                if direction:
                    assert maps[index][label] == start
                    assert apply(inverse(matrix, q), values[start], q) == value
                else:
                    assert maps[index][start] == label
                    assert apply(matrix, values[start], q) == value
                values[label] = value
            else:
                _, index, matrix, kind, pairs = event
                assert kind in [1, 2] and index not in actions
                matrix = canonical(matrix, q)
                if kind == 1:
                    pairs, parameter = pairs
                    assert len(pairs) == 2 and 0 < parameter < q
                    assert matrix == pair_action(pairs, values, parameter, q)
                else:
                    assert len(pairs) == 3
                assert len({u for u, _ in pairs}) == len({v for _, v in pairs}) == len(pairs)
                assert all(maps[index][u] == v and apply(matrix, values[u], q) == values[v] for u, v in pairs)
                actions[index] = matrix
    events(prefix)
    if parameter is not None:
        assert 0 < parameter < q and 13 not in actions
        assert len(pair_proof) == 2
        assert len({u for u, _ in pair_proof}) == len({v for _, v in pair_proof}) == 2
        assert all(maps[13][u] == v and u in values and v in values for u, v in pair_proof)
        matrix = pair_action(pair_proof, values, parameter, q)
        assert all(apply(matrix, values[u], q) == values[v] for u, v in pair_proof)
        actions[13] = matrix
    events(suffix)
    if failure is not None:
        kind, index, start, end, direction, force, old = failure
        assert start in values
        if direction:
            assert maps[index][end] == start
            expected = apply(inverse(actions[index], q), values[start], q)
        else:
            assert maps[index][start] == end
            expected = apply(actions[index], values[start], q)
        assert force == expected
        if kind == 0:
            assert values[end] == old != force
        else:
            assert kind == 1 and end not in values and old != end and values[old] == force
    return values, actions


def finite_search(maps, q, anchors=None, selected=SELECTED, truth=None, save_certificates=True):
    anchors = choose_chain(maps[12]) if anchors is None else anchors
    groups, counts, survivor_examples, true_case = [], Counter(), [], None
    true_c = normalized = None
    if truth is not None:
        normalized, _ = triple_gauge(truth, anchors, q)
        matrix = validate_map(maps[12], dict(enumerate(normalized)), q)
        assert matrix[:2] == (0, 1) and matrix[3] == 1
        true_c = matrix[2]
    for c in range(1, q):
        values = dict(zip(anchors, [q, 0, 1]))
        actions = {12: canonical([0, 1, c, 1], q)}
        values, actions, prefix, failure, status = propagate(maps, q, values, actions, selected, blocked=[13])
        group = {"c": c, "reference_trace": prefix, "reference_failure": failure,
                 "map13_pairs": None, "branches": []}
        replay(maps, q, anchors, c, prefix, None, None, [], failure)
        if failure is not None:
            counts["reference_rejected"] += 1
            assert c != true_c
            groups.append(group)
            continue
        pairs = [(u, v) for u, v in sorted(maps[13].items()) if u in values and v in values]
        if len(pairs) < 2:
            counts["reference_underdetermined_before_map13"] += 1
            if len(survivor_examples) < 3:
                survivor_examples.append({"c": c, "k": None, "forced_coordinates": len(values),
                                          "known_actions": sorted(actions), "scope": "unknown"})
            if c == true_c:
                assert all(normalized[i] == value for i, value in values.items())
                true_case = {"c": c, "k": None, "status": "underdetermined",
                             "forced_coordinates": len(values), "trace": prefix}
            groups.append(group)
            continue
        pair_proof = [list(pair) for pair in pairs[:2]]
        group["map13_pairs"] = pair_proof
        true_k = None
        if c == true_c:
            (u, v), (w, z) = pair_proof
            source_normal = pair_normalizer(normalized[u], normalized[w], q)
            target_normal = pair_normalizer(normalized[v], normalized[z], q)
            actual = validate_map(maps[13], dict(enumerate(normalized)), q)
            conjugated = compose(target_normal, compose(actual, inverse(source_normal, q), q), q)
            assert conjugated[1] == conjugated[2] == 0
            true_k = conjugated[0] * pow(conjugated[3], -1, q) % q
        for k in range(1, q):
            branch_actions = dict(actions)
            branch_actions[13] = pair_action(pair_proof, values, k, q)
            fitted, derived, suffix, branch_failure, branch_status = propagate(maps, q, values, branch_actions, selected)
            check_values, check_actions = replay(maps, q, anchors, c, prefix, k, pair_proof, suffix, branch_failure)
            assert fitted == check_values and derived == check_actions
            counts[branch_status] += 1
            # parameter,status,suffix trace,terminal contradiction
            group["branches"].append([k, branch_status, suffix, branch_failure])
            if branch_status != "rejected" and len(survivor_examples) < 3:
                survivor_examples.append({"c": c, "k": k, "forced_coordinates": len(fitted),
                                          "known_actions": sorted(derived), "scope": branch_status})
            if c == true_c and k == true_k:
                assert branch_failure is None
                assert all(normalized[i] == value for i, value in fitted.items())
                assert all(apply(matrix, normalized[u], q) == normalized[v]
                           for index, matrix in derived.items() for u, v in maps[index].items())
                true_case = {"c": c, "k": k, "status": branch_status,
                             "forced_coordinates": len(fitted), "prefix_trace": prefix, "suffix_trace": suffix,
                             "coordinates": {str(i): value for i, value in sorted(fitted.items())}}
        groups.append(group)
    assert truth is None or true_case is not None
    excluded = not counts["recovered"] and not counts["underdetermined"] and not counts["reference_underdetermined_before_map13"]
    result = {"modulus": q, "projective_slots": q + 1, "observed_labels": 83,
              "unseen_slots": q + 1 - 83, "selected_original_maps": selected,
              "gauge_labels_infinity_zero_one": anchors,
              "reference_nonzero_parameters_exhausted": q - 1,
              "pair_parameter_choices_per_eligible_reference": q - 1,
              "branch_counts": dict(sorted(counts.items())),
              "conditional_exclusion": excluded, "every_trace_replayed": True,
              "survivor_examples": survivor_examples, "planted_true_case": true_case,
              "coordinate_recovery_claimed": truth is not None and true_case["status"] == "recovered"}
    if save_certificates:
        result["certificate_groups"] = groups
    return result


def third_parameter_search(maps, second_stage, parent_limit=None, progress_every=0, truth=None):
    """One further finite pair stabilizer, then propagation only; never recurse.

    Full traces are checked in memory. Per-parent digests cover each parameter,
    outcome, new signed trace, terminal contradiction and coordinate count.
    Reproduction reruns the same exhaustive finite steps and trace checks.
    """
    q = second_stage["modulus"]
    anchors = second_stage["gauge_labels_infinity_zero_one"]
    counts, coordinates, ready_counts, terminal_maps, records, examples = Counter(), Counter(), Counter(), Counter(), [], []
    eligible_total = sum(status != "rejected" for group in second_stage["certificate_groups"]
                         for _, status, _, _ in group["branches"])
    unresolved_references = second_stage["branch_counts"].get("reference_underdetermined_before_map13", 0)
    processed = 0
    true_cases = []
    normalized = triple_gauge(truth, anchors, q)[0] if truth is not None else None
    active = [i for i, mapping in enumerate(maps) if mapping]
    for group in second_stage["certificate_groups"]:
        for k, status, old_trace, old_failure in group["branches"]:
            if status == "rejected":
                continue
            if parent_limit is not None and processed >= parent_limit:
                break
            processed += 1
            values, actions = replay(maps, q, anchors, group["c"], group["reference_trace"],
                                     k, group["map13_pairs"], old_trace, old_failure)
            options = []
            for i, mapping in enumerate(maps):
                if i not in actions:
                    pairs = [(u, v) for u, v in sorted(mapping.items()) if u in values and v in values]
                    if len(pairs) == 2:
                        options.append((len(mapping), i, pairs))
            if not options:
                counts["parent_underdetermined_no_two_pair_action"] += 1
                records.append([group["c"], k, None])
                continue
            _, index, pairs = max(options)
            ready_counts[index] += 1
            local, local_coords, digest = Counter(), Counter(), hashlib.sha256()
            true_parameter = None
            if normalized is not None and all(normalized[i] == value for i, value in values.items()):
                (u, v), (w, z) = pairs
                left = pair_normalizer(normalized[u], normalized[w], q)
                right = pair_normalizer(normalized[v], normalized[z], q)
                actual = validate_map(maps[index], dict(enumerate(normalized)), q)
                middle = compose(right, compose(actual, inverse(left, q), q), q)
                assert middle[1] == middle[2] == 0
                true_parameter = middle[0] * pow(middle[3], -1, q) % q
            for parameter in range(1, q):
                branch_actions = dict(actions)
                matrix = pair_action(pairs, values, parameter, q)
                branch_actions[index] = matrix
                event = [1, index, list(matrix), 1, [pairs, parameter]]
                fitted, derived, new_trace, failure, outcome = propagate(maps, q, values, branch_actions, active)
                checked_values, checked_actions = replay(maps, q, anchors, group["c"], group["reference_trace"],
                                                        k, group["map13_pairs"], old_trace + [event] + new_trace, failure)
                assert fitted == checked_values and derived == checked_actions
                if parameter == true_parameter:
                    assert failure is None
                    assert all(normalized[i] == value for i, value in fitted.items())
                    true_cases.append({"c": group["c"], "k": k, "third_map": index,
                                       "third_parameter": parameter, "status": outcome,
                                       "forced_coordinates": len(fitted), "all_forced_values_match_truth": True})
                counts[outcome] += 1
                local[outcome] += 1
                if failure is not None:
                    terminal_maps[failure[1]] += 1
                if outcome != "rejected":
                    coordinates[len(fitted)] += 1
                    local_coords[len(fitted)] += 1
                    if len(examples) < 3:
                        examples.append({"c": group["c"], "k": k, "third_map": index,
                                         "third_parameter": parameter, "forced_coordinates": len(fitted),
                                         "known_actions": sorted(derived), "status": outcome})
                record = [parameter, outcome, new_trace, failure, len(fitted)]
                digest.update((json.dumps(record, separators=(",", ":")) + "\n").encode("utf-8"))
            assert sum(local.values()) == q - 1
            records.append([group["c"], k, index, pairs, q - 1,
                            dict(sorted(local.items())), dict(sorted(local_coords.items())), digest.hexdigest()])
            if progress_every and processed % progress_every == 0:
                print(json.dumps({"projective_third_field": q, "parents_checked": processed,
                                  "parents_total": eligible_total, "outcomes": dict(counts)}), flush=True)
        if parent_limit is not None and processed >= parent_limit:
            break
    complete = processed == eligible_total
    assert truth is None or true_cases
    return {"modulus": q, "all_original_maps_propagated": active,
            "second_stage_surviving_parent_count": eligible_total, "parents_processed": processed,
            "complete_parent_coverage": complete, "one_additional_parameter_only": True,
            "unresolved_reference_parents_before_map13": unresolved_references,
            "complete_reference_case_coverage": complete and unresolved_references == 0,
            "next_map_choice_counts": dict(sorted(ready_counts.items())),
            "nonzero_parameters_per_ready_parent": q - 1,
            "branch_counts": dict(sorted(counts.items())),
            "terminal_contradiction_map_counts": dict(sorted(terminal_maps.items())),
            "survivor_forced_coordinate_counts": dict(sorted(coordinates.items())),
            "conditional_exclusion": complete and unresolved_references == 0
                                     and not counts["underdetermined"] and not counts["recovered"]
                                     and not counts["parent_underdetermined_no_two_pair_action"],
            "every_child_trace_independently_replayed": True,
            "digest_record_schema": ["c", "k", "next_map", "two_pairs", "parameter_count", "status_counts", "survivor_coordinate_histogram", "sha256_of_all_ordered_child_records"],
            "child_digest_schema": ["parameter", "status", "new_trace", "terminal_failure", "forced_coordinate_count"],
            "per_parent_records": records, "survivor_examples": examples,
            "planted_true_children": true_cases}


def random_matrix(rng, q):
    while True:
        matrix = [rng.randrange(q) for _ in range(4)]
        if (matrix[0] * matrix[3] - matrix[1] * matrix[2]) % q:
            return canonical(matrix, q)


def dense_control(q, seed):
    rng = random.Random(seed)
    coordinates = rng.sample(range(q + 1), 83)
    labels = {value: i for i, value in enumerate(coordinates)}
    maps = [{} for _ in range(14)]
    # Condition the random fixture on sufficient observed reference and pair
    # sampling. This is an explicit stronger calibration, not Eye evidence.
    for _ in range(100):
        reference = random_matrix(rng, q)
        mapping = {u: labels[v] for u, x in enumerate(coordinates)
                   if (v := apply(reference, x, q)) in labels}
        try:
            anchors = choose_chain(mapping)
        except AssertionError:
            continue
        component = known_component(mapping, anchors[0])
        if len(component) >= 8:
            break
    else:
        raise AssertionError("dense fixture could not sample a reference component")
    u, w, v, z = rng.sample(component, 4)
    second = pair_action([[u, v], [w, z]], dict(enumerate(coordinates)), rng.randrange(1, q), q)
    matrices = {12: reference, 13: second, 6: random_matrix(rng, q)}
    for i, matrix in matrices.items():
        maps[i] = {u: labels[v] for u, x in enumerate(coordinates)
                   if (v := apply(matrix, x, q)) in labels}
    result = finite_search(maps, q, truth=coordinates, save_certificates=False)
    assert not result["conditional_exclusion"] and result["coordinate_recovery_claimed"]
    case = result["planted_true_case"]
    normalized, _ = triple_gauge(coordinates, result["gauge_labels_infinity_zero_one"], q)
    assert [case["coordinates"][str(i)] for i in range(83)] == normalized
    withheld_matrix = random_matrix(rng, q)
    withheld = {u: labels[v] for u, x in enumerate(coordinates)
                if (v := apply(withheld_matrix, x, q)) in labels}
    validate_map(withheld, dict(enumerate(normalized)), q)
    return {"modulus": q, "seed": seed, "scope": "dense random PGL partial maps; stronger than Eye sampling",
            "training_partial_map_sizes": [len(maps[i]) for i in SELECTED],
            "reference_observed_component_size": len(component),
            "map13_sampling_condition": "two distinct known source/target pairs chosen inside reference component",
            "wholly_withheld_map_size": len(withheld), "heldout_map_verified": True,
            "coordinates_unknown_during_search": True,
            "finite_search": result}


def primitive_controls(q):
    """Independent homogeneous-vector evaluation, all points of random maps."""
    rng = random.Random(8315000 + q)
    cases = 0
    for _ in range(40):
        matrix, other = random_matrix(rng, q), random_matrix(rng, q)
        for point in range(q + 1):
            x, y = (1, 0) if point == q else (point, 1)
            a, b, c, d = matrix
            numerator, denominator = (a * x + b * y) % q, (c * x + d * y) % q
            assert numerator or denominator
            expected = next((z for z in range(q) if z * denominator % q == numerator), q) if denominator else q
            assert apply(matrix, point, q) == expected
            assert apply(inverse(matrix, q), expected, q) == point
            assert apply(compose(other, matrix, q), point, q) == apply(other, expected, q)
            cases += 1
        anchors = rng.sample(range(q + 1), 3)
        values = {i: x for i, x in enumerate(anchors + [apply(matrix, x, q) for x in anchors])}
        # Source and target labels may coincide numerically as coordinates;
        # this small arithmetic dictionary is not an injective cipher lookup.
        recovered = three_point_action([[0, 3], [1, 4], [2, 5]], values, q)
        assert recovered == matrix
    return {"modulus": q, "random_matrices": 40, "all_projective_point_inverse_composition_checks": cases,
            "three_point_unique_map_checks": 40}


def sparse_random_control(q, seed):
    rng = random.Random(seed)
    coordinates = rng.sample(range(q + 1), 83)
    labels = {value: i for i, value in enumerate(coordinates)}
    maps = [{} for _ in range(14)]
    for index, width in zip(SELECTED, [25, 25, 9]):
        for _ in range(100):
            matrix = random_matrix(rng, q)
            complete = {u: labels[v] for u, x in enumerate(coordinates)
                        if (v := apply(matrix, x, q)) in labels}
            mapping = dict(sorted(rng.sample(list(complete.items()), width)))
            if index == 12:
                try:
                    choose_chain(mapping)
                except AssertionError:
                    continue
            maps[index] = mapping
            break
        else:
            raise AssertionError("sparse random fixture could not sample a chain")
    result = finite_search(maps, q, truth=coordinates, save_certificates=False)
    assert not result["conditional_exclusion"]
    return {"modulus": q, "seed": seed, "scope": "random non-affine PGL partial maps sampled25/25/9; not matched plaintext context",
            "finite_search": result}


def third_parameter_control(q, seed):
    rng = random.Random(seed)
    coordinates = rng.sample(range(q + 1), 83)
    labels = {x: i for i, x in enumerate(coordinates)}
    maps = [{} for _ in range(14)]
    for _ in range(100):
        reference = random_matrix(rng, q)
        full = {u: labels[v] for u, x in enumerate(coordinates)
                if (v := apply(reference, x, q)) in labels}
        mapping = dict(sorted(rng.sample(list(full.items()), 12)))
        try:
            anchors = choose_chain(mapping)
        except AssertionError:
            continue
        component = known_component(mapping, anchors[0])
        if len(component) >= 4:
            break
    else:
        raise AssertionError("third-parameter fixture needs a four-label reference component")
    maps[12] = mapping
    u, w, v, z = rng.sample(component, 4)
    second = pair_action([[u, v], [w, z]], dict(enumerate(coordinates)), rng.randrange(1, q), q)
    required = {u: v, w: z}
    full = {u: labels[v] for u, x in enumerate(coordinates)
            if (v := apply(second, x, q)) in labels}
    other = [(u, v) for u, v in full.items() if u not in required]
    maps[13] = dict(sorted(list(required.items()) + rng.sample(other, 10)))
    assert all(apply(second, coordinates[u], q) == coordinates[v] for u, v in maps[13].items())
    stage = finite_search(maps, q, selected=[12, 13], truth=coordinates)
    case = stage["planted_true_case"]
    assert case["k"] is not None and case["status"] == "underdetermined"
    known_labels = [int(i) for i in case["coordinates"]]
    u, w, v, z = rng.sample(known_labels, 4)
    third = pair_action([[u, v], [w, z]], dict(enumerate(coordinates)), rng.randrange(1, q), q)
    maps[11] = {u: labels[v] for u, x in enumerate(coordinates)
                if (v := apply(third, x, q)) in labels}
    # Only the planted true c,k parent is used for this positive calibration;
    # all third parameters are still enumerated without true-X inference input.
    group = next(group for group in stage["certificate_groups"] if group["c"] == case["c"])
    group = dict(group)
    group["branches"] = [branch for branch in group["branches"] if branch[0] == case["k"]]
    restricted = dict(stage, certificate_groups=[group], branch_counts={case["status"]: 1})
    audit = third_parameter_search(maps, restricted, truth=coordinates)
    assert not audit["conditional_exclusion"]
    return {"modulus": q, "seed": seed,
            "scope": "true c,k parent from unknown-X sparse12/12-edge inference; all third pair parameters enumerated on dense map11",
            "stage2_true_forced_coordinates": case["forced_coordinates"],
            "training_map_sizes": {str(i): len(m) for i, m in enumerate(maps) if m},
            "third_audit": audit}


def unresolved_reference_control(second_stage):
    assert second_stage["branch_counts"]["reference_underdetermined_before_map13"] > 0
    assert not second_stage["branch_counts"].get("underdetermined", 0)
    assert not second_stage["branch_counts"].get("recovered", 0)
    # These actual matched plants have no ready c,k child groups. Their
    # unresolved reference cases must still prevent a third-stage exclusion.
    audit = third_parameter_search([{} for _ in range(14)], dict(second_stage, certificate_groups=[]))
    assert not audit["conditional_exclusion"] and not audit["complete_reference_case_coverage"]
    return {"modulus": second_stage["modulus"],
            "unresolved_reference_parents_before_map13": audit["unresolved_reference_parents_before_map13"],
            "ready_parents": 0, "correctly_remains_incomplete": True}


def different_entry_suffix_control(q, kind, seed):
    """Actual act-then-emit decks: only the last L-1 window actions agree.

    Materialized decks, coordinate states and known-key plaintext replay are
    separately compared. Entry actions have distinct forward/inverse images
    of the fixed emission slot, so each old predecessor violates the window
    coordinate map even though all L output points obey it.
    """
    rng = random.Random(seed)
    size, top = q + int(kind == "projective"), 0
    initial = rng.sample(range(size), size)
    label_coordinate = {label: point for point, label in enumerate(initial)}
    actions, forward, backward = [], set(), set()
    while len(actions) < 26:
        matrix = random_matrix(rng, q) if kind == "projective" else canonical([rng.randrange(1, q), rng.randrange(q), 0, 1], q)
        image, preimage = apply(matrix, top, q), apply(inverse(matrix, q), top, q)
        if image == top or preimage == top or image in forward or preimage in backward:
            continue
        forward.add(image)
        backward.add(preimage)
        actions.append(matrix)
    preimage_letter = {apply(inverse(matrix, q), top, q): i for i, matrix in enumerate(actions)}
    suffix = [rng.randrange(26) for _ in range(11)]
    streams, emission_checks, plaintext_checks = [], 0, 0
    for message in range(9):
        prefix_length = 1 + message % 4
        plain = [rng.randrange(26) for _ in range(prefix_length)] + [message] + suffix
        deck, state, cipher, states = list(initial), canonical([1, 0, 0, 1], q), [], []
        for letter in plain:
            matrix = actions[letter]
            shuffled = [None] * size
            for point, label in enumerate(deck):
                shuffled[apply(matrix, point, q)] = label
            assert all(label is not None for label in shuffled)
            deck = shuffled
            state = compose(state, inverse(matrix, q), q)
            cipher.append(deck[top])
            states.append(state)
            assert label_coordinate[cipher[-1]] == apply(state, top, q)
            emission_checks += 1
        # Known-key decoder identifies the unique old-slot preimage of top;
        # it gets no plaintext crib and resets at each actual stream.
        decode_state, decoded = canonical([1, 0, 0, 1], q), []
        for card in cipher:
            old_slot = apply(inverse(decode_state, q), label_coordinate[card], q)
            letter = preimage_letter[old_slot]
            decoded.append(letter)
            decode_state = compose(decode_state, inverse(actions[letter], q), q)
            plaintext_checks += 1
        assert decoded == plain
        streams.append({"entry_action": message, "cipher": cipher,
                        "plain": plain, "start": prefix_length, "entry_state": states[prefix_length]})
    reference = streams[0]
    output_checks, predecessor_mismatches = 0, 0
    for other in streams[1:]:
        relative = compose(other["entry_state"], inverse(reference["entry_state"], q), q)
        ref_window = reference["cipher"][reference["start"]:]
        other_window = other["cipher"][other["start"]:]
        assert len(ref_window) == len(other_window) == 12
        for a, b in zip(ref_window, other_window):
            assert apply(relative, label_coordinate[a], q) == label_coordinate[b]
            output_checks += 1
        a = reference["cipher"][reference["start"] - 1]
        b = other["cipher"][other["start"] - 1]
        assert apply(relative, label_coordinate[a], q) != label_coordinate[b]
        predecessor_mismatches += 1
    observed = {card for stream in streams for card in stream["cipher"]}
    assert len(observed) <= 83
    cards = sorted(observed) + sorted(set(range(size)) - observed)[:83 - len(observed)]
    rename = {card: label for label, card in enumerate(cards)}
    lookup = [label_coordinate[card] for card in cards]
    assert len(lookup) == len(set(lookup)) == 83
    replay83 = 0
    for stream in streams:
        state, decoded = canonical([1, 0, 0, 1], q), []
        for label in [rename[card] for card in stream["cipher"]]:
            old_slot = apply(inverse(state, q), lookup[label], q)
            letter = preimage_letter[old_slot]
            decoded.append(letter)
            state = compose(state, inverse(actions[letter], q), q)
            replay83 += 1
        assert decoded == stream["plain"]
    return {"kind": kind, "modulus": q, "seed": seed, "physical_slots": size,
            "common_observed_label_lookup_size": 83, "unseen_slots": size - 83,
            "messages": 9, "window_ciphertext_length": 12,
            "matching_suffix_action_count": 11, "distinct_entry_actions": 9,
            "observed_ciphertext_labels": len(observed),
            "materialized_deck_emission_state_checks": emission_checks,
            "known_key_plaintext_replay_checks": plaintext_checks,
            "known_key_83_label_plaintext_replay_checks": replay83,
            "full_window_coordinate_map_checks": output_checks,
            "old_predecessor_map_mismatches": predecessor_mismatches,
            "first_aligned_entry_actions_differ": True,
            "scope": "Actual nine-stream planted cipher, known-key replay and suffix-only window law; no Eye plaintext or unknown-key recovery."}


def write_third_artifact(first_stage_result, audits, output):
    encoded = (json.dumps(first_stage_result, separators=(",", ":")) + "\n").encode("utf-8")
    artifact = {"status": "EXACT CONDITIONAL PROJECTIVE THREE-PARAMETER AUDIT; no plaintext",
                "first_stage_result_sha256": hashlib.sha256(encoded).hexdigest(),
                "corpus_sha256": first_stage_result["corpus_sha256"],
                "conditional_specs": first_stage_result["conditional_specs"],
                "gauge": first_stage_result["gauge"],
                "model": first_stage_result["model"],
                "window_condition": first_stage_result["window_condition"],
                "conditional_action_suffix_specs": first_stage_result["conditional_action_suffix_specs"],
                "different_entry_suffix_controls": first_stage_result["different_entry_suffix_controls"],
                "first_stage_coverage": [{"modulus": row["modulus"],
                                          "reference_nonzero_parameters_exhausted": row["reference_nonzero_parameters_exhausted"],
                                          "branch_counts": row["branch_counts"]}
                                         for row in first_stage_result["all14_two_parameter_extension"]],
                "third_parameter_positive_controls": first_stage_result["third_parameter_positive_controls"],
                "unresolved_reference_controls": first_stage_result["unresolved_reference_controls"],
                "finite_audits": audits,
                "scope": "Exhausts the declared c,k and one further pair-stabilizer parameter under all14 conditional windows; never branches again.",
                "reproduce": "python scripts/projective_coordinate_probe.py --third-stage --third-output results/projective_coordinate_third.json",
                "limits": first_stage_result["limits"]}
    output.write_text(json.dumps(artifact, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    return artifact


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--third-stage", action="store_true")
    parser.add_argument("--third-output", type=Path, default=ROOT / "results/projective_coordinate_third.json")
    args = parser.parse_args()
    sequences, specs = source.load_contexts()
    maps = [entry["mapping"] for entry in source.partial_maps(sequences, specs)]
    primitives = [primitive_controls(q) for q in [83, 101]]
    dense = [dense_control(q, 8316000 + q) for q in [83, 101]]
    matched = []
    for q in [83, 101]:
        plant = source.action_plant(sequences, specs, q, 8310100 + q)
        planted_maps = [entry["mapping"] for entry in source.partial_maps(plant["ciphertext"], specs)]
        result = finite_search(planted_maps, q, truth=plant["true_normalized_coordinates"], save_certificates=False)
        assert not result["conditional_exclusion"]
        matched.append({"modulus": q, "seed": plant["seed"], "observed_label_count": plant["observed_label_count"],
                        "scope": "existing audited affine GAK plants embedded in PGL; all nine lengths and registered equal words",
                        "finite_search": result})
    sparse_controls = [sparse_random_control(q, 8317000 + q) for q in [83, 101]]
    third_controls = [third_parameter_control(q, 8318000 + q) for q in [83, 101]]
    suffix_controls = [different_entry_suffix_control(q, kind, 8320000 + q + 1000 * (kind == "projective"))
                       for q in [83, 101] for kind in ["affine", "projective"]]
    eye = [finite_search(maps, q, anchors=[79, 63, 31]) for q in [83, 101]]
    all_maps = [finite_search(maps, q, anchors=[79, 63, 31], selected=list(range(14))) for q in [83, 101]]
    # Full two-parameter certificates are already saved above. The extension
    # adds no new guesses and duplicates their coverage, so save summary only.
    all_map_summaries = [{k: v for k, v in row.items() if k != "certificate_groups"} for row in all_maps]
    third = [third_parameter_search(maps, row, progress_every=500) for row in all_maps] if args.third_stage else []
    result = {"status": "CONDITIONAL FINITE PROJECTIVE COORDINATE PROBE; no plaintext",
              "model": "One injective X[0..82] in P1(Fq), with arbitrary unseen slots; each conditional window has a nonsingular Mobius action.",
              "gauge": "Global projective normalization of three distinct labels to infinity,0,1; initial top stays unconstrained.",
              "infinity_encoding": "For field q, infinity is the integer q, matrices have field entries0..q-1.",
              "conditional_specs": specs,
              "window_condition": "For each L-output window only its last L-1 plaintext actions must match; the first output is the predecessor/fixed-slot reference for that shared suffix, and entry actions may differ.",
              "conditional_action_suffix_specs": [{"map": i, "reference": [s["reference"][0], s["reference"][1] + 1],
                                                    "other": [s["other"][0], s["other"][1] + 1], "length": s["length"] - 1}
                                                   for i, s in enumerate(specs)],
              "different_entry_suffix_controls": suffix_controls,
              "partial_map_sizes": [len(mapping) for mapping in maps],
              "selected_original_maps": SELECTED,
              "corpus_sha256": hashlib.sha256((ROOT / "data/derived/messages.json").read_bytes()).hexdigest(),
              "primitive_controls": primitives, "dense_hidden_coordinate_controls": dense,
              "sparse_random_projective_controls": sparse_controls,
              "third_parameter_positive_controls": third_controls,
              "matched_affine_subgroup_controls": matched, "eye": eye,
              "unresolved_reference_controls": [unresolved_reference_control(row["finite_search"]) for row in matched],
              "all14_two_parameter_extension": all_map_summaries,
              "trace_schema": {"coordinate_event": [0, "label", "value", "map", "known_start", "inverse_flag"],
                               "derived_action_event": [1, "map", "canonical_matrix_abcd", "kind2_three_pairs_or1_pair_parameter", "proof"],
                               "branch": ["k", "status", "suffix_events", "failure_or_null"],
                               "failure": ["kind0_inconsistency_or1_injectivity", "map", "known_start", "target", "inverse_flag", "forced_value", "old_value_or_colliding_label"]},
              "limits": ["Only equal action suffixes are assumed; entry-action equality is unnecessary and output motifs do not establish the correspondence.",
                         "A passing or incomplete necessary-coordinate search does not recover plaintext or per-letter actions.",
                         "Unknown different label/deck lookups per message lie outside this common lookup test.",
                         "No evidence attributes this higher-capacity projective mechanism to the Eye author."]}
    output = ROOT / "results/projective_coordinate_probe.json"
    # Compact certificate arrays keep the fully replayable finite proof small.
    output.write_text(json.dumps(result, separators=(",", ":")) + "\n", encoding="utf-8", newline="\n")
    if args.third_stage:
        write_third_artifact(result, third, args.third_output)
    print(json.dumps({"eye": [{"q": row["modulus"], "counts": row["branch_counts"],
                               "excluded": row["conditional_exclusion"]} for row in eye],
                      "dense_recovered": [row["finite_search"]["coordinate_recovery_claimed"] for row in dense],
                      "matched_true_status": [row["finite_search"]["planted_true_case"]["status"] for row in matched],
                      "third_stage": [{"q": row["modulus"], "counts": row["branch_counts"],
                                       "excluded": row["conditional_exclusion"]} for row in third]}, indent=2))


if __name__ == "__main__":
    main()
