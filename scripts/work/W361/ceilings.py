"""Certify arbitrary-skip transfer limits and a parser-independent source ceiling."""

import argparse
from itertools import product
import re
import time

from scripts.work.W361.replay import arrange, independent_source, load_inputs, plain
from scripts.work.W361.screen import FROZEN, RESULTS, build_menus, load_experiment, write


VOWELS = frozenset("AEIOUYÄÖ")


def lcs_cells(left, right):
    """Return one maximum common subsequence as paired zero-based offsets."""
    m, n = len(left), len(right)
    dp = [[0] * (n + 1) for _ in range(m + 1)]
    for i in range(m - 1, -1, -1):
        for j in range(n - 1, -1, -1):
            if left[i] == right[j]:
                dp[i][j] = 1 + dp[i + 1][j + 1]
            else:
                dp[i][j] = max(dp[i + 1][j], dp[i][j + 1])
    i = j = 0
    witness = []
    while i < m and j < n:
        if left[i] == right[j]:
            witness.append((i, j))
            i += 1
            j += 1
        elif dp[i + 1][j] >= dp[i][j + 1]:
            i += 1
        else:
            j += 1
    assert len(witness) == dp[0][0]
    return witness


def bit_lcs(left, right):
    positions = {}
    for j, char in enumerate(right):
        positions[char] = positions.get(char, 0) | 1 << j
    row_increases = 0
    for symbol in left:
        occupied = row_increases | positions.get(symbol, 0)
        next_slots = (row_increases << 1) | 1
        row_increases = occupied & ~(occupied - next_slots)
    return bin(row_increases).count("1")


def anchored(left, right):
    if not left or not right or left[0] != right[0]:
        return []
    return [(0, 0)] + [(i + 1, j + 1) for i, j in lcs_cells(left[1:], right[1:])]


def anchored_bit(left, right):
    if not left or not right or left[0] != right[0]:
        return 0
    return 1 + bit_lcs(left[1:], right[1:])


def verify_subsequence():
    cases = [word for length in range(7) for word in product((0, 1), repeat=length)]
    brute = {}
    for word in cases:
        brute[word] = {
            tuple(word[i] for i in range(len(word)) if mask & (1 << i))
            for mask in range(1, 1 << len(word), 2)
        }
    for left, right in product(cases, cases):
        expected = max(map(len, brute[left] & brute[right]), default=0)
        assert len(anchored(left, right)) == anchored_bit(left, right) == expected
    assert anchored((9, 2, 4, 8), (9, 4, 11, 8)) == [(0, 0), (2, 1), (3, 3)]
    assert not anchored((9, 2, 4, 8), (11, 9, 2, 4, 8))
    return len(cases) ** 2


def row_capacity(pair, main_bodies, replay_cells):
    a, b = pair
    trace = []
    for line in (0, 1):
        intervals = [(site.first, site.second) if line == 0 else
                     (site.second, len(main_bodies[site.panel])) for site in pair]
        left, right = [main_bodies[site.panel][start:end]
                       for site, (start, end) in zip(pair, intervals)]
        witness = anchored(left, right)
        rebuilt = [
            tuple(int("".join(map(str, cell["digits"])), 5) for cell in replay_cells[site.panel][start:end])
            for site, (start, end) in zip(pair, intervals)
        ]
        assert list((left, right)) == rebuilt
        assert len(witness) == anchored_bit(*rebuilt)
        assert not witness or witness[0] == (0, 0)
        assert all(i < k and j < ell for (i, j), (k, ell) in zip(witness, witness[1:]))
        assert all(left[i] == right[j] for i, j in witness)
        trace.append({
            "starts": [interval[0] for interval in intervals],
            "capacity": len(witness),
            "witness": [[intervals[0][0] + i, intervals[1][0] + j, left[i]] for i, j in witness],
        })
    return {"pair": (a.key(), b.key()), "lines": trace}


def allow_split(parts, onset):
    return not onset or all(a[-1] in VOWELS or b[0] not in VOWELS for a, b in zip(parts, parts[1:]))


def masked_syllables(word, onset):
    eligible = set()
    for mask in range(1 << (len(word) - 1)):
        breaks = [0] + [i for i in range(1, len(word)) if mask & 1 << (i - 1)] + [len(word)]
        parts = tuple(word[a:b] for a, b in zip(breaks, breaks[1:]))
        if not allow_split(parts, onset):
            continue
        if all(len(re.findall("[AEIOUYÄÖ]+", part)) == 1 for part in parts):
            eligible.add(parts)
    return eligible


