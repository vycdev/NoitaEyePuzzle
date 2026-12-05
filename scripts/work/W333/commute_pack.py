"""Construct an injective completion by separating independent displacement components."""

import argparse
import json
import math
import resource
from collections import Counter, defaultdict
from dataclasses import dataclass
from itertools import combinations, product
from random import Random
from time import process_time

from commute_linear import (
    BudgetReached, checkpoint, dense_rref, difference_rows, find_injective, replay_deck, scalar_witness,
)
from run_commute import (
    CATALOGUE_CPU, PRIME, RECIPES, RESULTS, TARGET, catalogue_inputs, eye_inputs, save,
)
from graph import action_words, build_graph, replay_incidence

SHAPE_LIMITS = (1, 4, 12)
SUBSET_CPU = 30
SCOPE_CPU = 240


@dataclass(frozen=True)
class Component:
    forms: dict
    active: tuple
    deferred: tuple
    coefficients: tuple


def peel(forms):
    """Reserve independent coefficient adjustments for deferred visible glyphs."""
    active = set(forms) - {0}
    dimension = len(next(iter(forms.values())))
    deferred = []
    while True:
        for coefficient in range(1, dimension):
            movable = [var for var in sorted(active) if forms[var][coefficient]]
            if len(movable) == 1:
                active.remove(movable[0])
                deferred.append((movable[0], coefficient))
                break
        else:
            break
    kept = tuple(i for i in range(1, dimension) if any(forms[var][i] for var in active))
    return Component(forms, tuple(sorted(active)), tuple(deferred), kept)


def components(words, rows, cards, prime):
    matrix = difference_rows(words, rows, cards, prime)
    graph = {i: {i} for i in range(len(cards) + 1)}
    for row in matrix:
        support = [i for i, value in enumerate(row) if value]
        if support:
            merged = set().union(*(graph[i] for i in support))
            for i in merged:
                graph[i] = merged
    buckets = defaultdict(list)
    for row in matrix:
        var = next((i for i, value in enumerate(row) if value), None)
        if var is not None:
            buckets[min(graph[var])].append(row)
    factors = []
    for root, connected in graph.items():
        if root != min(connected):
            continue
        variables = sorted(connected)
        matrix = [[row[i] for i in variables] + [0] for row in buckets[root]]
        glyphs = [i for i, var in enumerate(variables) if var]
        width = len(variables)
        if len(glyphs) >= 2:
            for at, val in zip(glyphs[:2], (0, 1)):
                anchor = [0] * (width + 1)
                anchor[at], anchor[-1] = 1, val
                matrix.append(anchor)
        reduced, pivots = dense_rref(matrix, width, prime)
        free = sorted(set(range(width)) - set(pivots))
        forms = {variables[col]: (0, *(int(col == i) for i in free)) for col in free}
        forms.update({variables[col]: (row[-1], *(-row[i] % prime for i in free))
                      for col, row in zip(pivots, reduced)})
        factors.append(peel(forms))
    return sorted(factors, key=lambda f: (-len(f.active), min(f.forms)))


def value(form, parameters, prime):
    return sum(a * b for a, b in zip(form, (1, *parameters))) % prime


def active_forms(component):
    return tuple(tuple(component.forms[var][i] for i in (0, *component.coefficients))
                 for var in component.active)


