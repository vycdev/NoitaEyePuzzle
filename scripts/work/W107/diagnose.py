"""Calibrate component counts on fresh matched synthetic row packets."""

import json
from collections import Counter
from fractions import Fraction
from random import Random
from time import perf_counter

from calibrate import add_plant, background, choose_disjoint, synthesize
from replay import direct_scan
from screen import (
    DRAWS, OUT, WIDTHS, Site, atlas_masks, disjoint, draw_endpoints, maximum,
    prepare_endpoints, rows_of_candidates, score, shuffle_draws, window_menu,
    write_receipt,
)

SEED = 2026120310730
CASES = 32


def score_ceiling(draws):
    perfect = sum(value == 1 for value in draws)
    return {"perfect": perfect, "draws": len(draws), "min_inclusive_p": (perfect + 1) / (len(draws) + 1)}


def archived_floors():
    floors = {}
    p = json.loads((OUT / "primary.json").read_text(encoding="utf-8"))
    for arm in ("shuffle", "endpoint"):
        floors["primary_" + arm] = score_ceiling([maximum(counts) for counts, _ in p[arm]])
    ext = json.loads((OUT / "extensions.json").read_text(encoding="utf-8"))
    for test in ("relaxed", "shifted"):
        for arm, packets in ext[test]["null_packets"].items():
            floors[test + "_" + arm] = score_ceiling([max(map(maximum, packet)) for packet in packets])
    longer = json.loads((OUT / "longer.json").read_text(encoding="utf-8"))
    for arm, packets in longer["longer_prefix_test"]["null_packets"].items():
        floors["longer_" + arm] = score_ceiling([maximum(counts) for counts in packets])
    return floors


def assess(bodies, masks, sites, pools, rng):
    seeds = [rng.getrandbits(64) for _ in range(3)]
    windows = window_menu(bodies, sites)
    observed, hits = score(windows, keep_witnesses=True)
    direct, direct_hits = direct_scan(bodies, sites)
    assert direct == list(map(list, observed)) and direct_hits == set(hits)
    conditional = rows_of_candidates(bodies, (span.site for span in windows), pools)
    geometry_only = rows_of_candidates(bodies, sites, pools, repeat_only=False)
    packets = {
        "shuffle": [counts for counts, _ in shuffle_draws(bodies, masks, sites, Random(seeds[0]))]
    }
    for arm, rows, seed in (("conditional", conditional, seeds[1]), ("geometry_only", geometry_only, seeds[2])):
        prepared = prepare_endpoints(rows)
        endpoint_rng = Random(seed)
        packets[arm] = [score(draw_endpoints(prepared, endpoint_rng))[0] for _ in range(DRAWS)]

    top = maximum(observed)
    counts = [sum(row[col] for row in observed) for col in (2, 3)]
    tags = ("literal", "profile")
    support = {
        tag: disjoint({(left.panel, right.panel) for kind, left, right in hits if kind == tag})
        for tag in tags
    }
    tails = {}
    distributions = {}
    floors = {}
    for arm, samples in packets.items():
        recomputed = [maximum(rows) for rows in samples]
        floors[arm] = score_ceiling(recomputed)
        tally = Counter((sum(row[2] for row in packet), sum(row[3] for row in packet))
                        for packet in samples)
        distributions[arm] = [[a, b, weight] for (a, b), weight in sorted(tally.items())]
        tails[arm] = {}
        for component, tag in enumerate(tags):
            exact = sum(weight for cell, weight in tally.items() if cell[component] >= counts[component])
            repeated = sum(sum(cell[component + 2] for cell in packet) >= counts[component]
                           for packet in samples)
            assert exact == repeated and sum(tally.values()) == DRAWS
            tails[arm][tag] = (1 + exact) / (DRAWS + 1)
        tails[arm]["original_max_rate"] = (1 + sum(value >= top for value in recomputed)) / (DRAWS + 1)
    passes = {
        "literal_conditional": bool(counts[0] and support["literal"]
                                    and tails["shuffle"]["literal"] <= .05
                                    and tails["conditional"]["literal"] <= .05),
        "literal_geometry": bool(counts[0] and support["literal"]
                                 and tails["shuffle"]["literal"] <= .05
                                 and tails["geometry_only"]["literal"] <= .05),
        "two_components_geometry": [
            tag for index, tag in enumerate(tags)
            if counts[index] and support[tag] and tails["shuffle"][tag] <= .025
            and tails["geometry_only"][tag] <= .025
        ],
    }
    return {"observed_counts": counts, "disjoint_support": support, "tails": tails, "max_rate": str(Fraction(top)),
            "ceiling_floors": floors, "null_count_distributions": distributions, "passes": passes, "seeds": seeds}


def main():
    began = perf_counter()
    rng = Random(SEED)
    ceilings = archived_floors()
    primary = json.loads((OUT / "primary.json").read_text(encoding="utf-8"))
    pools = {Site(*site): starts for site, starts in primary["geometric_sites"]}
    sites = tuple(pools)
    masks = atlas_masks()
    lengths = [max(row[3] for row in primary["rows"] if row[0] == panel)
               for panel in range(len(masks))]
    results = []
    for case in range(CASES):
        widths = tuple(WIDTHS[(case + pos) % len(WIDTHS)] for pos in range(4))
        pairs = choose_disjoint(sites, pools, widths, rng)
        assert pairs is not None
        base = tuple(background(length, rng) for length in lengths)
        planted = [(pair, add_plant(base, pair, rng)) for pair in pairs]
        arms = {name: synthesize(base, planted, 4, name == "reordered")
                for name in ("reordered", "unchanged")}
        assert tuple(map(Counter, arms["reordered"])) == tuple(map(Counter, arms["unchanged"]))
        results.append({"case": case + 1, "plant": planted,
                        "arms": {name: assess(packet, masks, sites, pools, rng)
                                 for name, packet in arms.items()}})
    summary = {}
    for rule in ("literal_conditional", "literal_geometry", "two_components_geometry"):
        summary[rule] = {
            arm: sum(bool(case["arms"][arm]["passes"][rule]) for case in results)
            for arm in ("reordered", "unchanged")
        }
        summary[rule]["qualifies"] = summary[rule]["reordered"] >= 24 and summary[rule]["unchanged"] <= 3
    result = {"seed": SEED, "summary": summary, "archived_ceiling_floors": ceilings,
              "cases": results, "elapsed_seconds": perf_counter() - began}
    write_receipt("scoring_diagnostic.json", result)
    print(json.dumps({key: value for key, value in result.items() if key != "cases"}))


if __name__ == "__main__":
    main()
