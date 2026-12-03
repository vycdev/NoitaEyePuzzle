"""Fresh strong-role plants on W169's actual seam geometry, with clustered decoys."""
import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from random import Random
from time import perf_counter

import replay
import seam_transfer as main

PACKET_SEED = 20261203169501
NULL_BASE = 20261203169600
ARM_NAMES = ("role", "no_role", "reversed_other_seam")


def names_for_role(rng, chosen, sign, excluded=()):
    pool = {c: [v for v in range(83) if main.role(v) == c and v not in excluded]
            for c in range(3)}
    others = [c for c in range(3) if c != chosen]
    rng.shuffle(others)
    weak = rng.sample(pool[others[0]], 2) + rng.sample(pool[others[1]], 1)
    rng.shuffle(weak)
    strong = rng.sample(pool[chosen], 3)
    return tuple(weak + strong if sign == 1 else strong + weak)


def motif(stem, begin, end, cut, names):
    for i in range(begin, end):
        stem[i] = names[(0 if i < cut else 3) + i % 3]


def anchor_set(stem, indices, names, rng):
    indices = tuple(indices)
    assert len(indices) == len(names) == 6 and all(stem[i] is None for i in indices)
    for proposal in range(100):
        values = rng.sample(names, len(names))
        for i, value in zip(indices, values):
            stem[i] = value
        if all((i == 0 or stem[i] != stem[i - 1])
               and (i == len(stem) - 1 or stem[i] != stem[i + 1]) for i in indices):
            return proposal + 1
    raise RuntimeError("The fixed synthetic anchor placement reached its proposal cap")


def fill(stem, rng, avoid=()):
    default = [x for x in range(83) if x not in avoid]
    for i, value in enumerate(stem):
        if value is not None:
            continue
        blocked = {stem[j] for j in (i - 1, i + 1) if 0 <= j < len(stem)}
        stem[i] = rng.choice([x for x in default if x not in blocked])
    assert all(a != b for a, b in zip(stem, stem[1:]))
    return tuple(stem)


def preserve_class(rng):
    mapping = {}
    for c in range(3):
        values = [x for x in range(83) if main.role(x) == c]
        mapping.update(zip(values, rng.sample(values, len(values))))
    return mapping


def paired_tape(stem, start, end, offset, target, rng):
    chart = preserve_class(rng)
    for i in range(start, end):
        stem[i] = chart[target[i + offset]]
    labels = fill(stem, rng, set(stem[start:end]))
    return labels, chart


def shuffle_equal_counts(rng, labels):
    buckets = defaultdict(list)
    for label, count in sorted(Counter(labels).items()):
        buckets[count].append(label)
    renaming = {a: b for options in buckets.values()
                for a, b in zip(options, rng.sample(options, len(options)))}
    result = tuple(renaming[label] for label in labels)
    assert Counter(result) == Counter(labels) and all(a != b for a, b in zip(result, result[1:]))
    return result


def make_packets(rng, geometry, expected):
    def blank(body):
        return [None] * geometry[body]["length"]

    training = names_for_role(rng, *expected)
    earlier = names_for_role(rng, *expected)
    later = names_for_role(rng, *expected, excluded=earlier)
    t = blank("E2")
    motif(t, 45, 58, 51, training)
    anchor_set(t, range(36, 42), training, rng)
    anchor_set(t, [42, 43, 44, 58, 59, 60], training, rng)
    t = fill(t, rng, training)

    h = blank("E5")
    motif(h, 44, 57, 51, earlier)
    anchor_set(h, range(32, 38), earlier, rng)
    anchor_set(h, range(38, 44), earlier, rng)
    motif(h, 71, 84, 77, later)
    anchor_set(h, range(65, 71), later, rng)
    anchor_set(h, range(84, 90), later, rng)
    anchor_set(h, range(90, 96), later, rng)
    h = fill(h, rng, earlier + later)

    w1, _ = paired_tape(blank("W1"), 61, 86, -25, t, rng)
    e4, _ = paired_tape(blank("E4"), 56, 98, 1, h, rng)
    w4, early_chart = paired_tape(blank("W4"), 33, 66, -1, h, rng)
    role = {"E2": t, "E5": h, "W1": w1, "E4": e4, "W4": w4}
    for name in sorted(geometry):
        if name not in role:
            role[name] = fill(blank(name), rng)
    no_role = {k: shuffle_equal_counts(rng, labels) for k, labels in role.items()}
    reversed_role = role.copy()
    swapped = earlier[3:] + earlier[:3]
    for body, chart in (("E5", {x: x for x in earlier}), ("W4", early_chart)):
        swap = {chart[a]: chart[b] for a, b in zip(earlier, swapped)}
        reversed_role[body] = tuple(swap.get(x, x) for x in role[body])
    for arm in (no_role, reversed_role):
        for name in role:
            original, modified = role[name], arm[name]
            assert len(set(zip(original, modified))) == len(set(original)) == len(set(modified))
            assert all(a != b for a, b in zip(modified, modified[1:]))
    return [{
        k: main.Body(labels, tuple(tuple(item) for item in geometry[k]["pairs"]))
        for k, labels in arm.items()
    } for arm in (role, no_role, reversed_role)]


def interpret_passages(rows):
    return {p.name: (replay.Leg(p.left, p.a, p.a + p.length), replay.Leg(p.right, p.b, p.b + p.length))
            for p in rows}


def physical_tables(geometry):
    return {name: tuple(pair for pair, (a, b) in enumerate(data["pairs"]) for _ in range(a, b))
            for name, data in geometry.items()}


