"""Replay all clock-zero-compatible radius-two permutations by cycle type."""

from collections import Counter
from itertools import combinations
import json
import signal
from time import perf_counter, process_time

import replay
from trial import ALPHABET, CSV_PATH, FIXED_START, J, JSON_PATH, KEYWORDS, NOTE, RESULTS, WIDTH, utc, write_json


CPU_LIMIT = 180
NEEDS_SEPARATOR_SITE = -1


def geometry(origin, target):
    free = [site for site in range(J + 1) if site not in (origin, target)]
    pair = {origin: target, target: origin}
    yield pair
    for left, right in combinations(free, 2):
        yield {**pair, left: right, right: left}
    for third in free:
        yield {origin: target, target: third, third: origin}


def opening_layers(glyphs, sorted_reset):
    by_glyph = {card: site for site, card in enumerate(sorted_reset)}
    before = {(): 0}
    layers = []
    for depth in range(1, FIXED_START + 1):
        group = dict.fromkeys(row[:depth] for row in glyphs)
        layers.append([(before[word[:-1]], by_glyph[word[-1]]) for word in group])
        before = {word: index for index, word in enumerate(group)}
    return layers


def forward_action(index, h):
    moved = replay.move(list(range(J + 1)), index, h, WIDTH)
    return tuple(moved.index(old) for old in range(J + 1))


def first_blocked(layers, switch, ordinary, separator=None):
    histories = [()]
    for clock, layer in enumerate(layers):
        next_histories = []
        for parent, original in layer:
            history = histories[parent]
            site = switch.get(original, original)
            for operation in history:
                site = operation[site]
            if WIDTH <= site < J:
                return clock
            if site == J:
                if separator is None:
                    return NEEDS_SEPARATOR_SITE
                applied = separator
            else:
                applied = ordinary[site]
            next_histories.append((*history, applied))
        histories = next_histories
    return FIXED_START


def verify(physical, chart, original):
    ordinary = [forward_action(index, 0) for index in range(WIDTH)]
    seps = tuple(forward_action(J, h) for h in range(WIDTH))
    result = {"original_h": Counter(), "other_h": Counter()}
    no_separator_states = conditioned_states = 0
    for keyword in KEYWORDS:
        deck = replay.reset(keyword, ALPHABET, chart)
        layers = opening_layers(physical, deck)
        origin = deck.index(66)
        assert origin == WIDTH + 25
        for target in (*range(WIDTH), J):
            for change in geometry(origin, target):
                clock = first_blocked(layers, change, ordinary)
                if clock == NEEDS_SEPARATOR_SITE:
                    conditioned_states += 1
                    for h, action in enumerate(seps):
                        arm = "original_h" if h in (0, ALPHABET.index("K")) else "other_h"
                        result[arm][first_blocked(layers, change, ordinary, action)] += 1
                else:
                    no_separator_states += 1
                    result["original_h"][clock] += 2
                    result["other_h"][clock] += WIDTH - 2
    for arm, audit in result.items():
        expected = Counter({int(key): value for key, value in original["direct_by_clock"][arm].items()})
        expected.update({int(key): value for key, value in original["support_by_clock"][arm].items()})
        expected[FIXED_START] = original["counts"][arm]["compatible"]
        assert all(audit[clock] == expected[clock] for clock in range(FIXED_START + 1)), (
            arm, dict(sorted(audit.items())), dict(sorted(expected.items())),
        )
    return result, no_separator_states, conditioned_states


def cap(signum, frame):
    raise TimeoutError("W140 independent radius check reached 180 CPU seconds")


def main():
    assert "Independent audit fixed" in NOTE.read_text(encoding="utf-8")
    started = utc()
    wall, cpu = perf_counter(), process_time()
    signal.signal(signal.SIGPROF, cap)
    signal.setitimer(signal.ITIMER_PROF, CPU_LIMIT)
    original = json.loads((RESULTS / "two_swaps.json").read_text(encoding="utf-8"))
    _, raw = replay.read_physical(CSV_PATH, JSON_PATH)
    prefixes = [panel[1:FIXED_START + 1] for panel in raw]
    chart = tuple(sorted(set().union(*(row[1:] for row in raw))))
    counts, ungated, replayed = verify(prefixes, chart, original)
    signal.setitimer(signal.ITIMER_PROF, 0)
    write_json(RESULTS / "radius_audit.json", {
        "utc_start": started, "utc_end": utc(), "wall_seconds": perf_counter() - wall,
        "cpu_seconds": process_time() - cpu, "cpu_cap": CPU_LIMIT,
        "exact_clock_counts": counts, "site_independent_before_stop": ungated,
        "enumerated_separately_per_separator_site": replayed,
    })
    print(counts)


if __name__ == "__main__":
    main()
