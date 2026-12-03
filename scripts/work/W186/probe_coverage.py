"""Certify a minimum universal width-six/seven probe count beyond the two-block law."""

from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, product
from pathlib import Path
from time import perf_counter

from replay import primitive
from primary import OUT, file_hash, utc, word, write


HALF = 17
LIFT = list(range(HALF)) * 2
FULL = (1 << HALF) - 1
TWO = (0, 1)
THREE = (0, 7, 14)


def window(start, width):
    return sum(1 << ((start + i) % HALF) for i in range(width))


def detected(key, starts):
    return any(word(key, a, 7) != word(key, a + HALF, 7) for a in starts)


def mask_census():
    assert primitive(LIFT) == HALF
    two = window(0, 7) | window(1, 7)
    three = window(0, 7) | window(7, 7) | window(14, 7)
    assert three == FULL
    counts = Counter()
    for defects in range(FULL + 1):
        key = LIFT[:HALF] + [i + HALF if defects & (1 << i) else i for i in range(HALF)]
        assert primitive(key) == (2 * HALF if defects else HALF)
        test = (detected(key, TWO), detected(key, THREE))
        assert test == (bool(defects & two), bool(defects & three))
        counts["".join(str(int(bit)) for bit in test)] += 1
    unseen = 2 ** (HALF - bin(two).count("1")) - 1
    assert counts == {"00": 1, "01": unseen, "11": FULL - unseen}
    return dict(counts)


def transposition(a, b):
    key = LIFT.copy()
    key[a + HALF], key[b + HALF] = key[b + HALF], key[a + HALF]
    return key


def histogram_census():
    nominal_histogram = Counter(LIFT)
    tested = {}
    for a, b in combinations(range(HALF), 2):
        key = transposition(a, b)
        assert Counter(key) == nominal_histogram and primitive(key) == 2 * HALF
        pattern = (detected(key, TWO), detected(key, THREE))
        assert pattern[1]
        tested[a, b] = key
    return tested, sum(not detected(key, TWO) for key in tested.values())


def probe_mask(a, b, width):
    return window(a, width) if (b - a) % (2 * HALF) == HALF else 0


def arbitrary_pair_census(transposed):
    groups = defaultdict(list)
    for width in (6, 7):
        for a, b in product(range(2 * HALF), repeat=2):
            mask = probe_mask(a, b, width)
            groups[mask].append((a, b, width, word(LIFT, a, width) == word(LIFT, b, width)))
    assert len(groups) == 35
    examples = []
    replayed = 0
    for x, y in combinations_with_replacement(sorted(groups), 2):
        allowed = [i for i in range(HALF) if not ((x | y) & (1 << i))]
        assert len(allowed) >= 3
        a, b = allowed[:2]
        key = transposed[a, b]
        for mask in {x, y}:
            for first, second, width, nominal in groups[mask]:
                assert (word(key, first, width) == word(key, second, width)) == nominal
                replayed += 1
        examples.append({"masks": [x, y], "swapped_second_half_residues": [a, b]})
    return {"physical_single_probes": sum(map(len, groups.values())), "coverage_masks": len(groups),
            "two_probe_mask_pairs": len(examples), "raw_probe_replays": replayed, "witnesses": examples}


def main():
    before, clock = utc(), perf_counter()
    masks = mask_census()
    keys, exceptions = histogram_census()
    exact = arbitrary_pair_census(keys)
    assert exceptions == 36
    report = {"start_utc": before, "end_utc": utc(), "seconds": perf_counter() - clock,
              "program_sha256": file_hash(Path(__file__)), "defect_census": masks,
              "transposed_controls": len(keys), "two_probe_transposed_misses": exceptions,
              "arbitrary_probe_pairs": exact}
    write(OUT / "probe_coverage.json", report)
    print("Mismatch-mask outcomes", masks, "transposed misses", exceptions, "/", len(keys))
    print({name: count for name, count in exact.items() if name != "witnesses"})
    print("seconds", report["seconds"])


if __name__ == "__main__":
    main()
