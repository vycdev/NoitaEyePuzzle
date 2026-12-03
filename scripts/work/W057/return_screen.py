"""Exhaust the W057 private and shared hold menus on synthetic words."""

import json
import sys
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from pathlib import Path
from time import perf_counter

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "scripts/work/W010"))
from square_screen import physical_outputs, traced_outputs  # noqa: E402

WIDTHS = (6, 7, 8)
ARMS = ("private", "shared")
RECEIPT = ROOT / "results/work/W057/return_screen.json"


def canonical(values):
    labels = {}
    return tuple(labels.setdefault(value, len(labels)) for value in values)


def return_pairs(pattern):
    previous = {}
    intervals = []
    for stop, label in enumerate(pattern):
        start = previous.get(label)
        if start is not None and stop - start in (3, 4):
            intervals.append((start, stop))
        previous[label] = stop
    return tuple(sorted(
        (left, right)
        for left, right in combinations(sorted(intervals), 2)
        if right[0] < left[1]
    ))


def independent_pairs(pattern):
    intervals = [
        (start, stop)
        for start, label in enumerate(pattern)
        for stop in range(start + 3, min(start + 5, len(pattern)))
        if label == pattern[stop] and label not in pattern[start + 1:stop]
    ]
    return tuple(
        (left, right)
        for left, right in combinations(intervals, 2)
        if max(left[0], right[0]) < min(left[1], right[1])
    )


def partitions(width, prefix=(0,)):
    if len(prefix) == width:
        yield prefix
        return
    for value in range(max(prefix) + 2):
        yield from partitions(width, prefix + (value,))


def has_abab(pattern):
    return any(a == c and b == d and a != b for a, b, c, d in zip(
        pattern, pattern[1:], pattern[2:], pattern[3:]
    ))


def filter_controls():
    counts = {}
    for width in WIDTHS:
        checked = eligible = 0
        for pattern in partitions(width):
            pairs = independent_pairs(pattern)
            assert pairs == return_pairs(pattern), pattern
            checked += 1
            eligible += bool(pairs)
        counts[width] = {"partitions": checked, "eligible": eligible}
    assert return_pairs((0, 1, 2, 0, 1, 3)) == (((0, 3), (1, 4)),)
    assert not return_pairs((0, 1, 2, 0, 3, 4, 0))  # Intervals touch.
    return counts


def timing_controls():
    controls = {
        "two_slot_private_ABA": (2, (0, 1), (2, 3), (0, 0, 0, 1), (0, 1, 2, 1)),
        "two_slot_private_non_ABAB": (2, (0, 1), (2, 3), (0, 0, 1, 0), (0, 1, 0, 3)),
        "two_slot_shared_ABAB": (2, (0, 1), (2, 2), (0, 0, 1, 0), (0, 1, 0, 1)),
        "one_slot_private_ABAB": (1, (0,), (1,), (0, 0, 0, 0), (0, 1, 0, 1)),
    }
    for size, readers, holders, source, expected in controls.values():
        assert physical_outputs(size, readers, holders, source) == expected
        assert traced_outputs(size, readers, holders, source) == expected
    return {name: output for name, (*_, output) in controls.items()}


@lru_cache(maxsize=None)
def eligible_windows(full_pattern):
    windows = []
    for width in WIDTHS:
        for start in range(len(full_pattern) - width + 1):
            pattern = canonical(full_pattern[start:start + width])
            if return_pairs(pattern):
                windows.append((width, start, pattern))
    return tuple(windows)


