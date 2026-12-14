"""W758F main simulation (synthetic only): fork-length histograms per (rule, cell, k) and calibration plants.
Two worker processes. Usage: python -I run.py [N]   (default N = 20000 trials per (rule, cell, k))."""
import json
import random
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w758flib as L

NPLANT = 200


def main_task(arg):
    rule, (lang, A, alloc), k, N = arg
    rng = random.Random(f'758006/{rule}/{lang}/{A}/{alloc}/{k}')
    hist = {Q: [0] * (L.WIN + 1) for Q in L.QS}  # index 0 = censored
    kept = disc = 0
    while kept < N:
        m = L.trial(rng, rule, lang, A, alloc, k)
        if m is None:
            disc += 1
            continue
        kept += 1
        for Q in L.QS:
            x = L.xq(m, Q)
            hist[Q][x or 0] += 1
    return dict(rule=rule, lang=lang, A=A, alloc=alloc, k=k, kept=kept, discarded=disc,
                hist={str(Q): h for Q, h in hist.items()})


def plant_task(arg):
    rule, (lang, A, alloc) = arg
    rng = random.Random(f'758007/{rule}/{lang}/{A}/{alloc}')
    packets, disc = [], 0
    for _ in range(NPLANT):
        pk = []
        for (_, Lf, Qf) in L.EYE_FORKS:
            k = rng.randint(1, 4)
            while True:
                m = L.trial(rng, rule, lang, A, alloc, k)
                if m is not None:
                    break
                disc += 1
            pk.append([k, L.xq(m, Qf) or 0])
        packets.append(pk)
    return dict(rule=rule, lang=lang, A=A, alloc=alloc, discarded=disc, packets=packets)


if __name__ == '__main__':
    N = int(sys.argv[1]) if len(sys.argv) > 1 else 20000
    t0 = time.time()
    tasks = [(r, c, k, N) for r in L.RULES for c in L.CELLS for k in (1, 2, 3, 4)]
    tasks.sort(key=lambda t: t[0] != 'T3')  # slowest rule first
    out = []
    with Pool(2) as pool:
        for i, res in enumerate(pool.imap_unordered(main_task, tasks)):
            out.append(res)
            if i % 20 == 0:
                print(i, len(tasks), round(time.time() - t0), flush=True)
        plants = pool.map(plant_task, [(r, c) for r in L.RULES for c in L.CELLS])
    out.sort(key=lambda d: (L.RULES.index(d['rule']), L.CELLS.index((d['lang'], d['A'], d['alloc'])), d['k']))
    json.dump(dict(N=N, burn=L.BURN, win=L.WIN, seconds=round(time.time() - t0, 1), cells=out),
              open(L.OUT / 'hist.json', 'w'))
    json.dump(dict(nplant=NPLANT, plants=plants), open(L.OUT / 'plants_raw.json', 'w'))
    print('done', round(time.time() - t0, 1))
