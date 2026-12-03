"""Exhaust the remaining source cells and the corpus-supported 28-cell null."""

import argparse
import json
import random
import time
from collections import Counter, defaultdict
from itertools import product

from conditioned import (
    ControlUniverse, audit_counts, exact_counts, load, packed_indexes, summarize,
)
from extend import (
    EXTENDED, HISTORICAL, RESULTS, W012, Catalog, CleanCarriers, Placement,
    carrier_labels, compatible, direct_types, encode, full_body, induced_bijection,
    inventory, receipt_pair, tagged, verse_menu,
)
from body_support import legal_body
from clean_false_copies import representatives
from independent import DirectCarriers, compatible_count, no_double


EXTRA = ((0, 1), (0, 1, 30, 31))
RANK = {letter: i for i, letter in enumerate(W012.ALPHABET)}


def counts(roles):
    prefix, suffix, both = Counter(), Counter(), Counter()
    for carrier in roles:
        a, b = carrier_labels(carrier)
        prefix[a] += 1
        suffix[b] += 1
        both[a, b] += 1
    return prefix, suffix, both


def check_arithmetic():
    rng = random.Random(114410)
    cells = tuple(product(range(3), repeat=2))
    for _ in range(1024):
        a, b = (rng.choices(cells, k=rng.randrange(16)) for _ in range(2))
        bundles = []
        for side in (a, b):
            bundles.append((Counter(x for x, _ in side), Counter(y for _, y in side), Counter(side)))
        assert compatible_count(*bundles) == sum(compatible(x, y) for x, y in product(a, b))
    return 1024


def observation_positions(side, mask):
    span = EXTENDED[side]
    return tuple(sorted((*range(span.start, span.stop),
                         *(position for i, position in enumerate(EXTRA[side]) if mask & (1 << i)))))


def compatible_masks(stream, observed, layouts):
    return tuple(induced_bijection(tuple(stream[pos] for pos in cells),
                                   tuple(observed[pos] for pos in cells)) is not None for cells in layouts)


def role_population(row, side, observed, early):
    width = 1 << len(EXTRA[side])
    layouts = tuple(observation_positions(side, mask) for mask in range(width))
    local = tagged(row.text)
    first = RANK[row.text[0]]
    warm_groups = defaultdict(list)
    witnesses = {}
    for host in early:
        types = direct_types(full_body(row, host.text))
        legal = no_double(types)
        assert legal == legal_body(row.text, host)
        if not legal:
            continue
        history = tuple(RANK[letter] % 3 for letter in host.final_two)
        a, b = history
        predicted = ((row.text[0], (b + 2 * a) % 3), (row.text[1], (first + 2 * b) % 3), *local[2:])
        assert predicted == types[16:48]
        if history not in witnesses:
            packed = compatible_masks(predicted, observed, layouts)
            raw = compatible_masks(types[16:48], observed, layouts)
            assert packed == raw and packed[0]
            witnesses[history] = packed
        warm_groups[history].append(host)
    result = []
    for mask in range(width):
        hosts = [host for key, group in warm_groups.items() if witnesses[key][mask] for host in group]
        result.append((counts(hosts), representatives(iter(hosts), carrier_labels)))
    return result


def complete_witness(row, host, observed, slots):
    types = direct_types(full_body(row, host.text))
    partial = induced_bijection(types[16:48], observed)
    assert partial is not None
    remaining = iter(sorted(set(range(len(slots))) - set(partial.values())))
    names = {item: partial[item] if item in partial else next(remaining) for item in slots}
    cipher = encode(row, host.text, names)
    assert cipher[16:48] == observed
    return {"source": row.__dict__, "carrier": host.text, "body_glyphs": cipher,
            "chart_in_inventory_order": tuple(names.values())}


