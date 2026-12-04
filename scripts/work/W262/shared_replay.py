"""Independently exhaust the shared ternary first-arm menu."""

import json
from itertools import permutations, product
from time import perf_counter, process_time

from replay import pairwise_periods
from screen import OUT, write_report
from solver import CpuLimit, check_limit

LABELS = (0, 1, 2)


def no_double_arms(deadline, length, word=(0,)):
    check_limit(deadline)
    if len(word) == length:
        yield word
        return
    for bit in LABELS:
        if bit != word[-1]:
            yield from no_double_arms(deadline, length, word + (bit,))


def replay_shared(windows, deadline):
    assert [(left, right) for left, right, _ in windows] == [(0, 30), (3, 31)]
    wanted_left, wanted_right = [tuple(periods) for _, _, periods in windows]
    first_left = tuple(range(6, 13))
    first_right = tuple(range(5, 11))
    assert tuple(p - 17 for p in wanted_left if p > 17) == first_left
    assert tuple(p - 17 for p in wanted_right if p > 17) == first_right
    checked_arms = retained = checked_words = suffixes = 0
    try:
        for first in no_double_arms(deadline, 14):
            checked_arms += 1
            if pairwise_periods(first[:13]) != first_left or pairwise_periods(first[3:]) != first_right:
                continue
            retained += 1
            for rename in permutations(LABELS):
                tail = tuple(rename[bit] for bit in first[:13])
                for final in LABELS:
                    if any((first[i] == first[-1]) != (tail[i] == final) for i in range(3, 13)):
                        continue
                    suffixes += 1
                    for bridge in product(LABELS, repeat=3):
                        check_limit(deadline)
                        word = first + bridge + tail + (final,)
                        checked_words += 1
                        if pairwise_periods(word[:30]) != wanted_left or pairwise_periods(word[3:]) != wanted_right:
                            continue
                        return {"status": "SAT", "word": word, "first_arms": checked_arms,
                                "retained": retained, "suffixes": suffixes, "complete_words": checked_words}
        status = "EXHAUSTED"
    except CpuLimit:
        status = "UNKNOWN"
    return {"status": status, "first_arms": checked_arms, "retained": retained,
            "suffixes": suffixes, "complete_words": checked_words}


def main():
    start = perf_counter()
    primary = json.loads((OUT / "screen.json").read_text(encoding="utf-8"))
    windows = []
    for row in primary["targets"]:
        if row["id"] in {"P12", "P13"}:
            leg = row["legs"][0]
            assert leg["body"] == "E4"
            windows.append((leg["start"] - 67, leg["end"] - 67, row["periods"]))
    cpu = process_time()
    result = replay_shared(windows, cpu + 90)
    report = {"windows": windows, **result, "cpu_seconds": process_time() - cpu,
              "wall_seconds": perf_counter() - start}
    write_report("shared_replay.json", report)
    print(report, flush=True)


if __name__ == "__main__":
    main()
