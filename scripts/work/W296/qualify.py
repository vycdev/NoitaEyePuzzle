"""Finite three-bit oracle and seeded XOR / mod-83 comparison packets."""

from collections import Counter
from itertools import combinations, permutations, product
import random

from algebra import Arrow, pair_count, set_bits, verify_xor, verify_z83
from inputs import GLYPHS, configurations


def tiny_control():
    glyph_count = 4
    kinds = [(0, 0), *combinations(range(glyph_count), 2)]
    arrows = [Arrow(m, offset, x, y)
              for m in range(2) for offset, (x, y) in enumerate(kinds)]
    subsets = 1 << len(arrows)
    allowed = bytearray(subsets)
    assignments = 0
    for chart in permutations(range(8), glyph_count):
        masks = [0] * 8
        for offset, (x, y) in enumerate(kinds):
            masks[chart[x] ^ chart[y]] |= 1 << offset
        for m0, m1 in product(range(8), repeat=2):
            allowed[masks[m0] | (masks[m1] << len(kinds))] = 1
            assignments += 1

    # A supported menu remains legal after removing any equation.
    for bit in range(len(arrows)):
        width = 1 << bit
        for start in range(0, subsets, 2 * width):
            for subset in range(start, start + width):
                allowed[subset] |= allowed[subset + width]

    counts = Counter()
    for subset, fits in enumerate(allowed):
        ids = list(set_bits(subset))
        rank, groups, _ = verify_xor(arrows, arrows, glyph_count, 2, ids)
        assert bool(fits) == (not groups), (subset, fits, rank, groups)
        _, diagnostic = verify_z83(arrows, arrows, glyph_count, 2, ids)
        counts[f"xor_{'legal' if fits else 'excluded'}"] += 1
        counts[f"z83_{'excluded' if diagnostic else 'legal'}"] += 1
        counts["pair_disagreements"] += groups != diagnostic
        counts["xor_witnesses_replayed"] += pair_count(groups)
    return {
        "glyphs": glyph_count, "equation_types": len(arrows), "equation_subsets": subsets,
        "literal_chart_mask_assignments": assignments, "counts": dict(counts),
    }


def packets(rng, passages, law):
    size = 128 if law == "xor" else 83
    chart = rng.sample(range(size), GLYPHS)
    inverse = {x: i for i, x in enumerate(chart)}
    arrows, masks = [], []
    special = None
    for row, p in enumerate(passages):
        m = rng.randrange(1, size)
        masks.append(m)
        translated = [(x ^ m if law == "xor" else (x + m) % size) for x in chart]
        eligible = [g for g, y in enumerate(translated) if y in inverse]
        if row == 0:
            candidates = [g for g in eligible if inverse[translated[g]] in eligible]
            first = rng.choice(candidates)
            second = inverse[translated[first]]
            remaining = [g for g in eligible if g not in (first, second)]
            distinct = rng.sample(remaining, p.distinct - 2)
            sources = distinct + rng.choices(distinct, k=p.length - p.distinct)
            rng.shuffle(sources)
            sources[4:4] = [first, second]
        else:
            distinct = rng.sample(eligible, p.distinct)
            sources = distinct + rng.choices(distinct, k=p.length - p.distinct)
            rng.shuffle(sources)
        targets = [inverse[translated[g]] for g in sources]
        arrows.extend(Arrow(row, offset, x, y) for offset, (x, y) in enumerate(zip(sources, targets)))
        if row == 0:
            assert len(set(sources)) == len(set(targets)) == p.distinct
            assert sources.count(first) == sources.count(second) == 1
            assert sources[5] == targets[4]
            if law == "xor":
                assert targets[5] == sources[4]
                candidate = rng.choice(sorted(set(range(GLYPHS)) - set(targets)))
                special = tuple(sorted((sources[4], candidate))), candidate
            else:
                assert targets[5] != sources[4]
                special = tuple(sorted((sources[4], targets[5]))), None

    return arrows, chart, masks, special


def supplied_replay(arrows, ids, chart, masks, law):
    assert len(chart) == len(set(chart)) == GLYPHS
    assert min(chart) >= 0 and max(chart) < (128 if law == "xor" else 83)
    for index in ids:
        m, _, x, y = arrows[index]
        output = chart[x] ^ masks[m] if law == "xor" else (chart[x] + masks[m]) % 83
        assert output == chart[y]
    return len(ids)


def contains_pair(groups, pair):
    return any(pair[0] in group and pair[1] in group for group in groups)


def large_controls(passages):
    seeds = {"xor": 2026120429601, "z83": 2026120429602}
    counts = Counter()
    rows = []
    for law, seed in seeds.items():
        rng = random.Random(seed)
        for packet in range(24):
            arrows, chart, masks, (pair, corrupt) = packets(rng, passages, law)
            versions = [(law, arrows)]
            if law == "xor":
                mutable = arrows.copy()
                original = mutable[5]
                mutable[5] = Arrow(original.row, original.offset, original.source, corrupt)
                assert arrows[4].target == mutable[5].source and arrows[4].source != corrupt
                row0 = [a for a in mutable if a.row == 0]
                assert len({a.source for a in row0}) == len({a.target for a in row0})
                versions.append(("mutant", mutable))

            for kind, version in versions:
                stats = Counter()
                for trim, removed, ids in configurations(version, passages):
                    assert len(ids) == len(set(ids))
                    _, x_groups, _ = verify_xor(
                        version, version, GLYPHS, len(passages), ids,
                        factorized_replay=(removed not in (-1, 0)),
                    )
                    _, z_groups = verify_z83(version, version, GLYPHS, len(passages), ids)
                    if kind == "xor":
                        assert not x_groups
                        stats["supplied_cells"] += supplied_replay(version, ids, chart, masks, law)
                        if removed != 0:
                            assert contains_pair(z_groups, tuple(sorted((version[4].source, version[4].target))))
                    elif kind == "mutant":
                        if removed == 0:
                            assert not x_groups
                            stats["supplied_cells"] += supplied_replay(version, ids, chart, masks, law)
                        else:
                            assert contains_pair(x_groups, pair)
                    else:
                        assert not z_groups
                        stats["supplied_cells"] += supplied_replay(version, ids, chart, masks, law)
                        if removed != 0:
                            assert contains_pair(x_groups, pair)
                    stats["configurations"] += 1
                    stats["xor_excluded"] += bool(x_groups)
                    stats["z83_excluded"] += bool(z_groups)
                    stats["xor_witnesses_replayed"] += pair_count(x_groups)
                    stats["xor_z83_decision_disagreements"] += bool(x_groups) != bool(z_groups)
                    stats["P01_removed"] += removed == 0
                    stats[f"trim_{trim}_xor_excluded"] += bool(x_groups)
                    stats[f"trim_{trim}_z83_excluded"] += bool(z_groups)
                counts.update({kind + "_" + key: value for key, value in stats.items()})
                rows.append({"kind": kind, "ordinal": packet, "counts": dict(stats)})
    return {"seeds": seeds, "packets": rows, "totals": dict(counts)}
