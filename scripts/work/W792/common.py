"""Shared packet conventions, independent physical verification and proof driver."""
from collections import Counter
import json
import os
from pathlib import Path
import resource
import subprocess
import sys
import time

from grouping import leaf

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[2]
GEN = REPO/'generated/work_W792'
OUT = REPO/'results/work/W792'
sys.path[:0] = [str(HERE.parent/x) for x in ('W762', 'W738', 'W713')]
import w762lib as W
import w738lib as earlier
import frames
import controls
import checkcert
import plants as previous

CELLS = [(deck, frame, j, name, state, fn) for deck, frame, j in W.CELLS
         for name, state in W.STOPS[deck] for fn in W.FNS]
assert len(CELLS) == 12 and W.CELLS == [(a, b, j) for a,b,u,q,j in earlier.CELLS if q == 3]
EXES = ('explicit', 'difference')


def label(cell):
    deck, frame, j, name, state, fn = cell
    return f'{deck}-{frame}-j{j}-{name}-{fn}'


def write(name, data):
    text = json.dumps(data, sort_keys=True, separators=(',', ':')) + '\n'
    assert len(text.encode()) < 2**20
    (OUT/name).write_text(text)


def cpu():
    c = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time() + c.ru_utime + c.ru_stime


def event_list(y, cards, j):
    basic = W.events(y, j)
    assert basic == [(t+2, a, s, o) for t, a, s, o in earlier.events(y, j)]
    pred = [row[t-1] for row in cards for t in range(2, len(row))]
    assert len(pred) == len(basic)
    return [e+(g,) for e, g in zip(basic, pred)]


def order_for(ev):
    # Repeated identical rows add no independent constraints. Count unique left sides.
    rows = {}
    for _, a, s, o, g in ev:
        rows.setdefault(s, set()).add((a, o, g))
    left = set(rows)
    touched, order = [set() for _ in range(3)], []
    def merit(s):
        return (sum(1 + sum(x in seen for x, seen in zip(row, touched))
                    for row in rows[s]), len(rows[s]), -s)
    while left:
        s = max(left, key=merit)
        order.append(s)
        left.remove(s)
        for row in rows[s]:
            for x, seen in zip(row, touched):
                seen.add(x)
    return order + sorted({a for e in ev for a in e[1:4]}-set(order))


def physical(deck, ranks):
    # Each step removes slot r, then places the held card just before
    # the new tail origin in the resulting cyclic list.
    cards = []
    z = list(deck)
    for y in ranks:
        r = y + 1
        cards.append(z[r])
        z = [z[r]] + z[r+1:] + z[1:r] + z[:1]
    return cards


def indexed(ev, d, n):
    # W762's word residue = predecessor. The quotient stores the actual digit.
    return ([(g + (n+1)*d[t], a, s, o) for t,a,s,o,g in ev],
            [k for k in range(3) for _ in range(n+1)])


def verify(book, ev, d, packet=None, given=None):
    classes, tags, profiles = book
    n = len(tags)
    assert len(profiles)*3+1 == n and len(classes) == n
    assert all(l in range(2) and u in range(3) and v in range(3) for l,u,v in profiles)
    assert all(t in range(3) for t in tags)
    pairs = Counter(zip(classes, tags))
    assert all(pairs[k, t] for k in range(len(profiles)) for t in range(3))
    assert sorted(pairs.values()) == [1]*(n-2) + [2]
    lookup = [profiles[i] for i in classes]
    corrections = {}
    for t, a, s, o, g in ev:
        v = (tags[a] - d[t] - lookup[o][1+lookup[s][0]]) % 3
        assert corrections.setdefault(g, v) == v
        if given is not None:
            assert given[g] == v
    if n == 82:
        wit = dict(T=tags, L=[x[0] for x in lookup], H0=[x[1] for x in lookup], H1=[x[2] for x in lookup])
        events, digits = indexed(ev, d, n)
        previous.verify_witness(events, digits, wit, 1, n+1)
    if packet:
        deck, y, cards, j = packet
        assert ev == event_list(y, cards, j)
        for z, printed in zip(y, cards):
            rebuilt = []
            for t, a in enumerate(z):
                tag = tags[a]
                if t >= 2:
                    b = profiles[classes[rebuilt[-j]]][0]
                    h = profiles[classes[rebuilt[j-3]]][1+b]
                    tag = (d[t]+corrections[printed[t-1]]+h) % 3
                options = [r for r in range(n) if (classes[r],tags[r]) == (classes[a],tag)]
                assert a in options
                rebuilt.append(options[options.index(a)])  # permitted free twin choice
            assert printed == physical(deck, rebuilt) == frames.emit(deck, rebuilt, 1)
            assert frames.inverse(deck, printed, 1) == (rebuilt, None)
    return len(corrections)


