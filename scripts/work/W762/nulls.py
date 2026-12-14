"""Control (c): structure-matched random packets (uniform ranks, eye panel lengths, shared openings copied)."""
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from random import Random

import w762lib as W

LEN = {'F3': [98, 102, 117, 101, 136, 123, 118, 119, 113]}
LEN['F2'] = [x - 2 for x in LEN['F3']]


def packet(rng, frame):
    skip = 2 if frame == 'F2' else 0
    y = []
    for i, n in enumerate(LEN[frame]):
        z = [rng.randrange(82) for _ in range(n)]
        best, src = 0, None
        for j in range(i):
            k = W.frames.opening(i, j) - skip
            if k > best:
                best, src = k, j
        if src is not None:
            z[:best] = y[src][:best]
            while z[best] == y[src][best]:
                z[best] = rng.randrange(82)
        y.append(z)
    return y


def one(args):
    ci, stopname, stop, fn, arm, seed = args
    deck, frame, j = W.CELLS[ci]
    rng = Random(seed)
    y = packet(rng, frame)
    ev = W.events(y, j)
    order = W.order_of(ev)
    d = W.stream(stop, fn, max(map(len, y)))
    r = W.run_arm(ev, d, order, arm, f'certs/null_{seed}.txt', cap=5_000_000, secs=600)
    r.update(cell=f'{deck}_{frame}_j{j}', stop=stopname, fn=fn, seed=seed)
    return r


if __name__ == '__main__':
    os.makedirs('certs', exist_ok=True)
    jobs, seed = [], 762500
    reps = int(sys.argv[1]) if len(sys.argv) > 1 else 2
    for ci, (deck, frame, j) in enumerate(W.CELLS):
        for stopname, stop in W.STOPS[deck]:
            for fn in W.FNS:
                for arm in (W.ARMS[0], W.ARMS[-1]):
                    for _ in range(reps):
                        jobs.append((ci, stopname, stop, fn, arm, seed))
                        seed += 1
    with ProcessPoolExecutor(2) as ex:
        res = list(ex.map(one, jobs))
    from collections import Counter
    c = Counter((r['arm'], r['status']) for r in res)
    print(json.dumps({f'{a}:{b}': v for (a, b), v in sorted(c.items())}))
    print('max nodes', max(r['nodes'] for r in res), 'max depth', max(r['maxdepth'] for r in res))
    json.dump(res, open('nulls_out.json', 'w'), indent=0)
