"""W762 eye run: 5 cells x 12 clock cells x 21 word arms = 252 runs, certificates replayed."""
import json
import os
from collections import Counter
from concurrent.futures import ProcessPoolExecutor

import w762lib as W


def jobs():
    out = []
    for ci, (deck, frame, j) in enumerate(W.CELLS):
        for stopname, stop in W.STOPS[deck]:
            for fn in W.FNS:
                out.append((ci, stopname, stop, fn))
    return out


def one(job):
    ci, stopname, stop, fn = job
    deck, frame, j = W.CELLS[ci]
    y = W.eye_packet(deck, frame)
    ev = W.events(y, j)
    order = W.order_of(ev)
    d = W.stream(stop, fn, max(map(len, y)))
    res = []
    for arm in W.ARMS:
        r = W.run_arm(ev, d, order, arm, f'certs/eye_{ci}_{stopname}_{fn}.txt')
        r.update(cell=f'{deck}_{frame}_j{j}', stop=stopname, fn=fn, events=len(ev))
        res.append(r)
    return res


if __name__ == '__main__':
    os.makedirs('certs', exist_ok=True)
    with ProcessPoolExecutor(2) as ex:
        res = [r for rs in ex.map(one, jobs()) for r in rs]
    c = Counter(r['status'] for r in res)
    print(json.dumps(c))
    for r in res:
        print(r['cell'], r['stop'], r['fn'], r['arm'], r['status'], r['nodes'], r['closed'], r['maxdepth'],
              r.get('cert', {}).get('kraft'), r['seconds'])
    json.dump(res, open('eye_out.json', 'w'), indent=0)
