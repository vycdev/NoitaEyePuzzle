"""Synthetic W258 calibration conditional on exact training and glyph inventory."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, permutations, product
from math import factorial, prod
import json
import string
import time

import coverage
import replay
import screen


LEG_OFFSETS = (0, 22)


def observations(plant):
    slices = []
    edges = []
    for (name, start), width in zip(plant["legs_short_long"], screen.WIDTHS):
        body = plant["bodies"][name]
        stop = start + width
        slices.append(tuple(body[start:stop]))
        edges.append((body[start - 1] if start else None, body[stop] if stop < len(body) else None))
    return tuple(slices), tuple(edges)


def permanent(allowed, labels):
    indices = {label: n for n, label in enumerate(sorted(labels))}
    assert len(allowed) == len(labels)
    constraints = [sum(1 << indices[label] for label in permitted) for permitted in sorted(allowed, key=len)]

    @lru_cache(maxsize=None)
    def count(index, used):
        if index == len(constraints):
            return 1
        available = constraints[index] & ~used
        total = 0
        while available:
            bit = available & -available
            available ^= bit
            total += count(index + 1, used | bit)
        return total

    return count(0, 0)


def exclusion_count(forbidden, labels, fixed_predictions):
    left = set(labels)
    remaining_positions = set(forbidden) - set(fixed_predictions)
    for position, label in fixed_predictions.items():
        if label not in left or label in forbidden[position]:
            return 0
        left.remove(label)
    edges = [(pos, val) for pos in sorted(remaining_positions) for val in sorted(left & forbidden[pos])]
    count = 0
    for n in range(len(edges) + 1):
        for subset in combinations(edges, n):
            if len({pos for pos, _ in subset}) == len({val for _, val in subset}) == n:
                count += (-1)**n * factorial(len(left) - n)
    return count


def ensure_clean(encoded, edges):
    return all(screen.clean((left,) + leg + (right,)) for leg, (left, right) in zip(encoded, edges))


def role_count(local, edges, leg, refs):
    base = LEG_OFFSETS[leg]
    bound = {n - base for n in screen.TRAIN if base <= n < base + len(local)}
    movable = set(range(len(local))) - bound
    values = {local[n] for n in movable}
    assert len(values) == len(movable), "This exact independent comparator requires singleton remaining glyphs."
    fixed = {n: local[n] for n in bound}
    fixed.update({-1: edges[0], len(local): edges[1]})
    forbidden = {n: {fixed.get(n - 1), fixed.get(n + 1)} - {None} for n in sorted(movable)}
    fixed_forecasts = {n - base: value for n, value in refs.items() if n - base in movable}
    total = permanent([values - invalid for invalid in forbidden.values()], values)
    forecast_count = permanent([
        (values - invalid) & {fixed_forecasts[n]} if n in fixed_forecasts else values - invalid
        for n, invalid in forbidden.items()
    ], values)
    assert total == exclusion_count(forbidden, values, {})
    assert forecast_count == exclusion_count(forbidden, values, fixed_forecasts)
    return {"total": total, "forecast_count": forecast_count, "movable": movable, "values": values,
            "forbidden": forbidden}


def conditional(plant, tags, forecasts):
    encodings, edges = observations(plant)
    flat = encodings[0] + encodings[1]
    training = {tags[i]: flat[i] for i in screen.TRAIN}
    refs = {i: training[tags[i]] for i in forecasts}
    roles = [role_count(encoding, edges[leg], leg, refs) for leg, encoding in enumerate(encodings)]
    unknown = {tag for tag in tags if tag not in training}
    free_glyphs = set.union(*(arm["values"] for arm in roles)) - set(training.values())
    assert len(unknown) == len(free_glyphs)
    assert all(flat[i] == training[tags[i]] for i, tag in enumerate(tags) if tag in training)
    tag_profiles = defaultdict(list)
    glyph_profiles = defaultdict(list)
    for tag in sorted(unknown):
        usage = tuple(sum(tags[base + n] == tag for n in arm["movable"])
                      for base, arm in zip(LEG_OFFSETS, roles))
        tag_profiles[usage].append(tag)
    for glyph in sorted(free_glyphs):
        usage = tuple(int(glyph in arm["values"]) for arm in roles)
        glyph_profiles[usage].append(glyph)
    assert {shape: len(items) for shape, items in tag_profiles.items()} == {
        shape: len(items) for shape, items in glyph_profiles.items()
    }
    profile_candidates = [
        [dict(zip(tag_profiles[shape], arranged)) for arranged in permutations(glyph_profiles[shape])]
        for shape in sorted(tag_profiles)
    ]
    exact = 0
    for tables in product(*profile_candidates):
        mapping = dict(training)
        for table in tables:
            mapping.update(table)
        assert len(set(mapping.values())) == len(mapping)
        replayed = (tuple(mapping[tag] for tag in tags[:22]), tuple(mapping[tag] for tag in tags[22:]))
        assert all(Counter(leg) == Counter(original) for leg, original in zip(replayed, encodings))
        if ensure_clean(replayed, edges):
            replayed_flat = replayed[0] + replayed[1]
            assert all(replayed_flat[i] == flat[i] for i in screen.TRAIN + forecasts)
            exact += 1

    # Count injective assignments by whether every occurrence of a tag may take a glyph.
    # Interior adjacent movable cells in a given leg necessarily hold distinct glyphs.
    requirements = []
    for tag in sorted(unknown):
        eligible = set(free_glyphs)
        for base, arm in zip(LEG_OFFSETS, roles):
            sites = [i for i in arm["movable"] if tags[base + i] == tag]
            assert len(sites) <= 1
            if sites:
                eligible.intersection_update(arm["values"] - arm["forbidden"][sites[0]])
            else:
                eligible.difference_update(arm["values"])
        requirements.append(eligible)
    assert exact == permanent(requirements, free_glyphs)
    return {
        "case": plant["case"],
        "leg_denominators": [arm["total"] for arm in roles],
        "leg_forecast_numerators": [arm["forecast_count"] for arm in roles],
        "pair_denominator": prod(arm["total"] for arm in roles),
        "forecast_pair_numerator": prod(arm["forecast_count"] for arm in roles),
        "full_pair_numerator": exact,
        "candidate_charts_before_joins": prod(map(len, profile_candidates)),
        "tag_profiles": [[shape, len(items)] for shape, items in sorted(tag_profiles.items())],
    }


def alt_slot_words(plants, words):
    short, long = words
    observed, _ = observations(plants[0])
    reference = observed[0] + observed[1]
    kernel = coverage.repeat_pairs(reference)
    equal_variants, assess = {}, Counter()
    focus = ["".join(token) for token in product(string.ascii_uppercase, repeat=3)]
    for token in focus:
        changed = long[:10] + token + long[13:]
        tags, suffix, distinct = screen.model((short, changed), "occurrence")
        equality_fit = coverage.repeat_pairs(tags) == kernel
        rows = replay.source_rows((short, changed), "occurrence")
        assignments = [(trace[2], glyph) for trace, glyph in zip(rows, reference)]
        forward = defaultdict(set)
        reverse = defaultdict(set)
        for tag, glyph in assignments:
            forward[tag].add(glyph)
            reverse[glyph].add(tag)
        direct_fit = all(len(group) == 1 for group in forward.values()) and all(
            len(group) == 1 for group in reverse.values()
        )
        assert equality_fit == direct_fit
        outcome = screen.evaluate(reference, (tags, suffix, distinct))
        assert equality_fit == (outcome["stage"] == "full")
        if outcome["stage"] in ("residual", "full") and len(suffix) >= 4 and distinct >= 2:
            assess["training_and_qualified_forecasts"] += 1
        assess[outcome["stage"]] += 1
        if equality_fit:
            equal_variants[token] = {"forecast_cells": len(suffix), "forecast_tags": distinct}
            for plant in plants:
                legs, edges = observations(plant)
                glyphs = legs[0] + legs[1]
                chart = dict(zip(tags, glyphs))
                assert len(chart) == len(set(chart.values())) <= 52
                replayed = tuple(chart[tag] for tag in tags)
                assert replayed == glyphs and ensure_clean((replayed[:22], replayed[22:]), edges)
    assert "FUR" in equal_variants
    return {"tokens": len(focus), "funnel": dict(assess), "variants": equal_variants,
            "reencoded_placements": len(plants) * len(equal_variants)}


def main():
    started = time.monotonic()
    plants = json.loads((screen.GENERATED / "plants.json").read_text())
    texts = screen.word_pair()
    tags, forecasts, _ = screen.model(texts, "occurrence")
    assert len(plants) == 16
    calibration = [conditional(plant, tags, forecasts) for plant in plants]
    token_variants = alt_slot_words(plants, texts)
    screen.dump(screen.RESULTS / "calibration.json", {
        "conditional": calibration,
        "slot_variants": token_variants,
        "seconds": time.monotonic() - started,
    })


if __name__ == "__main__":
    main()
