"""Certify the finite coverage ceiling of six missing-geometry comparisons."""

import json
import time
from collections import Counter, defaultdict
from dataclasses import dataclass
from functools import reduce
from itertools import combinations
from operator import or_

from census283 import GAP
from primary283 import ANCHORS, CPU_CAP, OUT, RESULTS, SEEDS, Capped, budget, clock, fingerprint, read, write

ARMS = ("strict_overlap", "removed")
WIDTH = 6
POPCOUNT = getattr(int, "bit_count", lambda value: bin(value).count("1"))


@dataclass(frozen=True)
class Miss:
    language: str
    arm: str
    rune: int
    offset: int
    donor_rune: int
    donor_offset: int
    gap: int


def decode_view(packet):
    ranked = {label: rank for rank, label in enumerate(packet["chart_in_inventory_order"])}
    return tuple(ranked[label] for label in packet["body_glyphs"][16:56])


def witnessed_difference(generating, fitted):
    a, _, c = tuple(map(decode_view, generating))
    x, _, z = tuple(map(decode_view, fitted))
    return sum(((a[left] == c[right]) != (x[left] == z[right])) << k
               for k, (left, right) in enumerate(GAP))


def witnesses(language, receipts):
    census = read(RESULTS / f"census_{language}.json")
    witness_path = OUT / f"census_witnesses_{language}.jsonl"
    effects_path = OUT / f"baseline_disagreements_{language}.json"
    assert fingerprint(witness_path) == census["witness_stream"]
    assert fingerprint(effects_path) == census["disagreement_stream"]
    receipts[language] = {
        "witness_stream": census["witness_stream"], "disagreements": census["disagreement_stream"],
    }

    def key(rune, offset, donor_rune, donor_offset, arm):
        return rune, offset, donor_rune, donor_offset, arm

    masks = {}
    with witness_path.open(encoding="utf-8") as file:
        for line in file:
            row = json.loads(line)
            for arm, field in (("strict_overlap", "options"), ("removed", "removed_options")):
                options = row[field]
                if arm not in row["arms"] or len(options["zero"]) != 1:
                    continue
                truth, donor = row["truth"], row["third"]
                ident = key(truth["rune"], truth["offset"], donor["rune"], donor["offset"], arm)
                chosen = options["zero"][0]
                assert ident not in masks
                masks[ident] = witnessed_difference(row["generating"], row["fitted"][chosen])
    for row in read(effects_path):
        for arm in set(row["arms"]) & set(ARMS):
            ident = key(row["rune"], row["offset"], row["donor_rune"], row["donor_offset"], arm)
            assert masks[ident] == row["gap_disagreements"]
            fixed = sum(bool(masks[ident] & (1 << GAP.index(pair))) << k
                        for k, pair in enumerate(ANCHORS))
            assert fixed == row["fixed_disagreements"]
    result = [Miss(language, arm, rune, offset, other, site, mask)
              for (rune, offset, other, site, arm), mask in masks.items()]
    for arm in ARMS:
        expected = census["cohorts"][arm]["settings"]
        rows = [r for r in result if r.arm == arm]
        assert len(rows) == expected["zero"]["singletons"]
        assert sum(bool(row.gap) for row in rows) == expected["gap"]["eliminated_baseline"]
    return result


def columns(rows):
    raw = [sum(bool(row.gap & (1 << col)) << index for index, row in enumerate(rows))
           for col in range(len(GAP))]
    unique = {}
    for index, coverage in enumerate(raw):
        if coverage:
            unique.setdefault(coverage, index)
    return sorted((index, coverage) for coverage, index in unique.items())


def better(incumbent, mask, path):
    count = POPCOUNT(mask)
    normalized = tuple(sorted(path))
    old_count, old_path = incumbent
    if (-count, len(normalized), normalized) < (-old_count, len(old_path), old_path):
        return count, normalized
    return incumbent


def optimum_combinations(catalog, maximum):
    best = (0, ())
    hits = [best]
    for size in range(1, maximum + 1):
        for window in combinations(catalog, size):
            coverage = reduce(or_, (effect for _, effect in window), 0)
            if POPCOUNT(coverage) >= best[0]:
                best = better(best, coverage, (index for index, _ in window))
        hits.append(best)
    return hits


