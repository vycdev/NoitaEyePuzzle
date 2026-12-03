"""Price absolute anchors over every compatible history and every random draw."""

import argparse
import json
import random
import time
from collections import Counter
from dataclasses import dataclass
from fractions import Fraction
from functools import lru_cache
from itertools import combinations, product
from math import comb

from anchors import (
    OUTPUT, ROOT, W012, Carriers, direct_bindings, direct_types, extend_bindings, options,
    verse_menu, witness, write_receipt,
)


def bits(mask):
    while mask:
        first = mask & -mask
        yield first.bit_length() - 1
        mask ^= first


def population(mask):
    return bin(mask).count("1")


def selected(indices):
    return sum(1 << index for index in indices)


@dataclass(frozen=True)
class Leg:
    history: tuple
    available: int
    observed: tuple
    stream: tuple
    forwards: dict
    backwards: dict

    def permits(self, item, glyph):
        return (self.forwards.get(item, glyph) == glyph
                and self.backwards.get(glyph, item) == item)


def leg_options(text, histories, observed, names, slots):
    streams = options(text)
    legs = []
    for history in map(tuple, histories):
        typed = streams[history]
        forward = extend_bindings(typed, observed, ())
        assert forward is not None
        back = {glyph: item for item, glyph in forward.items()}
        available = selected(i for i, item in enumerate(slots)
                             if forward.get(item, names[item]) == names[item]
                             and back.get(names[item], item) == item)
        legs.append(Leg(history, available, observed, typed, forward, back))
    return legs


def profiles(packet, carriers, slots):
    names = tuple(dict(zip(slots, leg)) for leg in packet["generating_charts"])
    out = {}
    for text, candidate in packet["answers"]["zero"].items():
        legs = tuple(leg_options(text, histories, tuple(observed), chart, slots)
                     for histories, observed, chart in zip(candidate["histories"], packet["observed"], names))
        allowed = tuple((a, b) for a, b in product(*legs)
                        if carriers.exists(text, ((a.history,), (b.history,))))
        assert allowed
        out[text] = allowed
    return out, names


def first_compatible(states, anchors):
    return next(((a, b) for a, b in states
                 if all(a.permits(item, glyph) for item, glyph in anchors[0])
                 and all(b.permits(item, glyph) for item, glyph in anchors[1])), None)


def surviving(profile, mask, second=None):
    right = mask if second is None else second
    return {text for text, states in profile.items()
            if any((a.available & mask) == mask and (b.available & right) == right for a, b in states)}


def rectangles_for(profile, truth, universe):
    return {(a.available & universe, b.available & universe)
            for text, states in profile.items() if text != truth for a, b in states}


def max_rectangles(rectangles):
    return [(left, right) for left, right in sorted(rectangles)
            if not any((left, right) != (a, b) and left & a == left and right & b == right
                       for a, b in rectangles)]


def union_count(rectangles, width):
    """Signed intersection counts for the finite product of uniform subset draws."""
    coefficients = Counter()
    feasible = {(l, r) for l, r in rectangles if min(population(l), population(r)) >= width}
    for left, right in max_rectangles(feasible):
        overlaps = Counter()
        for (a, b), weight in coefficients.items():
            meet = (a & left, b & right)
            if min(map(population, meet)) >= width:
                overlaps[meet] -= weight
        coefficients.update(overlaps)
        coefficients[left, right] += 1
        coefficients = Counter({pair: weight for pair, weight in coefficients.items() if weight})
    return sum(weight * comb(population(a), width) * comb(population(b), width)
               for (a, b), weight in coefficients.items())


def reduced_oracle(profile, truth, universe, rng):
    reduced = selected(rng.sample(list(bits(universe)), 9))
    rectangles = rectangles_for(profile, truth, reduced)
    cohorts = tuple(selected(draw) for draw in combinations(bits(reduced), 4))
    literal = sum(surviving(profile, left, right) != {truth} for left, right in product(cohorts, repeat=2))
    assert union_count(rectangles, 4) == literal
    return len(cohorts) ** 2


def clauses(profile, truth, universe):
    misses = {universe ^ (a.available & b.available)
              for text, states in profile.items() if text != truth for a, b in states}
    assert 0 not in misses
    return tuple(sorted(new for new in misses if not any(
        old != new and old & new == old for old in misses
    )))


