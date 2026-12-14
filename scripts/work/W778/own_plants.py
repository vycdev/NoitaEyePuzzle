"""Fresh own-history plants and full cross-reader rejection controls."""
import time
from itertools import product

import numpy as np
from common import (X, W, L, HIST, LANG, rng, equal, count, loops, grid, score, output,
                    SPEC, DK, E, READ, LEN, TMP, reader, ref_trace)
from calibrate import draw


def physically_encode(name, y):
    dn, fr, st = SPEC[name]
    if dn is None:
        return [[a[:st] + row[st:n].tolist() for a, row, n in zip(E, v, LEN)] for v in y]
    B = DK[dn]
    enc = W.enc_sd if fr.startswith('c') else W.enc_machine
    arg = st if fr.startswith('c') else fr
    return [[enc(B, row[st:n].tolist(), arg, a[:st]) for a, row, n in zip(E, v, LEN)] for v in y]


def plants():
    t0 = time.perf_counter()
    results = np.zeros((4, 2, 13, 500, 13, 2), np.int16)
    floors = np.zeros((4, 2, 2, 500, 2), np.int16)
    checks = physical = 0
    for hi, li, fi in product(range(4), range(2), range(2)):
        h, lang, st = HIST[hi], LANG[li], 1+2*fi
        A = len(L.ALPHA[lang])
        for nr in ([82, 83] if st == 3 else [82]):
            g = rng('own', h, lang, st, nr, 'tables')
            names = [name for name, (dn, fr, s) in SPEC.items() if s == st and (dn is None) == (nr == 83)]
            # The same letters and bits are used for both alphabet sizes at c3.
            for b, (x, H, bits, eq, f) in enumerate(draw(h, lang, st, 'own', 500)):
                sl = slice(b*100, (b+1)*100)
                if nr == 82:
                    floors[hi, li, fi, sl] = f
                else:
                    assert np.array_equal(floors[hi, li, fi, sl], f)
                y = np.array([X.random_tables_y(g, xx, hh, st, A, nr) for xx, hh in zip(x, H)], np.int16)
                ey = equal(y)
                assert (ey | ~eq).all()
                ky = count(ey)
                assert (ky >= f).all()
                for yy, k in zip(y, ky):
                    assert loops(yy) == k.tolist()
                for name in names:
                    packs = physically_encode(name, y)
                    v = grid(packs)
                    for pack in packs:
                        assert all(L.first_diff(pack[i], pack[j]) == X.FD[i][j]
                                   for j in range(9) for i in range(j))
                    if nr == 82:
                        read, good = reader(v, SPEC[name])
                        assert good.all() and np.array_equal(read, y)
                        physical += len(y)
                        for i in range(2):
                            assert np.array_equal(ref_trace(packs[i], SPEC[name]), y[i])
                            checks += 1
                    s = score(v)
                    j = READ.index(name)
                    assert np.array_equal(s[:, j], ky)
                    results[hi, li, j, sl] = s
        print(h, lang, st, round(time.perf_counter()-t0, 3), flush=True)
    np.savez_compressed(TMP / 'own.npz', counts=results, forced=floors)
    output('plant_checks', dict(seconds=time.perf_counter()-t0, physical=physical,
                                extraW721=checks, rejected=X.letters.rejected))


if __name__ == '__main__':
    plants()