def cluster_rows(rows, sites, members):
    return {
        str(j): tuple(rows[sites[i].row] for i in indices if sites[i].row in rows)
        for j, (indices, _) in enumerate(members)
        if any(sites[i].row in rows for i in indices)
    }


def stats(sites, groups, values):
    choice, _ = replay.winner(replay.row_contrasts(sites, values, "train"))
    rows = replay.row_contrasts(sites, values, "held")
    original = replay.held_stat(rows, choice)
    grouped = cluster_rows(rows, sites, groups)
    if choice is None or len(grouped) < 2:
        return original, replay.MISSING, choice
    category, sign = choice
    c = replay.CATEGORIES.index(category)
    cluster_scores = sorted((max(sign * v[c] for v in item) for item in grouped.values()), reverse=True)
    return original, cluster_scores[1], choice


def compare_nulls(tapes, physical, passages, expected, seeds, original):
    sites = [s for s in replay.sites_at(physical, passages) if s.split != "crossed"]
    assert [s.row for s in sites] == ["P02", "P11", "P12", "P13", "P18"]
    groups = replay.seam_components(sites)
    assert len(groups) == 3 and len({s.row for s in sites}) == len(sites)
    cache = []
    for site in sites:
        outside, flanks, left, _ = replay.window_context(tapes, site, 6)
        chart = replay.edges_outside(outside)
        score, _ = replay.direct_roles(flanks, chart)
        cache.append((flanks, left, chart, score))
    raw = [score for _, _, _, score in cache]
    s_original, s_grouped, selected = stats(sites, groups, raw)
    assert s_original == Fraction(original["observed"])
    assert original["selection"] == (list(selected) if selected else None)

    tables = []
    for indices, menu in groups:
        table = {}
        for d in menu:
            charted = {}
            for i in indices:
                outside, flanks, _, _ = replay.window_context(tapes, sites[i], 6, d)
                charted[i] = replay.direct_roles(flanks, replay.edges_outside(outside))[0]
            table[d] = charted
        tables.append(table)

    def at_offsets(choices):
        scores = {i: value for table, d in zip(tables, choices) for i, value in table[d].items()}
        return stats(sites, groups, [scores[i] for i in range(len(sites))])[:2]

    exact = [at_offsets(shifts) for shifts in product(*tables)]
    rng = Random(seeds[0])
    moved = [at_offsets([rng.choice(menu) for _, menu in groups]) for _ in range(399)]
    rng = Random(seeds[1])
    targets = replay.order_tables(sites, cache)
    arrows = []
    for _ in range(399):
        priorities = {body: labels.copy() for body, labels in targets.items()}
        for order in priorities.values():
            rng.shuffle(order)
        score = replay.arrow_contrasts(sites, cache, priorities)
        arrows.append(stats(sites, groups, score)[:2])

    replay.verify_null([a[0] for a in moved], s_original, original["nulls"]["displacement"])
    replay.verify_null([a[0] for a in arrows], s_original, original["nulls"]["arrows"])
    arm = {"selected": list(selected) if selected is not None else None,
           "expected": list(expected),
           "row_contrasts": {row: list(map(str, vals)) for row, vals in
                             replay.row_contrasts(sites, raw, "held").items()}}
    for j, (name, value) in enumerate((("original", s_original), ("grouped", s_grouped))):
        move_p, map_p = (Fraction(1 + sum(score[j] >= value for score in draw), 400)
                         for draw in (moved, arrows))
        exact_p = Fraction(sum(score[j] >= value for score in exact), len(exact))
        arm[name] = {
            "score": str(value), "p": list(map(str, (move_p, map_p))),
            "exact_displacement": str(exact_p),
            "call": value > 0 and max(move_p, map_p) <= Fraction(1, 20),
            "exact_displacement_call": value > 0 and max(exact_p, map_p) <= Fraction(1, 20),
        }
    assert arm["original"]["call"] == original["call"]
    return arm


def run():
    start = perf_counter()
    geometry = json.loads((main.RESULTS / "eye.json").read_text())["physical"]
    rows = main.read_atlas()
    passages = interpret_passages(rows)
    physical = physical_tables(geometry)
    rng = Random(PACKET_SEED)
    cases = []
    for case in range(16):
        choice = main.SIGNS[case % len(main.SIGNS)]
        expected = tuple(main.choice_record(choice))
        arms = {}
        for arm, bodies in enumerate(make_packets(rng, geometry, choice)):
            a = NULL_BASE + 6 * case + 2 * arm
            seeds = (a, a + 1)
            original = main.evaluate(bodies, rows, seeds)
            score = compare_nulls({k: v.labels for k, v in bodies.items()}, physical, passages,
                                  expected, seeds, original)
            if arm == 0:
                assert len(original["training_rows"]) == 1 and len(original["held_rows"]) == 4
                assert score["selected"] == list(expected)
            arms[ARM_NAMES[arm]] = score
        cases.append(arms)
    counts = {}
    for rule in ("original", "grouped"):
        total = {
            name: sum(case[name][rule]["call"] and (
                name != "role" or case[name]["selected"] == case[name]["expected"]) for case in cases)
            for name in ARM_NAMES
        }
        total["qualified"] = (total["role"] >= 12 and total["no_role"] <= 1
                              and total["reversed_other_seam"] <= 1)
        counts[rule] = total
    main.write("geometry_power.json", {"summary": counts, "cases": cases, "null_draws": 48 * 798,
                                       "exact_displacements": 48 * 126,
                                       "seconds": perf_counter() - start, "finished_utc": main.utc()})
    print(counts)


if __name__ == "__main__":
    run()
