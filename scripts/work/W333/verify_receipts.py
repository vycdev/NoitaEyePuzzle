"""Replay serialized W333 certificates by suffix accumulation and physical card movement."""

import argparse
import json
from collections import Counter, defaultdict
from itertools import combinations
from time import process_time

from run_commute import PRIME, RECIPES, RESULTS, TARGET, catalogue_inputs, eye_inputs, replay_decks, save
from graph import action_words, replay_incidence


def load(name):
    return json.loads((RESULTS / f"{name}.json").read_text())


def coefficients(certificate, words, rows, modulus):
    """Collect each action's coefficient from suffix sums of observation weights."""
    data = defaultdict(dict)
    for p, t, weight in certificate["terms"]:
        assert 0 <= p < len(words) and 1 <= t <= len(words[p]) and weight
        assert t not in data[p]
        data[p][t] = weight
    glyph_weights = Counter()
    action_weights = Counter()
    start_weight = 0
    for p, ledger in data.items():
        running = 0
        for t in range(max(ledger), 0, -1):
            weight = ledger.get(t, 0)
            running += weight
            glyph_weights[rows[p][t - 1]] += weight
            action_weights[words[p][t - 1]] -= running
        start_weight -= running
    normalize = (lambda x: x % modulus) if modulus else (lambda x: x)
    assert not normalize(start_weight)
    assert all(not normalize(x) for x in action_weights.values())
    first, second = certificate["cards"]
    assert first != second
    found = {g: normalize(x) for g, x in glyph_weights.items() if normalize(x)}
    assert found == {first: 1, second: normalize(-1)}
    return len(certificate["terms"])


