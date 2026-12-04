"""Exact disjoint-window feasibility for the weak-support key/band combinations."""

import argparse
import bisect
import itertools
import time

from protocol import BULK, CALIBRATION, FRESH, KEYS, LENGTHS, MOD, OUT, PAYLOAD, read, utc, write
from cases import load_books
from verify import emit, no_double


def earliest_plan(lengths, starts):
    n = len(lengths)
    earliest = [None] * (1 << n)
    earliest[0] = 0
    predecessor = [None] * len(earliest)
    for mask, end in enumerate(earliest):
        if end is None:
            continue
        for index, length in enumerate(lengths):
            if mask & (1 << index):
                continue
            choices = starts[length]
            offset = bisect.bisect_left(choices, end)
            if offset == len(choices):
                continue
            start = choices[offset]
            following = mask | 1 << index
            new_end = start + length
            if earliest[following] is None or new_end < earliest[following]:
                earliest[following] = new_end
                predecessor[following] = mask, index, start
    best = max((mask for mask, end in enumerate(earliest) if end is not None),
               key=lambda mask: (bin(mask).count("1"), -earliest[mask], -mask))
    witness = {}
    while best:
        best, index, start = predecessor[best]
        witness[index] = start
    return earliest, witness


def latest_starts(lengths, choices, terminal):
    latest = {0: terminal}
    for mask in range(1, 1 << len(lengths)):
        possible = []
        for index, length in enumerate(lengths):
            remainder = mask ^ (1 << index)
            if (mask & (1 << index)) == 0 or remainder not in latest:
                continue
            maximum = latest[remainder] - length
            starts = choices[length]
            offset = bisect.bisect_right(starts, maximum)
            if offset:
                possible.append(starts[offset - 1])
        if possible:
            latest[mask] = max(possible)
    return latest


def tiny_check():
    lengths = (1, 2, 3)
    subsets = [tuple(start for start in range(3) if (1 << start) & mask) for mask in range(8)]
    checked = 0
    for pupils in itertools.product(subsets, repeat=len(lengths)):
        choices = dict(zip(lengths, pupils))
        earliest, _ = earliest_plan(lengths, choices)
        latest = latest_starts(lengths, choices, 6)
        for mask in range(1, 8):
            allowed = [length for i, length in enumerate(lengths) if (1 << i) & mask]
            ranges = []
            for starts in itertools.product(*(choices[length] for length in allowed)):
                intervals = sorted((start, start + length) for start, length in zip(starts, allowed))
                if all(end <= start for (_, end), (start, _) in zip(intervals, intervals[1:])):
                    ranges.append((intervals[0][0], intervals[-1][-1]))
            assert earliest[mask] == (min(end for _, end in ranges) if ranges else None)
            assert latest.get(mask) == (max(start for start, _ in ranges) if ranges else None)
            checked += 1
    return checked


def repeat_free_lengths(verse, key):
    """Independent absolute stream until the first stationary adjacent collision."""
    a, b = key
    steady = [(verse[i] + a * verse[i - 1] + b * verse[i - 2]) % MOD
              for i in range(2, len(verse))]
    bad = [i for i in range(3, len(verse)) if steady[i - 2] == steady[i - 3]]
    for start, first in enumerate(verse):
        if start + 1 == len(verse):
            yield 1
            continue
        second = (verse[start + 1] + a * first) % MOD
        if second == first:
            yield 1
        elif start + 2 == len(verse) or second == steady[start]:
            yield 2
        else:
            insertion = bisect.bisect_left(bad, start + 3)
            boundary = bad[insertion] if insertion < len(bad) else len(verse)
            yield boundary - start


def source_options(runes, numbers, key):
    lengths = sorted(set((*PAYLOAD, *LENGTHS)))
    options = {length: [] for length in lengths}
    offsets = []
    base = 0
    for number in numbers:
        verse = runes[number]
        offsets.append(base)
        for start, limit in enumerate(repeat_free_lengths(verse, key)):
            for length in lengths[:bisect.bisect_right(lengths, limit)]:
                options[length].append(base + start)
        base += len(verse)
    return options, offsets, base


def weak_keys(details):
    by_length = details["counts"]
    short_starts = details["starts"]
    runes = details["rune_count"]
    for index, key in enumerate(KEYS):
        for length in PAYLOAD:
            counts = by_length[str(length)]
            n = short_starts[str(length)]
            if 256 * counts["short"][index] < n or 256 * counts["long"][index] < n - runes:
                yield index, key
                break


def case(runes, numbers, details, index, key):
    options, offsets, terminal = source_options(runes, numbers, key)
    for length in PAYLOAD:
        counts = details["counts"][str(length)]
        assert len(options[length]) == counts["short"][index]
        assert len(options[length + 1]) == counts["long"][index]
    results = {}
    for label, lengths in (("short", PAYLOAD), ("long", LENGTHS)):
        earliest, witness = earliest_plan(lengths, options)
        latest = latest_starts(lengths, options, terminal)
        reachable = {mask for mask, end in enumerate(earliest) if end is not None}
        assert latest.keys() == reachable
        coords = []
        for slot, absolute in sorted(witness.items()):
            block = bisect.bisect_right(offsets, absolute) - 1
            number = numbers[block]
            start = absolute - offsets[block]
            end = start + lengths[slot]
            assert end <= len(runes[number]) and no_double(emit(runes[number][start:end], key))
            assert all(number != r or start >= hi or end <= lo for _, r, lo, hi in coords)
            coords.append([slot, number, start, end])
        results[label] = {"max_disjoint_bodies": len(coords), "reachable_subsets": len(reachable),
                          "complete": len(coords) == len(lengths), "witness": coords}
    return {"key": key, **results}


def main():
    argparse.ArgumentParser(description=__doc__).parse_args()
    started = utc()
    cpu = time.process_time()
    tiny = tiny_check()
    books = load_books()
    inputs = read(BULK / "source_support_counts.json")
    rows = {}
    for language, runes in books.items():
        for numbers in (CALIBRATION, *FRESH):
            label = f"{language}-{numbers[0]}-{numbers[-1]}"
            details = {**inputs[label], "rune_count": len(numbers)}
            rows[label] = [case(runes, numbers, details, i, key) for i, key in weak_keys(details)]
            print(label, [(r["key"], r["short"]["max_disjoint_bodies"], r["long"]["max_disjoint_bodies"])
                          for r in rows[label]], flush=True)
    write(OUT / "disjoint_capacity.json", {"started_utc": started, "finished_utc": utc(),
                                          "cpu_seconds": time.process_time() - cpu,
                                          "tiny_literal_subset_checks": tiny, "entries": rows})


if __name__ == "__main__":
    main()
