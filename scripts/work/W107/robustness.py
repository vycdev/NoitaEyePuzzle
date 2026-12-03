"""Verify minimal literal sensitivity and challenge the anonymous-profile rule."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import comb
from random import Random
from time import perf_counter

from calibrate import add_plant, background, choose_disjoint, synthesize
from diagnose import assess
from screen import OUT, WIDTHS, Site, atlas_masks, no_doubles, patterned, write_receipt

SEED = 2026120310740
CASES = 32


def exact_partition_counts():
    controls = []
    for width in WIDTHS:
        edges = [(i, j) for i, j in combinations(range(width), 2) if j - i > 1]
        degree = [sum(i in edge for edge in edges) for i in range(width)]
        counts = {
            "one_double": comb(width - 1, 2),
            "two_doubles": comb(len(edges), 2) - sum(comb(n, 2) for n in degree),
            "one_triple": comb(width - 2, 3),
        }
        assert counts["one_double"] == len(edges)
        assert counts["two_doubles"] == sum(len(set(a + b)) == 4 for a, b in combinations(edges, 2))
        assert counts["one_triple"] == sum(j > i + 1 and k > j + 1
                                          for i, j, k in combinations(range(width), 3))
        # A second two-double enumeration chooses four occupied positions and one of three pairings.
        pairings = ((0, 1, 2, 3), (0, 2, 1, 3), (0, 3, 1, 2))
        assert counts["two_doubles"] == sum(
            occupied[b] > occupied[a] + 1 and occupied[d] > occupied[c] + 1
            for occupied in combinations(range(width), 4) for a, b, c, d in pairings
        )
        probabilities = {name: Fraction(n - 1, n) for name, n in counts.items()}
        controls.append({"width": width, "partitions": counts,
                         "conditional_different_partition": {name: [p.numerator, p.denominator]
                                                             for name, p in probabilities.items()}})
    return controls


def swap_blocks(body, start, alternate, width):
    return (body[:start] + body[alternate:alternate + width] + body[start + width:alternate]
            + body[start:start + width] + body[alternate + width:])


def move(planted, alternates):
    bodies = list(planted)
    for (panel, _, start, width), alternate in alternates.items():
        assert alternate >= start + width
        bodies[panel] = swap_blocks(bodies[panel], start, alternate, width)
    return tuple(bodies)


def make_literal_background(lengths, pairs, alternates, masks, rng):
    for draw in range(1, 65):
        base = tuple(background(length, rng) for length in lengths)
        samples = [(pair, add_plant(base, pair, rng)) for pair in pairs]
        at_boundary = synthesize(base, samples, 2, True)
        displaced = move(at_boundary, alternates)
        if all(map(no_doubles, displaced)):
            break
    else:
        raise RuntimeError("The matched moved-control background hit its proposal cap")
    assert tuple(map(Counter, at_boundary)) == tuple(map(Counter, displaced))
    for (panel, _, start, width), alternate in alternates.items():
        assert masks[panel].isdisjoint(range(start, start + width))
        assert masks[panel].isdisjoint(range(alternate, alternate + width))
        assert displaced[panel][alternate:alternate + width] == at_boundary[panel][start:start + width]
        assert swap_blocks(displaced[panel], start, alternate, width) == at_boundary[panel]
    return base, at_boundary, displaced, samples, draw


def triple_patterns(width, labels):
    a, b, c, d, *tail = labels
    return (a, b, a, c, a, d, *tail[:width - 6]), (a, b, c, a, d, a, *tail[:width - 6])


def independently_ordered(unit, rng):
    for _ in range(10_000):
        proposal = list(unit)
        rng.shuffle(proposal)
        if no_doubles(proposal):
            return tuple(proposal)
    raise RuntimeError("Independent profile-order control hit its proposal cap")


def anonymous_pair_profiles(base, pairs, rng):
    reserved = set()
    copied = list(base)
    independent = list(base)
    shapes = []
    for i, pair in enumerate(pairs):
        generate = patterned if i == 0 else triple_patterns
        units = []
        for side, (panel, _, start, width) in enumerate(pair):
            flanks = set(base[panel][start - 1:start]) | set(base[panel][start + width:start + width + 1])
            labels = rng.sample(sorted(set(range(83)) - reserved - flanks), width - 2)
            reserved.update(labels)
            unit = generate(width, labels)[side]
            control = independently_ordered(unit, rng)
            assert Counter(unit) == Counter(control)
            copied[panel] = base[panel][:start] + unit + base[panel][start + width:]
            independent[panel] = base[panel][:start] + control + base[panel][start + width:]
            units.append((unit, control))
        shapes.append((pair, units))
    assert all(map(no_doubles, copied)) and all(map(no_doubles, independent))
    assert tuple(map(Counter, copied)) == tuple(map(Counter, independent))
    return tuple(copied), tuple(independent), shapes


def main():
    began = perf_counter()
    rng = Random(SEED)
    partitions = exact_partition_counts()
    primary = json.loads((OUT / "primary.json").read_text(encoding="utf-8"))
    pools = {Site(*site): starts for site, starts in primary["geometric_sites"]}
    movable = tuple(site for site, starts in pools.items() if starts[-1] >= site.start + site.width)
    sites = tuple(pools)
    masks = atlas_masks()
    lengths = [max(row[3] for row in primary["rows"] if row[0] == panel)
               for panel in range(len(masks))]
    results = []
    for index in range(CASES):
        widths = tuple(WIDTHS[(index + step) % len(WIDTHS)] for step in (0, 1))
        pairs = choose_disjoint(movable, pools, widths, rng)
        assert pairs is not None
        alternates = {site: rng.choice([start for start in pools[site] if start >= site.start + site.width])
                      for pair in pairs for site in pair}
        base, positive, moved, plant, attempts = make_literal_background(lengths, pairs, alternates, masks, rng)
        anonymous, independent, shapes = anonymous_pair_profiles(base, pairs, rng)
        arms = {"literal_boundary": positive, "literal_moved": moved,
                "anonymous_reordered": anonymous, "anonymous_independent": independent}
        results.append({
            "case": index + 1, "plant": plant, "profile_plant": shapes, "attempts": attempts,
            "alternate_starts": [(s, start) for s, start in alternates.items()],
            "arms": {name: assess(packet, masks, sites, pools, rng) for name, packet in arms.items()},
        })
    summary = {}
    for arm in ("literal_boundary", "literal_moved", "anonymous_reordered", "anonymous_independent"):
        fits = [row["arms"][arm] for row in results]
        literal = arm.startswith("literal")
        tag = "literal" if literal else "profile"
        summary[arm] = {
            "passes": sum(fit["passes"]["literal_geometry"] if literal
                          else "profile" in fit["passes"]["two_components_geometry"] for fit in fits),
            "shuffle_tail_below_bar": sum(fit["tails"]["shuffle"][tag] <= (.05 if literal else .025)
                                          for fit in fits),
            "endpoint_tail_below_bar": sum(fit["tails"]["geometry_only"][tag] <= (.05 if literal else .025)
                                           for fit in fits),
            "has_disjoint_support": sum(fit["disjoint_support"][tag] for fit in fits),
        }
    summary["qualifies"] = {
        "literal_two_pairs": summary["literal_boundary"]["passes"] >= 24
        and summary["literal_moved"]["passes"] <= 3,
        "anonymous_profile_two_pairs": summary["anonymous_reordered"]["passes"] >= 24
        and summary["anonymous_independent"]["passes"] <= 3,
    }
    result = {"seed": SEED, "summary": summary, "exact_partition_check": partitions,
              "cases": results, "elapsed_seconds": perf_counter() - began}
    write_receipt("robustness.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "cases"}))


if __name__ == "__main__":
    main()
