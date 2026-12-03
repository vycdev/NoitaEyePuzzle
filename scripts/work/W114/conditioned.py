"""Exact W114 control rates conditional on a 22- or 28-cell overlap."""

import argparse
import json
import time
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache

from extend import (
    AUDIT_CASES, EXTENDED, HISTORICAL, OVERLAP, RESULTS, ROOT, SETTINGS, SPANS, W012,
    Catalog, CleanCarriers, Placement, clean_pair, direct_types, full_body, induced_bijection,
    inventory, legal_controls, old_draws, pattern, separated, tagged, verse_menu, windows_from,
)
from independent import DirectCarriers, equal_pairs, no_double


OVERLAPS = {22: OVERLAP, 28: EXTENDED[1]}


def load(path, inputs):
    return json.loads(W012.read_input(path.relative_to(ROOT).as_posix(), inputs))


def overlap_key(text, width):
    return pattern(tagged(text)[OVERLAPS[width]])


class ControlUniverse:
    def __init__(self, placements, catalog, support):
        self.support = support
        self.groups = {22: catalog.by_overlap, 28: defaultdict(list)}
        for row in placements:
            self.groups[28][overlap_key(row.text, 28)].append(row)

    @lru_cache(maxsize=None)
    def single_body(self, text):
        return bool(self.support.for_source(text))

    @lru_cache(maxsize=None)
    def clean_group(self, width, key):
        group = self.groups[width][key]
        return tuple(row for row in group if self.single_body(row.text))

    @lru_cache(maxsize=None)
    def first_control(self, width, key, withheld=None):
        pool = self.clean_group(width, key)
        candidates = tuple(row for row in pool if row.text != withheld)
        return next(legal_controls(candidates, self.support), None)

    def supports(self, row, width):
        key = overlap_key(row.text, width)
        if len(self.groups[width][key]) < 3:
            return False
        pair = self.first_control(width, key)
        if pair is None:
            return False
        if all(other.text != row.text for other in pair):
            return True
        return self.first_control(width, key, row.text) is not None

    def pool(self, row, width):
        key = overlap_key(row.text, width)
        original = self.groups[width][key]
        clean = self.clean_group(width, key)
        return original, tuple(p for p in clean if p.text != row.text)


def classify(view, stats, truth):
    for name, (a, b) in SETTINGS.items():
        hits = view[a] & view[b]
        stats[name]["nonempty"] += bool(hits)
        stats[name]["singleton"] += len(hits) == 1
        stats[name]["plant_returned"] += truth in hits


def new_stats():
    return {name: Counter(nonempty=0, singleton=0, plant_returned=0) for name in SETTINGS}


def exact_counts(row, width, universe, catalog, fixed):
    population, eligible = universe.pool(row, width)
    stats = new_stats()
    count = 0
    for a, b in legal_controls(eligible, universe.support):
        ab = tagged(a.text), tagged(b.text)
        glyphs = tuple(ab[i % 2][span] for i, span in enumerate(SPANS))
        views = catalog.views(glyphs)
        if width == 22 and count == fixed["selected_pair_rank"]:
            assert (a, b) == tuple(Placement(**x) for x in fixed["alternative"]["sources"])
            assert all(pattern(wa) == pattern(wb) for wa, wb in zip(glyphs, fixed["observations"]["unrelated"]))
        shared = pattern(ab[0][EXTENDED[1]]) == pattern(ab[1][EXTENDED[1]])
        assert views[2] & views[3] == (views[2] if shared else set())
        assert not (width == 28 and not shared)
        classify(views, stats, row.text)
        count += 1
    if width == 22:
        assert count == fixed["eligible_pairs"]
        assert (len(population), sum(p.text != row.text for p in population), len(eligible)) == tuple(fixed["pool_sizes"])
    return {"placements_in_bin": len(population), "clean_single_role_placements": len(eligible),
            "legal_ordered_pairs": count, "settings": stats}


def packed_indexes(catalog):
    indexes = tuple(defaultdict(set) for _ in SPANS)
    for text in catalog.spots:
        stream = direct_types(text)
        for span, index in zip(SPANS, indexes):
            index[equal_pairs(stream[span])].add(text)
    return indexes


