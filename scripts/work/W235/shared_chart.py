"""Verify the alternate held forecast interpretation on the same supplied-key plants."""

from collections import Counter
from time import perf_counter

import crib
from scripts.work.W235 import replay
from scripts.work.W221 import audit as physical_audit


def forecasts(typed, training, clause):
    return {r: training[item] for r, item in typed.items() if r not in clause and item in training}


def main():
    started = perf_counter()
    hashes = {}
    source, _ = crib.prior.load_sources(hashes)
    tagged = crib.types(source)
    qualification = replay.load("qualification.json")
    words = physical_audit.source_words(qualification)
    independent = {v: replay.relative_types(tokens) for v, tokens in words.items()}
    assert tagged == independent
    clause = range(len(source["A"].clause))
    cases = []
    counts = Counter()
    for case in qualification["diagnostic"]:
        different = []
        width = []
        for (_, anchor), version, (body, _, supplied) in zip(case["grade"]["site"]["legs"],
                                                              case["order"], case["inputs"]):
            trained = {tagged[version][r]: body[anchor + r] for r in clause}
            supplied_key = {(letter, tag): glyph for letter, tag, glyph in supplied}
            known = {independent[version][r] for r in clause}
            assert trained == {item: supplied_key[item] for item in known}
            a, b = [forecasts(tagged[v], trained, clause) for v in "AB"]
            distinct = sorted(r for r in a.keys() & b.keys() if a[r] != b[r])
            direct = [r for r in sorted(independent["A"].keys() & independent["B"].keys())
                      if r not in clause and all(independent[v][r] in known for v in "AB")
                      and supplied_key[independent["A"][r]] != supplied_key[independent["B"][r]]]
            assert distinct == direct
            actual = a if version == "A" else b
            assert all(body[anchor + r] == name for r, name in actual.items())
            width.append(len(actual))
            different.append(distinct)
        qualified = min(width) >= 2 and any(different)
        counts["with_distinct_forecasts"] += qualified
        counts["no_double"] += case["clean"]
        counts["with_distinct_and_no_double"] += qualified and case["clean"]
        cases.append(dict(row=case["row"], offset=case["offset"], order=case["order"],
                          forecasts=width, different=different))
    primary = replay.load("primary.json")
    assert not primary["observed"]["exact"]
    report = dict(cases=cases, counts=counts, wall_seconds=perf_counter() - started,
                  input_sha256=qualification["input_sha256"])
    crib.save("shared_chart.json", report)
    print(counts, "seconds", report["wall_seconds"])


if __name__ == "__main__":
    main()
