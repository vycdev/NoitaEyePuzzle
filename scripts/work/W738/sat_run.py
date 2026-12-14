"""W738 follow-up 1 driver: tiny, plants, eye.  Run: .venv python -X utf8 sat_run.py <mode> [secs]"""
import json
import sys
import time
from collections import Counter
from concurrent.futures import ProcessPoolExecutor
from random import Random

import satenc as S
import w738lib as L


def decide(ev, q, m, nt, secs, order0):
    out = {}
    FA, encA = S.encode_A(ev, q, m, nt, order0)
    t = time.process_time(); w = time.time()
    st, model, stats = S.run_solver('cadical195', FA.cl, secs)
    out['A'] = dict(status=st, vars=FA.pool.top, clauses=len(FA.cl), wall=round(time.time() - w, 2),
                    conflicts=stats.get('conflicts'))
    if st == 'SAT':
        P, T, H = S.decode_model(model, q, m, nt, encA, 'A')
        out['A']['verified'] = S.verify(ev, q, m, P, T, H)
    pool, cls, encB = S.encode_B(ev, q, m, nt)
    w = time.time()
    st, model, stats = S.run_solver('glucose4', cls, secs)
    out['B'] = dict(status=st, vars=pool.top, clauses=len(cls), wall=round(time.time() - w, 2),
                    conflicts=stats.get('conflicts'))
    if st == 'SAT':
        P, T, H = S.decode_model(model, q, m, nt, encB, 'B')
        out['B']['verified'] = S.verify(ev, q, m, P, T, H)
    return out


def order0_of(ev, m):
    cnt = Counter(e[2] for e in ev)
    return sorted(range(m), key=lambda r: (-cnt[r], r))[0]


def tiny_one(args):
    import tiny
    seed, m, q, lag, kind = args
    rng = Random(seed)
    npan = 2 + seed % 3
    length = 4 + seed % 5 if q == 2 else 4 + seed % 4
    if kind == 'planted':
        y = None
        while y is None:
            y = tiny.planted(rng, m, q, lag, npan, length)
    else:
        y = [[rng.randrange(m) for _ in range(length - rng.randrange(2))] for _ in range(npan)]
        if seed % 4 == 0:
            y[1] = y[0][:]
    ev = L.events(y, lag)
    nt = max(map(len, y)) - 2
    truth = L.brute(y, q, lag, m)
    tree = [L.solve(y, q, lag, audit=a, m=m, cap=10**6, secs=60) for a in (0, 1)]
    return dict(seed=seed, m=m, q=q, lag=lag, kind=kind, y=y, truth=truth, tree=tree,
                res=decide(ev, q, m, nt, 60, order0_of(ev, m)))


def plant_one(args):
    import plants
    cell, lang, seed, kind = args
    b, f, u, q, lag = cell
    y, sel, nchar = plants.make(cell, lang, seed, kind)
    ev = L.events(y, lag)
    nt = max(map(len, y)) - 2
    return dict(cell=L.cell_key(cell), lang=lang, seed=seed, kind=kind, chars=nchar,
                res=decide(ev, q, 82, nt, 300, order0_of(ev, 82)))


def eye_one(args):
    cell, secs = args
    b, f, u, q, lag = cell
    y = L.eye_packet(b, f, u)
    ev = L.events(y, lag)
    nt = max(map(len, y)) - 2
    return dict(cell=L.cell_key(cell), events=len(ev), res=decide(ev, q, 82, nt, secs, order0_of(ev, 82)))


def main():
    mode = sys.argv[1]
    if mode == 'tiny':
        jobs = []
        s = 7380
        for m, q in ((4, 2), (6, 2), (4, 3), (7, 3)):
            n = 24 if m < 7 else 10
            for i in range(n):
                for lag in (1, 2):
                    jobs.append((s, m, q, lag, 'planted' if i % 2 else 'random'))
                    s += 1
        with ProcessPoolExecutor(24) as ex:
            res = list(ex.map(tiny_one, jobs))
        json.dump(res, open('sat_tiny.json', 'w'))
    elif mode == 'plants':
        jobs = []
        seed = 738000
        for cell in L.CELLS:
            q = cell[3]
            for lang in (['EN'] if q == 3 else ['EN', 'FI']):
                for kind in ('letter', 'rank'):
                    jobs.append((cell, lang, seed, kind))
                    seed += 1
        with ProcessPoolExecutor(15) as ex:
            res = list(ex.map(plant_one, jobs))
        json.dump(res, open('sat_plants.json', 'w'))
    else:
        secs = float(sys.argv[2])
        with ProcessPoolExecutor(10) as ex:
            res = list(ex.map(eye_one, [(c, secs) for c in L.CELLS]))
        json.dump(res, open('sat_eye.json', 'w'))
    c = Counter()
    for r in res:
        for e in ('A', 'B'):
            x = r['res'][e]
            c[f"{r.get('kind', 'eye')}_{e}_{x['status']}_{x.get('verified', ['-'])[0]}"] += 1
    print(json.dumps(c))


if __name__ == '__main__':
    main()
