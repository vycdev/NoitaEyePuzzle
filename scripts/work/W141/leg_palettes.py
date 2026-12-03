"""Bound and transfer quartets whose types can differ between the two legs."""

import argparse
import random
import time
from collections import Counter
from dataclasses import asdict, dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product

from anchors import (
    HISTORIES, OUTPUT, ROOT, W012, Carriers, Catalogue, Filter, Placement,
    audit_menu, equal_pairs, options, packet, verse_menu, write_receipt,
)
from binding_screen import Controls
from population_scan import Compare, bin_outcome, new_counts
from price import bits, population, profiles, read


@dataclass(frozen=True)
class Choice:
    side: int
    binding: int
    hits: int


def separated_requirements(profile, truth, width):
    domain = (1 << width) - 1
    conflicting = {(domain ^ a.available) | ((domain ^ b.available) << width)
                   for text, turns in profile.items() if text != truth for a, b in turns}
    assert 0 not in conflicting
    return tuple(sorted(new for new in conflicting if not any(
        old != new and old & new == old for old in conflicting
    )))


def collect_choices(requirements, order, width):
    groups = []
    prefix = 0
    effects = Counter()
    for row in requirements:
        groups.append(((1 << len(row)) - 1) << prefix)
        for clause in row:
            for index in bits(clause):
                effects[index] |= 1 << prefix
            prefix += 1
    options = []
    for side in range(2):
        used = set()
        for binding in order:
            impact = effects[side * width + binding]
            if impact and impact not in used:
                options.append(Choice(side, binding, impact))
                used.add(impact)
    type_rank = {binding: i for i, binding in enumerate(order)}
    options.sort(key=lambda c: (-population(c.hits), type_rank[c.binding], c.side))
    return tuple(groups), tuple(options)


class Capped(Exception):
    pass


def optimize(requirements, order, width, budget, seconds):
    groups, choices = collect_choices(requirements, order, width)
    deadline = time.monotonic() + seconds
    tails = [(0, 0)] * (len(choices) + 1)
    access = Counter()
    for i, option in enumerate(reversed(choices), 1):
        a, b = tails[-i]
        tails[-i - 1] = (a | option.hits, b) if option.side == 0 else (a, b | option.hits)
        for col in bits(option.hits):
            access[col] += 1

    def score(picked):
        return sum(picked & group == group for group in groups)

    def upper(start, budget, covered, already):
        a, b = tails[start]
        possible = covered | (a if budget[0] else 0) | (b if budget[1] else 0)
        required = 0
        unresolved = 0
        for group in groups:
            if covered & group == group or possible & group != group:
                continue
            missing = group & ~covered
            required |= 1 << min(bits(missing), key=access.__getitem__)
            unresolved += 1
        if unresolved == 0:
            return already
        capped_hits = [[], []]
        for option in choices[start:]:
            if budget[option.side]:
                capped_hits[option.side].append(population(option.hits & required))
        max_hits = sum(sum(sorted(impacts, reverse=True)[:limit])
                       for impacts, limit in zip(capped_hits, budget))
        return already + min(unresolved, max_hits)

    def greedy():
        remaining = list(choices)
        limits = list(budget)
        chosen = []
        covered = 0
        while any(limits):
            allowed = [c for c in remaining if limits[c.side] and c.hits & ~covered]
            if not allowed:
                break
            option = max(allowed, key=lambda c: (score(covered | c.hits), population(c.hits & ~covered)))
            chosen.append(option)
            covered |= option.hits
            limits[option.side] -= 1
            remaining.remove(option)
        return tuple(chosen), score(covered)

    winner, best = greedy()
    bound = upper(0, budget, 0, score(0))
    visited = 0

    def descend(start, left, right, covered, chosen):
        nonlocal winner, best, visited
        visited += 1
        if visited % 256 == 0 and time.monotonic() >= deadline:
            raise Capped
        already = score(covered)
        if already > best:
            best, winner = already, chosen
        if not (left or right) or already == bound or start == len(choices):
            return
        capacity = (left, right)
        if upper(start, capacity, covered, already) <= best:
            return
        choice = choices[start]
        if capacity[choice.side] and choice.hits & ~covered:
            descend(start + 1, left - (choice.side == 0), right - (choice.side == 1),
                    covered | choice.hits, (*chosen, choice))
        if best < bound:
            descend(start + 1, left, right, covered, chosen)

    try:
        descend(0, *budget, 0, ())
    except Capped:
        finished = False
    else:
        finished = True
    indices = tuple(tuple(option.binding for option in winner if option.side == side) for side in range(2))
    selection = sum(1 << (side * width + index) for side, leg in enumerate(indices) for index in leg)
    assert sum(all(selection & row for row in case) for case in requirements) == best
    return {"lower": best, "upper": best if finished else bound, "complete": finished,
            "indices": indices, "visited": visited, "effect_choices": len(choices)}