def shape_search(component, limit, prime, rng, deadline):
    active = active_forms(component)
    full_width = len(next(iter(component.forms.values()))) - 1
    dimension = len(component.coefficients)
    shapes = {}

    def remember(parameters, coords):
        if coords not in shapes:
            full = [0] * full_width
            for i, coefficient in zip(component.coefficients, parameters):
                full[i - 1] = coefficient
            shapes[coords] = tuple(full)

    if dimension <= 2:
        for i, choice in enumerate(product(range(prime), repeat=dimension)):
            if i % 64 == 0:
                checkpoint(deadline)
            coords = tuple(value(form, choice, prime) for form in active)
            if len(set(coords)) == len(coords):
                remember(choice, coords)
                if len(shapes) == limit:
                    break
        return tuple(shapes.items())

    try:
        first, _ = find_injective(((0,) * (dimension + 1), *active), prime,
                                  min(deadline, process_time() + 3))
        if first is not None:
            remember(first, tuple(value(form, first, prime) for form in active))
            if limit == 1:
                return tuple(shapes.items())
    except BudgetReached:
        checkpoint(deadline)

    influences = [tuple(form[i] for form in active) for i in range(1, dimension + 1)]
    changes = []
    collision_choices = defaultdict(list)
    for coefficient, effects in enumerate(influences):
        to_check = []
        for i, j in combinations(range(len(active)), 2):
            delta = (effects[i] - effects[j]) % prime
            if delta:
                to_check.append((i, j, pow(delta, -1, prime)))
                collision_choices[i, j].append(coefficient)
        changes.append(to_check)

    for _ in range(8):
        parameters = [rng.randrange(prime) for _ in range(dimension)]
        coords = [value(form, parameters, prime) for form in active]
        for step in range(3000):
            if step % 16 == 0:
                checkpoint(deadline)
            by_coordinate = defaultdict(list)
            for i, coordinate in enumerate(coords):
                by_coordinate[coordinate].append(i)
            collisions = [pair for members in by_coordinate.values() for pair in combinations(members, 2)]
            if not collisions:
                remember(parameters, tuple(coords))
                if len(shapes) == limit:
                    return tuple(shapes.items())
                break
            choices = collision_choices[rng.choice(collisions)]
            if not choices:
                return tuple(shapes.items())
            sample = rng.sample(choices, min(3, len(choices)))
            proposals = []
            for coefficient in sample:
                cost = [0] * prime
                for i, j, inv in changes[coefficient]:
                    cost[(coords[j] - coords[i]) * inv % prime] += 1
                least = min(cost[1:])
                delta = rng.choice([delta for delta in range(1, prime) if cost[delta] == least])
                proposals.append((least - cost[0], coefficient, delta))
            _, coefficient, delta = min(proposals) if rng.random() >= 0.02 else rng.choice(proposals)
            parameters[coefficient] = (parameters[coefficient] + delta) % prime
            coords = [(v + delta * change) % prime for v, change in zip(coords, influences[coefficient])]
    return tuple(shapes.items())


def pack(shape_lists, prime, deadline=float("inf")):
    """Pack occupied sites as bitsets, retaining a corresponding affine transform."""
    arena = (1 << prime) - 1

    def visit(i, used):
        checkpoint(deadline)
        if i == len(shape_lists):
            return ()
        seen = set()
        distinct_scales = range(1, prime) if i else (1,)
        offsets = range(prime) if i else (0,)
        for coordinates, parameters in shape_lists[i]:
            for scale in distinct_scales:
                bits = sum(1 << (scale * coordinate % prime) for coordinate in coordinates)
                for offset in offsets:
                    transformed = ((bits << offset) | (bits >> (prime - offset))) & arena
                    if transformed & used or transformed in seen:
                        continue
                    seen.add(transformed)
                    result = visit(i + 1, used | transformed)
                    if result is not None:
                        return ((scale, offset, parameters), *result)
        return None

    return visit(0, 0)


def restore(factors, packed, prime):
    """Place deferred glyphs in leftover slots, then materialize all coordinates."""
    placement = [(scale, offset, list(params))
                 for scale, offset, params in packed]
    taken = set()
    for component, (scale, offset, parameters) in zip(factors, placement):
        for var in component.active:
            site = (scale * value(component.forms[var], parameters, prime) + offset) % prime
            assert site not in taken
            taken.add(site)
    available = iter(sorted(set(range(prime)) - taken))
    coordinates = {}
    for component, (scale, offset, parameters) in zip(factors, placement):
        inverse = pow(scale, -1, prime)
        for glyph, coefficient in reversed(component.deferred):
            free_site = next(available)
            desired = (free_site - offset) * inverse % prime
            form = component.forms[glyph]
            currency = value(form, parameters, prime)
            change = (desired - currency) * pow(form[coefficient], -1, prime) % prime
            parameters[coefficient - 1] = (parameters[coefficient - 1] + change) % prime
        coordinates.update({var: (scale * value(f, parameters, prime) + offset) % prime
                            for var, f in component.forms.items()})
    values = tuple(coordinates[i] for i in range(len(coordinates)))
    assert set(values[1:]) == set(range(prime))
    norm = pow(values[2] - values[1], -1, prime)
    return tuple((v - values[1]) * norm % prime for v in values)


def solve(factors, seed, prime, deadline, attempts):
    for limit in SHAPE_LIMITS:
        rng = Random(seed + limit)
        alternatives = []
        for component in factors:
            alternatives.append(shape_search(component, limit, prime, rng, deadline))
            if not alternatives[-1]:
                break
        attempts.append({"limit": limit, "shape_counts": [len(shapes) for shapes in alternatives]})
        if len(alternatives) < len(factors) or not alternatives[-1]:
            continue
        packing = pack(alternatives, prime, deadline)
        if packing is not None:
            return restore(factors, packing, prime)
    return None


