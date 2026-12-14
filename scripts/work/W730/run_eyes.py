"""W730 eye run: 16 cells (F1/F2 x starts c1,c2,c3,c16 x retain/release) on the eyes, independent checks,
then the frozen matched nulls (N1 random decks, N2 shuffled panel labels, 199 each, random.Random(730)).
usage: python run_eyes.py eyes | python run_eyes.py nulls <part> <nparts>"""
import json
import random
import sys
import time
from functools import lru_cache

sys.path.insert(0, 'C:/Users/Vycto/eyeopus/W730')
from w730lib import *

REF = 'C:/Users/Vycto/eyeopus/W730/'
STARTS = (1, 2, 3, 16)
wires = load_wires()
C0 = [r[0] for r in wires]
D, _ = deal(82)
assert D[74:] == C0


def live_feasible_segments(C0, P, retain):
    """independent: every segment decided by live-hold subset search, no edges, no monotone breaks"""
    n = len(P)
    Lmax = max(map(len, P))
    okset = set()
    for a in range(Lmax):
        for b in range(a + 1, Lmax + 1):
            act = [m for m in range(n) if a < len(P[m])]
            full = sum(1 << m for m in act)
            chunks = {m: P[m][a:min(b, len(P[m]))] for m in act}

            def holds(done):
                h = {}
                for m in range(n):
                    if a >= len(P[m]):
                        if retain:
                            h[m] = P[m][-1]
                    elif done >> m & 1:
                        e = min(b, len(P[m]))
                        if not (e == len(P[m]) and not retain):
                            h[m] = P[m][e - 1]
                    else:
                        h[m] = P[m][a - 1] if a > 0 else C0[m]
                return h
            seen = set()
            stack = [0]
            found = False
            while stack and not found:
                done = stack.pop()
                if done == full:
                    found = True
                    break
                if done in seen:
                    continue
                seen.add(done)
                h = holds(done)
                for m in act:
                    if done >> m & 1:
                        continue
                    own = h[m]
                    others = {v for k, v in h.items() if k != m}
                    ok = True
                    for x in chunks[m]:
                        if x in others or x == own:
                            ok = False
                            break
                        own = x
                    if ok:
                        stack.append(done | 1 << m)
            if found:
                okset.add((a, b))
    reach = {0}
    for b in range(1, Lmax + 1):
        if any(a in reach and (a, b) in okset for a in range(b)):
            reach.add(b)
    return okset, (Lmax in reach), max(reach)


def eval_cell(C0, P, fam, retain, full=False):
    if fam == 'F1':
        r = f1_exist(C0, P, retain, want_count=full)
        best = r['_best']
        reach_max = max(b for b in range(len(best)) if best[b] < 10 ** 9)
        o = dict(feasible=r['feasible'], value=r['min_max_seg'], furthest_cut=reach_max,
                 n_ok_segments=r['n_ok_segments'], first_cuts=r['first_cuts'])
        if full:
            o['log10_count'] = r['log10_count']
            o['count'] = str(r['count'])
            o['_ok'] = r['_ok']
        return o
    r = f2_decide(C0, P, retain)
    return dict(feasible=(r['status'] == 'SAT'), status=r['status'], value=r['min_span'], nodes=r['nodes'],
                delays=r['delays'])


def eyes():
    t0 = time.time()
    res = {}
    for s in STARTS:
        P = [r[s:] for r in wires]
        Lmax = max(map(len, P))
        for retain in (True, False):
            mode = 'retain' if retain else 'release'
            # F1
            tt = time.time()
            o = eval_cell(C0, P, 'F1', retain, full=True)
            okfast = set(o.pop('_ok'))
            okl, feas_l, reach_l = live_feasible_segments(C0, P, retain)
            o['independent_live_agrees'] = (okl == okfast and feas_l == o['feasible'])
            o['independent_live_furthest'] = reach_l
            o['seconds'] = round(time.time() - tt, 2)
            res[f'F1 c{s} {mode}'] = o
            print('F1', s, mode, {k: v for k, v in o.items() if k != 'first_cuts'}, 'first_cuts', o['first_cuts'][:20], flush=True)
            # F2
            tt = time.time()
            forbA = {}
            forbR = {}
            for i in range(9):
                for j in range(i + 1, 9):
                    forbA[(i, j)] = f2_forbidden(C0, P, i, j, retain, Lmax)
                    forbR[(i, j)] = f2_forbidden_replay(C0, P, i, j, retain, Lmax)
            o = eval_cell(C0, P, 'F2', retain)
            o2 = f2_decide(C0, P, retain, forb=forbR, dynamic=False)
            o['forbidden_sets_agree'] = forbA == forbR
            o['second_search_status'] = o2['status']
            o['second_search_span'] = o2['min_span']
            if o['feasible']:
                okr, _ = replay_events(C0, P, f2_events(P, o['delays']), retain)
                o['nine_panel_replay_ok'] = okr
            pairs = {}
            for (i, j), msk in forbA.items():
                pairs[f'{NAMES[i]}-{NAMES[j]}'] = [dl - Lmax for dl in range(2 * Lmax + 1) if msk >> dl & 1]
            o['allowed_delta_counts'] = {k: len(v) for k, v in pairs.items()}
            o['allowed_E1_W1'] = pairs['E1-W1']
            o['pairs_with_no_allowed_delta'] = [k for k, v in pairs.items() if not v]
            o['seconds'] = round(time.time() - tt, 2)
            res[f'F2 c{s} {mode}'] = o
            print('F2', s, mode, {k: v for k, v in o.items() if k not in ('allowed_delta_counts',)}, flush=True)
    res['seconds'] = round(time.time() - t0, 1)
    json.dump(res, open(REF + 'eyes.json', 'w'), indent=1, default=str)


def null_draws():
    rng = random.Random(730)
    firsts = [{r[1], r[2], r[3], r[16]} for r in wires]
    n1 = []
    while len(n1) < 199:
        deck = list(range(83))
        rng.shuffle(deck)
        h = deck[74:]
        if all(h[m] not in firsts[m] for m in range(9)):
            n1.append(h)
    n2 = []
    while len(n2) < 199:
        perm = list(range(9))
        rng.shuffle(perm)
        if perm == list(range(9)):
            continue
        h = [C0[perm[m]] for m in range(9)]
        if all(h[m] not in firsts[m] for m in range(9)):
            n2.append(h)
    return n1, n2


def nulls(part, nparts):
    n1, n2 = null_draws()
    jobs = [('N1', k, h) for k, h in enumerate(n1)] + [('N2', k, h) for k, h in enumerate(n2)]
    jobs = jobs[part::nparts]
    out = []
    t0 = time.time()
    for name, k, h in jobs:
        row = dict(null=name, k=k, holds=h)
        for s in STARTS:
            P = [r[s:] for r in wires]
            for retain in (True, False):
                mode = 'retain' if retain else 'release'
                for fam in ('F1', 'F2'):
                    o = eval_cell(h, P, fam, retain)
                    row[f'{fam} c{s} {mode}'] = [o['feasible'], o['value'], o.get('status')]
        out.append(row)
        if len(out) % 10 == 0:
            print(part, len(out), round(time.time() - t0), flush=True)
            json.dump(out, open(REF + f'nulls_{part}.json', 'w'))
    json.dump(out, open(REF + f'nulls_{part}.json', 'w'))


if __name__ == '__main__':
    if sys.argv[1] == 'eyes':
        eyes()
    else:
        nulls(int(sys.argv[2]), int(sys.argv[3]))
