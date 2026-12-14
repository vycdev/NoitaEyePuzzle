"""Fresh calibration. Store the complete small marginal histograms."""
import time
from itertools import product

import numpy as np
from common import X, L, HIST, LANG, rng, hist, equal, count, loops, simple_input, output


def draw(h, lang, st, role, n):
    A = len(L.ALPHA[lang])
    g, gb = (rng(role, h, lang, st, stream) for stream in ('letters', 'bits'))
    for i in range(0, n, 100):
        size = min(n-i, 100)
        x = np.array([X.letters(g, lang, st) for _ in range(size)], np.int16)
        bits = np.array([[gb.randrange(2) for _ in range(A)] for _ in range(size)], np.int16)
        H = hist(x, h, st, bits, A)
        eq = equal(x) & equal(H)
        f = count(eq)
        # Compare actual W772 history implementation using a replayed bit stream.
        if i == 0:
            check = rng(role, h, lang, st, 'bits')
            for j in range(10):
                arm = h if h == 'H1' else ('Hb', int(h[-1]))
                H0, b = X.hist_letters(x[j], st, arm, check, A)
                assert b is None or b == bits[j].tolist()
                assert np.array_equal(H0[x[j] >= 0], H[j][x[j] >= 0])
                assert X.count_eq2(x[j], H0) == f[j, 0]
        for j in range(size):
            assert loops(simple_input(x[j], bits[j], h, st)) == f[j].tolist()
        yield x, H, bits, eq, f


def calibrate():
    t0 = time.perf_counter()
    res = {}
    for h, lang, st in product(HIST, LANG, (1, 3)):
        vals = np.concatenate([f for *_, f in draw(h, lang, st, 'calibrate', 10000)])
        name = f'{h}/{lang}/{st}'
        res[name] = {label: np.bincount(v).tolist() for label, v in zip(('F', 'A'), vals.T)}
        print(name, res[name]['A'][:6], np.median(vals, axis=0), round(time.perf_counter()-t0, 2), flush=True)
    output('calibration', dict(bands=res, rejected=X.letters.rejected, seconds=time.perf_counter()-t0))


if __name__ == '__main__':
    calibrate()
