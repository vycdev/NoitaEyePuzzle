"""One SAT decision in its own process (hard-killed by the caller on timeout).
argv[1] = JSON job: {"what": "plant"|"eye", "cell": [...], "lang", "seed", "kind", "enc": "A"|"B"}"""
import json
import sys
import time
from collections import Counter

import satenc as S
import w738lib as L


def main():
    job = json.loads(sys.argv[1])
    cell = tuple(job['cell'])
    b, f, u, q, lag = cell
    if job['what'] == 'plant':
        import plants
        y, sel, nchar = plants.make(cell, job['lang'], job['seed'], job['kind'])
    else:
        y = L.eye_packet(b, f, u)
    ev = L.events(y, lag)
    nt = max(map(len, y)) - 2
    m = 82
    cnt = Counter(e[2] for e in ev)
    order0 = sorted(range(m), key=lambda r: (-cnt[r], r))[0]
    t0 = time.time()
    if job['enc'] == 'A':
        F, enc = S.encode_A(ev, q, m, nt, order0)
        cls, top, name = F.cl, F.pool.top, 'cadical195'
    else:
        pool, cls, enc = S.encode_B(ev, q, m, nt)
        top, name = pool.top, 'glucose4'
    t1 = time.time()
    st, model, stats = S.run_solver(name, cls, 10 ** 6)   # no internal limit; the caller kills on timeout
    out = dict(status=st, vars=top, clauses=len(cls), encode_s=round(t1 - t0, 2),
               solve_s=round(time.time() - t1, 2), conflicts=stats.get('conflicts'), solver=name,
               events=len(ev))
    if st == 'SAT':
        P, T, H = S.decode_model(model, q, m, nt, enc, job['enc'])
        out['verified'] = S.verify(ev, q, m, P, T, H)
    print(json.dumps(out))


if __name__ == '__main__':
    main()
