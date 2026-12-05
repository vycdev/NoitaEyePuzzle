"""Check the nine-pattern boundary with certified partial hyperplane covers."""

import argparse
import json
import math
import resource
from collections import Counter, defaultdict
from itertools import combinations, product
from random import Random
from time import process_time

from commute_cover import cover_differences, effective, normalized_pairs, singleton_lift
from commute_linear import (
    BudgetReached, Echelon, checkpoint, independent_collisions, independent_prefix_replay,
    prefix_system, replay_deck, scalar_witness,
)
from commute_pack import components, value
from commute_patterns import PatternMenu, included
from run_commute import (
    CATALOGUE_CPU, PRIME, RESULTS, TARGET, catalogue_inputs, eye_inputs, save,
)
from graph import action_words, build_graph, replay_incidence

SCOPE = "anchor"
SIZE = 9


def bitmask(columns):
    return sum(1 << col for col in columns)


def support(row):
    return bitmask(i for i, coef in enumerate(row[1:]) if coef)


def restrict(differences, columns):
    mask = bitmask(columns)
    return tuple(tuple(row[j] for j in (0, *(i + 1 for i in columns)))
                 for row in differences if not support(row) & ~mask)


def projections(differences, dimension, prime, deadline):
    if dimension <= 5:
        yield tuple(range(dimension)), differences
        return
    counts = Counter(support(row) for row in differences)
    for k in range(1, 6):
        highest, chosen = 0, None
        for i, columns in enumerate(combinations(range(dimension), k)):
            if i % 1024 == 0:
                checkpoint(deadline)
            mask = bitmask(columns)
            submask = mask
            amount = 0
            while submask:
                amount += counts[submask]
                submask = (submask - 1) & mask
            if amount > highest:
                highest, chosen = amount, columns
        if highest >= prime:
            constraints = restrict(differences, chosen)
            assert len(constraints) == highest
            yield chosen, constraints


def independent_forms(chosen, active, words, rows, cards, prime, deadline):
    """Express literal prefix equations in the same explicitly named free coordinates."""
    variables = sorted(chosen.forms)
    visible = sorted(set(variables) - {0})
    dimension = len(active)
    shifted = {col: col + dimension + 1 for col in variables}
    system = Echelon(prime)
    source, _, _ = prefix_system(words, rows, prime, deadline)
    for pivot, (row, _) in source.pivots.items():
        if pivot <= len(cards):
            system.insert({shifted[i]: c for i, c in row.items() if i in shifted})
    for i, col in enumerate(visible[:2]):
        gauge = {shifted[col]: 1}
        if i:
            gauge[-1] = prime - 1
        system.insert(gauge)
    for i, coefficient in enumerate(active):
        free = next(var for var, form in sorted(chosen.forms.items())
                    if form[coefficient] == 1 and sum(form) == 1)
        system.insert({shifted[free]: 1, i: prime - 1})
    derived = []
    for col in visible:
        residual, _ = system.reduce({shifted[col]: 1})
        assert all(i == -1 or 0 <= i < dimension for i in residual)
        derived.append(tuple(residual.get(i, 0) for i in range(-1, dimension)))
    return tuple(derived)


def control():
    rng = Random(33390)
    stats = Counter()
    prime = 5
    for _ in range(24):
        forms = ((0, 0, 0, 0), (1, 0, 0, 0),
                 *(tuple(rng.randrange(prime) for _ in range(4)) for _ in range(3)))
        differences = normalized_pairs(forms, prime)
        if differences is None:
            continue
        for chosen in ((0,), (1, 2), (0, 1, 2)):
            rows = restrict(differences, chosen)
            assert all(len(row) == len(chosen) + 1 for row in rows)
            admissible = [params for params in product(range(prime), repeat=len(chosen))
                          if all(value(row, params, prime) for row in rows)]
            for transposed in (False, True):
                result, _ = cover_differences(rows, len(chosen), prime, transposed)
                assert (result is None) == (not admissible)
                if result is not None:
                    assert result in admissible
            stats["positive" if admissible else "excluded"] += 1
    terms = tuple((n, 1, 0, 0, 0, 0, 0) for n in range(prime))
    chosen, rows = next(projections(terms, 6, prime, float("inf")))
    assert chosen == (0,) and cover_differences(rows, 1, prime, True)[0] is None
    stats["strict_projected_cover"] = 1
    return stats


def census(rows, csv, patterns, old, deadline, data):
    other_rows = tuple(row[1:] for row in csv)
    full = replay_incidence(csv, patterns, SCOPE, TARGET, False)
    pattern_ids = {pattern.signature: i for i, pattern in enumerate(patterns)}
    by_pattern = defaultdict(list)
    for (signature, column), cells in full.columns.items():
        if len(cells) > 1:
            by_pattern[pattern_ids[signature]].append((column, sorted(cells)))
    menu = PatternMenu(rows, [by_pattern[i] for i in range(len(patterns))], PRIME)
    cores = {bitmask(record["patterns"]) for record in old["cores"]}
    new = data["new_cores"] = []
    survivors = []
    for subset in combinations(range(len(patterns)), SIZE):
        checkpoint(deadline)
        mask = bitmask(subset)
        if any(mask & core == core for core in cores):
            continue
        if menu.collision(mask):
            minimal = mask
            for i in subset:
                removed = minimal ^ (1 << i)
                if menu.collision(removed):
                    minimal = removed
            origins = included(minimal, len(patterns))
            cert = menu.certificate(minimal)
            incidence = replay_incidence(csv, tuple(patterns[i] for i in origins), SCOPE, TARGET, False)
            for i, offset, a, b, _ in cert["premises"]:
                assert (patterns[i].signature, offset) in incidence.origins(a, b)
            independent_prefix_replay([cert], action_words(csv, incidence.labels), other_rows, PRIME)
            cores.add(minimal)
            new.append({"patterns": origins, **cert})
        else:
            cols = replay_incidence(csv, tuple(patterns[i] for i in subset), SCOPE, TARGET, False)
            forced, _ = independent_collisions(action_words(csv, cols.labels), other_rows, menu.cards, PRIME)
            assert not forced
            survivors.append(subset)
    independently = {tuple(subset) for subset in combinations(range(len(patterns)), SIZE)
                     if all(bitmask(subset) & core != core for core in cores)}
    assert independently == set(survivors)
    data.update({"subset_menu": math.comb(len(patterns), SIZE), "collision_free": survivors,
                 "forced_collision_subsets": math.comb(len(patterns), SIZE) - len(survivors)})
    return survivors


