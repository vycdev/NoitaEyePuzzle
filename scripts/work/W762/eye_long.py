"""Follow-up 1 on the eyes: longer word periods per clock cell (ascending, stop at first non-EXCLUDED), then the
free clock (period = longest payload) once per machine cell. Stops launching at 17:20 UTC."""
import datetime as dt
import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor

import w762lib as W

PERIODS = list(range(13, 25)) + [27, 30, 36, 40, 48, 60, 72, 84, 96, 108, 120]
DEADLINE = dt.datetime(2026, 12, 14, 17, 20, tzinfo=dt.timezone.utc)


def late():
    return dt.datetime.now(dt.timezone.utc) >= DEADLINE


def clock_job(job):
    ci, stopname, stop, fn = job
    deck, frame, j = W.CELLS[ci]
    y = W.eye_packet(deck, frame)
    ev = W.events(y, j)
    order = W.order_of(ev)
    d = W.stream(stop, fn, max(map(len, y)))
    res = []
    for m in PERIODS:
        if late():
            res.append(dict(arm=f'm{m}', status='NOT_RUN_DEADLINE'))
            continue
        if res and res[-1]['status'] not in ('EXCLUDED',):
            res.append(dict(arm=f'm{m}', status='NOT_RUN_STOPPED'))
            continue
        r = W.run_arm(ev, d, order, ('per', f'm{m}', m), f'certs/long_{ci}_{stopname}_{fn}.txt')
        res.append(r)
        print(deck, frame, j, stopname, fn, m, r['status'], r['nodes'], r['maxdepth'], r['seconds'],
              r.get('cert', {}).get('kraft'), flush=True)
    for r in res:
        r.update(cell=f'{deck}_{frame}_j{j}', stop=stopname, fn=fn)
    return res


def free_job(ci):
    deck, frame, j = W.CELLS[ci]
    y = W.eye_packet(deck, frame)
    ev = W.events(y, j)
    order = W.order_of(ev)
    m = max(map(len, y))
    d = W.stream(W.STOP9, 'R', m)       # absorbed: every clock has its own word column
    if late():
        return dict(cell=f'{deck}_{frame}_j{j}', arm=f'free{m}', status='NOT_RUN_DEADLINE')
    r = W.run_arm(ev, d, order, ('per', f'free{m}', m), f'certs/free_{ci}.txt')
    r.update(cell=f'{deck}_{frame}_j{j}')
    print('FREE', deck, frame, j, m, r['status'], r['nodes'], r['maxdepth'], r['seconds'], flush=True)
    return r


if __name__ == '__main__':
    os.makedirs('certs', exist_ok=True)
    jobs = [(ci, sn, s, fn) for ci, (deck, frame, j) in enumerate(W.CELLS) for sn, s in W.STOPS[deck] for fn in W.FNS]
    with ProcessPoolExecutor(2) as ex:
        res = [r for rs in ex.map(clock_job, jobs) for r in rs]
        json.dump(dict(periods=res), open('eye_long_out.json', 'w'), indent=0)
        free = list(ex.map(free_job, range(len(W.CELLS))))
    json.dump(dict(periods=res, free=free), open('eye_long_out.json', 'w'), indent=0)
    print('DONE', flush=True)
