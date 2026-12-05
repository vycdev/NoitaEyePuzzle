"""Transfer proven coordinates and find less tightly coupled pattern subsets."""

import argparse
import json
import math
import resource
from collections import defaultdict
from itertools import combinations
from time import process_time

from commute_linear import BudgetReached, checkpoint, independent_collisions, replay_deck, scalar_witness
from commute_pack import components, solve
from commute_patterns import PatternMenu
from run_commute import (
    CATALOGUE_CPU, PRIME, RESULTS, TARGET, catalogue_inputs, eye_inputs, save,
)
from graph import action_words, build_graph, replay_incidence
from catalogues import Pattern

SCOPE = "anchor"
SOURCES = (
    ("january_50_5", "_patterns", "all", "completion_attempts"),
    ("january_50_5", "_packing", "anchor", "attempts"),
    ("september_100_3", "_packing", "all", "attempts"),
    ("constructive_100_2", "_packing", "all", "attempts"),
)


def stored_coordinate_maps():
    for catalogue, stage, scope, field in SOURCES:
        record = json.loads((RESULTS / f"{catalogue}{stage}.json").read_text())
        witness = next(item for item in record["scopes"][scope][field] if item["status"] == "FEASIBLE")
        start, coords, _ = witness["witness"]
        yield (catalogue, scope), (start, {int(card): val for card, val in coords.items()})


def transition_coordinate(cell, rows, start, coords, prime):
    p, t = cell
    assert t > 0
    before = coords[rows[p][t - 2]] if t > 1 else start
    return (coords[rows[p][t - 1]] - before) % prime


def transfer(framed, csv, patterns, scope, supplied, prime):
    start, coords = supplied
    rows = tuple(row[1:] for row in framed)
    other_rows = tuple(row[1:] for row in csv)
    cards = sorted(coords)
    assert set(coords.values()) == set(range(prime))
    retained = []
    for i, pattern in enumerate(patterns):
        primary = build_graph(framed, (pattern,), scope, TARGET, False)
        independent = replay_incidence(csv, (pattern,), scope, TARGET, False)
        words = action_words(framed, primary.labels)
        first = defaultdict(set)
        for p, word in enumerate(words):
            for t, action in enumerate(word, 1):
                first[action].add(transition_coordinate((p, t), rows, start, coords, prime))
        valid = all(len(shifts) == 1 for shifts in first.values())
        alternative = all(len({transition_coordinate(cell, other_rows, start, coords, prime)
                               for cell in sites}) <= 1 for sites in independent.columns.values()
                          if len(sites) > 1)
        assert valid == alternative
        if valid:
            retained.append(i)
    selection = tuple(patterns[i] for i in retained)
    primary = build_graph(framed, selection, scope, TARGET, False)
    independent = replay_incidence(csv, selection, scope, TARGET, False)
    assert primary.labels == independent.labels
    words = action_words(framed, primary.labels)
    other_words = action_words(csv, independent.labels)
    witness = scalar_witness([start, *(coords[c] for c in cards)], cards, words, rows, prime)
    return {"patterns": retained, "witness": witness,
            "replay": replay_deck(witness, other_words, other_rows, prime)}


def control():
    framed = ((9, 0, 1, 3, 4, 1, 5), (8, 2, 3, 0, 6, 3))
    selector = (Pattern("A..A", ((0, 2), (1, 2))),)
    supplied = (0, dict(enumerate(range(7))))
    whole = transfer(framed, framed, selector, "all", supplied, 7)
    anchor = transfer(framed, framed, selector, "anchor", supplied, 7)
    assert whole["patterns"] == [] and anchor["patterns"] == [0]
    return {"whole_patterns": whole["patterns"], "anchor_patterns": anchor["patterns"],
            "replay": anchor["replay"]}


def prepare(framed, csv, patterns, subset, prime):
    selected = tuple(patterns[i] for i in subset)
    primary = build_graph(framed, selected, SCOPE, TARGET, False)
    incidence = replay_incidence(csv, selected, SCOPE, TARGET, False)
    assert primary.labels == incidence.labels and primary.components[TARGET] == (TARGET,)
    words = action_words(framed, primary.labels)
    other_words = action_words(csv, incidence.labels)
    rows = tuple(row[1:] for row in framed)
    cards = sorted(set().union(*rows))
    forced, _ = independent_collisions(other_words, tuple(row[1:] for row in csv), cards, prime)
    if forced:
        return None
    factors = components(words, rows, cards, prime)
    stiffness = max((len(f.active), -len(f.coefficients)) for f in factors)
    return stiffness, subset, factors, words, other_words, cards


