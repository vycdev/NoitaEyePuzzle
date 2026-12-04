"""Exhaust new-cell masks with a fixed shared-overlap control population."""

import argparse
import time
from collections import Counter, defaultdict
from functools import lru_cache

from census248 import Null, SourceAudit
from model248 import (
    FLANK, LEFT, W012, Carriers, Index, Placement, corpus, direct_types, equal_pairs,
    induced_bijection, load, overlaps, write,
)

MASKS = range(256)
ALL = (1 << len(MASKS)) - 1
BITS = tuple(1 << mask for mask in MASKS)
SHARED = slice(12, 32)
SITES = tuple(tuple(range(20)) + tuple(20 + j for j in range(8) if mask & (1 << j))
              for mask in MASKS)


def pair_requirements():
    included = tuple(sum(BITS[mask] for mask in MASKS if mask & need == need) for need in MASKS)
    required = tuple(0 if i < 20 else 1 << (i - 20) for i in range(28))
    return tuple(included[required[i] | required[j]] for j in range(28) for i in range(j))


CONFLICT_IF = pair_requirements()


@lru_cache(maxsize=131072)
def compatible_masks(differences):
    failed = 0
    while differences:
        bit = differences & -differences
        failed |= CONFLICT_IF[bit.bit_length() - 1]
        if failed == ALL:
            return 0
        differences ^= bit
    return ALL ^ failed


def direct_masks(a, b):
    results = 0
    for bit, cells in zip(BITS, SITES):
        left = tuple(a[i] for i in cells)
        right = tuple(b[i] for i in cells)
        if induced_bijection(left, right) is not None:
            results |= bit
    return results


def states(donor, options):
    """Bit lanes contain masks with any hit, multiple hits, and truth hit."""
    any_hits = multiple_hits = truth_hit = 0
    for source, is_truth in options:
        mask = compatible_masks(source ^ donor)
        multiple_hits |= any_hits & mask
        any_hits |= mask
        if is_truth:
            truth_hit = mask
    singleton = any_hits ^ multiple_hits
    return any_hits, singleton, singleton & truth_hit


def accumulate(events, bits, count):
    if count:
        events[bits] += count


def totals(events):
    values = [0] * len(MASKS)
    for bits, weight in events.items():
        while bits:
            bit = bits & -bits
            values[bit.bit_length() - 1] += weight
            bits ^= bit
    return values


def historical(report):
    retained = Counter(dict.fromkeys(MASKS, 0))
    audited = replayable = 0
    for case in report["stress_cases"]:
        for alias in case["aliases"]:
            if not alias["replayable"]:
                continue
            replayable += 1
            admitted = 0
            observed = case["third_observations"]["flank"]
            key = equal_pairs(observed)
            for explanation in alias["assignments"]:
                rival = direct_types(explanation["third_source"])[FLANK]
                allowed = compatible_masks(equal_pairs(rival) ^ key)
                assert allowed == direct_masks(rival, observed)
                audited += len(MASKS)
                admitted |= allowed
            assert bool(admitted & BITS[-1]) == alias["flank"]
            for mask, bit in enumerate(BITS):
                retained[mask] += bool(admitted & bit)
    assert retained[0] == replayable
    qualified = [mask for mask in MASKS if replayable >= 8 and 4 * retained[mask] <= replayable]
    smallest = min((len(SITES[mask]) for mask in qualified), default=None)
    return {
        "replayable": replayable, "retained": [retained[mask] for mask in MASKS],
        "minimum_masks": [mask for mask in qualified if len(SITES[mask]) == smallest],
        "direct_binding_checks": audited,
    }


def held_out_rows(long, index, fixed):
    previous = [Placement(**row["extended_truth"]) for row in fixed["stress_cases"] if row["extended_truth"]]
    exposed = {row.text for row in previous}
    legal = set(index.legal)
    return [row for row in long if row.rune >= 26 and row.word == 0 and row.text in legal
            and row.text not in exposed and not any(overlaps(row, earlier) for earlier in previous)]


def replay_truth(row, base, audit):
    actual = audit.streams[row.text][FLANK]
    keep = [0] * len(MASKS)
    for candidate in base - {row.text}:
        rival = audit.streams[candidate][FLANK]
        can = compatible_masks(equal_pairs(rival) ^ equal_pairs(actual))
        assert can == direct_masks(rival, actual)
        for mask, bit in enumerate(BITS):
            keep[mask] += bool(can & bit)
    return keep