def optimum_search(catalog, maximum):
    ordered = sorted(catalog, key=lambda row: (-POPCOUNT(row[1]), row[0]))
    suffix = [0] * (len(ordered) + 1)
    for n in range(len(ordered) - 1, -1, -1):
        suffix[n] = suffix[n + 1] | ordered[n][1]
    best, count = (0, ()), Counter()
    scores = [best]

    def visit(cursor, left, seen, chosen):
        nonlocal best
        count["nodes"] += 1
        best = better(best, seen, chosen)
        if left <= 0 or cursor == len(ordered):
            return
        if POPCOUNT(seen | suffix[cursor]) < best[0]:
            count["pruned"] += 1
            return
        for i in range(cursor, len(ordered)):
            bit, extra = ordered[i]
            if extra & ~seen:
                visit(i + 1, left - 1, seen | extra, (*chosen, bit))

    for size in range(1, maximum + 1):
        visit(0, size, 0, ())
        scores.append(best)
    return scores, count


def run_optimum(rows):
    started = time.process_time()
    edges = columns(rows)
    try:
        with budget(CPU_CAP):
            exact = optimum_combinations(edges, WIDTH)
            other, work = optimum_search(edges, WIDTH)
            assert exact == other
    except Capped:
        return None, {"status": "UNKNOWN", "nonzero_distinct_columns": len(edges)}
    return exact[-1][1], {
        "status": "exact", "nonzero_distinct_columns": len(edges), "process_cpu_seconds": time.process_time() - started,
        "branch_counts": work, "best_counts": [count for count, mask in exact],
        "best_pairs": [[GAP[k] for k in mask] for count, mask in exact],
    }


def evaluate(cases, chosen):
    mask = sum(1 << pos for pos in chosen)
    truth_places = defaultdict(list)
    per_arm = defaultdict(Counter)
    for row in cases:
        stage = per_arm[row.language, row.arm]
        hit = bool(row.gap & mask)
        stage["baseline"] += 1
        stage["eliminated"] += hit
        truth_places[row.language, row.rune, row.offset].append(hit)
    return {
        "comparisons": [GAP[key] for key in chosen], "baseline": len(cases),
        "eliminated": sum(bool(row.gap & mask) for row in cases),
        "distinct_truth_starts": len(truth_places),
        "truth_starts_with_every_false_call_eliminated": sum(all(hits) for hits in truth_places.values()),
        "by_edition_and_arm": {f"{language}_{arm}": count for (language, arm), count in per_arm.items()},
    }


def main():
    start = clock()
    receipts = {}
    cases = [row for language in SEEDS for row in witnesses(language, receipts)]
    older, later = ([row for row in cases if (row.rune <= 37) == side] for side in (True, False))
    splits = {
        "whole_census_bound": (cases, cases),
        "train_runes_26_to_37": (older, later),
        "train_runes_38_to_50": (later, older),
    }
    results = {}
    for name, (fit, evaluate_on) in splits.items():
        path, details = run_optimum(fit)
        report = {"fit_records": len(fit), "evaluation_records": len(evaluate_on), "optimization": details}
        if path is not None:
            report["fit"] = evaluate(fit, path)
            report["evaluation"] = evaluate(evaluate_on, path)
            report["fixed_six_evaluation"] = evaluate(evaluate_on, [GAP.index(pair) for pair in ANCHORS])
            report["full_80_evaluation"] = evaluate(evaluate_on, range(len(GAP)))
            report["at_least_75_percent_with_support"] = (
                len(evaluate_on) >= 8 and 4 * report["evaluation"]["eliminated"] >= 3 * len(evaluate_on)
            )
        results[name] = report
    write(RESULTS / "placement_bound.json", {
        "start": start, "end": clock(), "corpus_receipts": receipts, "results": results,
        "protocol": fingerprint(OUT / "protocol_followup_5.md"),
    })
    for name, report in results.items():
        print(name, report.get("evaluation"), flush=True)


if __name__ == "__main__":
    main()
