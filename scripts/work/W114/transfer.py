"""Transfer historical minimum cell masks to the disjoint wider stress menu."""

import argparse
import json
import random
import time
from collections import Counter
from fractions import Fraction
from functools import lru_cache

from ablation import role_masks
from conditioned import ControlUniverse, load
from extend import (
    RESULTS, SPANS, W012, Catalog, CleanCarriers, Placement, legal_controls,
    live_packet, pattern, tagged, verse_menu, windows_from,
)
from independent import DirectCarriers
from stress_census import placement_pairs


MASKS = (0, 4, 16, 20, 24, 28, 56, 148, 255)


class Disclosures:
    def __init__(self, catalog):
        self.catalog = catalog

    @lru_cache(maxsize=None)
    def side(self, side, fingerprint):
        options = tuple(set() for _ in range(16))
        old = fingerprint[:26] if side == 0 else fingerprint[4:]
        short_matches = self.catalog.indexes[side].get(pattern(old), set())
        for text in short_matches:
            enabled, _ = role_masks(self.catalog.spots[text][0], fingerprint, side)
            for i in enabled:
                options[i].add(text)
        assert options[0] == short_matches
        assert options[-1] == self.catalog.indexes[side + 2].get(fingerprint, set())
        return options

    def sides(self, windows):
        return tuple(self.side(side, pattern(windows[side + 2])) for side in range(2))

    def matches(self, windows):
        a, b = self.sides(windows)
        return {mask: a[mask & 15] & b[mask >> 4] for mask in MASKS}


def summarize_packets(primary, disclosures, universe, support):
    arms = ("copy", "unrelated", "displaced")
    totals = {arm: {mask: Counter(tested=0, truths=0, singleton=0, correct_singleton=0, nonempty=0)
                    for mask in MASKS} for arm in arms}
    nulls = {mask: Counter(pairs=0, nonempty=0, singleton=0) for mask in MASKS}
    rates = {mask: Fraction(0) for mask in MASKS}
    for case in primary["fresh"]["cases"]:
        truth = Placement(**case["truth"])
        for arm, glyphs in case["observations"].items():
            for mask, hits in disclosures.matches(glyphs).items():
                row = totals[arm][mask]
                row["tested"] += 1
                row["nonempty"] += bool(hits)
                row["truths"] += truth.text in hits
                row["singleton"] += len(hits) == 1
                row["correct_singleton"] += len(hits) == 1 and truth.text in hits
        _, eligible = universe.pool(truth, 22)
        per_truth = Counter()
        pair_count = 0
        for a, b in legal_controls(eligible, support):
            tagged_sources = tagged(a.text), tagged(b.text)
            glyphs = tuple(tagged_sources[i % 2][span] for i, span in enumerate(SPANS))
            for mask, hits in disclosures.matches(glyphs).items():
                nulls[mask]["pairs"] += 1
                nulls[mask]["nonempty"] += bool(hits)
                nulls[mask]["singleton"] += len(hits) == 1
                per_truth[mask] += len(hits) == 1
            pair_count += 1
        assert pair_count == case["eligible_pairs"] > 0
        for mask in MASKS:
            rates[mask] += Fraction(per_truth[mask], pair_count * len(primary["fresh"]["cases"]))
    return totals, nulls, rates


def disjoint_stress(stress, disclosures, catalog, support, direct, alphabet):
    rng = random.Random(stress["seed"])
    totals = Counter(dict.fromkeys(MASKS, 0))
    cases = []
    for case in stress["contested"]:
        truth = Placement(**case["truth"])
        physical, _ = live_packet((truth, truth), support, alphabet, rng)
        if case["historical"]:
            continue
        left, right = disclosures.sides(windows_from(physical))
        pools = (catalog.locations(side[0] - {truth.text}) for side in (left, right))
        pairs, before = placement_pairs(tuple(pools), support, direct)
        assert before == case["count_before_body_legality"] and len(pairs) == case["survivors"]["old"]
        local = Counter(dict.fromkeys(MASKS, 0))
        for (a, b), _ in pairs:
            for mask in MASKS:
                local[mask] += a.text in left[mask & 15] and b.text in right[mask >> 4]
        assert local[255] == case["survivors"]["both"]
        totals.update(local)
        cases.append({"truth": case["truth"], "survivors": local})
    return totals, cases


def edition(language, inputs):
    primary, condition, stress = (load(RESULTS / f"{name}_{language}.json", inputs)
                                  for name in ("extension", "conditioned", "stress_census"))
    placements, alphabet = verse_menu(language, W012.CORPORA[language], inputs)
    catalog = Catalog(placements)
    early = [row for row in placements if row.rune <= 25]
    support, direct = CleanCarriers(early), DirectCarriers(early)
    disclosures = Disclosures(catalog)
    cohorts, nulls, exact = summarize_packets(primary, disclosures, ControlUniverse(placements, catalog, support), support)
    prior = condition["summary"]["22"]["settings"]
    for mask, name in ((0, "old"), (255, "both")):
        assert prior[name]["singleton"]["total"] == nulls[mask]["singleton"]
        assert prior[name]["singleton"]["mean_exact"] == str(exact[mask])
    pairs, cases = disjoint_stress(stress, disclosures, catalog, support, direct, alphabet)
    supported = len({row["truth"]["text"] for row in cases}) >= 24
    grades = {}
    for mask in MASKS:
        copy, unrelated, displaced = (cohorts[arm][mask] for arm in ("copy", "unrelated", "displaced"))
        grades[mask] = (supported and pairs[0] > 0 and 4 * pairs[mask] <= pairs[0]
                        and copy["truths"] >= 18 and copy["correct_singleton"] >= 12
                        and max(unrelated["singleton"], displaced["singleton"]) <= 2
                        and exact[mask] <= Fraction(2, 24))
    return {"fresh": cohorts, "finite_unrelated": nulls, "null_means": {i: str(r) for i, r in exact.items()},
            "disjoint_stress": {"supported": supported, "candidates": pairs, "cases": cases}, "grades": grades}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    args = parser.parse_args()
    began, clock = W012.utc(), time.perf_counter()
    inputs = {}
    report = edition(args.language, inputs)
    report.update(start=began, finish=W012.utc(), seconds=time.perf_counter() - clock, inputs=inputs)
    path = RESULTS / f"transfer_{args.language}.json"
    path.write_text(json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    print(args.language, report["disjoint_stress"]["candidates"], report["grades"], report["seconds"], flush=True)


if __name__ == "__main__":
    main()