def verify_classes(groups, certs):
    edges = defaultdict(set)
    for c in certs:
        u, v = c["cards"]
        edges[u].add(v)
        edges[v].add(u)
    seen = set()
    recovered = set()
    for node in sorted(edges):
        if node in seen:
            continue
        reached = {node}
        todo = [node]
        while todo:
            for other in edges[todo.pop()] - reached:
                reached.add(other)
                todo.append(other)
        seen.update(reached)
        recovered.add(tuple(sorted(reached)))
    assert recovered == {tuple(group) for group in groups}
    return sum(len(group) * (len(group) - 1) // 2 for group in groups)


def witness(witness_value, words, rows):
    start, coordinate, shift = witness_value
    coordinate = {int(k): v for k, v in coordinate.items()}
    shift = {int(k): v for k, v in shift.items()}
    assert set(coordinate) == set().union(*rows)
    assert set(coordinate.values()) == set(range(PRIME))
    assert set(shift) == set().union(*words)
    physical = {label: tuple((s + delta) % PRIME for s in range(PRIME))
                for label, delta in shift.items()}
    reset_label = max(shift) + 1
    physical[reset_label] = tuple(g for g in sorted(coordinate, key=coordinate.get))
    labels = {g: i for i, g in enumerate(sorted(coordinate))}
    reset = physical[reset_label]
    physical[reset_label] = tuple(labels[g] for g in reset)
    return replay_decks(words, rows, (0,) * len(rows), physical, labels, start, reset_label)


def sparse_words(csv, links):
    groups = {(p, t): {(p, t)} for p, row in enumerate(csv) for t in range(len(row))}
    for a, b in links:
        group = groups[a] | groups[b]
        for cell in group:
            groups[cell] = group
    return action_words(csv, {cell: min(bundle) for cell, bundle in groups.items()})


def verify_catalogue(catalogue, framed, csv):
    started = process_time()
    rows = tuple(row[1:] for row in csv)
    _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
    full, short, intervals, limits, integral, packing = (
        load(catalogue + suffix) for suffix in ("", "_short", "_intervals", "_patterns", "_integer", "_packing")
    )
    results = {}
    for scope in ("all", "anchor"):
        counts = Counter()

        def working(indices):
            return replay_incidence(csv, tuple(patterns[i] for i in indices), scope, TARGET, False)

        inc = working(range(len(patterns)))
        words = action_words(csv, inc.labels)
        finite = full if scope == "all" else short["scopes"][scope]
        plain = finite["certificates"]
        counts["field_certificates"] = len(plain)
        assert verify_classes(finite["forced_equalities"], plain) == finite["forced_pairs"]
        counts["field_terms"] = sum(coefficients(cert, words, rows, PRIME) for cert in plain)
        assert counts["field_terms"] == finite["replayed_original_row_terms"]
        ints = integral["scopes"][scope]
        integer_certs = ints["integer_certificates"]
        counts["integer_certificates"] = len(integer_certs)
        assert verify_classes(ints["integer_forced_equalities"], integer_certs) == ints["integer_forced_pairs"]
        counts["integer_terms"] = sum(coefficients(cert, words, rows, None) for cert in integer_certs)
        assert counts["integer_terms"] == ints["integer_replayed_terms"]
        for cert in short["scopes"][scope]["single_link_certificates"]:
            a, b = map(tuple, cert["cells"])
            assert inc.origins(a, b) == {tuple(source) for source in cert["origins"]}
            coefficients(cert, sparse_words(csv, [(a, b)]), rows, PRIME)
            counts["single_link_replays"] += 1
        for selected in intervals["scopes"][scope].get("selected", []):
            coefficients(selected["certificate"], words, rows, PRIME)
            counts["interval_replays"] += 1
        if catalogue == "january_50_5":
            small = load("january_link_minimum")["scopes"][scope]["minimum"]
            links = []
            for link in small["links"]:
                a, b = map(tuple, link["cells"])
                assert inc.origins(a, b) == {tuple(source) for source in link["origins"]}
                links.append((a, b))
            coefficients(small["certificate"], sparse_words(csv, links), rows, PRIME)
            counts["shortest_january_links"] = len(links)
        bound = limits["scopes"][scope]
        for core in bound["cores"]:
            original = working(core["patterns"])
            coefficients(core, action_words(csv, original.labels), rows, PRIME)
            counts["checked_pattern_cores"] += 1
        for row in (bound["completion_attempts"], packing["scopes"][scope].get("attempts", [])):
            for attempt in row:
                if attempt["status"] == "FEASIBLE":
                    subset = working(attempt["patterns"])
                    counts["witness_observations"] += witness(attempt["witness"], action_words(csv, subset.labels), rows)
        if catalogue != "january_50_5" and scope == "anchor":
            cover = load(f"{catalogue}_cover")["scopes"][scope]
            assert {tuple(i["patterns"]) for i in cover["attempts"]} == {
                tuple(group) for group in bound["collision_free_maxima"]
            }
            for attempt in cover["attempts"]:
                assert attempt["status"] == "EXHAUSTED"
                for route in ("primary", "independent"):
                    outcome = attempt[route]
                    dimension = outcome["dimension"]
                    assert outcome["possible_assignments"] == PRIME ** dimension
                    if dimension >= 2:
                        assert outcome["blocked_heads"] + outcome["planes_checked"] == PRIME ** (dimension - 2)
                    else:
                        assert outcome["literal_assignments"] == outcome["possible_assignments"]
                counts["covered_maximum_masks"] += 1
            lower = load(f"{catalogue}_lower_bound")
            for attempt in lower["transfers"] + lower["attempts"]:
                if attempt.get("status", "FEASIBLE") == "FEASIBLE":
                    subset = working(attempt["patterns"])
                    counts["witness_observations"] += witness(attempt["witness"], action_words(csv, subset.labels), rows)
        results[scope] = counts
    return {"scopes": results, "cpu_seconds": process_time() - started}


def check_cover(outcome):
    dimension = outcome["dimension"]
    assert outcome["possible_assignments"] == PRIME ** dimension
    if dimension >= 2:
        assert outcome["blocked_heads"] + outcome["planes_checked"] == PRIME ** (dimension - 2)
    else:
        assert outcome["literal_assignments"] == outcome["possible_assignments"]


def vector_witness(record, words, rows):
    start, coordinate, shift = record
    coords = {int(glyph): tuple(site) for glyph, site in coordinate.items()}
    moves = {int(label): tuple(delta) for label, delta in shift.items()}
    assert len(set(coords.values())) == len(coords) == PRIME
    assert set(moves) == set().union(*words)
    count = 0
    for word, row in zip(words, rows):
        positions = coords.copy()
        for action, glyph in zip(word, row):
            u, v = moves[action]
            positions = {g: ((x - u) % PRIME, (y - v) % PRIME) for g, (x, y) in positions.items()}
            assert positions[glyph] == tuple(start)
            count += 1
    return count


def verify_extensions(catalogue, framed, csv):
    started = process_time()
    _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
    rows = tuple(row[1:] for row in csv)
    side_reset = load(f"{catalogue}_side_reset")
    counts = Counter()
    for scope, status in side_reset.get("scopes", {}).items():
        incidence = replay_incidence(csv, patterns, scope, TARGET, False)
        words = action_words(csv, incidence.labels)
        tagged = tuple(tuple((p % 2, glyph) for glyph in row) for p, row in enumerate(rows))
        for info in status["sides"].values():
            if "certificate" in info:
                proof = info["certificate"]
                proof["cards"] = list(map(tuple, proof["cards"]))
                assert coefficients(proof, words, tagged, PRIME) == info["replayed_terms"]
                counts["side_reset_certificates"] += 1
    if catalogue == "january_50_5":
        for selected in load("january_link_minimum")["scopes"].values():
            record = selected["minimum"]
            links = [(tuple(link["cells"][0]), tuple(link["cells"][1])) for link in record["links"]]
            assert all(link["coefficient"] == 1 for link in record["links"])
            modulo = record["certificate"]
            lifted = {"cards": modulo["cards"],
                      "terms": [[p, t, w if w <= PRIME // 2 else w - PRIME]
                                for p, t, w in modulo["terms"]]}
            coefficients(lifted, sparse_words(csv, links), rows, None)
            counts["short_integer_link_replays"] += 1
    if catalogue != "january_50_5":
        def working(indices):
            incidence = replay_incidence(csv, tuple(patterns[i] for i in indices), "anchor", TARGET, False)
            return action_words(csv, incidence.labels)

        vector = load(f"{catalogue}_vector")
        for result in vector["cases"]:
            replayed = vector_witness(result["witness"], working(result["patterns"]), rows)
            assert replayed == result["replay"]["forward_observations"]
            counts["vector_witnesses"] += 1
            counts["vector_observations"] += replayed
        border = load(f"{catalogue}_border")
        for core in border["new_cores"]:
            coefficients(core, working(core["patterns"]), rows, PRIME)
            counts["new_pattern_cores"] += 1
        if border.get("collision_free") is not None:
            old = load(f"{catalogue}_patterns")["scopes"]["anchor"]
            masks = [sum(1 << i for i in core["patterns"]) for core in old["cores"] + border["new_cores"]]
            collision_free = []
            for subset in combinations(range(len(patterns)), 9):
                mask = sum(1 << i for i in subset)
                if all(mask & core != core for core in masks):
                    collision_free.append(list(subset))
            assert collision_free == border["collision_free"]
            counts["checked_nine_pattern_census"] = border["subset_menu"]
        for attempt in border["attempts"]:
            if attempt["status"] == "EXHAUSTED":
                cover = attempt["projections"][-1]
                check_cover(cover["primary"])
                check_cover(cover["independent"])
                counts["border_covers"] += 1
            elif attempt["status"] == "FEASIBLE":
                counts["border_observations"] += witness(attempt["witness"], working(attempt["patterns"]), rows)
    return {"verified": counts, "cpu_seconds": process_time() - started}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--extensions", action="store_true")
    extensions = parser.parse_args().extensions
    framed, csv = eye_inputs()
    verifier = verify_extensions if extensions else verify_catalogue
    result = {name: verifier(name, framed, csv) for name in RECIPES}
    save("receipt_replay_extensions" if extensions else "receipt_replay", result)
    for name, record in result.items():
        print(name, record)