@lru_cache(maxsize=8192)
def best_single_case(requirements):
    if not requirements:
        return 0
    binding = min(requirements, key=population)
    alternatives = []
    for i in bits(binding):
        anchor = 1 << i
        rest = tuple(group for group in requirements if not group & anchor)
        alternatives.append(anchor | best_single_case(rest))
    return min(alternatives, key=lambda group: (population(group), group))


def train(training, order):
    """Collapse identical incidence columns; enumerate all effective shared sets."""
    class_masks = []
    count = 0
    for requirements in training:
        class_masks.append(((1 << len(requirements)) - 1) << count)
        count += len(requirements)
    coverage = {}
    for binding in order:
        incidence = 0
        pos = 0
        for group in training:
            for clause in group:
                incidence |= bool(clause & (1 << binding)) << pos
                pos += 1
        if incidence:
            coverage.setdefault(incidence, binding)
    sizes = {}
    for width in range(1, 5):
        winner = ()
        best = -1
        for combo in combinations(coverage, min(width, len(coverage))):
            union = 0
            for pattern in combo:
                union |= pattern
            score = sum(union & target == target for target in class_masks)
            if score > best:
                winner = tuple(coverage[pattern] for pattern in combo)
                best = score
        if len(winner) < width:
            winner += tuple(i for i in order if i not in winner)[:width - len(winner)]
        layers = comb(len(coverage), min(width, len(coverage)))
        # Ties are among the effective sets in frequency order. Equivalent columns
        # always use their first representative; extra slots are filled in that order.
        sizes[width] = {"indices": winner, "resolved": best, "effective_sets": layers}
    return sizes, len(coverage), count


def enumerate_errors(packet, profile, names, slots, fixed, truth):
    others = [key for key in slots if key not in fixed]
    rules = [tuple((item, mapping[item]) for item in fixed) for mapping in names]
    typed = tuple(direct_types(host[:16] + source["text"] + host[16:])[16:48]
                  for source, host in zip(packet["sources"], packet["generating_carriers"]))
    summary = Counter()
    for side, index, impostor in product(range(2), range(4), others):
        updated = tuple((item, names[side][impostor] if index == j else glyph)
                        for j, (item, glyph) in enumerate(rules[side]))
        revised = (updated, rules[1]) if side == 0 else (rules[0], updated)
        answers = {text for text, histories in profile.items() if first_compatible(histories, revised)}
        conflict = not direct_bindings(typed[side], packet["observed"][side], updated)
        if truth is not None and not conflict:
            assert truth in answers
        summary["settings"] += 1
        summary["generating_history_conflicts"] += conflict
        summary["truth_survives"] += truth in answers
        summary["truth_survives_despite_conflict"] += truth in answers and conflict
        summary["false_singletons"] += len(answers) == 1 and truth not in answers
        summary["empty"] += not answers
    assert summary["settings"] == 8 * len(others)
    return summary


def verify_trained(packet, profile, names, slots, mask, carriers, locations):
    anchors = tuple(tuple((slots[i], mapping[slots[i]]) for i in bits(mask)) for mapping in names)
    expected = surviving(profile, mask)
    actual = {}
    for text, states in profile.items():
        for a, b in states:
            agrees = all(direct_bindings(leg.stream, leg.observed, bindings)
                         for leg, bindings in zip((a, b), anchors))
            if not agrees:
                continue
            hosts = carriers.pair(carriers.small(text, (a.history,)), carriers.small(text, (b.history,)))
            assert hosts is not None
            row = locations[text]
            actual[text] = tuple(witness(row, host, leg.observed, bindings, slots)
                                 for host, leg, bindings in zip(hosts, (a, b), anchors))
            break
    assert set(actual) == expected
    return actual


