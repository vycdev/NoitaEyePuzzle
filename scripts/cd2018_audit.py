"""Independently audit crib relations against full legal toy keys."""

from itertools import permutations
from random import Random

from cd2018_relations import fragments, opening_pattern, placements


def legal_move(pull, sites, n):
    moved = sum(p != source for p, source in enumerate(pull))
    return 2 <= moved <= 3 and all(pull[site] != n - 1 for site in sites)


def step(state, token, space, pull):
    rotated = state[1:] + state[:1]
    return [rotated[i] for i in pull] if token == space else rotated


def encode(deck, sites, pull, text, space):
    result = []
    for row in text:
        state, body = list(deck), []
        for token in row:
            body.append(state[sites[token]])
            state = step(state, token, space, pull)
        result.append(body)
    return result


def decode(deck, sites, pull, glyphs, space):
    result = []
    for row in glyphs:
        state, body = list(deck), []
        for g in row:
            occupants = [state[site] for site in sites]
            if g not in occupants:
                return None
            token = occupants.index(g)
            body.append(token)
            state = step(state, token, space, pull)
        result.append(body)
    return result


def audit():
    result = []
    for number in range(8):
        n = 5 + number // 4
        cells, space = 2 + number % 3, 1
        rng = Random(201800 + number)
        decks = list(permutations(range(n)))
        sites = (2 + number % 2, 0)
        text = [[0] * (1 + number % 3) + [space, 0, space], [space, 0, 0, space]]
        planted_pull = rng.choice([pull for pull in decks if legal_move(pull, sites, n)])
        glyphs = encode(rng.choice(decks), sites, planted_pull, text, space)
        pattern = opening_pattern(text, cells, space)
        parts, equations = fragments(glyphs, pattern, n, space)
        fixed, unique, _ = placements(parts, n, len(sites))
        tested, matches = 0, 0

        for ordinary in range(2, n - 1):
            sites = (ordinary, 0)
            moves = [pull for pull in decks if legal_move(pull, sites, n)]
            for deck in decks:
                for pull in moves:
                    tested += 1
                    decoded = decode(deck, sites, pull, glyphs, space)
                    if decoded is None or opening_pattern(decoded, cells, space) != pattern:
                        continue
                    matches += 1
                    assert encode(deck, sites, pull, decoded, space) == glyphs
                    assert all(deck[p] == g for p, g in fixed.items())
                    for part in parts:
                        origins = {((deck.index(name) if kind == 0 else sites[name]) - offset) % n
                                   for kind, name, offset in part}
                        assert len(origins) == 1
        assert matches
        result.append(dict(toy=number + 1, deck_size=n, cells=cells, tested_legal_keys=tested,
                           full_crib_compatible_keys=matches, equations=equations,
                           certified_fixed_slots=len(fixed), unique_fragments=len(unique)))
    return result


if __name__ == "__main__":
    from ft1578_runtime import ROOT, awake, read, utc, write

    out = ROOT / "results/cribdeck_2018_20261128"
    start = read(out / "START.json")
    rows = audit()
    record = dict(utc=utc(), awake_s=awake() - start["start_awake"], rows=rows,
                  tested=sum(row["tested_legal_keys"] for row in rows),
                  matches=sum(row["full_crib_compatible_keys"] for row in rows),
                  supersedes="STAGE0.json toy counts: that helper indexed the pull at the shifted space slot. "
                             "This audit excludes every pull whose image of a reader is the shifted space slot.",
                  solver_and_relations_unchanged=True)
    write(out / "TOY_AUDIT.json", record)
    print(f'{len(rows)} toys, {record["tested"]} legal keys, {record["matches"]} full matches')
