"""Use two gauged F83 solutions to build vector-translation witnesses."""

import argparse
import json
import math
import resource
from collections import defaultdict
from itertools import combinations
from time import process_time

from commute_linear import (
    BudgetReached, checkpoint, evaluate, gauged_forms, independent_collisions, prefix_system,
    scalar_witness,
)
from run_commute import (
    CATALOGUE_CPU, PRIME, RESULTS, TARGET, catalogue_inputs, eye_inputs, save,
)
from graph import action_words, build_graph, replay_incidence

SCOPE = "anchor"


def minimize_expected_equalities(forms, goals, prime):
    """Choose each coefficient minimizing the number of newly determined equalities."""
    constraints = defaultdict(list)
    for i, j in goals:
        diff = tuple((a - b) % prime for a, b in zip(forms[i], forms[j]))
        last = next((col for col in range(len(diff) - 1, 0, -1) if diff[col]), 0)
        if not last:
            assert diff[0], "the normalized equality is unavoidable"
            continue
        scale = -pow(diff[last], -1, prime)
        constraints[last].append((scale * diff[0] % prime,
                                  tuple((col - 1, scale * c % prime)
                                        for col, c in enumerate(diff[1:last], 1) if c)))
    free = []
    for col in range(1, len(forms[0])):
        forbidden = [0] * prime
        for constant, terms in constraints[col]:
            at = (constant + sum(c * free[i] for i, c in terms)) % prime
            forbidden[at] += 1
        free.append(min(range(prime), key=lambda parameter: forbidden[parameter]))
    return evaluate(forms, free, prime)


def injective_vectors(forms, prime):
    pairs = tuple(combinations(range(1, len(forms)), 2))
    first = minimize_expected_equalities(forms, pairs, prime)
    still_equal = [(i, j) for i, j in pairs if first[i] == first[j]]
    assert len(still_equal) <= len(pairs) // prime and len(still_equal) < prime
    second = minimize_expected_equalities(forms, still_equal, prime)
    assert all(second[i] != second[j] for i, j in still_equal)
    assert len(set(zip(first[1:], second[1:]))) == len(forms) - 1
    return first, second, len(still_equal)


def make_witness(forms, cards, words, rows, prime):
    first, second, collisions = injective_vectors(forms, prime)
    start_a, coord_a, shifts_a = scalar_witness(first, cards, words, rows, prime)
    start_b, coord_b, shifts_b = scalar_witness(second, cards, words, rows, prime)
    return ((start_a, start_b), {g: (coord_a[g], coord_b[g]) for g in cards},
            {a: (shifts_a[a], shifts_b[a]) for a in shifts_a}), collisions


def replay(witness, words, rows, prime):
    """Replay a full square deck of distinct cards independently of the scalar solver."""
    (start_u, start_v), coordinates, shifts = witness
    assert len(set(coordinates.values())) == len(coordinates)
    assert set(coordinates) == set().union(*rows)
    assert set(shifts) == set().union(*words)
    a, b = next(move for move in shifts.values() if any(move))
    assert any((a * v - b * u) % prime for u, v in shifts.values())
    label_base = max(coordinates) + 1
    reset = [[label_base + u * prime + v for v in range(prime)] for u in range(prime)]
    for glyph, (u, v) in coordinates.items():
        reset[u][v] = glyph
    assert len(set().union(*reset)) == prime ** 2
    forward_observations = reverse_incidences = 0
    for word, row in zip(words, rows):
        deck = reset
        for t, (op, glyph) in enumerate(zip(word, row), 1):
            u, v = shifts[op]
            row_order = deck[u:] + deck[:u]
            deck = [line[v:] + line[:v] for line in row_order] if v else row_order
            assert deck[start_u][start_v] == glyph
            x, y = start_u, start_v
            for action in reversed(word[:t]):
                forward_u, forward_v = shifts[action]
                x += forward_u
                y += forward_v
                reverse_incidences += 1
            assert reset[x % prime][y % prime] == glyph
            forward_observations += 1
    return {"physical_sites": prime ** 2, "orbit_rank": 2, "named_glyphs": len(coordinates),
            "forward_observations": forward_observations, "reverse_incidences": reverse_incidences}


def controls():
    cards = tuple(range(5))
    # The gauge makes every scalar assignment collide, but no specific pair must collide.
    forms = ((0, 0), (0, 0), (1, 0), (0, 1), (1, 1), (2, 3))
    assert all(len(set(evaluate(forms, (b,), 5)[1:])) < 5 for b in range(5))
    words = ((0, 1, 2, 3, 4),)
    rows = (cards,)
    witness, count = make_witness(forms, cards, words, rows, 5)
    assert count > 0
    return {"first_column_equal_pairs": count, "witness": witness,
            "physical_replay": replay(witness, words, rows, 5)}


def run_catalogue(catalogue):
    start = process_time()
    previous = {suffix: json.loads((RESULTS / f"{catalogue}{suffix}.json").read_text())
                for suffix in ("", "_short", "_intervals", "_patterns", "_integer", "_packing",
                               "_connectivity", "_cover", "_lower_bound", "_border")}
    audit = json.loads((RESULTS / "receipt_replay.json").read_text())[catalogue]["cpu_seconds"]
    remaining = math.floor(CATALOGUE_CPU - audit - sum(item["cpu_seconds"] for item in previous.values()))
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
    deadline = start + remaining - 10
    framed, csv = eye_inputs()
    _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
    rows = tuple(row[1:] for row in framed)
    csv_rows = tuple(row[1:] for row in csv)
    finite = previous["_cover"]["scopes"][SCOPE]
    assert finite["new_upper_bound"] == 9
    data = {"catalogue": catalogue, "capped": False, "cases": []}
    try:
        for assessment in finite["attempts"]:
            checkpoint(deadline)
            assert assessment["status"] == "EXHAUSTED"
            subset = assessment["patterns"]
            selected = tuple(patterns[i] for i in subset)
            primary = build_graph(framed, selected, SCOPE, TARGET, False)
            other = replay_incidence(csv, selected, SCOPE, TARGET, False)
            assert primary.labels == other.labels and primary.components[TARGET] == (TARGET,)
            words = action_words(framed, primary.labels)
            other_words = action_words(csv, other.labels)
            system, cards, _ = prefix_system(words, rows, PRIME, deadline)
            forced, _ = independent_collisions(other_words, csv_rows, cards, PRIME)
            assert not forced
            forms = gauged_forms(system, PRIME)
            witness, count = make_witness(forms, cards, words, rows, PRIME)
            certified = replay(witness, other_words, csv_rows, PRIME)
            data["cases"].append({"patterns": subset, "first_column_equal_pairs": count,
                                  "witness": witness, "replay": certified})
    except BudgetReached:
        data["capped"] = True
    if len(data["cases"]) == len(finite["attempts"]):
        data["exact_maximum_patterns_in_rank_two"] = 10
    data["cpu_seconds"] = process_time() - start
    save(f"{catalogue}_vector", data)
    print(catalogue, len(data["cases"]), [record["first_column_equal_pairs"] for record in data["cases"]],
          data["cpu_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "september_100_3", "constructive_100_2"))
    stage = parser.parse_args().stage
    if stage == "controls":
        save("vector_controls", controls())
    else:
        run_catalogue(stage)