def sweep_grid(size, letters, first):
    holds = {"private": tuple(range(size, size + letters)), "shared": (size,) * letters}
    words = tuple(product(range(letters), repeat=8))
    boundary_words = {words[0], words[-1]}
    counts = {arm: Counter() for arm in ARMS}
    families = {arm: {width: set() for width in WIDTHS} for arm in ARMS}
    maps = 0
    for readers in product(range(size), repeat=letters):
        maps += 1
        for source in words:
            for arm, holders in holds.items():
                output = physical_outputs(size, readers, holders, source)
                if source in boundary_words:
                    assert output == traced_outputs(size, readers, holders, source)
                for width, start, pattern in eligible_windows(canonical(output)):
                    counts[arm][width] += 1
                    families[arm][width].add(pattern)
                    if pattern not in first[arm][width]:
                        first[arm][width][pattern] = (size, readers, holders, source, start)
    return {
        "ring_slots": size,
        "letters": letters,
        "reader_maps": maps,
        "words_per_map": len(words),
        "words_per_arm": maps * len(words),
        "reverse_replays_per_arm": maps * len(boundary_words),
        "eligible_windows": counts,
        "distinct_patterns": {
            arm: {width: len(patterns) for width, patterns in by_width.items()}
            for arm, by_width in families.items()
        },
    }


def witness_record(pattern, settings, arm):
    size, readers, holders, source, start = settings
    forward = physical_outputs(size, readers, holders, source)
    backward = traced_outputs(size, readers, holders, source)
    assert forward == backward
    assert canonical(backward[start:start + len(pattern)]) == pattern
    pairs = independent_pairs(pattern)
    assert pairs and pairs == return_pairs(pattern)
    return {
        "arm": arm,
        "pattern": pattern,
        "ring_slots": size,
        "readers": readers,
        "holds": holders,
        "source": source,
        "window_start": start,
        "forward_card_ids": forward,
        "reverse_initial_slots": backward,
        "overlapping_return_pairs": pairs,
        "contains_ABAB": has_abab(pattern),
    }


def main():
    start = perf_counter()
    controls = {"filters": filter_controls(), "timing": timing_controls()}
    first = {arm: {width: {} for width in WIDTHS} for arm in ARMS}
    after_controls = perf_counter()
    grid = [
        sweep_grid(size, letters, first)
        for size in range(2, 7)
        for letters in range(1, 4)
    ]
    after_sweep = perf_counter()
    menus = {}
    first_shared = None
    first_shared_abab_free = None
    for width in WIDTHS:
        private, shared = (set(first[arm][width]) for arm in ARMS)
        shared_only = sorted(shared - private)
        menus[width] = {
            "private": len(private),
            "shared": len(shared),
            "both": len(private & shared),
            "private_only": sorted(private - shared),
            "shared_only": shared_only,
            "shared_only_ABAB_free": sum(not has_abab(pattern) for pattern in shared_only),
        }
        if first_shared is None and shared_only:
            first_shared = witness_record(shared_only[0], first["shared"][width][shared_only[0]], "shared")
        if first_shared_abab_free is None and first_shared and first_shared["contains_ABAB"]:
            for pattern in shared_only:
                if not has_abab(pattern):
                    first_shared_abab_free = witness_record(pattern, first["shared"][width][pattern], "shared")
                    break

    cases = sum(row["words_per_arm"] for row in grid)
    assert cases == 2_909_900
    receipt = {
        "settings": {"ring_slots": list(range(2, 7)), "alphabet_sizes": [1, 2, 3], "word_length": 8},
        "controls": controls,
        "grid": grid,
        "source_words_per_arm": cases,
        "reader_maps": sum(row["reader_maps"] for row in grid),
        "reverse_replays_per_arm": sum(row["reverse_replays_per_arm"] for row in grid),
        "candidate_windows_per_arm": {width: cases * (9 - width) for width in WIDTHS},
        "pooled_patterns": menus,
        "first_shared_only": first_shared,
        "first_shared_only_ABAB_free_if_needed": first_shared_abab_free,
        "seconds": {"controls": after_controls - start, "sweep": after_sweep - after_controls},
    }
    RECEIPT.write_text(json.dumps(receipt, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({
        "counts": {
            width: {key: len(value) if isinstance(value, list) else value for key, value in menu.items()}
            for width, menu in menus.items()
        },
        "first_shared_only": first_shared,
        "first_shared_only_ABAB_free_if_needed": first_shared_abab_free,
        "seconds": receipt["seconds"],
    }, indent=2))


if __name__ == "__main__":
    main()
