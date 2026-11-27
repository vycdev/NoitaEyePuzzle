"""Count exact, contiguous post-fork rejoins on the Noita practice decks."""

from itertools import combinations
from math import factorial
from random import Random

from ce1888_score import charts_for
from el1774_model import proposal, universal_no_double
from es1884_rebuild import WINDOW_FIELDS
from fm1577_common import decrypt, encrypt, legal
from fs1883_geometry import forks
from nj1775_model import bank

BAND = 24
CUTOFF = 4
EYE_DRAWS = 1999
FAMILIES = ("shared-W4", "L1249", "W4", "free")


def chart_mask(rows, windows, released):
    charts = charts_for(rows, windows, released)
    if charts is None:
        raise ValueError("Trimmed chart lacks a partial bijection")
    excluded = set(released)
    for w, chart in zip(windows, charts, strict=True):
        i, s, j, t, n = (w[k] for k in WINDOW_FIELDS)
        if s != t or any(a != b for a, b in chart.items()):
            excluded.update((i, p) for p in range(s, s + n))
            excluded.update((j, p) for p in range(t, t + n))
    return excluded


def score(rows, pairs, windows=(), released=frozenset()):
    excluded = chart_mask(rows, windows, released)
    width = eligible = 0
    for i, j, fork in pairs:
        seen = set()
        end = min(len(rows[i]), len(rows[j]), fork + BAND + 1)
        for p in range(fork + 1, end):
            if (i, p) in excluded or (j, p) in excluded:
                seen.clear()
                continue
            eligible += 1
            a, b = rows[i][p], rows[j][p]
            if a == b:
                seen.add(a)
                width = max(width, len(seen))
            else:
                seen.clear()
    return width, eligible


def relabel(rows, pairs, generator, n=83):
    """Preserve every prefix and each row's internal equality partition."""
    cuts = [0] * len(rows)
    for i, j, depth in pairs:
        cuts[i] = max(cuts[i], depth + 1)
        cuts[j] = max(cuts[j], depth + 1)
    output = []
    moved = []
    for row, cut in zip(rows, cuts, strict=True):
        movable = sorted(set(range(n)) - set(row[:cut]))
        images = generator.sample(movable, len(movable))
        rename = dict(zip(movable, images, strict=True))
        output.append([rename.get(g, g) for g in row])
        moved.append(sum(a != b for a, b in rename.items()))
    if forks(output) != pairs:
        raise AssertionError("Row relabeling changed the opening tree")
    return output, moved


def shared_key(label, alphabet_size):
    """Use four shared W4 pull rows, all legal for their assigned letters."""
    generator = Random(label)
    n = 83
    reset = generator.sample(range(n), n)
    readers = bank("no-adjacent", generator.getrandbits(64), k=alphabet_size)
    identity = list(range(n))
    for attempt in range(1, 257):
        assignment = [0, *generator.choices(range(4), k=alphabet_size - 1)]
        if len(set(assignment)) != 4:
            continue
        palette = [identity, *(proposal("W4", 1, generator) for _ in range(3))]
        if len({tuple(row) for row in palette}) != 4:
            continue
        moves = [palette[k] for k in assignment]
        if all(universal_no_double(row, a, readers) for a, row in enumerate(moves)):
            return (reset, moves, readers), assignment, attempt
    raise RuntimeError("Four-row key proposal exhausted")


def checked_encode(plain, key, family):
    reset, moves, readers = key
    law = "W4" if family == "shared-W4" else family
    assert sorted(reset) == list(range(len(reset)))
    assert len(set(readers)) == len(readers) == len(moves)
    assert all(legal(row, a, readers, law, len(reset))
               and universal_no_double(row, a, readers) for a, row in enumerate(moves))
    assert len({tuple(r) for r in moves}) == (4 if family == "shared-W4" else len(readers))
    rows = encrypt(plain, *key)
    assert decrypt(rows, *key) == plain
    assert encrypt(decrypt(rows, *key), *key) == rows
    assert all(a != b for row in rows for a, b in zip(row, row[1:]))
    return rows


def brute_score(rows, pairs, windows, released):
    """Independent interval enumeration and equality-partition chart check."""
    covered = set(released)
    for w in windows:
        i, s, j, t, n = (w[k] for k in WINDOW_FIELDS)
        pairs_in_chart = [(rows[i][s + p], rows[j][t + p]) for p in range(n)
                          if (i, s + p) not in released and (j, t + p) not in released]
        if not pairs_in_chart or any((a == c) != (b == d)
                                     for (a, b), (c, d) in combinations(pairs_in_chart, 2)):
            raise ValueError("Inconsistent oracle chart")
        if s != t or any(a != b for a, b in pairs_in_chart):
            covered.update((r, start + p) for r, start in ((i, s), (j, t)) for p in range(n))
    width = eligible = 0
    for i, j, fork in pairs:
        reach = range(fork + 1, min(fork + BAND + 1, len(rows[i]), len(rows[j])))
        eligible += sum((i, p) not in covered and (j, p) not in covered for p in reach)
        for a, b in combinations(reach, 2):
            indices = range(a, b + 1)
            if all((i, p) not in covered and (j, p) not in covered
                   and rows[i][p] == rows[j][p] for p in indices):
                width = max(width, len({rows[i][p] for p in indices}))
        if any((i, p) not in covered and (j, p) not in covered and rows[i][p] == rows[j][p]
               for p in reach):
            width = max(width, 1)
    return width, eligible


def toy_checks():
    """Exhaust every candidate second row on 4–8 cards and check both forks."""
    from itertools import permutations, product

    counts = {}
    for n in range(4, 9):
        reset = list(range(n))
        ns = 0
        for row in permutations(reset):
            moves = [reset, reset, row]
            assert len(set(row)) == n
            # Three reader sites suffice here. This finite proof does not require a no-double bank.
            for r in (1, 2):
                left, right = encrypt([[0, 0, 0, 0, 0], [r, 0, 0, 0, 0]], reset, moves, [0, 1, 2])
                assert left[0] != right[0]
                if r == 1:
                    assert left[1:] == right[1:]
                result = score((left, right), [(0, 1, 0)])
                assert result == brute_score((left, right), [(0, 1, 0)], (), set())
                ns += 1
        assert ns == 2 * factorial(n)
        counts[n] = ns

    # Exhaust all four-clock suffix match patterns, with shifted/identity/released charts.
    chart_cases = 0
    for pattern in product((False, True), repeat=4):
        suffix = [g if keep else 4 for g, keep in zip((2, 3, 0, 2), pattern, strict=True)]
        rows = [[0, 1, 2, 3, 0, 2], [1, 5, *suffix]]
        for w in (dict(i=0, s=2, j=1, t=2, n=2), dict(i=0, s=1, j=1, t=2, n=2)):
            for released in (set(), {(1, 3)}):
                args = (rows, [(0, 1, 0)], [w], released)
                try:
                    want = brute_score(*args)
                except ValueError:
                    try:
                        score(*args)
                    except ValueError:
                        pass
                    else:
                        raise AssertionError("Missed chart conflict")
                else:
                    assert score(*args) == want
                chart_cases += 1
    return dict(exhaustive_pairs_by_cards=counts, chart_cases=chart_cases)
