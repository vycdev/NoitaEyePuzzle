"""Both exact traversals, identical menus on nulls and eyes. Retain only proofs and counts."""
from collections import Counter
import json
import signal
import time

import model as m
import direct
import links


class Meter:
    """Process CPU cap, shared across calls in one traversal."""
    def __init__(self, budget=1500):
        self.budget = budget
        self.cpu = 0

    def call(self, fn, *args):
        if self.cpu >= self.budget-.05:
            raise TimeoutError
        start = time.process_time()
        signal.setitimer(signal.ITIMER_PROF, self.budget-self.cpu-.02)
        try:
            return fn(*args)
        finally:
            signal.setitimer(signal.ITIMER_PROF, 0)
            self.cpu += time.process_time()-start


def timeout(*_):
    raise TimeoutError


def proof(ev, sig, pool, mode, d, core):
    """Delete events from a contradictory cycle set only if a cycle still rules it out."""
    keep = [r for r in ev if r[0]*9+r[1] in core]
    for e in keep[:]:
        attempt = [r for r in keep if r != e]
        if links.solve(attempt, sig, pool, mode, d, cycles_only=True)[1]['why'] == 'cycle':
            keep = attempt
    return [t*9+p for t, p, *_ in keep]


def decide(ys, j, sig, pool, mode, meters, replay, certify=False, late=0):
    ev = m.events(ys, j, late)
    # Independent unfolding of W769 event radix and orientation.
    assert sorted(ev) == sorted((t, p, y[t], y[t-j], y[t-j-1]) for p, y in enumerate(ys)
                                for t in range(late+j+1, len(y)))
    out = {'status':'no', 'paths':[0,0]}
    tests = [None]
    for d in tests:
        a, sa = meters[0].call(links.solve, ev, sig, pool, mode, d)
        b, sb = meters[1].call(direct.solve, ys, j, sig, pool, mode, d, late)
        assert (a is None) == (b is None)
        out['paths'][0] += sa['branches']
        out['paths'][1] += sb['branches']
        if d is None:
            out['how'] = sa['why']
            if sa['why'] == 'cycle':
                out['first'] = sa['at']
                if certify:
                    core = meters[0].call(proof, ev, sig, pool, mode, d, sa['core'])
                    assert max(core) == sa['at']
                    assert meters[1].call(direct.solve, ys, j, sig, pool, mode, d, late, set(core))[0] is None
                    out['proof'] = core
        if a is None:
            if d is None:
                break
            continue
        if mode == 'group' and d is None:
            tests.extend(range(len(pool)))
            out['how'] = 'split'
            continue
        for tags in (a, b):
            # In the middle arm the spare has a free tag, so it can copy any
            # regular spelling of that tag. It has no effect on raw pair inputs.
            dup = tags[:-1].index(tags[-1]) if mode == 'middle' else d
            replay(m.check(ys, j, sig, pool, mode, tags, dup, late))
        out['status'] = 'yes'
        if mode != 'group':
            break
        out['choices'] = out.get('choices', 0)+1
    return out


def packets(wires, decks):
    for k in range(8):
        yield 'labels'+str(k), m.v.relabelled_packet(m.rng('labels', k), wires), decks
    for k in range(8):
        yield 'heads'+str(k), wires, {name:m.v.random_deck(m.rng('heads', k, name), B)
                                     for name, B in decks.items()}
    yield 'eyes', wires, decks


def run(name, wires, decks, meters, modes, late=False):
    traces = {}
    counts = Counter()
    cells = {}
    for stop, rule, mix, stride, j, direction in m.menus():
        bn = m.STOPS[stop][0]
        B, st = decks[bn], m.w.start_of(rule)
        if (bn, rule) not in traces:
            traces[bn, rule] = m.read(B, wires, rule)
        ys = traces[bn, rule]
        pool, sig, _ = m.layout(stop, mix, stride, direction)

        def replay(new):
            if new is not ys:
                for y, row in zip(new, wires):
                    assert m.w.encode(B, y, rule, row[:st]) == row

        for mode in modes:
            if mode == 'balanced' and stride:
                continue
            key = '/'.join(map(str, (mode, stop, rule[1], mix, stride, j, direction)))
            if ys is None:
                item = {'status':'barred'}
            else:
                try:
                    item = decide(ys, j, sig, pool, mode, meters, replay,
                                  name == 'eyes' and mode == 'group', 25-st if late else 0)
                except TimeoutError:
                    item = {'status':'unknown'}
            counts[mode+'/'+item['status']] += 1
            if 'how' in item:
                counts[mode+'/via/'+item['how']] += 1
            cells[key] = item
    if all(mode in modes for mode in ('group','middle','balanced')):
        for key, item in cells.items():
            if key.startswith('group/') and item['status'] == 'yes':
                assert cells['middle'+key[5:]]['status'] != 'no'
            if key.startswith('middle/') and item['status'] == 'yes':
                parts = key.split('/')
                parts[0], parts[4] = 'balanced', '0'
                assert cells['/'.join(parts)]['status'] != 'no'
    return dict(counts), cells


def main():
    start = time.process_time()
    signal.signal(signal.SIGPROF, timeout)
    meters = Meter(), Meter()
    packets_done = {}
    for name, wires, decks in packets(*m.inputs()):
        counts, cells = run(name, wires, decks, meters, ['group','middle','balanced'])
        packets_done[name] = counts
        print(name, counts, [round(x.cpu, 2) for x in meters], flush=True)
        if name == 'eyes':
            (m.OUT/'cells.json').write_text(json.dumps(cells, separators=(',',':'))+'\n')
        summary = dict(packets=packets_done, solver_cpu=[x.cpu for x in meters], cpu=time.process_time()-start)
        (m.OUT/'screen.json').write_text(json.dumps(summary, indent=1)+'\n')


if __name__ == '__main__':
    main()
