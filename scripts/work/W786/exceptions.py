"""Pack contradictory sets whose input and output rank positions are disjoint."""
import json
from collections import Counter
import signal
import time
from itertools import product

import model as m
from links import solve
from practice import plant, texts
from replay import consistent
from screen import Meter, packets, timeout


def pack(ys, j, late, sig, pool):
    events = m.events(ys, j, late)
    parts = []
    while events:
        _, why = solve(events, sig, pool, 'group', cycles_only=True)
        if why['why'] != 'cycle':
            break
        ids = why['core']
        parts.append(ids)
        used = set()
        for i in ids:
            used.update([i, i-9*j, i-9*j-9])
        events = [e for e in events if all((e[0]-h)*9+e[1] not in used for h in (0, j, j+1))]
    return parts


def verify(ys, j, late, sig, pool, parts):
    taken = set()
    for part in parts:
        rows, used = [], set()
        for i in part:
            t, p = divmod(i, 9)
            assert t >= late+j+1
            y = ys[p]
            b, c = y[t-j], y[t-j-1]
            assert 81 not in (y[t], b, c)
            rows.append((t, p, y[t], b, c, (pool[b], pool[c]), sig[t]))
            used.update((p, k) for k in (t,t-j,t-j-1))
        assert not taken.intersection(used)
        assert not consistent(rows)
        taken |= used
    return True


def qualify():
    wires, decks = m.inputs()
    out = Counter()
    for lang, book in m.books().items():
        for i, (name, rule, j) in enumerate(product(decks, m.w.RULES, m.v.JS)):
            g = m.rng('exception', lang, i)
            st = m.w.start_of(rule)
            pool, sig, _ = m.layout(0 if name=='D9' else 1+i%2, i//2%2, i//3%2, 'WI'[i//4%2])
            xs = texts(g, book, wires, st)
            ys, tags, d = plant(g, xs, j, sig, pool, True)
            assert not pack(ys,j,25-st,sig,pool)
            p = g.randrange(9)
            t = g.randrange(25-st, len(ys[p]))
            ys[p][t] = (ys[p][t]+g.randint(1,81))%82
            parts = pack(ys,j,25-st,sig,pool)
            verify(ys,j,25-st,sig,pool,parts)
            assert len(parts)<=1
            if parts:
                assert any(i in parts[0] for i in (9*u+p for u in (t,t+j,t+j+1)))
            out[f'{lang}/{len(parts)}'] += 1
    return out


def main():
    before = time.process_time()
    signal.signal(signal.SIGPROF, timeout)
    meters = Meter(180), Meter(100)
    data = dict(one_change=qualify(), packets={})
    for name, wires, decks in packets(*m.inputs()):
        counts = Counter()
        cache = {}
        for stop, rule, mix, stride, j, direction in m.menus():
            bn = m.STOPS[stop][0]
            if (bn,rule) not in cache:
                cache[bn,rule] = m.read(decks[bn], wires, rule)
            ys = cache[bn,rule]
            if ys is None:
                counts['barred'] += 1
                continue
            pool, sig, _ = m.layout(stop, mix, stride, direction)
            args = ys, j, 25-m.w.start_of(rule), sig, pool
            try:
                parts = meters[0].call(pack, *args)
                assert meters[1].call(verify, *args, parts)
            except TimeoutError:
                counts['unknown'] += 1
                continue
            counts[str(len(parts))] += 1
            if name=='eyes':
                key = '/'.join(map(str, (stop, rule[1], mix, stride, j, direction)))
                data.setdefault('cells', {})[key] = len(parts)
        data['packets'][name] = counts
        data.update(solver_cpu=[x.cpu for x in meters], cpu=time.process_time()-before)
        print(name, counts, data['solver_cpu'], flush=True)
        (m.OUT/'exceptions.json').write_text(json.dumps(data, indent=1)+'\n')


if __name__ == '__main__':
    main()