def prefixed_syllables(word, onset):
    if not word:
        return {()}
    outcomes = set()
    for i in range(1, len(word) + 1):
        left, rest = word[:i], word[i:]
        if onset and rest and left[-1] not in VOWELS and rest[0] in VOWELS:
            continue
        vowels = [j for j, token in enumerate(left) if token in VOWELS]
        if not vowels or vowels[-1] - vowels[0] + 1 != len(vowels):
            continue
        outcomes.update((left,) + right for right in prefixed_syllables(rest, onset))
    return outcomes


def count_sources(words):
    potential = {}
    for onset in (False, True):
        choices = []
        token_options = {}
        for line in words:
            menus = [masked_syllables(word, onset) for word in line]
            for word, proposals in zip(line, menus):
                assert proposals == prefixed_syllables(word, onset)
                token_options[word] = [list(tokens) for tokens in sorted(proposals)]
            choices.append(sorted({sum(rows, ()) for rows in product(*menus)}))
        counts = {}
        for moderate in (False, True):
            first, second = [tuple(x for x in line if not moderate or 8 <= len(x) <= 10) for line in choices]
            pairs = []
            support = set()
            best_A, best_B = (), ()
            best = -1
            for a, b in product(first, second):
                trained = set(a)
                known = [token for token in b if token in trained]
                support.update(known)
                pairs.append(len(known))
                if len(known) > best:
                    best, best_A, best_B = len(known), a, b
            counts["eight_to_ten" if moderate else "any_length"] = {
                "line_tokenizations": [len(first), len(second)], "pairs": len(pairs),
                "pairs_reaching_two": sum(val >= 2 for val in pairs), "maximum_forecasts": best,
                "all_shared_token_types": sorted(support),
                "first_maximizer": [best_A, best_B],
            }
        potential["require_onset" if onset else "one_nucleus"] = {
            "parts_by_word": token_options, "counts": counts,
        }
    return potential


def run():
    started = time.perf_counter()
    small_checks = verify_subsequence()
    _, bounds, atlas, bodies, sizes = load_experiment()
    other, intervals, passages, points, _ = load_inputs()
    assert bodies == other
    assert plain(atlas) == plain(passages)
    main = build_menus((1, 1), sizes, bounds, atlas)
    independent = arrange((1, 1), sizes, intervals, passages)
    rows = []
    for pair, origins in sorted(main["row"].pairs.items()):
        record = row_capacity(pair, bodies, points)
        assert origins == independent["row"][1][record["pair"]]
        rows.append(record)
    caps = [tuple(line["capacity"] for line in record["lines"]) for record in rows]
    atlas_checks = []
    for identifier, (a, b) in atlas:
        source = points[a[0]][a[1]]
        target = points[b[0]][b[1]]
        core = [bodies[a[0]][a[1]], bodies[b[0]][b[1]]]
        assert core == [int("".join(map(str, point["digits"])), 5) for point in (source, target)]
        atlas_checks.append({"entry": identifier, "first_cells": [a[:2], b[:2]], "first_glyphs": core,
                             "first_anchor_equal": core[0] == core[1]})
    _, words = independent_source()
    assert words == FROZEN
    return {
        "exhaustive_binary_checks": small_checks,
        "row_pair_ceiling": {
            "tested": len(rows),
            "cap_first": max(a for a, _ in caps), "cap_second": max(b for _, b in caps),
            "cap_both": max(min(a, b) for a, b in caps),
            "pairs_satisfying_8_8": sum(a >= 8 and b >= 8 for a, b in caps),
            "pairs_with_first_equal": sum(a >= 1 for a, _ in caps),
            "pairs_with_second_equal": sum(b >= 1 for _, b in caps),
            "pairs_with_both_equal": sum(a >= 1 and b >= 1 for a, b in caps),
            "rows": rows,
        },
        "all_atlas_anchors": atlas_checks,
        "syllable_source_ceiling": count_sources(words),
        "elapsed_seconds": time.perf_counter() - started,
    }


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force", action="store_true", help="regenerate this item's own receipt")
    args = parser.parse_args()
    result = run()
    write(RESULTS / "ceilings.json", result, args.force)
    print({name: value for name, value in result["row_pair_ceiling"].items() if name != "rows"})
    for method, result_set in result["syllable_source_ceiling"].items():
        print(method, result_set["counts"])
