"""Check the primary sign tails by exact rational arithmetic."""

from bisect import bisect_left, bisect_right
from collections import Counter
from fractions import Fraction
import json

from replay350 import BULK, RESULTS, digest, load


def pooled_over_separate(packet):
    chart = {a: b for first, second in packet["matchings"][0]
             for a, b in ((first, second), (second, first))}
    columns = [Counter() for _ in range(34)]
    for panel in packet["panels"][:6]:
        for offset, label in enumerate(panel[24:], 23):
            columns[offset % 34][label] += 1
    totals = [sum(count.values()) for count in columns]
    ratio = Fraction(1)
    for panel in packet["panels"][6:]:
        for offset, label in enumerate(panel[24:], 23):
            phase = offset % 34
            friend = chart[phase]
            a, b = columns[phase][label], columns[friend][label]
            ratio *= Fraction((1 + a + b) * (83 + totals[phase]),
                              (1 + a) * (83 + totals[phase] + totals[friend]))
    return ratio


def products(factors):
    subsets = [Fraction(1)]
    for factor in factors:
        subsets += [value * factor for value in subsets]
    return subsets


def exact_tail(ratios):
    mid = len(ratios) // 2
    left = products(ratios[:mid])
    right = sorted(products(ratios[mid:]))
    included = ties = 0
    for value in left:
        threshold = 1 / value
        hi = bisect_right(right, threshold)
        included += hi
        ties += hi - bisect_left(right, threshold)
    return {"exceed_or_tie": included, "ties": ties, "assignments": len(left) * len(right)}


def main():
    tiny = [Fraction(2), Fraction(1, 2), Fraction(1)]
    assert exact_tail(tiny) == {"exceed_or_tie": 6, "ties": 4, "assignments": 8}
    packet_path = BULK / "primary_packets.json"
    assert digest(packet_path) == load(RESULTS / "primary_seal.json")["packets_sha256"]
    packets = {packet["id"]: packet for packet in load(packet_path)}
    ratios = {ticket: pooled_over_separate(packet) for ticket, packet in packets.items()}
    answers = load(BULK / "primary_answers.json")["cases"]
    original = load(RESULTS / "primary_audit.json")["grades"]
    result = {}
    for language in ("EN", "FI"):
        result[language] = {}
        for arm in ("plant", "euler"):
            cohort = [ratios[case["tickets"][arm]] for case in answers if case["language"] == language]
            exact = exact_tail(cohort)
            previous = original[language]["arms"][arm]["sign_tail_vs_separate"]
            assert exact["exceed_or_tie"] == previous["exceed_or_tie"]
            assert exact["assignments"] == previous["signs"]
            result[language][arm] = exact
    with (RESULTS / "rational_tail_audit.json").open("x", encoding="utf-8") as handle:
        json.dump(result, handle, indent=2)
        handle.write("\n")
    print(result)


if __name__ == "__main__":
    main()