def audit_counts(row, width, universe, support, direct, alphabet, replay_indexes, expected):
    original, _ = universe.pool(row, width)
    source_key = equal_pairs(direct_types(row.text)[OVERLAPS[width]])
    available = tuple(p for p in reversed(original) if p.text != row.text)
    slots = inventory(alphabet)
    labels = tuple(range(len(slots)))
    role_charts = (dict(zip(slots, reversed(labels))), dict(zip(slots, labels[1:] + labels[:1])))
    stats = new_stats()
    count = 0
    for b in available:
        streams_b = direct_types(b.text)
        assert equal_pairs(streams_b[OVERLAPS[width]]) == source_key
        for a in available:
            if a.text[OVERLAP] == b.text[OVERLAP] or a.overlaps(b):
                continue
            hosts = clean_pair(support, a, b)
            legal = direct.feasible(a, b)
            assert legal == (hosts is not None)
            if not legal:
                continue
            physical = []
            for source, host, names in zip((a, b), hosts, role_charts):
                stream = direct_types(full_body(source, host.text))
                cipher = tuple(names[key] for key in stream)
                assert no_double(cipher)
                physical.append(cipher)
            observed = windows_from(physical)
            sets = []
            for i, (window, span, index) in enumerate(zip(observed, SPANS, replay_indexes)):
                matches = index.get(equal_pairs(window), set())
                assert (a if i % 2 == 0 else b).text in matches
                for text in matches:
                    assert induced_bijection(direct_types(text)[span], window) is not None
                sets.append(matches)
            shared = induced_bijection(observed[2][:28], observed[3]) is not None
            assert shared == bool(sets[2] & sets[3])
            classify(sets, stats, row.text)
            count += 1
    assert count == expected["legal_ordered_pairs"] and stats == expected["settings"]
    return count


def eligible_population(known, prior, strict, support, universe):
    counts = Counter({"first_word_starts": len(known)})
    for row in known:
        if row in strict or not separated(row, prior):
            continue
        counts["fresh_placement_menu"] += 1
        if not support.pair(row.text, row.text):
            continue
        counts["clean_fresh_placements"] += 1
        short, long = (universe.supports(row, width) for width in OVERLAPS)
        assert short or not long
        counts["supported_at_22"] += short
        counts["supported_at_28"] += long
    return counts


def summarize(rows, widths=OVERLAPS):
    totals = {}
    for width in widths:
        counts = [row["widths"][width] for row in rows]
        live = [c for c in counts if c["legal_ordered_pairs"]]
        summary = {"supported": len(live), "pairs": sum(c["legal_ordered_pairs"] for c in live),
                   "pool_sizes": sorted(c["legal_ordered_pairs"] for c in counts), "settings": {}}
        for setting in SETTINGS:
            bucket = {}
            for metric in ("nonempty", "singleton", "plant_returned"):
                total = sum(c["settings"][setting][metric] for c in live)
                mean = (sum(Fraction(c["settings"][setting][metric], c["legal_ordered_pairs"])
                            for c in live) / len(live) if live else None)
                bucket[metric] = {"total": total, "mean_exact": str(mean) if mean is not None else None,
                                  "mean": float(mean) if mean is not None else None}
            summary["settings"][setting] = bucket
        overall = summary["settings"]["both"]["singleton"]["mean_exact"]
        summary["meets_2_in_24_rule"] = Fraction(overall) <= Fraction(2, 24) if len(live) == 24 else None
        totals[width] = summary
    return totals


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    language = args.language
    began, clock = W012.utc(), time.perf_counter()
    inputs = {}
    historical, primary, registration = (load(HISTORICAL / f"{name}.json", inputs)["editions"][language]
                                         for name in ("clean_false_copies", "primary", "registration"))
    fixed = load(RESULTS / f"extension_{language}.json", inputs)
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    catalog = Catalog(placements)
    early = [row for row in placements if row.rune <= 25]
    support, direct = CleanCarriers(early), DirectCarriers(early)
    universe = ControlUniverse(placements, catalog, support)
    known, prior, strict = old_draws(placements, historical, primary, registration)
    census = eligible_population(known, prior, strict, support, universe)
    replay_indexes = packed_indexes(catalog)
    rows = []
    for case in fixed["fresh"]["cases"]:
        row = Placement(**case["truth"])
        widths = {width: exact_counts(row, width, universe, catalog, case) for width in OVERLAPS}
        audited = {}
        if case["case"] in AUDIT_CASES:
            for width in OVERLAPS:
                audited[width] = audit_counts(row, width, universe, support, direct, alphabet,
                                              replay_indexes, widths[width])
        rows.append({"case": case["case"], "truth": case["truth"], "widths": widths, "replayed": audited})
    totals = summarize(rows)
    report = {"start": began, "finish": W012.utc(), "seconds": time.perf_counter() - clock,
              "inputs": inputs, "population": census, "summary": totals, "cases": rows,
              "carrier_checks": dict(direct.scans)}
    result = RESULTS / f"conditioned_{language}.json"
    result.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(language, census,
          {k: (v["supported"], v["pairs"], v["settings"]["both"]["singleton"]["mean"])
           for k, v in totals.items()}, report["seconds"], flush=True)


if __name__ == "__main__":
    main()
