"""Enumerate all old-fingerprint false copies around clean later-half sources."""

import argparse
import json
import random
import time
from collections import Counter
from itertools import product

from conditioned import load, packed_indexes
from extend import (
    EXTENDED, OVERLAP, RESULTS, SETTINGS, SPANS, W012, Catalog, CleanCarriers,
    added_binding, encode, finish_chart, inventory, live_packet, tagged, verse_menu, windows_from,
)
from independent import DirectCarriers, equal_pairs


def placement_key(row):
    return row.rune, row.offset, row.text


def placement_pairs(pools, support, direct):
    before = 0
    legal = []
    for a, b in product(*pools):
        if a.text[OVERLAP] == b.text[OVERLAP] or a.overlaps(b):
            continue
        before += 1
        hosts = support.pair(a.text, b.text)
        assert (hosts is not None) == direct.feasible(a, b)
        if hosts:
            legal.append(((a, b), hosts))
    return legal, before


def review_case(truth, type_views, pairs, before, support, alphabet, rng):
    physical, _ = live_packet((truth, truth), support, alphabet, rng)
    observed = windows_from(physical)
    assert tuple(map(equal_pairs, observed)) == tuple(map(equal_pairs, type_views))
    slots = inventory(alphabet)
    stores = ({}, {})
    tally = Counter(dict.fromkeys(SETTINGS, 0))
    example = None
    for rows, hosts in pairs:
        capable = []
        for side, (row, host, span) in enumerate(zip(rows, hosts, EXTENDED)):
            if row.text not in stores[side]:
                stores[side][row.text] = added_binding(row.text, observed[side], observed[side + 2], side)
            forward, conflict = stores[side][row.text]
            capable.append(conflict is None)
            if conflict is None:
                recoded = encode(row, host.text, finish_chart(slots, forward))
                assert recoded[16 + span.start:16 + span.stop] == observed[side + 2]
        left, right = capable
        tally["old"] += 1
        tally["left"] += left
        tally["right"] += right
        tally["both"] += left and right
        if left and right and example is None:
            example = {"sources": [row.__dict__ for row in rows], "carriers": [host.text for host in hosts],
                       "aligned_plaintext_differences": sum(x != y for x, y in
                                                           zip(*(row.text[OVERLAP] for row in rows)))}
    return {"truth": truth.__dict__, "count_before_body_legality": before,
            "survivors": tally, "historical": False, "example": example,
            "explicit_binding_queries": sum(map(len, stores))}


def summarize(rows):
    counts = {name: sum(row["survivors"][name] for row in rows) for name in SETTINGS}
    support = len({row["truth"]["text"] for row in rows})
    return {"contested_truth_placements": len(rows), "contested_distinct_truths": support,
            "supported_by_24_distinct_truths": support >= 24, "survivors": counts,
            "cases_with_rivals": {name: sum(row["survivors"][name] > 0 for row in rows) for name in SETTINGS},
            "eliminates_75pct": counts["old"] > 0 and 4 * counts["both"] <= counts["old"]}


def edition(language, inputs):
    seed = {"EN": 114501, "FI": 114502}[language]
    rng = random.Random(seed)
    historical = load(RESULTS / f"extension_{language}.json", inputs)["historical"]["cases"]
    prior = {(row["source"]["rune"], row["source"]["offset"], row["source"]["text"]): row for row in historical}
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    catalog = Catalog(placements)
    packed = packed_indexes(catalog)
    early = [row for row in placements if row.rune <= 25]
    support, direct = CleanCarriers(early), DirectCarriers(early)
    rows = []
    clean = 0
    direct_placements = 0
    for truth in placements:
        if truth.rune < 26 or truth.word != 0 or not support.pair(truth.text, truth.text):
            continue
        clean += 1
        stream = tagged(truth.text)
        type_views = tuple(stream[span] for span in SPANS)
        views = catalog.views(type_views)
        expected = tuple(view.get(equal_pairs(glyph), set()) for view, glyph in zip(packed, type_views))
        assert views == expected
        direct_placements += 1
        p, q = (choice - {truth.text} for choice in views[:2])
        if not p or not q:
            continue
        alternatives, before = placement_pairs(tuple(catalog.locations(choice) for choice in (p, q)),
                                               support, direct)
        if not alternatives:
            continue
        assert direct.feasible(truth, truth)
        outcome = review_case(truth, type_views, alternatives, before, support, alphabet, rng)
        table_counts = {"old": len(alternatives), "left": 0, "right": 0, "both": 0}
        for (a, b), _ in alternatives:
            left, right = a.text in views[2], b.text in views[3]
            table_counts["left"] += left
            table_counts["right"] += right
            table_counts["both"] += left and right
        assert outcome["survivors"] == table_counts
        if placement_key(truth) in prior:
            original = prior[placement_key(truth)]
            assert outcome["survivors"] == original["legal_survivors"]
            assert before == original["old_different_core_pairs"]
            outcome["historical"] = True
        rows.append(outcome)
    old = [row for row in rows if row["historical"]]
    new = [row for row in rows if not row["historical"]]
    assert len(old) == len(historical)
    return {"clean_truth_placements": clean, "independent_full_set_replays": 4 * direct_placements,
            "explicit_role_bindings": sum(row["explicit_binding_queries"] for row in rows),
            "carrier_checks": dict(direct.scans), "summary": {"all": summarize(rows), "new": summarize(new),
                                                              "historical": summarize(old)},
            "contested": rows, "seed": seed}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    began, clock = W012.utc(), time.perf_counter()
    inputs = {}
    result = edition(args.language, inputs)
    result.update(start=began, finish=W012.utc(), seconds=time.perf_counter() - clock, inputs=inputs)
    path = RESULTS / f"stress_census_{args.language}.json"
    path.write_text(json.dumps(result, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(args.language, result["summary"], result["seconds"], flush=True)


if __name__ == "__main__":
    main()
