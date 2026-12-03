"""Census held-out coverage for fixed pair dictionaries over the full line-start menu."""

import heapq
import itertools
import time
from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction
from pathlib import Path

import audit
import dose
import fresh
import inventory_test
import prepare
from ceiling import section_hash
from prepare import RESULTS, ROOT, digest, read_json, utc, write_json


HEADING = "### Follow-up 9 — Exact held-out-window coverage census"


def build_rune_tables(main, alternate):
    rune_tables = {}
    for rune in range(26, 51):
        body = []
        bounds = {}
        postings = {}
        for line, _, pairs in alternate[rune]:
            start = len(body)
            for pair in pairs:
                postings[pair] = postings.get(pair, 0) | (1 << len(body))
                body.append(pair)
            bounds[line] = (start, len(body))
        rune_tables[rune] = (body, bounds, postings)

    physical = list(audit.candidate_passages(alternate))
    expected = list(prepare.passages(main))
    assert len(physical) == len(expected)
    candidates = []
    for (loc, line), body in zip(physical, expected):
        assert list(loc) == body.location and line == list(body.pairs)
        rune, first, last = loc
        stream, bounds, _ = rune_tables[rune]
        start, stop = bounds[first][0], bounds[last][1]
        assert stream[start:stop] == line
        candidates.append((rune, first, last, start, stop))
    return rune_tables, candidates


def endpoints_overlapping(intervals):
    firsts = sorted(a for a, _ in intervals)
    lasts = sorted(b for _, b in intervals)
    count = sum(bisect_right(firsts, b) - bisect_left(lasts, a) for a, b in intervals)
    alive = []
    unordered = 0
    max_degree = 0
    for a, b in sorted(intervals):
        while alive and alive[0] < a:
            heapq.heappop(alive)
        unordered += len(alive)
        heapq.heappush(alive, b)
        max_degree = max(max_degree, bisect_right(firsts, b) - bisect_left(lasts, a))
    assert count == len(intervals) + 2 * unordered
    assert 2 * max_degree < len(intervals)
    return count, max_degree


def triple_count(histogram):
    support = sorted(histogram)
    suffix_counts = [0] * (len(support) + 1)
    for i in reversed(range(len(support))):
        suffix_counts[i] = suffix_counts[i + 1] + histogram[support[i]]
    return sum(
        a_count * b_count * suffix_counts[bisect_left(support, -a - b)]
        for a, a_count in histogram.items() for b, b_count in histogram.items()
    )


def tiny_check():
    cases = 0
    for n in range(1, 7):
        for case in itertools.combinations_with_replacement(range(-3, 4), n):
            explicit = sum(a + b + c >= 0 for a, b, c in itertools.product(case, repeat=3))
            assert explicit == triple_count(Counter(case))
            cases += 1
    return cases


def pair_bits(postings, supported):
    bits = 0
    for pair in supported:
        bits |= postings.get(pair, 0)
    return bits & (bits >> 1) & (bits >> 2)


def coverage_counts(runes, candidates, supported):
    masks, prefix = {}, {}
    for rune, (stream, _, postings) in runes.items():
        masks[rune] = pair_bits(postings, supported)
        known = [pair in supported for pair in stream]
        prefix[rune] = list(itertools.accumulate(
            (a and b and c for a, b, c in zip(known, known[1:], known[2:])),
            initial=0,
        ))
    for rune, _, _, start, stop in candidates:
        span = stop - start - 2
        covered = prefix[rune][stop - 2] - prefix[rune][start]
        bits = (masks[rune] >> start) & ((1 << span) - 1)
        assert covered == bin(bits).count("1")
        yield span, covered