def small_oracle(seed):
    rng = random.Random(seed)
    checked = 0
    for _ in range(64):
        width = 4
        universe = range(width)
        groups = [tuple(rng.sample(range(1, 1 << (2 * width)), rng.randint(1, 5)))
                  for _ in range(rng.randint(1, 8))]
        limits = rng.randrange(3), rng.randrange(3)
        brute = []
        for left, right in product(*(combinations(universe, size) for size in limits)):
            picked = sum(1 << index for index in left) | sum(1 << (width + index) for index in right)
            brute.append(sum(all(picked & clause for clause in group) for group in groups))
        result = optimize(groups, universe, width, limits, 5)
        assert result["complete"] and result["lower"] == max(brute)
        checked += len(brute)
    return checked


def historic_requirements(historical, carriers, slots):
    cases = []
    for row in historical["cases"]:
        if len(row["answers"]["zero"]) < 2:
            continue
        truth = row["sources"][0]["text"]
        structure, _ = profiles(row, carriers, slots)
        cases.append(separated_requirements(structure, truth, len(slots)))
    return cases


def from_population(row, carriers, slots):
    truth = Placement(**row["source"])
    hosts = carriers.support.pair(truth.text, truth.text)
    names = dict(zip(slots, range(len(slots))))
    seen, _ = packet((truth, truth), hosts, (names, names))
    base = {}
    for text in row["answers"]["zero"]:
        streams = options(text)
        base[text] = {"histories": tuple(tuple(h for h, stream in streams.items()
                                              if equal_pairs(stream) == equal_pairs(glyphs))
                                        for glyphs in seen)}
    structure, _ = profiles({"generating_charts": (tuple(names.values()),) * 2,
                             "answers": {"zero": base}, "observed": seen}, carriers, slots)
    return separated_requirements(structure, truth.text, len(slots))


def independent_roster(rows):
    conflict = []
    for a in rows:
        conflict.append(sum(1 << i for i, b in enumerate(rows)
                            if a.text == b.text or a.overlaps(b)))

    @lru_cache(maxsize=None)
    def maximize(mask):
        if not mask:
            return 0
        pivot = max(bits(mask), key=lambda i: population(mask & conflict[i]))
        include = (1 << pivot) | maximize(mask & ~conflict[pivot])
        if population(mask & conflict[pivot]) == 1:
            return include
        exclude = maximize(mask & ~(1 << pivot))
        return max((include, exclude), key=population)

    chosen = tuple(rows[i] for i in bits(maximize((1 << len(rows)) - 1)))
    assert all(a.text != b.text and not a.overlaps(b) for a, b in combinations(chosen, 2))
    # Equal-width interval packing by finish time is exact when texts may repeat.
    by_rune = {}
    upper = 0
    for row in sorted(rows, key=lambda r: (r.rune, r.offset)):
        if row.offset >= by_rune.get(row.rune, 0):
            by_rune[row.rune] = row.offset + 32
            upper += 1
    assert len(chosen) <= upper
    return {"support": len(rows), "exact_independent_max": len(chosen), "no_overlap_upper": upper,
            "witness": tuple(map(asdict, chosen))}


class TwoPalettes(Compare):
    def names_for(self, types, chart):
        return tuple(tuple((item, mapping[item]) for item in leg) for leg, mapping in zip(types, chart))

    @lru_cache(maxsize=None)
    def direct(self, text):
        # These history classes were separately audited in the primary and census runs.
        # The paired-chart replay still uses packed equalities and direct map checks.
        return {key: self.carriers.small(text, (key,)) for key in HISTORIES}