def check_mask(framed, csv, patterns, subset, attempt, deadline):
    rows = tuple(row[1:] for row in framed)
    other_rows = tuple(row[1:] for row in csv)
    cards = sorted(set().union(*rows))
    selected = tuple(patterns[i] for i in subset)
    graph = build_graph(framed, selected, SCOPE, TARGET, False)
    incidence = replay_incidence(csv, selected, SCOPE, TARGET, False)
    assert graph.labels == incidence.labels and graph.components[TARGET] == (TARGET,)
    words = action_words(framed, graph.labels)
    other_words = action_words(csv, incidence.labels)
    factors = components(words, rows, cards, PRIME)
    chosen = max(factors, key=lambda factor: (len(set(factor.forms) - {0}), -min(factor.forms)))
    visible = sorted(set(chosen.forms) - {0})
    forms, active = effective(chosen.forms, visible)
    d = len(active)
    differences = normalized_pairs(forms, PRIME)
    assert differences is not None
    attempt.update({"dimension": d, "visible": len(forms), "projections": []})
    for columns, constraints in projections(differences, d, PRIME, deadline):
        record = {"coefficients": columns, "inequalities": len(constraints)}
        attempt["projections"].append(record)
        primary, exact = cover_differences(constraints, len(columns), PRIME, False, deadline)
        record["primary"] = exact
        if primary is None:
            rebuilt = independent_forms(chosen, active, other_words, other_rows, cards, PRIME, deadline)
            assert rebuilt == forms
            alt_constraints = restrict(normalized_pairs(rebuilt, PRIME), columns)
            assert alt_constraints == constraints
            alternative, other = cover_differences(alt_constraints, len(columns), PRIME, True, deadline)
            assert alternative is None
            record["independent"] = other
            attempt["status"] = "EXHAUSTED"
            break
        if len(columns) == d and all(len(factor.forms) == 1 for factor in factors if factor is not chosen):
            coords = singleton_lift(factors, chosen, active, primary, cards, PRIME)
            witness = scalar_witness(coords, cards, words, rows, PRIME)
            attempt.update({"status": "FEASIBLE", "witness": witness,
                            "replay": replay_deck(witness, other_words, other_rows, PRIME)})
            break


def run_catalogue(catalogue):
    start = process_time()
    previous = {suffix: json.loads((RESULTS / f"{catalogue}{suffix}.json").read_text())
                for suffix in ("", "_short", "_intervals", "_patterns", "_integer", "_packing",
                               "_connectivity", "_cover", "_lower_bound")}
    audit = json.loads((RESULTS / "receipt_replay.json").read_text())[catalogue]["cpu_seconds"]
    remaining = math.floor(CATALOGUE_CPU - audit - sum(item["cpu_seconds"] for item in previous.values()))
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
    deadline = start + remaining - 25
    assert previous["_lower_bound"]["lower_bound"] == SIZE - 1
    assert previous["_lower_bound"]["upper_bound"] == SIZE
    framed, csv = eye_inputs()
    _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
    rows = tuple(row[1:] for row in framed)
    data = {"catalogue": catalogue, "capped": False, "attempts": []}
    try:
        survivors = census(rows, csv, patterns, previous["_patterns"]["scopes"][SCOPE], deadline, data)
        for subset in survivors:
            checkpoint(deadline)
            started = process_time()
            attempt = {"patterns": subset, "status": "UNKNOWN"}
            data["attempts"].append(attempt)
            try:
                check_mask(framed, csv, patterns, subset, attempt, min(deadline, started + 60))
            except BudgetReached:
                attempt["capped"] = True
            attempt["cpu_seconds"] = process_time() - started
            if attempt["status"] == "FEASIBLE":
                data["status"] = "FEASIBLE"
                break
        else:
            if all(attempt["status"] == "EXHAUSTED" for attempt in data["attempts"]):
                data["status"] = "EXHAUSTED"
    except BudgetReached:
        data["capped"] = True
    data["cpu_seconds"] = process_time() - start
    save(f"{catalogue}_border", data)
    print(catalogue, data.get("status", "UNKNOWN"), len(data.get("collision_free", [])),
          Counter(a["status"] for a in data["attempts"]), data["cpu_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "september_100_3", "constructive_100_2"))
    stage = parser.parse_args().stage
    if stage == "controls":
        save("border_controls", control())
    else:
        run_catalogue(stage)
