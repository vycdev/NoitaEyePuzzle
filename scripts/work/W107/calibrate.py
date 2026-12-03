"""Calibrate power using published row and mask geometry with synthetic labels."""

import json
from collections import Counter
from fractions import Fraction
from itertools import combinations
from math import prod
from random import Random
from time import perf_counter

from replay import direct_scan
from screen import OUT, WIDTHS, atlas_masks, evaluate, no_doubles, patterned, write_receipt

SEED = 2026120310710
CASES = 32


def background(length, rng):
    values = [rng.randrange(83)]
    for _ in range(1, length):
        symbol = rng.randrange(82)
        values.append(symbol + (symbol >= values[-1]))
    return tuple(values)


def choose_disjoint(sites, pools, widths, rng):
    by_width = {
        width: [site for site in sites if site.width == width and len(pools[site]) > 1]
        for width in WIDTHS
    }
    candidates = []
    for width in widths:
        pairs = [(left, right) for left, right in combinations(by_width[width], 2)
                 if left.panel != right.panel]
        rng.shuffle(pairs)
        candidates.append(pairs)

    def search(depth, occupied):
        if depth == len(widths):
            return []
        for pair in candidates[depth]:
            panels = {site.panel for site in pair}
            if occupied.isdisjoint(panels):
                tail = search(depth + 1, occupied | panels)
                if tail is not None:
                    return [pair] + tail
        return None

    return search(0, set())


def add_plant(base, pair, rng):
    # Exclude flanks so both orders remain legal without redrawing the background.
    forbidden = set()
    for panel, _, start, width in pair:
        forbidden.add(base[panel][start - 1])
        if start + width < len(base[panel]):
            forbidden.add(base[panel][start + width])
    width = pair[0].width
    labels = rng.sample(sorted(set(range(83)) - forbidden), width - 2)
    return patterned(width, labels)


def synthesize(base, planted, use, reordered):
    bodies = list(base)
    for (left, right), (original, permuted) in planted[:use]:
        for (panel, _, start, width), order in (
            (left, original), (right, permuted if reordered else original)
        ):
            bodies[panel] = bodies[panel][:start] + order + bodies[panel][start + width:]
    assert all(map(no_doubles, bodies))
    return tuple(bodies)


def digest_fit(bodies, masks, sites, pools, rng):
    seeds = [rng.getrandbits(64), rng.getrandbits(64)]
    fit = evaluate(bodies, masks, sites, pools, *seeds)
    direct_counts, direct_witnesses = direct_scan(bodies, sites)
    assert direct_counts == list(map(list, fit["counts"]))
    assert direct_witnesses == set(fit["witnesses"])
    row_factors = [len(set().union(*(pool for _, pool in menus)))
                   for _, menus in fit["rows"]]
    same_packet = Fraction(1, prod(row_factors))
    return {
        "counts": fit["counts"],
        "witness_edges": fit["witness_edges"],
        "disjoint_witnesses": fit["disjoint_witnesses"],
        "disjoint_movable": fit["disjoint_movable"],
        "tails": fit["tails"],
        "endpoint_exact_return_floor": [same_packet.numerator, same_packet.denominator],
        "passes": fit["signal_bar"],
        "seeds": seeds,
    }


def main():
    began = perf_counter()
    rng = Random(SEED)
    primary = json.loads((OUT / "primary.json").read_text(encoding="utf-8"))
    from screen import Site
    pools = {Site(*site): starts for site, starts in primary["geometric_sites"]}
    sites = tuple(pools)
    masks = atlas_masks()
    lengths = [max(row[3] for row in primary["rows"] if row[0] == panel)
               for panel in range(len(masks))]
    results = []
    arm_settings = {
        "two_reordered": (2, True),
        "four_reordered": (4, True),
        "four_unchanged": (4, False),
    }
    for case in range(CASES):
        widths = tuple(WIDTHS[(case + slot) % len(WIDTHS)] for slot in range(4))
        pairs = choose_disjoint(sites, pools, widths, rng)
        if pairs is None:
            results.append({"case": case + 1, "widths": widths, "status": "infeasible"})
            continue
        base = tuple(background(length, rng) for length in lengths)
        planted = [(pair, add_plant(base, pair, rng)) for pair in pairs]
        arms = {name: synthesize(base, planted, *settings) for name, settings in arm_settings.items()}
        assert tuple(map(Counter, arms["four_reordered"])) == tuple(map(Counter, arms["four_unchanged"]))
        fits = {name: digest_fit(packet, masks, sites, pools, rng) for name, packet in arms.items()}
        results.append({"case": case + 1, "plant": planted, "arms": fits})
    summary = {}
    for name in arm_settings:
        fits = [row["arms"][name] for row in results if "arms" in row]
        summary[name] = {
            "completed": len(fits),
            "passes": sum(fit["passes"] for fit in fits),
            "disjoint_witnesses": sum(fit["disjoint_witnesses"] for fit in fits),
            "disjoint_movable": sum(fit["disjoint_movable"] for fit in fits),
            "shuffle_p_le_05": sum(fit["tails"]["shuffle"]["p"] <= .05 for fit in fits),
            "endpoint_p_le_05": sum(fit["tails"]["endpoint"]["p"] <= .05 for fit in fits),
            "exact_return_floor_gt_05": sum(Fraction(*fit["endpoint_exact_return_floor"]) > .05
                                            for fit in fits),
        }
    adequate_power = (
        summary["four_reordered"]["completed"] == CASES
        and summary["four_reordered"]["passes"] >= 24
        and summary["four_unchanged"]["passes"] <= 3
    )
    result = {"seed": SEED, "summary": summary, "adequate_power": adequate_power,
              "cases": results, "elapsed_seconds": perf_counter() - began}
    write_receipt("power.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "cases"}))


if __name__ == "__main__":
    main()
