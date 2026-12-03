"""Synthetic power census over all common W099 residue-history tag tables."""

import json
import time
from collections import Counter
from itertools import product

from framing import passages
from paired_crib import ALPHABET, HOLD_START, MIN_PREDICTIONS, no_double, source_pair, tagged, write_receipt
from source_power import all_partitions, bind, pattern


def classes_for(table, source):
    ranks = [ALPHABET.index(letter) % 3 for letter in "AA" + source]
    return tuple((letter, table[3 * ranks[i] + ranks[i + 1]]) for i, letter in enumerate(source))


def physical_encode(table, source, chart):
    lookup = dict(zip(product(range(3), repeat=2), table))
    older, previous = "A", "A"
    output = []
    for letter in source:
        history = ALPHABET.index(older) % 3, ALPHABET.index(previous) % 3
        output.append(chart[letter, lookup[history]])
        older, previous = previous, letter
    return tuple(output)


def anchors(tokens):
    first = {}
    return tuple(first.setdefault(token, i) for i, token in enumerate(tokens[2:], 2))


def anchored_census(types, width):
    a, b = [anchors(types[v][:width]) for v in "AB"]
    same_training = a[:HOLD_START - 2] == b[:HOLD_START - 2]
    changes = [i for i in range(HOLD_START, width) if a[i - 2] != b[i - 2]
               and max(a[i - 2], b[i - 2]) < HOLD_START] if same_training else []
    coverage = [sum(i < HOLD_START for i in first[HOLD_START - 2:]) for first in (a, b)]
    return same_training, a == b, coverage, changes


def physical_census(types, encrypted, width):
    possible = []
    training = []
    coverage = []
    differences = []
    for side, v in enumerate("AB"):
        obs = encrypted[side][v][:width]
        other = "B" if v == "A" else "A"
        true_chart = bind(types[v][2:HOLD_START], obs[2:HOLD_START])
        competing = bind(types[other][2:HOLD_START], obs[2:HOLD_START])
        assert true_chart is not None
        training.append(competing is not None)
        possible.append(bind(types[other][2:width], obs[2:width]) is not None)
        count = 0
        diff = []
        for i in range(HOLD_START, width):
            if types[v][i] in true_chart:
                count += 1
                assert obs[i] == true_chart[types[v][i]]
                if competing is not None and types[other][i] in competing:
                    if competing[types[other][i]] != obs[i]:
                        diff.append(i)
        coverage.append(count)
        differences.append(diff)
    assert training[0] == training[1] and possible[0] == possible[1]
    assert differences[0] == differences[1]
    return training[0], possible[0], coverage, differences[0]


def main():
    started = time.monotonic()
    hashes = {}
    sources = source_pair()
    widths = sorted({row.width for row in passages(hashes) if row.width >= 27} | {len(sources["A"])})
    canonical = [table for table in all_partitions(9) if max(table) <= 2]
    assert len(canonical) == 3281 and len(set(canonical)) == 3281
    alternatives = Counter(pattern(table) for table in product(range(3), repeat=9))
    assert set(alternatives) == set(canonical) and sum(alternatives.values()) == 19683
    assert all(n == (3 if max(t) == 0 else 6) for t, n in alternatives.items())
    source_alphabet = sorted(set("".join(sources.values())))
    domain = list(product(source_alphabet, range(3)))
    charts = [{t: (offset + step * i) % 83 for i, t in enumerate(domain)}
              for offset, step in ((4, 2), (23, 5))]
    counters = {width: Counter() for width in widths}
    examples = {width: {} for width in widths}
    fixed_law = {}
    w099 = tuple((previous + 2 * older) % 3 for older, previous in product(range(3), repeat=2))
    assert pattern(w099) == w099
    for table in canonical:
        types = {v: classes_for(table, source) for v, source in sources.items()}
        enc = [{v: physical_encode(table, source, chart) for v, source in sources.items()} for chart in charts]
        if table == w099:
            assert types == {v: tagged(source) for v, source in sources.items()}
        for chart, segments in zip(charts, enc):
            inverse = {g: t for t, g in chart.items()}
            assert len(inverse) == len(chart)
            for v, glyphs in segments.items():
                assert tuple(inverse[g] for g in glyphs) == types[v]
        for width in widths:
            stats = anchored_census(types, width)
            assert stats == physical_census(types, enc, width)
            training, same, coverage, changes = stats
            clean_a, clean_b = (no_double(types[v][:width]) for v in "AB")
            assert all(no_double(segment[v][:width]) == clean for segment in enc
                       for v, clean in zip("AB", (clean_a, clean_b)))
            case = {"A_clean": clean_a, "B_clean": clean_b, "both_clean": clean_a and clean_b,
                    "training_equal": training, "training_equal_both_clean": training and clean_a and clean_b,
                    "restricted_split_isomorph": same, "clean_split_isomorph": same and clean_a and clean_b,
                    "A_changed_with_coverage": bool(changes) and coverage[0] >= MIN_PREDICTIONS,
                    "B_changed_with_coverage": bool(changes) and coverage[1] >= MIN_PREDICTIONS}
            for v in "AB":
                case[f"{v}_clean_intact_power"] = case[f"{v}_changed_with_coverage"] and case[f"{v}_clean"]
                case[f"{v}_intact_power_both_clean"] = case[f"{v}_changed_with_coverage"] and case["both_clean"]
            counters[width].update(case)
            if table == w099:
                fixed_law[width] = {"case": case, "coverage": coverage, "changes": changes}
            for name in ("clean_split_isomorph", "A_clean_intact_power", "B_clean_intact_power",
                         "A_intact_power_both_clean", "B_intact_power_both_clean"):
                if case[name] and name not in examples[width]:
                    examples[width][name] = {"table": table, "forecast_positions": changes, "coverage": coverage,
                                             "A_glyphs": [arm["A"] for arm in enc],
                                             "B_glyphs": [arm["B"] for arm in enc]}
    report = {"atlas_sha256": hashes, "canonical_tables": len(canonical), "labelled_tables": sum(alternatives.values()),
              "two_chart_full_encodings": 4 * len(canonical),
              "width_cases_independently_replayed": len(widths) * len(canonical),
              "counts": counters, "w099_table": w099, "w099_results": fixed_law, "example_tables": examples,
              "eye_data_read": False, "runtime_seconds": round(time.monotonic() - started, 6)}
    write_receipt("tag_power.json", report)
    print(json.dumps({"counts": counters, "width_cases": report["width_cases_independently_replayed"],
                      "runtime_seconds": report["runtime_seconds"]}))


if __name__ == "__main__":
    main()