class MaskControl:
    def __init__(self, audit):
        self.by_condition = defaultdict(lambda: defaultdict(list))
        self.audit = audit
        for text, values in audit.streams.items():
            overlap = equal_pairs(values[SHARED])
            tagged28 = equal_pairs(values[FLANK])
            self.by_condition[overlap][tagged28].append(text)
        self.independent_full = Null(SHARED, FLANK, audit)

    def roster(self, truth):
        stream = self.audit.streams[truth.text]
        group = self.by_condition[equal_pairs(stream[SHARED])]
        reports = {}
        core = truth.text[SHARED]
        for signature, donors in group.items():
            eligible = [text for text in donors if text != truth.text and self.audit.runes[text] != {truth.rune}]
            if eligible:
                different_core = [text for text in eligible if text[SHARED] != core]
                reports[signature] = eligible, different_core
        return reports

    def audit_masks(self, truth, base, roster, expected):
        audit = self.audit
        given = audit.streams[truth.text][SHARED]
        actual_core = truth.text[SHARED]
        groups = defaultdict(list)
        for group, donors in roster.items():
            for source in donors[0]:
                donor = audit.streams[source]
                assert induced_bijection(donor[SHARED], given) is not None
                assert equal_pairs(donor[FLANK]) == group
                groups[group].append(source)
        direct = [[Counter() for _ in range(3)] for _ in range(2)]
        for pack in groups.values():
            donor = audit.streams[pack[0]][FLANK]
            by_edition = len(pack), sum(text[SHARED] != actual_core for text in pack)
            matching = {text: direct_masks(audit.streams[text][FLANK], donor) for text in base}
            for mask, bit in enumerate(BITS):
                candidates = {text for text, seen in matching.items() if seen & bit}
                predicates = bool(candidates), len(candidates) == 1, candidates == {truth.text}
                for setting, weight in zip(direct, by_edition):
                    for outcome, succeeds in zip(setting, predicates):
                        outcome[mask] += weight * succeeds
        assert [[tuple(group[mask] for mask in MASKS) for group in setting] for setting in direct] == [
            [tuple(group) for group in setting] for setting in expected
        ]

    def score(self, truth, base, roster, check):
        options = [(equal_pairs(self.audit.streams[text][FLANK]), text == truth.text) for text in base]
        among = [[Counter() for _ in range(3)] for _ in range(2)]
        for key, sources in roster.items():
            result = states(key, options)
            for arm, texts in zip(among, sources):
                for events, bits in zip(arm, result):
                    accumulate(events, bits, len(texts))
        support = [sum(len(sources[i]) for sources in roster.values()) for i in range(2)]
        calculated = [[totals(events) for events in arm] for arm in among]
        exact_full, _ = self.independent_full.count(truth, base, brute=False)
        for n, arm, recovered in zip(support, calculated, exact_full):
            assert [n, *(values[-1] for values in arm)] == [
                recovered[label] for label in ("support", "any_candidate", "singleton", "returns_truth")
            ]
        if check:
            self.audit_masks(truth, base, roster, calculated)
        return support, calculated


def update(scores, support, counts):
    for arm, n, rows in zip(scores, support, counts):
        if not n:
            continue
        arm["supported"] += 1
        arm["pairs"] += n
        for dest, key, values in zip(
            ("any_candidate_count", "singleton_count", "returns_truth_count"),
            ("mean_any_candidate", "mean_singleton", "mean_returns_truth"),
            rows,
        ):
            for mask in MASKS:
                arm[dest][mask] += values[mask]
                arm[key][mask] += values[mask] / n


def summarize(arms):
    for arm in arms:
        for key in ("mean_any_candidate", "mean_singleton", "mean_returns_truth"):
            if arm["supported"]:
                arm[key] = [value / arm["supported"] for value in arm[key]]
            else:
                arm[key] = [None] * len(MASKS)


def run(language):
    begin, clock = W012.utc(), time.perf_counter()
    inputs = {}
    short, long, alphabet = corpus(language, inputs)
    old = load(f"results/work/W248/screen_{language}.json", inputs)
    assert old["inputs"][W012.CORPORA[language]] == inputs[W012.CORPORA[language]]
    hist = historical(old)
    hosts = Carriers([row for row in short if row.rune <= 25])
    index = Index(long, hosts)
    audit = SourceAudit(index)
    cohort = held_out_rows(long, index, old)
    control = MaskControl(audit)
    selected = [k for k, row in enumerate(cohort) if control.roster(row)]
    prespecified = {selected[i * (len(selected) - 1) // 3] for i in range(4)}
    scores = [{"supported": 0, "pairs": 0, **{
        key: [0] * len(MASKS) for key in ("any_candidate_count", "singleton_count", "returns_truth_count",
                                         "mean_any_candidate", "mean_singleton", "mean_returns_truth")
    }} for _ in range(2)]
    retained = [0] * len(MASKS)
    singleton = [0] * len(MASKS)
    contested = 0
    for k, row in enumerate(cohort):
        types = audit.streams[row.text]
        base = audit.by_left[equal_pairs(types[LEFT])]
        if len(base) > 1:
            contested += 1
            stayed = replay_truth(row, base, audit)
            for mask in MASKS:
                retained[mask] += stayed[mask]
                singleton[mask] += stayed[mask] == 0
        else:
            for mask in MASKS:
                singleton[mask] += 1
        roster = control.roster(row)
        if not roster:
            continue
        n, control_counts = control.score(row, base, roster, check=k in prespecified)
        update(scores, n, control_counts)
    summarize(scores)
    assert selected and scores[0]["supported"] == len(selected)
    assert singleton[0] == len(cohort) - contested
    supported = scores[0]["supported"] >= 24
    transfer = [mask for mask in hist["minimum_masks"]
                if retained[0] >= 8 and 4 * retained[mask] <= retained[0] and supported
                and scores[0]["mean_singleton"][mask] <= 2 / 24]
    result = {
        "language": language, "inputs": inputs, "start": begin, "finish": W012.utc(),
        "seconds": time.perf_counter() - clock, "historical": hist,
        "held_out_cohort": len(cohort), "held_out_contested": contested,
        "held_out_aliases_retained": retained, "held_out_singletons": singleton,
        "held_out_null": dict(zip(("all", "different_core"), scores)),
        "direct_control_ranks": sorted(prespecified), "historical_masks_that_transfer": transfer,
    }
    write(f"ablation_{language}.json", result)
    print(language, "minimum masks", hist["minimum_masks"], "held-out aliases", retained[0], retained[-1],
          "direct control ranks", sorted(prespecified), "transfer", transfer, "seconds", result["seconds"], flush=True)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("language", choices=("EN", "FI"))
    run(parser.parse_args().language)
