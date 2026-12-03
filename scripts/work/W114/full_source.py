"""Exhaust all remaining complete-source ambiguities in the finite W114 corpus."""

import argparse
import json
import random
import time
from collections import Counter, defaultdict
from itertools import product

from boundary import complete_witness, counts
from conditioned import load
from extend import (
    OVERLAP, RESULTS, W012, Catalog, CleanCarriers, Placement, carrier_labels,
    compatible, direct_types, full_body, induced_bijection, inventory, live_packet,
    verse_menu, windows_from,
)
from body_support import intrinsic, near_join
from clean_false_copies import representatives
from independent import compatible_count, equal_pairs, no_double
from stress_census import placement_key


RESIDUES = {letter: n % 3 for n, letter in enumerate(W012.ALPHABET)}


def warm_types(source, history, rest):
    older, previous = history
    first, second = source[:2]
    return ((first, (previous - older) % 3), (second, (RESIDUES[first] - previous) % 3), *rest)


class WholeSource:
    def __init__(self, early, alphabet):
        self.early = defaultdict(list)
        for host in early:
            if host.internal_clean:
                self.early[tuple(RESIDUES[letter] for letter in host.final_two)].append(host)
        self.slots = inventory(alphabet)
        self.audits = Counter()

    def role(self, row, observed):
        desired = equal_pairs(observed)
        rest = direct_types(row.text)[2:]
        permitted = []
        for history in product(range(3), repeat=2):
            filled = warm_types(row.text, history, rest)
            agrees = induced_bijection(filled, observed) is not None
            assert agrees == (equal_pairs(filled) == desired)
            self.audits["bidirectional_history_checks"] += 1
            if agrees:
                permitted.append(history)
        if intrinsic(row.text) or not permitted:
            return counts(()), ()
        front, back = row.text[:3], row.text[-3:]
        hosts = []
        for history in permitted:
            raw = self.early[history]
            # The only unchecked adjacent comparisons across the two joins use these endpoints.
            clean = [host for host in raw if not near_join(host.prefix_tail, front)
                     and not near_join(back, host.suffix_head)]
            disposition = set(clean)
            for host in dict.fromkeys(raw[:8] + raw[-8:] + clean[:8] + clean[-8:]):
                audited = direct_types(full_body(row, host.text))
                assert no_double(audited) == (host in disposition)
                assert audited[16:48] == warm_types(row.text, history, rest)
                assert induced_bijection(audited[16:48], observed) is not None
                self.audits["explicit_carrier_body_replays"] += 1
            hosts.extend(clean)
        return counts(hosts), representatives(iter(hosts), carrier_labels)

    def pair(self, rows, observed, saved):
        for side, (row, glyphs) in enumerate(zip(rows, observed)):
            if row.text not in saved[side]:
                saved[side][row.text] = self.role(row, glyphs)
        a, b = (panel[row.text] for panel, row in zip(saved, rows))
        size = compatible_count(a[0], b[0])
        witness = next(((x, y) for x, y in product(a[1], b[1])
                        if compatible(carrier_labels(x), carrier_labels(y))), None)
        assert bool(size) == (witness is not None)
        terminals = None if witness is None else [complete_witness(r, c, g, self.slots)
                                                  for r, c, g in zip(rows, witness, observed)]
        return size, terminals


def historical_packets(stress, support, alphabet):
    rng = random.Random(stress["seed"])
    observed = {}
    for case in stress["contested"]:
        row = Placement(**case["truth"])
        physical, _ = live_packet((row, row), support, alphabet, rng)
        if case["survivors"]["both"]:
            observed[placement_key(row)] = (physical, case)
    return observed


def rivals_from_views(views, truth, catalog, support):
    left, right = tuple(catalog.locations(view - {truth.text}) for view in views[2:])
    for a, b in product(left, right):
        if a.text[OVERLAP] != b.text[OVERLAP] and not a.overlaps(b) and support.pair(a.text, b.text):
            yield a, b


