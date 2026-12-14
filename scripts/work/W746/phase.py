"""Universal phase screen. Never persist cursors or assignments."""
from collections import Counter
import math
import os
from random import Random
import resource
import subprocess
import sys
import time
import numpy as np
import difference as D
import traces as T
from main import palette

P, G = 2147483647, 16807
ORBIT = (P-1)//9
STRIDE = pow(G, 81, P)
C = [palette(*cell) for cell in T.CELLS]
NAMES = [f'{b}/{o}/{lang}/{rule}' for b in ('D9', 'D') for o in ('W', 'I') for lang, rule in T.CELLS]
BIN = T.ROOT/'generated/work_W746'


def cpu():
    child = resource.getrusage(resource.RUSAGE_CHILDREN)
    return time.process_time()+child.ru_utime+child.ru_stime


def period():
    assert all(P%i for i in range(2, 1+math.isqrt(P)))
    n = P-1
    for p in (2, 3, 7, 11, 31, 151, 331):
        assert pow(G, (P-1)//p, P) != 1
        while n % p == 0:
            n //= p
    assert n == 1 and pow(G, P-1, P) == 1 and math.gcd(P-1, 81) == 9


def data(wires, reverse):
    if not reverse:
        s = []
        for B in T.decks().values():
            ev = [list(zip(w[2:-1], T.W.sd_trace(B, w[3:], 5))) for w in wires]
            s.append({(v-83, g): sorted(set(z for p,z in group)) for (g,v),group in T.grouped(ev).items()})
    else:
        s = [{}, {}]
        for b, B in enumerate((T.L.deal(9)[0], T.L.deal(82)[0])):
            for i in range(3, max(map(len, wires))):
                for w in reversed(wires):
                    if i < len(w):
                        g = w[i-1]
                        rank = [x for x in B if x != g].index(w[i])
                        s[b].setdefault((i-3, g), set()).add(rank)
    keys = sorted((k for k in s[0] if len(s[0][k])>1), key=lambda k: (-len(s[0][k]), k))
    assert len(keys) == 55 and max(t for t,g in keys) == 109
    return [(t, sorted(s[0][t,g]), sorted(s[1][t,g])) for t,g in keys]


def execute(reverse, rows, first, n, limit=1490):
    stream = ''.join(' '.join(map(str, [t, len(a), *a, *b]))+'\n' for t, a, b in rows)
    run = subprocess.run([BIN / f'phase{reverse}', str(first), str(n), str(limit)],
                         text=True, input=stream, stdout=subprocess.PIPE)
    if run.returncode == 3:
        raise D.Cap
    run.check_returncode()
    survivors, counts = {}, []
    for line in run.stdout.splitlines():
        typ, *values = line.split()
        if typ == 'check':
            state, alive = map(int, values)
            assert state not in survivors
            survivors[state] = alive
        else:
            assert typ == 'count' and len(values)==16
            counts.append(list(map(int, values)))
    assert len(counts) == 4
    assert counts[-1] == [sum((mask>>i)&1 for mask in survivors.values()) for i in range(16)]
    return counts, survivors


def direct(rows, first, n):
    counts = [[0]*16 for _ in range(4)]
    survivors = {}
    choices = [[{(z-x)%82 for x in col} for z in range(82)] for col in C]
    for i in range(9):
        for j in range(first, first+n):
            state = pow(G, i+81*j, P)
            f = T.W.shuffles(state, 110)
            for cell in range(16):
                for row_index, row in enumerate(rows):
                    t = row[0]
                    vals = row[1+cell//8]
                    q = f[t].tolist()
                    d = set(range(82))
                    for y in vals:
                        z = q[y] if cell&4 else q.index(y)
                        d &= choices[cell%4][z]
                    if not d:
                        break
                    if row_index in (0, 1, 5, 54):
                        counts[(0, 1, 5, 54).index(row_index)][cell] += 1
                else:
                    survivors[state] = survivors.get(state,0)|(1<<cell)
    return counts, survivors


def plants():
    rng = Random(746)
    stats = []
    for k in range(4):
        first = ORBIT-13 if k&1 else 0
        target = pow(G, 8+81*(first+12 if k%2 else first), P)
        f = T.W.shuffles(target, 110)
        fi = T.W.inv_rows(f)
        rows = []
        for j, t in enumerate([0,109]+rng.sample(range(1,109),53)):
            n = 5 if j<2 else 3 if j<6 else 2
            d = rng.randrange(82)
            z = [(x+d)%82 for x in rng.sample(C[k], n)]
            rows.append((t, f[t,z].tolist(), fi[t,z].tolist()))
        truth = direct(rows, first, 13)
        assert truth[1][target] & (1<<k) and truth[1][target] & (1<<(12+k))
        for rev in range(2):
            assert execute(rev, rows, first, 13) == truth
        stats.append(truth[0])
    return rows, stats


def qualify():
    period()
    rows, stages = plants()
    print('Direct and native controls passed')
    results = []
    for rev in range(2):
        then = cpu()
        result = execute(rev, rows, 0, 500000)
        elapsed = cpu()-then
        results.append(elapsed)
        print('benchmark', rev, elapsed, 'projected', elapsed*ORBIT/500000)
        if rev == 0:
            prev = result
        else:
            assert result == prev
    T.save('phase_controls', dict(stages=stages, cpu_4500000=results, benchmark_counts=result[0]))



def suffix(wires, state, cell, seconds, col=None):
    b, inv = ('D9','D')[cell//8], bool(cell & 4)
    B = T.decks()[b]
    if col is None:
        col = C[cell%4]
    f, r = T.perms(state, max(map(len, wires))-3)
    ev, back = [], []
    for w in wires:
        indices = T.W.sd_trace(B, w[3:], 5)
        z = T.W.unmask(indices, f[not inv]).tolist()
        ev.append(list(zip(w[2:-1], z)))
        seq = []
        for t, (g, card) in enumerate(zip(w[2:], w[3:])):
            deck = B.copy()
            deck.remove(g)
            seq.append((g, r[inv][t].index(deck.index(card))))
        back.append(seq)
    assert ev == back
    edges = T.constraints(ev, 3, col, 'free')
    assert all(edges.values())
    rev = T.reverse_constraints(back, 3, col, 'free')
    verdict, sol = D.decide(82, edges, rev, seconds=seconds)
    if sol is not None:
        for w in wires:
            for t, (g, card) in enumerate(zip(w[2:], w[3:])):
                deck = B.copy()
                deck.remove(g)
                assert card in {deck[r[inv][t][(x+sol[g]-sol[83+t])%82]] for x in col}
    return verdict


def run(reverse):
    begin, wall = cpu(), time.monotonic()
    period()
    wires = T.inputs()
    rows = data(wires, reverse)
    assert rows == data(wires, 1-reverse)
    # Check a block through both executables and a separate direct implementation.
    first = Random(746).randrange(ORBIT-32)
    assert execute(0,rows,first,32) == direct(rows,first,32) == execute(1,rows,first,32)
    try:
        counts, survivors = execute(reverse, rows, 0, ORBIT, 1495)
    except D.Cap:
        print('UNKNOWN cap')
        return
    outcomes = [[] for _ in NAMES]
    for state, flags in survivors.items():
        for cell in D.members(flags):
            seconds = (1499-(cpu()-begin))/2
            verdict = suffix(wires,state,cell,seconds) if seconds>0 else dict(status='UNKNOWN')
            outcomes[cell].append(verdict)
    elapsed = cpu()-begin
    assert elapsed<1500
    report = dict(cursors=9*ORBIT, stages=dict(zip(NAMES, zip(*counts))),
                  decisions=dict(zip(NAMES,outcomes)), cpu=elapsed, wall=time.monotonic()-wall)
    T.save('phase'+str(reverse),report)
    print(report)


if __name__ == '__main__':
    if len(sys.argv)==1:
        qualify()
    else:
        run(int(sys.argv[1]))