def packet_diagnostics(packet, profile, names, slots, fixed, truth, rng, universe):
    for setting, data in packet["bindings"].items():
        anchors = tuple(tuple((tuple(item), glyph) for item, glyph in rules) for rules in data)
        assert {text for text, states in profile.items() if first_compatible(states, anchors)} == set(
            packet["answers"][setting]
        )
    info = {"errors": enumerate_errors(packet, profile, names, slots, fixed, truth)}
    if truth is not None and len(profile) > 1:
        random_domain = universe ^ selected(i for i, item in enumerate(slots) if item in fixed)
        fail = union_count(rectangles_for(profile, truth, random_domain), 4)
        total = comb(population(random_domain), 4) ** 2
        assert 0 <= fail <= total
        replayed = reduced_oracle(profile, truth, random_domain, rng)
        requirements = clauses(profile, truth, universe)
        best = best_single_case(requirements)
        assert surviving(profile, best) == {truth}
        info.update(random_successes=total - fail, random_space=total,
                    random_success_exact=str(Fraction(total - fail, total)),
                    reduced_oracle_pairs=replayed, oracle_indices=tuple(bits(best)),
                    requirements=requirements)
    return info


def read(path, inputs):
    return json.loads(W012.read_input(path.relative_to(ROOT).as_posix(), inputs))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    start, clock = W012.utc(), time.monotonic()
    inputs = {}
    historical = read(OUTPUT / f"{language}_historical.json", inputs)
    fresh = read(OUTPUT / f"{language}_fresh.json", inputs)
    placements, _ = verse_menu(language, W012.CORPORA[language], inputs)
    locations = {row.text: row for row in reversed(placements)}
    carriers = Carriers([row for row in placements if row.rune <= 25])
    slots = tuple(map(tuple, fresh["chart_inventory"]))
    order = [slots.index(tuple(item)) for item, _ in fresh["frequency_ranks"]]
    order += [i for i in range(len(slots)) if i not in order]
    fixed = tuple(map(tuple, fresh["fixed_types"]))
    rng = random.Random(141201 if language == "EN" else 141202)
    universe = (1 << len(slots)) - 1
    groups = {
        "historical": [row for row in historical["cases"] if len(row["answers"]["zero"]) > 1],
        "fresh": [row["copy"] for row in fresh["roster"] if row["truth"]],
        "unrelated": [row["control"] for row in fresh["roster"] if row["control"]],
    }
    results = {}
    training = []
    for group, packets in groups.items():
        rows = []
        for packet in packets:
            profile, names = profiles(packet, carriers, slots)
            truth = packet["sources"][0]["text"] if group != "unrelated" else None
            info = packet_diagnostics(packet, profile, names, slots, fixed, truth, rng, universe)
            if group == "historical":
                training.append(info["requirements"])
            rows.append({"source": packet["sources"], **info})
        results[group] = rows
    alternatives, effect_classes, historical_clauses = train(training, order)
    for group, packets in groups.items():
        for packet, report in zip(packets, results[group]):
            profile, names = profiles(packet, carriers, slots)
            report["trained"] = {}
            for width in (2, 4):
                chosen = selected(alternatives[width]["indices"])
                report["trained"][width] = verify_trained(
                    packet, profile, names, slots, chosen, carriers, locations
                )
    for width, detail in alternatives.items():
        detail["types"] = tuple(slots[i] for i in detail["indices"])
        if width in (2, 4):
            assert sum(len(row["trained"][width]) == 1 for row in results["historical"]) == detail["resolved"]
    report = {"start": start, "end": W012.utc(), "seconds": time.monotonic() - clock,
              "inputs": inputs, "menus": alternatives, "historical_effect_classes": effect_classes,
              "historical_clauses": historical_clauses, "cases": results}
    write_receipt(language, "price", report)
    for group, rows in results.items():
        ambiguous = [row for row in rows if "random_success_exact" in row]
        mean = (sum(Fraction(row["random_success_exact"]) for row in ambiguous) / len(ambiguous)
                if ambiguous else None)
        errors = sum((row["errors"] for row in rows), Counter())
        print(language, group, "mean uniform collapse", float(mean) if mean is not None else None,
              "oracle", Counter(len(row["oracle_indices"]) for row in ambiguous), "error", errors,
              "trained two/four singleton numbers",
              [sum(len(row["trained"][w]) == 1 for row in rows) for w in (2, 4)], flush=True)
    print(language, alternatives, "seconds", report["seconds"], flush=True)


if __name__ == "__main__":
    main()
