"""Verify count compatibility with a packed profile and direct tiny allocation."""

import json
import random
import re
from collections import Counter
from functools import lru_cache
from itertools import combinations, product
from time import perf_counter

from replay import DIRECTORY, PIECES, physical_bodies

BIT_CAP = 50_000_000


class PackedProfileCap(RuntimeError):
    def __init__(self, positions):
        super().__init__(f"packed two-chart profile exceeded its bit cap ({positions} positions)")
        self.positions = positions


def packed_retained(letters, glyphs, shared_bounds=False):
    sides = [list(Counter(tokens).values()) for tokens in (letters, glyphs)]
    largest = min(map(max, sides))
    radices = []
    strides = [1]
    bound_estimator = min if shared_bounds else max
    for weight in range(1, largest + 1):
        bound = bound_estimator(sum(min(c // weight, 2) for c in counts) for counts in sides)
        radices.append(bound + 1)
        strides.append(strides[-1] * radices[-1])
    if strides[-1] > BIT_CAP:
        raise PackedProfileCap(strides[-1])

    @lru_cache(maxsize=None)
    def digit_room(weight, needed):
        if not shared_bounds or weight == 0:
            return -1
        stride, radix = strides[weight - 1], radices[weight - 1]
        if radix <= needed:
            return 0
        period = stride * radix
        repeated = ((1 << strides[-1]) - 1) // ((1 << period) - 1)
        return repeated * ((1 << (stride * (radix - needed))) - 1)

    def representations(counts):
        bits = 1
        one_group = [0] + strides[:-1]
        for capacity in counts:
            previous = bits
            for a in range(min(largest, capacity) + 1):
                for b in range(min(a, capacity - a) + 1):
                    mask = digit_room(a, 2) if a == b else digit_room(a, 1) & digit_room(b, 1)
                    bits |= (previous & mask) << (one_group[a] + one_group[b])
        assert bits.bit_length() <= strides[-1]
        return bits

    common = representations(sides[0]) & representations(sides[1])
    compact = common.to_bytes((common.bit_length() + 7) // 8, "little")
    best = 0
    for index, remaining in enumerate(compact):
        while remaining:
            active = remaining & -remaining
            code = 8 * index + active.bit_length() - 1
            total = 0
            for weight, radix in enumerate(radices, 1):
                code, count = divmod(code, radix)
                total += weight * count
            assert code == 0
            best = max(best, total)
            remaining ^= active
    return best, strides[-1]


def allocate_tiny(letters, glyphs):
    """Directly assign up to two glyph types to each letter, using integer counts."""
    supplies = tuple(sorted(Counter(letters).values(), reverse=True))
    demands = tuple(Counter(glyphs).values())

    @lru_cache(maxsize=None)
    def choose(i, remaining, degrees):
        if i == len(supplies):
            return 0
        available = [j for j, count in enumerate(remaining) if count > 0 and degrees[j] < 2]
        best = choose(i + 1, remaining, degrees)
        for width in (1, 2):
            for columns in combinations(available, width):
                domains = [range(1, min(remaining[j], supplies[i]) + 1) for j in columns]
                for allocated in product(*domains):
                    total = sum(allocated)
                    if total > supplies[i]:
                        continue
                    next_remaining, next_degrees = list(remaining), list(degrees)
                    for j, count in zip(columns, allocated):
                        next_remaining[j] -= count
                        next_degrees[j] += 1
                    best = max(best, total + choose(i + 1, tuple(next_remaining), tuple(next_degrees)))
        return best

    return choose(0, demands, (0,) * len(demands))


def main():
    started = perf_counter()
    primary = json.loads((DIRECTORY / "screen.json").read_text(encoding="utf-8"))
    phase = json.loads((DIRECTORY / "schedule.json").read_text(encoding="utf-8"))
    receipt = json.loads((DIRECTORY / "counts.json").read_text(encoding="utf-8"))
    quote = "".join(re.sub("[^A-Z]", "", piece.upper()) for piece in PIECES)
    eyes = physical_bodies()
    menu = [[name, start] for name, body in eyes.items() for start in (0, 9, 24)
            if start + len(quote) <= len(body)]
    assert menu == primary["menu"]
    assert menu == [[row["body"], row["start"]] for row in receipt["eye"]]
    largest_bitset = 0
    replay_retries = []

    def require(letters, glyphs, expected, placement=None):
        nonlocal largest_bitset
        try:
            retained, positions = packed_retained(letters, glyphs)
        except PackedProfileCap as cap:
            if placement is None:
                raise
            retained, positions = packed_retained(letters, glyphs, shared_bounds=True)
            replay_retries.append({"placement": placement, "original_positions": cap.positions,
                                   "retry_positions": positions})
        largest_bitset = max(largest_bitset, positions)
        assert retained == expected

    for row, phase_row in zip(receipt["eye"], phase["eye"]):
        name, start = row["body"], row["start"]
        require(quote, eyes[name][start:start + len(quote)], row["retained"], [name, start])
        assert row["omitted_from_each"] == len(quote) - row["retained"]
        assert row["gain_over_fixed_pairing"] == row["retained"] - phase_row["full"]["retained"]

    for label, body in (("alternating", primary["plant_bodies"]["E3"]),
                        ("slip", phase["slip_plant_target_body"])):
        glyphs = body[9:9 + len(quote)]
        assert len(glyphs) == len(quote)
        types = set(zip(quote, glyphs))
        assert all(max(Counter(side).values()) <= 2 for side in zip(*types))
        assert receipt["controls"][label] == {
            "retained": len(quote), "omitted_from_each": 0, "full_pair_types": len(types),
        }
    cases = [("AAAAAAAA", list(range(8))), ("ABCDEFGH", [0] * 8), ("AAAABBBB", [0, 1, 2, 3] * 2)]
    letters, glyphs = cases[-1]
    assert len({glyph for letter, glyph in zip(letters, glyphs) if letter == "A"}) == 4
    assert receipt["tiny_seed"] == 78006 and len(receipt["tiny_retained"]) == 259
    rng = random.Random(78006)
    for _ in range(256):
        length = rng.randint(2, 8)
        letters, glyphs = ([rng.randrange(4) for _ in range(length)] for _ in range(2))
        cases.append((letters, glyphs))
    for (letters, glyphs), retained in zip(cases, receipt["tiny_retained"]):
        require(letters, glyphs, retained)
        assert packed_retained(letters, glyphs, shared_bounds=True)[0] == retained
        assert allocate_tiny(letters, glyphs) == retained
    assert receipt["tiny_retained"][:3] == [2, 2, 8]

    result = {
        "eye_windows": len(menu), "large_controls": 2, "tiny_direct_and_packed_checks": len(cases),
        "packed_retries": replay_retries,
        "largest_bitset_positions": largest_bitset, "runtime_seconds": perf_counter() - started,
    }
    (DIRECTORY / "counts_replay.json").write_text(json.dumps(result, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
