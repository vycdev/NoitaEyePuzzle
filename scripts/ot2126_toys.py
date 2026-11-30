"""Exhaust physical toy puzzles without the range formula or opening closure."""
from collections import Counter
from itertools import permutations
from math import comb, factorial
from random import Random

from jc1962_toys import moves
from ot2126_model import ANY, LETTER, SPACE, Sheet, check_partial, opening
from sf2097_oracle import LAYOUTS, SEED
from sb2005_oracle import toy


def physical_completions(sheet, glyphs, check):
    """Factor out deck rotation and letter naming, retaining every key's outcome."""
    n, count = sheet.n, sheet.readers
    outcomes = set()
    tested = legal = 0
    for width in range(sheet.width[0], sheet.width[1] + 1):
        for move in moves(n, width):
            check()
            for reset in permutations(range(n)):
                tested += 1
                state, used = {}, set()
                for path, line in zip(sheet.paths, glyphs, strict=True):
                    deck = reset
                    for cell, glyph in zip(path, line, strict=True):
                        position = deck.index(glyph)
                        if position:
                            used.add(position)
                            if len(used) >= count:
                                break
                        state[cell] = position
                        deck = deck[1:] + deck[:1]
                        if position == 0:
                            deck = tuple(deck[p] for p in move)
                    else:
                        continue
                    break
                else:
                    key_multiplicity = comb(n - 1 - len(used), count - 1 - len(used))
                    legal += n * factorial(count - 1) * key_multiplicity
                    outcomes.add(tuple(state[i] for i in range(len(sheet.cells))))
    return outcomes, tested, legal


def matches(candidate, query):
    names = {}
    for cell, token in query.items():
        observed = candidate[cell]
        if token == ANY:
            continue
        if (token == SPACE) != (observed == 0):
            return False
        if token >= 0 and names.setdefault(token, observed) != observed:
            return False
    return len(names) == len(set(names.values()))


def row_probes(sheet, answer, archival, seed):
    rng = Random(seed)
    full = opening(sheet, answer, sheet.full)
    partial = opening(sheet, answer, min(4, sheet.full))
    typed = {i: SPACE if a == SPACE else LETTER for i, a in partial.items()}
    flipped = dict(typed)
    first = min(flipped)
    flipped[first] = LETTER if flipped[first] == SPACE else SPACE
    probes = {"empty": {}, "archived": archival, "full": full, "typed": typed,
              "flipped": flipped, "known_after_hole": full.copy()}
    probes["known_after_hole"][first] = ANY
    probes["distant_anchor"] = {i: a for i, a in full.items() if i % 3 == 2}
    for index in range(8):
        values = (ANY, LETTER, SPACE, *range(sheet.readers - 1))
        probes[f"mixed_{index}"] = {i: rng.choice(values) if index % 2 else
                                   rng.choice([ANY, a, LETTER if a != SPACE else SPACE])
                                   for i, a in full.items() if rng.random() < .65}
    return probes


def audit(check):
    extra = ((4, 3, 2, 2), (4, 3, 3, 3), (5, 3, 3, 2), (5, 4, 2, 2))
    rows = []
    for index, layout in enumerate((*LAYOUTS, *LAYOUTS, *extra)):
        check()
        seed = SEED + index
        case, witness = toy(seed, layout)
        n, readers, _, depth = layout
        glyphs = case["ciphertext"]
        sheet = Sheet(glyphs, n, readers, (2, n - 1))
        archived = opening(sheet, case["prefixes"], depth)
        outcomes, tested, legal = physical_completions(sheet, glyphs, check)
        tally = Counter()
        details = []
        for label, probe in row_probes(sheet, witness["plaintext"], archived, seed).items():
            count = sum(matches(candidate, probe) for candidate in outcomes)
            status, reason = check_partial(sheet, probe, check=check)
            expected = "CONSISTENT" if count else "REFUTED"
            details.append(dict(id=label, expected=expected, actual=status,
                                matching_site_paths=count, reason=reason))
            assert status == expected, (index, layout, label, probe, status, reason, count)
            tally[status] += 1
        rows.append(dict(seed=seed, layout=layout, physical_site_paths=len(outcomes),
                         rotation_reduced_reset_move_pairs=tested, legal_keys_before_symmetry=legal,
                         decisions=dict(tally), probes=details))
    return rows
