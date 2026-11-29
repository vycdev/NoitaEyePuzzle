"""Exhaustively check five-card decks and verify the full native round trip."""

import ctypes as ct
from itertools import combinations, permutations

from dr2012_model import CELLS, LENGTHS, make_key, replay, trace
from tq2094_data import Native, flat_pairs, linked_sites


def brute(glyphs, deck, move, separator, edges, readers):
    n = len(deck)
    paths, grammar = [], 0
    for body in glyphs:
        state = list(deck)
        path, age = [], -1
        for g in body:
            slot = state.index(g)
            path.append(slot)
            if slot == separator:
                grammar += age == 0
                age = 0
            else:
                grammar += age >= 20
                age = max(0, age) + 1
            state = state[1:] + state[:1]
            if slot == separator:
                state = [state[r] for r in move]
        paths.append(path)
    forbidden = move.index((separator - 1) % n)
    banks = [set((separator, *choice)) for choice in combinations(
        (p for p in range(n) if p not in (separator, forbidden)), readers - 1)
             if all((p + 1) % n not in (separator, *choice) for p in (separator, *choice))]
    base = min(sum(p not in bank for body in paths for p in body) for bank in banks) + grammar
    ties = sum(paths[i][s] != paths[j][t] for i, s, j, t in edges)
    return base, ties


def toys(library):
    glyphs = [[0, 1, 4, 1, 3, 2, 0, 2], [3, 2, 0, 4, 3, 0, 1, 0]]
    edges = [(0, 1, 0, 6), (0, 0, 1, 7), (0, 2, 1, 1), (0, 4, 1, 4), (1, 5, 1, 7)]
    labels = list(permutations(range(5)))
    swaps = list(combinations(range(5), 2))
    exact = alternative = 0
    violations = set()
    for move in ([0, 2, 1, 3, 4], [1, 2, 0, 3, 4]):
        expected = {deck: brute(glyphs, deck, move, 4, edges, 2) for deck in labels}
        for weight in (0, 1, 4):
            with Native(library, glyphs, move, 4, flat_pairs(glyphs, edges), weight, readers=2) as native:
                for deck, (score, ties) in expected.items():
                    assert native.score(deck) == native.score(deck, 1) == score + weight * ties
                    assert native.score(deck, 2) == score + weight * ties
                    violations.add(ties)
                    exact += 1
                    for a, b in swaps:
                        trial = list(deck)
                        trial[a], trial[b] = trial[b], trial[a]
                        s, v = expected[tuple(trial)]
                        assert native.score(trial, 2) == s + weight * v
                        alternative += 1
    assert len(violations) >= 3
    return dict(decks_per_move=120, moves=2, weights=[0, 1, 4], static=exact,
                incremental=alternative, distinct_tie_counts=sorted(violations))


def roundtrip(sheet, run, library, em, ties, paths):
    from md2062_model import Native as Exact
    from tq2094_data import dimensions
    glyphs, deck, move, space = dimensions(sheet)
    sites, plain = sheet["known_key"]["readers"], sheet["plaintext"]
    key = make_key(deck, 1, sites, move)
    assert trace(key, glyphs) == plain and replay(key, plain, glyphs) == LENGTHS
    with Exact(em, glyphs, len(deck), space) as verifier:
        assert verifier.score(deck, move) == 0
    with Native(library, glyphs, move, space, flat_pairs(glyphs, ties)) as verifier:
        assert verifier.score(deck) == linked_sites(paths, ties)
    rows = [[-1, 1, 2094, 20, 0], deck, *([len(b), *b] for b in glyphs), sites, move]
    result = run("roundtrip", "br2061-v1", rows)
    first, tokens = result["path"].read_text().splitlines()
    assert first.split()[:2] == ["decode", str(CELLS)]
    assert list(map(int, tokens.split())) == [x for body in plain for x in body]
    return dict(correct=CELLS, replayed_bodies=len(LENGTHS), S=0, output=result["output"],
                cpu_s=result["cpu_s"])