def analyze(truth, physical, views, rivals, completion, catalog):
    observed = tuple(cipher[16:48] for cipher in physical)
    seen = ({}, {})
    truth_count, truth_witness = completion.pair((truth, truth), observed, seen)
    assert truth_count > 0 and truth_witness is not None
    remaining = []
    aliased = sorted((views[2] & views[3]) - {truth.text})
    for category, rows in [("same_source_alternative", (catalog.spots[text][0],) * 2) for text in aliased] + [
        ("different_source", pair) for pair in rivals
    ]:
        found, certified = completion.pair(rows, observed, seen)
        remaining.append({"relation": category, "sources": tuple(p.__dict__ for p in rows),
                          "carrier_assignments": found, "witness": certified})
    return {"truth": truth.__dict__, "observations": observed, "truth_carrier_assignments": truth_count,
            "candidates": remaining}


def edition(language, inputs):
    stress = load(RESULTS / f"stress_census_{language}.json", inputs)
    census = load(RESULTS / f"census_{language}.json", inputs)
    earlier_boundary = load(RESULTS / f"boundary_{language}.json", inputs)
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    early = [row for row in placements if row.rune <= 25]
    support = CleanCarriers(early)
    completion = WholeSource(support.early, alphabet)
    catalog = Catalog(placements)
    contested = historical_packets(stress, support, alphabet)
    aliases_rng = random.Random({"EN": 114601, "FI": 114602}[language])
    diagnostic = []
    counts_by_case = Counter(same_source_alternative_before=0, same_source_alternative_after=0,
                             different_source_before=0, different_source_after=0)
    for truth in placements:
        if truth.rune < 26 or truth.word or not support.pair(truth.text, truth.text):
            continue
        counts_by_case["clean_truths"] += 1
        types = direct_types(truth.text)
        sides = (types[2:28], types[6:30], types[2:32], types[2:30])
        views = catalog.views(sides)
        assert truth.text in views[2] & views[3]
        ambiguous = len(views[2] & views[3]) > 1
        matched = contested.get(placement_key(truth))
        if not (ambiguous or matched):
            continue
        if matched:
            physical, case = matched
            rivals = tuple(rivals_from_views(views, truth, catalog, support))
            assert len(rivals) == case["survivors"]["both"]
        else:
            physical, _ = live_packet((truth, truth), support, alphabet, aliases_rng)
            rivals = ()
        assert views == catalog.views(windows_from(physical))
        result = analyze(truth, physical, views, rivals, completion, catalog)
        counts_by_case["truths_with_same_source_alternative_before"] += ambiguous
        counts_by_case["truths_with_same_source_alternative_after"] += any(
            row["relation"] == "same_source_alternative" and row["carrier_assignments"] > 0
            for row in result["candidates"])
        for row in result["candidates"]:
            relation = row["relation"]
            counts_by_case[f"{relation}_before"] += 1
            counts_by_case[f"{relation}_after"] += row["carrier_assignments"] > 0
        diagnostic.append(result)
    assert counts_by_case["clean_truths"] == census["cohort_sizes"]["clean"]
    assert counts_by_case["truths_with_same_source_alternative_before"] == census["counts"]["clean"]["both"]["ambiguous"]
    assert counts_by_case["different_source_before"] == stress["summary"]["all"]["survivors"]["both"]
    for case in earlier_boundary["boundary"]:
        spot = next(row for row in diagnostic if row["truth"] == case["truth"])
        assert tuple(map(equal_pairs, spot["observations"])) == tuple(map(equal_pairs, case["actual_32_cell_observations"]))
        audited = {(row["relation"], tuple(r["text"] for r in row["sources"])): row["allowed_carrier_assignments"][-1]
                   for row in case["rows"] if row["relation"] != "genuine"}
        rebound = {(row["relation"], tuple(r["text"] for r in row["sources"])): row["carrier_assignments"]
                   for row in spot["candidates"]}
        assert rebound == audited and spot["truth_carrier_assignments"] == case["rows"][0]["allowed_carrier_assignments"][-1]
    return {"summary": counts_by_case, "independent_checks": completion.audits, "cases": diagnostic}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    began, clock = W012.utc(), time.perf_counter()
    inputs = {}
    report = edition(args.language, inputs)
    report.update(start=began, finish=W012.utc(), seconds=time.perf_counter() - clock, inputs=inputs)
    path = RESULTS / f"full_source_{args.language}.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(args.language, report["summary"], report["independent_checks"], report["seconds"], flush=True)


if __name__ == "__main__":
    main()