def shortlist_patterns(patterns, menu, cores, skipped, size, deadline):
    support = [sum(1 << i for i in set().union(*(row for _, row in equations)) if i)
               for equations in menu.equations]
    scored = []
    eligible = 0
    for n, subset in enumerate(combinations(range(len(patterns)), size)):
        if n % 512 == 0:
            checkpoint(deadline)
        mask = sum(1 << i for i in subset)
        if subset in skipped or any(mask & core == core for core in cores):
            continue
        eligible += 1
        footprint = 0
        for i in subset:
            footprint |= support[i]
        scored.append((bin(footprint).count("1"), subset))
    return sorted(scored)[:24], eligible


def run_catalogue(catalogue):
    start = process_time()
    previous = {suffix: json.loads((RESULTS / f"{catalogue}{suffix}.json").read_text())
                for suffix in ("", "_short", "_intervals", "_patterns", "_integer", "_packing",
                               "_connectivity", "_cover")}
    remaining = math.floor(CATALOGUE_CPU - sum(item["cpu_seconds"] for item in previous.values()))
    resource.setrlimit(resource.RLIMIT_CPU, (remaining, remaining))
    deadline = min(start + 120, start + remaining - 20)
    framed, csv = eye_inputs()
    _, _, _, patterns, _ = catalogue_inputs(framed, csv, catalogue)
    pattern = previous["_patterns"]["scopes"][SCOPE]
    packing = previous["_packing"]["scopes"][SCOPE]
    finite = previous["_cover"]["scopes"].get(SCOPE, {})
    upper = finite.get("new_upper_bound", pattern["collision_free_maximum"])
    data = {"catalogue": catalogue, "upper_bound": upper, "transfers": [], "sizes": [],
            "capped": False, "attempts": []}
    for source, coords in stored_coordinate_maps():
        replay = transfer(framed, csv, patterns, SCOPE, coords, PRIME)
        data["transfers"].append({"source": source, **replay})
    lower = max([len(record["patterns"]) for record in data["transfers"]] + [
        packing.get("witnessed_lower_bound", 0), finite.get("maximum_feasible", 0),
    ])
    assert lower <= upper
    data["lower_bound"] = lower
    skipped = {tuple(attempt["patterns"]) for result, key in (
        (pattern, "completion_attempts"), (packing, "attempts"), (finite, "attempts"),
    ) for attempt in result.get(key, [])}
    cores = tuple(sum(1 << i for i in core["patterns"]) for core in pattern["cores"])
    rows = tuple(row[1:] for row in framed)
    other_rows = tuple(row[1:] for row in csv)
    incidence = replay_incidence(csv, patterns, SCOPE, TARGET, False)
    index = {p.signature: i for i, p in enumerate(patterns)}
    by_pattern = defaultdict(list)
    for (signature, offset), sites in incidence.columns.items():
        if len(sites) > 1:
            by_pattern[index[signature]].append((offset, sorted(sites)))
    menu = PatternMenu(rows, [by_pattern[i] for i in range(len(patterns))], PRIME)
    try:
        for size in range(upper, max(lower, upper - 4), -1):
            checkpoint(deadline)
            shortlist, eligible = shortlist_patterns(patterns, menu, cores, skipped, size, deadline)
            ranked = [prepare(framed, csv, patterns, subset, PRIME) for _, subset in shortlist]
            data["sizes"].append({"cardinality": size, "eligible": eligible,
                                  "footprint_shortlist": shortlist,
                                  "shortlisted_forced_collision": ranked.count(None)})
            selected = sorted(candidate for candidate in ranked if candidate is not None)[:3]
            for stiffness, subset, factors, words, other_words, cards in selected:
                checkpoint(deadline)
                attempt = {"patterns": subset, "stiffness": stiffness, "shape_rounds": [], "status": "UNKNOWN"}
                data["attempts"].append(attempt)
                began = process_time()
                try:
                    values = solve(factors, 33420 + len(data["attempts"]) * 20, PRIME,
                                   min(deadline, began + 12), attempt["shape_rounds"])
                    if values is not None:
                        certified = scalar_witness(values, cards, words, rows, PRIME)
                        attempt.update({"status": "FEASIBLE", "witness": certified,
                                        "replay": replay_deck(certified, other_words, other_rows, PRIME)})
                        data["lower_bound"] = size
                except BudgetReached:
                    attempt["capped"] = True
                attempt["cpu_seconds"] = process_time() - began
                if attempt["status"] == "FEASIBLE":
                    break
            if data["lower_bound"] > lower:
                break
    except BudgetReached:
        data["capped"] = True
    data["cpu_seconds"] = process_time() - start
    save(f"{catalogue}_lower_bound", data)
    print(catalogue, data["lower_bound"], data["upper_bound"], data["cpu_seconds"])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("stage", choices=("controls", "september_100_3", "constructive_100_2"))
    stage = parser.parse_args().stage
    if stage == "controls":
        save("lower_bound_controls", control())
    else:
        run_catalogue(stage)