def evaluate(catalog, carriers, slots, training, hindsight, cases, fresh, controls, control_rows):
    settings = {
        "historical_dual": tuple(tuple(slots[i] for i in leg) for leg in training["indices"]),
        "retrospective_dual": tuple(tuple(slots[i] for i in leg) for leg in hindsight["indices"]),
    }
    comparison = TwoPalettes(Filter(catalog, carriers, slots), {
        "zero": ((), ()), **settings,
    }, slots)
    truth_results = {}
    for row in cases:
        source = row["source"]["text"]
        answers, _ = comparison.query((source, source))
        assert list(answers["zero"]) == row["answers"]["zero"]
        truth_results[source] = {name: answer == (source,) for name, answer in answers.items()}
    roster = [row["truth"]["text"] for row in fresh["roster"] if row["truth"]
              and len(row["copy"]["answers"]["zero"]) > 1]
    outcome = {name: {"full_distinct": sum(row[name] for row in truth_results.values()),
                      "fresh_roster": sum(truth_results[text][name] for text in roster)}
               for name in settings}
    assert outcome["retrospective_dual"]["full_distinct"] == hindsight["lower"]
    false = {name: [] for name in settings}
    for truth in control_rows:
        pairs = controls.match(truth)
        counts = {name: new_counts() for name in settings}
        for a, b in pairs:
            answers, _ = comparison.query((a.text, b.text))
            for name in settings:
                counts[name][bin_outcome(answers[name])] += 1
        for name in settings:
            false[name].append({"source": truth.text, "pairs": len(pairs), **counts[name]})
    for name in settings:
        outcome[name]["control_false_singletons_by_plant"] = (
            str(sum(Fraction(row["singleton"], row["pairs"]) for row in false[name]) / len(false[name]))
            if false[name] else None
        )
    return {"selected_types": settings, "outcome": outcome, "distinct_denominator": len(truth_results),
            "roster_denominator": len(roster), "raw_control_results": false,
            "audit": comparison.audit, "witness_sha256": comparison.witness_digest.hexdigest()}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    start, clock = W012.utc(), time.monotonic()
    inputs = {}
    historical, fresh, modeled = (read(OUTPUT / f"{language}_{kind}.json", inputs)
                                  for kind in ("historical", "fresh", "population"))
    path = W012.CORPORA[language]
    placements, alphabet = verse_menu(language, path, inputs)
    independent, letters = audit_menu(language, ROOT / path)
    assert placements == independent and letters == set(alphabet)
    slots = tuple(map(tuple, fresh["chart_inventory"]))
    order = [slots.index(tuple(item)) for item, _ in fresh["frequency_ranks"]]
    order += [i for i in range(len(slots)) if i not in order]
    carriers = Carriers(row for row in placements if row.rune <= 25)
    catalogue = Catalogue(placements, independent)
    samples = list({row["source"]["text"]: row for row in modeled["ambiguous_cases"]}.values())
    old_rules = historic_requirements(historical, carriers, slots)
    new_rules = [from_population(row, carriers, slots) for row in samples]
    oracle = small_oracle(141401 if language == "EN" else 141402)
    training = optimize(old_rules, order, len(slots), (4, 4), 300)
    hindsight = optimize(new_rules, order, len(slots), (4, 4), 300)
    control_rows = [Placement(**row["source"]) for row in modeled["matched_cases"]]
    result = evaluate(catalogue, carriers, slots, training, hindsight, samples, fresh,
                      Controls(catalogue, carriers), control_rows)
    report = {"start": start, "finish": W012.utc(), "seconds": time.monotonic() - clock,
              "inputs": inputs, "small_exhaustive_assignments": oracle, "training": training,
              "hindsight": hindsight, "control_roster": independent_roster(control_rows),
              **result}
    write_receipt(language, "dual", report)
    print(language, report["training"], report["hindsight"], report["outcome"], flush=True)
    print(language, report["selected_types"], report["control_roster"]["exact_independent_max"],
          report["seconds"], flush=True)


if __name__ == "__main__":
    main()