def crosscheck(sample, ev, d, order, n):
    # Extra replay of the shortest proof via the unchanged W762 Python checker.
    bits, *terms = sample.split()
    scratch = GEN/f'one_{os.getpid()}.txt'
    try:
        expr = ' '.join(f'{abs(i)-1}:{1 if i>0 else 2}' for i in map(int, terms))
        scratch.write_text(f'C {bits} {expr}\n')
        rows, digits = indexed(ev, d, n)
        assert checkcert.check(scratch, rows, digits, order, 1, n+1)['closed'] == 1
    finally:
        scratch.unlink(missing_ok=True)


def run(exe, ev, d, n, order, seconds, packet=None, supplied=None, collect=None, complete=leaf, leaf_fraction=0.15):
    t0 = cpu()
    deadline = time.process_time() + seconds*leaf_fraction
    hint = '-'
    if supplied:
        classes, tags, profiles = supplied
        values = [profiles[classes[a]][0] for a in order]
        hint = ''.join(str(v ^ values[0]) for v in values)
    request = [f'{n} {len(ev)} {len(d)} {len(order)} {seconds*(0.99-leaf_fraction)} {hint}',
               ' '.join(map(str, d)), ' '.join(map(str, order))]
    request.extend(' '.join(map(str, e)) for e in ev)
    stats = Counter()
    with subprocess.Popen([str(GEN/exe)], stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                          text=True) as proc:
        proc.stdin.write('\n'.join(request)+'\n')
        proc.stdin.flush()
        for line in proc.stdout:
            if not line.startswith('L '):
                res = json.loads(line)
                break
            bits = line.split()[1]
            assert len(bits) == len(order) and (hint == '-' or hint == bits)
            selector = dict(zip(order, map(int, bits)))
            try:
                if time.process_time() >= deadline:
                    raise TimeoutError
                if collect is not None:
                    collect.append(selector)
                solution, dim, nodes = complete(ev, d, selector, n, deadline)
                stats['max_dim'] = max(stats['max_dim'], dim)
                stats['group_nodes'] += nodes
                if solution:
                    stats['verified_predecessors'] = verify(solution, ev, d, packet)
                    reply = 'Y' if collect is None else 'A'
                else:
                    stats['failed_groupings'] += 1
                    reply = 'N'
            except TimeoutError:
                reply = '?'
            proc.stdin.write(reply+'\n')
            proc.stdin.flush()
        else:
            raise RuntimeError(f'{exe} failed to return a verdict')
        assert proc.wait() == 0
    if res['closed']:
        crosscheck(res['sample'], ev, d, order, n)
    assert res['status'] != 'EMPTY' or res['covered']
    res.update(stats)
    res['total_cpu'] = round(cpu()-t0, 6)
    return res


def pair(ev, d, n, seconds, packet=None, supplied=None, order=None):
    if order is None:
        order = order_for(ev)
    got = {exe: run(exe, ev, d, n, order, seconds, packet, supplied) for exe in EXES}
    a, b = got.values()
    verdict = 'UNKNOWN'
    if all(r['status'] in ('FEASIBLE','EMPTY') for r in got.values()):
        for k in ('status','nodes','closed','leaves','paths','depth','covered'):
            assert a[k] == b[k], (k, a, b)
        verdict = a['status']
    return dict(status=verdict, events=len(ev), predecessors=len(set(e[4] for e in ev)),
                ranks=len(order), order=order, **got)
