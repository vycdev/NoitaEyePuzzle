"""Check whether training partitions alone constrain deletion-only support."""

import itertools
import time
from collections import defaultdict

import dominance
import replay
import screen


def masks(row, start, stop):
    groups = defaultdict(int)
    for site in range(start, stop):
        groups[row[site]] |= 1 << site
    return (0, *groups.values())


def popcount(value):
    return bin(value).count("1")


def candidate_only(left, right, slot):
    width = slot[1]
    pool = len(range(24 + width))
    baseline = (1 << 24) - 1
    candidate = sum(1 << site for site in screen.coordinates(slot))
    occupied = [
        tuple(a | b for a, b in itertools.product(masks(row, 0, 24), masks(row, 24, pool)))
        for row in (left, right)
    ]
    exclusive = []
    for a, b in itertools.product(*occupied):
        if a & candidate != b & candidate or popcount(a & candidate) < 2:
            continue
        if a & baseline != b & baseline or popcount(a & baseline) < 2:
            exclusive.append((a, b))
    return exclusive


def independent(left, right, slot):
    universe = list(range(24 + slot[1]))
    retained = set(universe) - set(range(slot[0], sum(slot)))
    base = set(range(24))

    def exhaust(row):
        appended = set(row[24:len(universe)]) | {None}
        return [mask for label in appended for mask in dominance.raw_options(row, universe, label)]

    return [
        (source, target)
        for source, target in itertools.product(exhaust(left), exhaust(right))
        if source.intersection(retained) == target.intersection(retained)
        and len(source.intersection(retained)) > 1
        and (source.intersection(base) != target.intersection(base)
             or len(source.intersection(base)) < 2)
    ]


def main():
    started = time.monotonic()
    packet = screen.read_csv()
    rows_from_glyphs = replay.physical_bodies()
    assert packet == rows_from_glyphs
    forks = screen.pairs_by_fork(packet)
    rows = []
    for slot in screen.MENU:
        pairs = screen.fork_eligible(forks, screen.TEST_PAIRS, slot)
        counts, examples = [], []
        for a, b in pairs:
            exact = candidate_only(packet[a], packet[b], slot)
            other = independent(rows_from_glyphs[a], rows_from_glyphs[b], slot)
            assert set(exact) == {
                (sum(1 << index for index in left), sum(1 << index for index in right))
                for left, right in other
            }
            counts.append(len(exact))
            if other:
                earliest = min((sorted(p), sorted(q)) for p, q in other)
                examples.append({"pair": (a, b), "example_masks": earliest})
        rows.append({"slot": slot, "eligible_pairs": len(pairs), "candidate_only_masks_by_pair": counts,
                     "examples": examples})
        print(slot, counts)
    screen.as_json(screen.RESULTS / "training_bound.json",
                   {"slots": rows, "elapsed_seconds": round(time.monotonic() - started, 3)})


if __name__ == "__main__":
    main()