def boundary_packet(case, old, certificates, catalog, early, alphabet):
    slots = inventory(alphabet)
    original, old_glyphs = receipt_pair(old["witness"]["copy"], slots)
    assert tuple(map(tuple, case["observations"])) == old_glyphs
    old_copy = old["witness"]["copy"]
    charts = tuple(dict(zip(slots, names)) for names in old_copy["full_charts_in_inventory_order"])
    observed = tuple(encode(*args)[16:48] for args in zip(original, old_copy["carrier_texts"], charts))
    views = catalog.views(old_glyphs)
    copy_candidates = sorted((views[2] & views[3]) - {original[0].text})
    distinct = [("different_source", tuple(Placement(**row) for row in witness["positions"]))
                for witness in certificates]
    genuine = [("genuine", original)]
    common = [("same_source_alternative", (catalog.spots[text][0],) * 2) for text in copy_candidates]
    cached = ({}, {})
    results = []
    for label, rows in genuine + common + distinct:
        for side, row in enumerate(rows):
            if row.text not in cached[side]:
                cached[side][row.text] = role_population(row, side, observed[side], early)
        a, b = (by_text[row.text] for by_text, row in zip(cached, rows))
        assignments = []
        last_hosts = None
        for right, left in product(b, a):
            cardinality = compatible_count(left[0], right[0])
            witness = next(((x, y) for x, y in product(left[1], right[1])
                            if compatible(carrier_labels(x), carrier_labels(y))), None)
            assert (cardinality > 0) == (witness is not None)
            assignments.append(cardinality)
            last_hosts = witness
        assert assignments[0] > 0 or label == "same_source_alternative"
        terminal = None
        if last_hosts:
            terminal = [complete_witness(*args, slots) for args in zip(rows, last_hosts, observed)]
        elif label == "genuine":
            raise AssertionError("Full source observation rejected the known legal key")
        results.append({"relation": label, "sources": tuple(row.__dict__ for row in rows),
                        "allowed_carrier_assignments": assignments, "full_chart_witness": terminal})
    return {"truth": case["source"], "actual_32_cell_observations": observed, "rows": results,
            "independent_carrier_body_replays": sum(map(len, cached)) * len(early)}


def natural_null(language, placements, alphabet, catalog):
    support, direct = CleanCarriers(row for row in placements if row.rune <= 25), DirectCarriers(
        row for row in placements if row.rune <= 25)
    universe = ControlUniverse(placements, catalog, support)
    cohort = [p for p in placements if p.rune >= 26 and p.word == 0 and support.pair(p.text, p.text)]
    supported = [row for row in cohort if universe.supports(row, 28)]
    if not supported:
        return {"language": language, "clean_line_starts": len(cohort), "cases": [],
                "summary": summarize([], (28,))[28], "physical_pairs_replayed": 0}
    replay_indexes = packed_indexes(catalog)
    rows = []
    for row in supported:
        result = exact_counts(row, 28, universe, catalog, {})
        replayed = audit_counts(row, 28, universe, support, direct, alphabet, replay_indexes, result)
        assert replayed > 0
        rows.append({"truth": row.__dict__, "widths": {28: result}, "physical_pairs_replayed": replayed})
    return {"language": language, "clean_line_starts": len(cohort), "cases": rows,
            "summary": summarize(rows, (28,))[28],
            "physical_pairs_replayed": sum(row["physical_pairs_replayed"] for row in rows)}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    began, clock = W012.utc(), time.perf_counter()
    inputs = {}
    old = load(HISTORICAL / "clean_false_copies.json", inputs)["editions"][language]["cases"]
    fixed = load(RESULTS / f"extension_{language}.json", inputs)["historical"]["cases"]
    ablation = load(RESULTS / f"ablation_{language}.json", inputs)["cases"]
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    early = CleanCarriers(row for row in placements if row.rune <= 25).early
    catalog = Catalog(placements)
    assert len(old) == len(fixed) == len(ablation)
    tiny = check_arithmetic()
    boundary = []
    for original, packet, replay in zip(old, fixed, ablation):
        residual = replay["joint_survivor_certificates"]
        assert len(residual) == packet["legal_survivors"]["both"]
        if residual:
            boundary.append(boundary_packet(packet, original, residual, catalog, early, alphabet))
    null = natural_null(language, placements, alphabet, catalog)
    report = {"start": began, "finish": W012.utc(), "seconds": time.perf_counter() - clock,
              "inputs": inputs, "added_cells": EXTRA, "small_pair_oracles": tiny,
              "boundary": boundary, "natural_28_cell_null": null}
    path = RESULTS / f"boundary_{language}.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(language, null["summary"],
          [[(row["relation"], row["allowed_carrier_assignments"][0], row["allowed_carrier_assignments"][-1])
            for row in case["rows"]] for case in boundary], report["seconds"], flush=True)


if __name__ == "__main__":
    main()