def controls():
    forms = {0: (0, 0, 1), 1: (0, 1, 0), 2: (0, 1, 1), 3: (0, 0, 0),
             4: (1, 0, 0), 5: (2, 0, 0)}
    component = peel(forms)
    assert component.deferred == ((2, 2), (1, 1)) and component.active == (3, 4, 5)
    assert restore((component,), ((1, 0, (0, 0)),), 5)[1:3] == (0, 1)
    results = Counter()
    prime = 7
    for x, y in combinations(range(2, prime), 2):
        first = (0, 1, x, y)
        for z in range(2, prime):
            second = (0, 1, z)
            packed = pack((((first, ()),), ((second, ()),)), prime)
            exact = any(set(first).isdisjoint((scale * i + offset) % prime for i in second)
                        for scale in range(1, prime) for offset in range(prime))
            assert (packed is not None) == exact
            results["possible" if exact else "impossible"] += 1
    assert results["possible"] and results["impossible"]
    words = ((0, 1, 1), (2, 3))
    rows = ((0, 1, 2), (3, 4))
    deck = tuple(range(5))
    factors = components(words, rows, deck, 5)
    attempts = []
    values = solve(factors, 33350, 5, float("inf"), attempts)
    witness = scalar_witness(values, deck, words, rows, 5)
    return {"peels": component.deferred, "packing_menu": results,
            "translation_plant": replay_deck(witness, words, rows, 5)}


def candidate_subsets(maxima, maximum):
    selected = [tuple(group) for group in maxima[:6]]
    for size in range(maximum, max(0, maximum - 3), -1):
        yield from sorted({subset for group in selected for subset in combinations(group, size)})[:6]


def run_scope(framed, csv, patterns, scope, pattern_result, scope_id, deadline):
    if "maximum_commuting_feasible" in pattern_result:
        return {"already_witnessed": pattern_result["maximum_commuting_feasible"]}
    maximum = pattern_result["collision_free_maximum"]
    attempts = []
    data = {"upper_bound": maximum, "attempts": attempts}
    rows = tuple(row[1:] for row in framed)
    other_rows = tuple(row[1:] for row in csv)
    cards = tuple(sorted(set().union(*rows)))
    scope_stop = min(deadline, process_time() + SCOPE_CPU)
    for i, subset in enumerate(candidate_subsets(pattern_result["collision_free_maxima"], maximum)):
        if process_time() >= scope_stop:
            data["scope_capped"] = True
            break
        begin = process_time()
        stop = min(scope_stop, begin + SUBSET_CPU)
        selected = tuple(patterns[index] for index in subset)
        primary = build_graph(framed, selected, scope, TARGET, False)
        incidence = replay_incidence(csv, selected, scope, TARGET, False)
        assert primary.labels == incidence.labels and primary.components[TARGET] == (TARGET,)
        words = action_words(framed, primary.labels)
        other_words = action_words(csv, incidence.labels)
        factors = components(words, rows, cards, PRIME)
        seed = 33350 + scope_id * 1000 + i * 20
        attempt = {"patterns": subset, "seed_base": seed, "shape_rounds": [], "status": "UNKNOWN",
                   "factors": [[len(f.forms), len(f.active), len(f.deferred), len(f.coefficients)]
                               for f in factors if len(f.forms) > 1]}
        try:
            values = solve(factors, seed, PRIME, stop, attempt["shape_rounds"])
            if values is not None:
                witness = scalar_witness(values, cards, words, rows, PRIME)
                attempt.update({"status": "FEASIBLE", "witness": witness,
                                "replay": replay_deck(witness, other_words, other_rows, PRIME)})
                data["witnessed_lower_bound"] = len(subset)
        except BudgetReached:
            attempt["capped"] = True
        attempt["cpu_seconds"] = process_time() - begin
        attempts.append(attempt)
        if attempt["status"] == "FEASIBLE":
            break
    return data


def run_catalogue(catalogue):
    start = process_time()
    previous = {suffix: json.loads((RESULTS / f"{catalogue}{suffix}.json").read_text())
                for suffix in ("", "_short", "_intervals", "_patterns", "_integer")}
    remaining = math.floor(CATALOGUE_CPU - sum(item["cpu_seconds"] for item in previous.values()))
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
    deadline = start + remaining - 30
    data = {"catalogue": catalogue, "scopes": {}, "capped": False}
    try:
        framed, csv = eye_inputs()
        _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
        for i, scope in enumerate(("all", "anchor")):
            checkpoint(deadline)
            data["scopes"][scope] = run_scope(framed, csv, patterns, scope,
                                              previous["_patterns"]["scopes"][scope], i, deadline)
    except BudgetReached:
        data["capped"] = True
    data["cpu_seconds"] = process_time() - start
    save(f"{catalogue}_packing", data)
    print(catalogue, {key: (val.get("witnessed_lower_bound", val.get("already_witnessed")),
                            val.get("upper_bound")) for key, val in data["scopes"].items()},
          data["cpu_seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", *RECIPES))
    stage = parser.parse_args().stage
    if stage == "controls":
        save("packing_controls", controls())
    else:
        run_catalogue(stage)
