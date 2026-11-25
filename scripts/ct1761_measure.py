"""Trim observed copy maps and count fully observed commutation squares."""
import itertools
from pathlib import Path

from cr1413_common import definitions
from cz1759_model import arrows

ROOT = Path(__file__).resolve().parents[1]
SQUARE_1252 = dict(itertools=itertools)
definitions(ROOT / 'scripts/cb1252_common.py', {'compose', 'squares'}, SQUARE_1252)
SQUARE_1164 = dict(itertools=itertools)
definitions(ROOT / 'scripts/tp1057_commute.py', {'count'}, SQUARE_1164)


def trim(windows, left, right):
    return [(i, s + left, j, t + left, width - left - right)
            for i, s, j, t, width in windows if width > left + right]


def direct_maps(cipher, windows):
    maps = []
    for index, window in enumerate(windows):
        observed = arrows(cipher, window)
        assert len(observed) == len(dict(observed)) == len({y for _, y in observed})
        maps.append(dict(id=index, arrows=observed))
    return maps


def square_measure(cipher, windows):
    maps = direct_maps(cipher, windows)
    result = SQUARE_1252['squares'](maps)
    check = SQUARE_1164['count'](maps)
    assert (result['failed'], result['defined']) == (check['failures'], check['comparisons'])
    assert [(w['maps'], w['x'], w['fg'], w['gf']) for w in result['failures']] == [
        ([w['i'], w['j']], w['x'], w['f_g_x'], w['g_f_x']) for w in check['witnesses']]
    return result


def coordinates(cipher, windows, index, x, y):
    i, s, j, t, width = windows[index]
    return [((i, s + k), (j, t + k)) for k in range(width)
            if (cipher[i][s + k], cipher[j][t + k]) == (x, y)]


def certificate(cipher, maximal, trimmed):
    """Follow fact 34's four directed arrows and the original positions separately."""
    originals = [
        (0, 2, 12, [(33, 15, 57), (19, 65, 73)]),
        (1, 2, -25, [(15, 77, 85), (33, 19, 65)]),
    ]
    records = []
    for i, j, delta, wanted in originals:
        arms = {}
        for label, windows in (('maximal', maximal), ('trimmed', trimmed)):
            entries = []
            for index, (a, s, b, t, width) in enumerate(windows):
                if (a, b, t - s) != (i, j, delta):
                    continue
                hits = [dict(arrow=(x, y), original_coordinate_retained=s <= offset < s + width,
                             observed_coordinates=coordinates(cipher, windows, index, x, y))
                        for x, y, offset in wanted]
                entries.append(dict(window_id=index, window=windows[index], arrows=hits,
                                    supports_both_arrows=all(h['observed_coordinates'] for h in hits)))
            arms[label] = entries
        records.append(arms)
    return dict(maps=records, survives=all(any(w['supports_both_arrows'] for w in r['trimmed'])
                                          for r in records))


def toy_controls():
    """Observe two literal two-letter copies in a known five-card deck."""
    n = 5
    identity = list(range(n))
    f = [(x + 1) % n for x in range(n)]
    text = [[0, 2], [3, 0, 2], [0, 1], [4, 0, 1]]
    windows = [(0, 0, 1, 1, 2), (2, 0, 3, 1, 2)]
    assert all(text[i][s:s + w] == text[j][t:t + w] for i, s, j, t, w in windows)
    controls = []
    for kind, g in (('commuting', [(x + 2) % n for x in range(n)]),
                    ('noncommuting', [2, 4, 0, 1, 3])):
        moves = [identity, identity, identity, f, g]
        assert all(sorted(row) == identity for row in moves)
        cipher = []
        for body in text:
            deck = identity[:]
            observed = []
            for letter in body:
                observed.append(deck[letter])
                deck = [deck[src] for src in moves[letter]]
            cipher.append(observed)
        squares = square_measure(cipher, windows)
        assert squares['defined'] == 1
        if kind == 'commuting':
            assert squares['failed'] == 0
        else:
            assert squares['failures'] == [dict(maps=[0, 1], x=0, fg=3, gf=4, failed=True,
                                               arrows=[[0, 0, 1], [1, 1, 4], [1, 0, 2], [0, 2, 3]])]
        controls.append(dict(kind=kind, moves=moves, ciphertext=cipher, **squares))
    return dict(text=text, windows=windows, cases=controls)