def measure_map(runes, candidates, training, known):
    eligible = [
        row for row in candidates
        if not any(dose.overlap(row, used) for used in training)
    ]
    histogram = Counter()
    per_rune = {}
    for (r, _, _, _, _), (starts, covered) in zip(eligible, coverage_counts(runes, eligible, known)):
        slack = 5 * covered - starts
        histogram[slack] += 1
        counts = per_rune.setdefault(r, [0, 0])
        counts[0] += 1
        counts[1] += slack >= 0
    n = len(eligible)
    assert sum(histogram.values()) == n
    collisions, degree = endpoints_overlapping([(a, b) for _, a, b, _, _ in eligible])
    iid = Fraction(triple_count(histogram), n ** 3)
    loss = Fraction(3 * collisions, n ** 2)
    bound = max(Fraction(0), iid - loss), min(Fraction(1), iid + loss)
    return {
        "known_pairs": len(known), "eligible_windows": n,
        "overlapping_ordered_pairs": collisions, "max_overlapping_windows_per_candidate": degree,
        "iid_probability_exact": str(iid), "iid_probability": float(iid),
        "sequential_lower": float(bound[0]), "sequential_upper": float(bound[1]),
        "sequential_lower_exact": str(bound[0]), "sequential_upper_exact": str(bound[1]),
        "rune_windows_and_at_least_20_percent": per_rune,
    }


def summary(rows):
    count = len(rows)
    assert count == 24
    lower = sum(Fraction(row["sequential_lower_exact"]) for row in rows) / count
    upper = sum(Fraction(row["sequential_upper_exact"]) for row in rows) / count
    grade = "passed" if lower >= Fraction(3, 4) else "failed" if upper < Fraction(3, 4) else "inconclusive"
    return {
        "maps": rows, "qualified": grade,
        "average_sequential_lower": float(lower), "average_sequential_upper": float(upper),
        "minimum_iid": min(row["iid_probability"] for row in rows),
        "maximum_iid": max(row["iid_probability"] for row in rows),
        "maps_with_sequential_lower_above_75_percent": sum(row["sequential_lower"] >= .75 for row in rows),
        "window_counts_replayed": sum(row["eligible_windows"] for row in rows),
    }


def main():
    started, tick = utc(), time.monotonic()
    w072 = prepare.load_w072()
    anchor = read_json(fresh.RESULT)
    a_answer, a_fit = map(read_json, (fresh.ANSWERS, fresh.PREDICTIONS))
    assert anchor["preparation"]["answers_sha256"] == digest(fresh.ANSWERS)
    assert anchor["prediction_seal"]["predictions_sha256"] == digest(fresh.PREDICTIONS)
    iv_result = read_json(inventory_test.RESULT)
    iv_answer, iv_fit = map(read_json, (inventory_test.ANSWERS, inventory_test.PREDICTIONS))
    assert iv_result["preparation"]["answers_sha256"] == digest(inventory_test.ANSWERS)
    assert iv_result["prediction_seal"]["predictions_sha256"] == digest(inventory_test.PREDICTIONS)
    books, sources = {}, {}
    for language, path in w072.W012.CORPORA.items():
        main_verses = prepare.verse_lines(w072, language, path, sources)
        independent_verses = audit.verse_lines(ROOT / path, language)
        runes, candidates = build_rune_tables(main_verses, independent_verses)
        cohorts = {
            "singleton64": (a_answer[language], a_fit[language], "singleton64"),
            "targeted32": (a_answer[language], a_fit[language], "targeted32"),
            "targeted_top83": (iv_answer[language], iv_fit[language], "top83"),
            "targeted_context83": (iv_answer[language], iv_fit[language], "context83"),
        }
        books[language] = {
            name: summary([
                measure_map(runes, candidates, packet["locations"][:6], {p for _, p in fit[setting]["bindings"]})
                for packet, fit in zip(answers, fitted)
            ])
            for name, (answers, fitted, setting) in cohorts.items()
        }
    receipt = {
        **dose.timing(started, tick), "books": books, "protocol_sha256": section_hash(HEADING),
        "script_sha256": digest(Path(__file__)), "sources": sources,
        "tiny_three_body_fixture_replays": tiny_check(),
        "command": "python3 -B scripts/work/W124/population.py",
    }
    write_json(RESULTS / "population.json", receipt)
    print({lang: {
        p: (row["average_sequential_lower"], row["average_sequential_upper"], row["qualified"])
        for p, row in data.items()
    } for lang, data in books.items()})


if __name__ == "__main__":
    main()
