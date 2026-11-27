"""Independent exhaustive oracles for the indicator rule."""

from itertools import combinations, permutations, product

from fs1883_geometry import forks
from na1908_indicator import Key, costs, decode, encode, score


def literal_costs(rows):
    """Try each ordered pocket and follow its physical cards at every event."""
    seen = set()
    count_cell = []
    for row in rows:
        flags = []
        for tick in range(len(row)):
            prefix = tuple(row[:tick + 1])
            flags.append(prefix not in seen)
            seen.add(prefix)
        count_cell.append(flags)
    labels = sorted({g for row in rows for g in row})
    output = {}
    for a, b in combinations(labels, 2):
        errors = []
        for initial_pocket in ((a, b), (b, a)):
            clashes = 0
            for row, flags in zip(rows, count_cell, strict=True):
                front, back = initial_pocket
                previous_marker = False
                for glyph, count in zip(row, flags, strict=True):
                    if glyph in initial_pocket:
                        clashes += count and glyph != front
                        front, back = back, front
                        previous_marker = True
                    else:
                        if not previous_marker:
                            front, back = back, front
                        previous_marker = False
            errors.append(clashes)
        output[a, b] = tuple(errors)
    return output


def check_physical_key(key):
    """Check the emitted card misses every reader on the following step."""
    n = key.belt_size
    assert sorted(key.reset) == list(range(n + 2))
    assert len(set(key.swaps)) == len(key.readers) == len(set(key.readers))
    assert key.readers[key.indicator] == n
    for letter, read_site in enumerate(key.readers):
        for previous in (False, True):
            belt = [*range(1, n), 0]
            swap = key.swaps[letter]
            if swap is not None:
                neighbor = (swap + 1) % n
                belt[swap], belt[neighbor] = belt[neighbor], belt[swap]
            pocket = [n + 1, n] if letter == key.indicator or not previous else [n, n + 1]
            updated = belt + pocket
            assert read_site not in {updated[site] for site in key.readers}


def check_toys(check):
    results = {}
    for alphabet, lengths in ((3, (3, 4)), (3, (2, 2, 2)), (4, (3, 3))):
        tables = orientations = 0
        for rows in product(*(product(range(alphabet), repeat=length) for length in lengths)):
            if tables % 256 == 0:
                check()
            expected = literal_costs(rows)
            assert costs(rows, forks(rows)) == expected
            tables += 1
            orientations += 2 * len(expected)
        results[f"{alphabet}/{'.'.join(map(str, lengths))}"] = dict(
            packets=tables, ordered_pair_scores=orientations)

    # Exhaust all 5! reset names and distinct toy swaps at one reader per belt.
    source = list(product((0, 1), repeat=4))
    tested = rejected_no_double = 0
    for marker in (0, 1):
        for site, swaps in product(range(3), permutations((None, 0, 1, 2), 2)):
            readers = (3, site) if marker == 0 else (site, 3)
            try:
                check_physical_key(Key(tuple(range(5)), readers, marker, swaps))
            except AssertionError:
                rejected_no_double += 1
                continue
            check()
            for reset in permutations(range(5)):
                key = Key(reset, readers, marker, swaps)
                glyphs = encode(source, key)
                assert decode(glyphs, key) == [list(row) for row in source]
                assert all(x != y for row in glyphs for x, y in zip(row, row[1:]))
                a, b = sorted(reset[-2:])
                assert literal_costs(glyphs)[a, b][reset[-2] != a] == 0
                tested += len(source)
    return dict(toy_checker=results, physical_messages=tested,
                rejected_toy_swap_layouts=rejected_no_double)


def check_full_packet(rows, pairs, raw_windows, summary):
    expected = literal_costs(rows)
    assert costs(rows, pairs) == expected
    renamed = [[(2 * g + 11) % 83 for g in row] for row in rows]
    assert score(renamed, pairs, raw_windows) == summary
