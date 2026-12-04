"""Exact disjoint-window capacity under the repeat-free natural source law."""

import itertools
import time
from bisect import bisect_left, bisect_right

from audit import forward
from healing import order
from samples import load_books
from spec import KEYS, LENGTHS, MOD, OUT, PALETTES, TRAIN, read, utc, write


def reset_window_lengths(rune, key, required_max):
    a, b = key
    size = len(rune)
    stationary = [
        (rune[t] + a * rune[t - 1] + b * rune[t - 2]) % MOD for t in range(2, size)
    ]
    next_repeat = [size] * (size + 1)
    for t in range(size - 1, 2, -1):
        next_repeat[t] = t if stationary[t - 2] == stationary[t - 3] else next_repeat[t + 1]
    result = []
    for start in range(size):
        if start + 1 == size:
            result.append(1)
            continue
        first = rune[start]
        second = (rune[start + 1] + a * first) % MOD
        if first == second:
            result.append(1)
        elif start + 2 == size or second == stationary[start]:
            result.append(2)
        else:
            result.append(min(required_max, next_repeat[start + 3] - start))
    return result


def direct_window_lengths(rune, key, required_max):
    a, b = key
    longest = []
    for start in range(len(rune)):
        limit = min(required_max, len(rune) - start)
        count = 0
        earlier, older = 0, 0
        previous = -1
        for rank in rune[start:start + limit]:
            emitted = (rank + a * earlier + b * older) % MOD
            if emitted == previous:
                break
            count += 1
            previous = emitted
            earlier, older = rank, earlier
        longest.append(count)
    return longest


def allocate(lengths, options):
    ends = [None] * (1 << len(lengths))
    plan = [None] * len(ends)
    ends[0] = 0
    for used, boundary in enumerate(ends):
        if boundary is None:
            continue
        for slot, length in enumerate(lengths):
            if used & (1 << slot):
                continue
            starts = options[length]
            index = bisect_left(starts, boundary)
            if index == len(starts):
                continue
            new_boundary = starts[index] + length
            new_slots = used | (1 << slot)
            if ends[new_slots] is None or new_boundary < ends[new_slots]:
                ends[new_slots] = new_boundary
                plan[new_slots] = (used, slot, starts[index])

    witness = {}
    if ends[-1] is not None:
        mask = len(ends) - 1
        while mask:
            mask, slot, start = plan[mask]
            witness[slot] = start
    return ends, witness


def tiny_fixtures():
    lengths = (1, 2, 3)
    subsets = [tuple(i for i in range(3) if mask & (1 << i)) for mask in range(8)]
    checked = 0
    for options_by_length in itertools.product(subsets, repeat=len(lengths)):
        table = dict(zip(lengths, options_by_length))
        actual, _ = allocate(lengths, table)
        for mask, slots in enumerate(subsets):
            expected = []
            for starts in itertools.product(*(table[lengths[slot]] for slot in slots)):
                ordered = sorted((start, start + lengths[slot]) for start, slot in zip(starts, slots))
                if all(end <= next_start for (_, end), (next_start, _) in zip(ordered, ordered[1:])):
                    expected.append(max((end for _, end in ordered), default=0))
            assert actual[mask] == min(expected, default=None)
            checked += 1
    return checked


def capacity(runes, key):
    offset = 0
    offsets = []
    options = {length: [] for length in LENGTHS}
    required_max = max(LENGTHS)
    for n in TRAIN:
        offsets.append(offset)
        verse = runes[n]
        maximums = reset_window_lengths(verse, key, required_max)
        assert maximums == direct_window_lengths(verse, key, required_max)
        for length in LENGTHS:
            options[length].extend(t + offset for t, maximum in enumerate(maximums)
                                   if maximum >= length)
        offset += len(verse)

    ends, witness = allocate(LENGTHS, options)
    intervals = {}
    for slot, start in witness.items():
        rune_index = bisect_right(offsets, start) - 1
        rune = TRAIN[rune_index]
        begin = start - offsets[rune_index]
        end = begin + LENGTHS[slot]
        assert end <= len(runes[rune])
        cipher = forward(list(runes[rune][begin:end]), key)
        assert all(x != y for x, y in zip(cipher, cipher[1:]))
        assert all(rune != r or end <= lo or begin >= hi for r, lo, hi in intervals.values())
        intervals[slot] = (rune, begin, end)
    return {
        "possible": bool(intervals), "checked_source_starts": offset,
        "valid_starts_by_length": {length: len(rows) for length, rows in options.items()},
        "reachable_subsets": sum(end is not None for end in ends),
        "largest_subset": max(bin(mask).count("1") for mask, end in enumerate(ends) if end is not None),
        "witness_by_slot": intervals,
    }


def run():
    started = utc()
    cpu_start = time.process_time()
    tiny_checked = tiny_fixtures()
    input_names = ("source_stress_1_41.json", "source_stress_42_82.json")
    capped = set()
    for name in input_names:
        for a, b, language, arm, status, *_ in read(OUT / name)["rows"]:
            if arm == "natural" and status == "source_cap":
                capped.add((language, (a, b)))
    short = {key for key in KEYS if order(key) <= 14}
    cases = sorted({(lang, key) for lang in PALETTES for key in short} | capped)
    books = load_books()
    result = [{
        "language": language, "key": key, "in_source_stress_caps": (language, key) in capped,
        **capacity(books[language], key),
    } for language, key in cases]
    write(OUT / "window_capacity.json", {
        "started": started, "finished": utc(), "cpu_seconds": time.process_time() - cpu_start,
        "tiny_subset_fixtures": tiny_checked, "cases": result,
    })
    for row in result:
        if row["in_source_stress_caps"] or not row["possible"]:
            print(row["language"], row["key"], "capacity", row["largest_subset"],
                  "previously capped", row["in_source_stress_caps"])
    print("capacity passed", sum(row["possible"] for row in result), "/", len(result), flush=True)


if __name__ == "__main__":
    run()
