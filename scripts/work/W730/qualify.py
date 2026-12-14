"""W730 qualification: tiny exhaustive/brute-force agreement, planted EN/FI interleaved encodings, faults,
W672 endpoints. Runs before any decider touches the eye bodies (the W672 endpoint check uses only the
one-segment serial count and c0 counts, both already published by W672)."""
import itertools
import json
import random
import sys
import time
import unicodedata

sys.path.insert(0, 'C:/Users/Vycto/eyeopus/W730')
from w730lib import *

t0 = time.time()
out = {}


# ---------------- brute force references
def compositions(n):
    for mask in range(1 << (n - 1)):
        cuts = [0] + [i + 1 for i in range(n - 1) if mask >> i & 1] + [n]
        yield cuts


def f1_brute(C0, P, retain):
    Lmax = max(map(len, P))
    total = 0
    best = None
    for cuts in compositions(Lmax):
        segs = list(zip(cuts, cuts[1:]))
        acts = [[m for m in range(len(P)) if a < len(P[m])] for a, b in segs]
        for orders in itertools.product(*[list(itertools.permutations(ac)) for ac in acts]):
            ok, _ = replay_events(C0, P, f1_events(P, cuts, orders), retain)
            if ok:
                total += 1
                mx = max(b - a for a, b in segs)
                best = mx if best is None else min(best, mx)
    return total, best


def f2_brute(C0, P, retain):
    Lmax = max(map(len, P))
    best = None
    n = len(P)
    for d in itertools.product(range(Lmax + 1), repeat=n):
        if min(d) != 0:
            continue
        ok, _ = replay_events(C0, P, f2_events(P, list(d)), retain)
        if ok:
            sp = max(d)
            best = sp if best is None else min(best, sp)
    return best


def rand_wire(rng, n, ncard, maxlen, allow_double=False):
    C0 = rng.sample(range(ncard), n) if ncard >= n else None
    P = []
    for m in range(n):
        L = rng.randint(1, maxlen)
        row = []
        prev = C0[m]
        for k in range(L):
            choices = list(range(ncard)) if (allow_double or rng.random() < 0.05) else [c for c in range(ncard) if c != prev]
            x = rng.choice(choices)
            row.append(x)
            prev = x
        P.append(row)
    return C0, P


def path_count_live(C0, P, retain):
    Lmax = max(map(len, P))
    ways = [0] * (Lmax + 1)
    ways[0] = 1
    for b in range(1, Lmax + 1):
        for a in range(b):
            if ways[a]:
                ways[b] += ways[a] * count_orders_live(C0, P, a, b, retain)
    return ways[Lmax]


rng = random.Random(730)
tiny = dict(cases=0, f1_mismatch=0, f2_mismatch=0, f1_feasible=0, f2_feasible=0, live_mismatch=0, forb_mismatch=0)
cases = []
# exhaustive 2-panel over 4 cards, payloads 1..3 (all wires with distinct c0)
for c0 in itertools.permutations(range(4), 2):
    for L1 in range(1, 4):
        for L2 in range(1, 3):
            for p1 in itertools.product(range(4), repeat=L1):
                for p2 in itertools.product(range(4), repeat=L2):
                    cases.append((list(c0), [list(p1), list(p2)]))
n_exh = len(cases)
for _ in range(3000):
    n = rng.choice([2, 3, 3])
    ncard = rng.choice([5, 6])
    cases.append(rand_wire(rng, n, ncard, 3))
for idx, (C0, P) in enumerate(cases):
    for retain in (True, False):
        tiny['cases'] += 1
        bc, bm = f1_brute(C0, P, retain)
        r = f1_exist(C0, P, retain, want_count=True)
        if r['count'] != bc or (bc > 0 and r['min_max_seg'] != bm) or (bc == 0 and r['feasible']):
            tiny['f1_mismatch'] += 1
            if tiny['f1_mismatch'] < 4:
                print('F1 MISMATCH', C0, P, retain, bc, bm, r['count'], r['min_max_seg'])
        if path_count_live(C0, P, retain) != bc:
            tiny['live_mismatch'] += 1
        tiny['f1_feasible'] += bc > 0
        b2 = f2_brute(C0, P, retain)
        r2 = f2_decide(C0, P, retain)
        Lmax = max(map(len, P))
        forbA = {}
        forbR = {}
        for i in range(len(P)):
            for j in range(i + 1, len(P)):
                forbA[(i, j)] = f2_forbidden(C0, P, i, j, retain, Lmax)
                forbR[(i, j)] = f2_forbidden_replay(C0, P, i, j, retain, Lmax)
        if forbA != forbR and not any(P[m][0] == C0[m] or any(x == y for x, y in zip(P[m], P[m][1:])) for m in range(len(P))):
            tiny['forb_mismatch'] += 1
            if tiny['forb_mismatch'] < 4:
                print('FORB MISMATCH', C0, P, retain, forbA, forbR)
        r3 = f2_decide(C0, P, retain, forb=forbR, dynamic=False)
        got = r2['min_span'] if r2['status'] == 'SAT' else None
        got3 = r3['min_span'] if r3['status'] == 'SAT' else None
        if got != b2 or got3 != b2:
            tiny['f2_mismatch'] += 1
            if tiny['f2_mismatch'] < 4:
                print('F2 MISMATCH', C0, P, retain, b2, r2, r3)
        tiny['f2_feasible'] += b2 is not None
tiny['exhaustive_2panel_wires'] = n_exh
tiny['seconds'] = round(time.time() - t0, 1)
out['tiny'] = tiny
print('tiny', tiny, flush=True)


# ---------------- planted EN / FI interleaved encodings
EN = 'ABCDEFGHIJKLMNOPQRSTUVWXYZ '
FI = 'ABCDEFGHIJKLMNOPQRSTUVWXYZÅÄÖ '


def norm(path, alpha):
    t = unicodedata.normalize('NFC', open(path, encoding='utf-8').read()).upper()
    o = []
    sp = False
    for ch in t:
        if ch in alpha and ch != ' ':
            o.append(ch)
            sp = False
        elif not sp:
            o.append(' ')
            sp = True
    return ''.join(o)


REF = 'C:/Users/Vycto/eyeopus/W730/'
wires = load_wires()
C0 = [r[0] for r in wires]
D, st = deal(82)
D9, st9 = deal(9)
assert D[74:] == C0 and D9[74:] == C0 and st9[-1] == 1465118639 and st[-1] == 278659395
w671 = json.load(open(REF + 'deck671.json'))
deck_keys = [k for k in w671 if isinstance(w671[k], list) and len(w671[k]) == 83]
out['w671_deck_keys'] = deck_keys
for k in deck_keys:
    out.setdefault('w671_deck_agree', {})[k] = (w671[k] == D)
LENS = [len(r) - 1 for r in wires]  # payload lengths at c1
GROUPS = [([0, 1, 2], 24), ([3, 4, 5, 6, 7, 8], 5), ([4, 6, 7, 8], 9), ([6, 7, 8], 20)]


def make_texts(text, rng, lens):
    N = len(text)
    base = rng.randrange(N // 10, N - 2000)
    X = text[base:base + 200]
    texts = []
    for m in range(9):
        shared = 2
        for g, k in GROUPS:
            if m in g:
                shared = max(shared, k)
        own = rng.randrange(N // 10, N - 2000)
        texts.append((X[:shared] + text[own:own + 400])[:lens[m]])
    return texts


def shared_agreement(cipher):
    tot = agree = 0
    for g, k in GROUPS + [(list(range(9)), 2)]:
        for a in g:
            for b in g:
                if a < b:
                    for t in range(k):
                        tot += 1
                        agree += cipher[a][t] == cipher[b][t]
    return agree, tot


plants = []
prng = random.Random(7301)
srcs = [('EN', REF + 'kalevala_english_pg5186.txt', EN), ('FI', REF + 'kalevala_finnish_pg7000.txt', FI)]
pl = dict(f2_plants=0, f2_found=0, f2_planted_legal=0, f2_span_ok=0, f1_plants=0, f1_found=0, f1_planted_legal=0,
          f1_path_counted=0, faults=dict(same_tick=[0, 0], cyclic=[0, 0], waiting_c0=[0, 0]),
          opening_agreement=dict(EN=[0, 0], FI=[0, 0]))
for lang, path, alpha in srcs:
    text = norm(path, alpha)
    for Bname, B in (('D9', D9), ('D', D)):
        for rep in range(8):
            texts = make_texts(text, prng, LENS)
            letters = [[alpha.index(ch) for ch in t] for t in texts]
            off = prng.randrange(83)
            # (i) staggered launch, span <= Lmax
            Lmax = max(LENS)
            d = [prng.randrange(Lmax + 1) for _ in range(9)]
            d = [x - min(d) for x in d]
            ev = f2_events(letters, d)
            ciph = encode_schedule(B, C0, letters, ev, off, True)
            a_, t_ = shared_agreement(ciph)
            pl['opening_agreement'][lang][0] += a_
            pl['opening_agreement'][lang][1] += t_
            ok, _ = replay_events(C0, ciph, f2_events(ciph, d), True)
            pl['f2_plants'] += 1
            pl['f2_planted_legal'] += ok
            r = f2_decide(C0, ciph, True)
            pl['f2_found'] += r['status'] == 'SAT'
            pl['f2_span_ok'] += r['status'] == 'SAT' and r['min_span'] <= max(d)
            if r['status'] == 'SAT':
                ok2, _ = replay_events(C0, ciph, f2_events(ciph, r['delays']), True)
                assert ok2
            # fault: same-tick reuse
            ticks = [(t, tk) for t, tk in enumerate(ev) if len(tk) >= 2]
            t, tk = prng.choice(ticks)
            i, j = tk[0], tk[1]
            ki, kj = t - d[i], t - d[j]
            bad = [list(c) for c in ciph]
            bad[j][kj] = bad[i][ki]
            nbr_ok = all(bad[j][q] != bad[j][q + 1] for q in range(len(bad[j]) - 1)) and bad[j][0] != C0[j]
            okf, info = replay_events(C0, bad, f2_events(bad, d), True)
            allowed = F2Solver(C0, bad, True).A
            pair_ok = all(allowed[(u, v)] >> (d[u] - d[v] + Lmax) & 1 for u in range(9) for v in range(9) if u != v) if not F2Solver(C0, bad, True).selfbad else False
            pl['faults']['same_tick'][0] += 1
            pl['faults']['same_tick'][1] += (not okf) and (not pair_ok)
            # fault: waiting c0 (earliest launcher requests a later launcher's c0 before it launches)
            order = sorted(range(9), key=lambda m: d[m])
            jj = order[0]
            ii = order[-1]
            gap = d[ii] - d[jj]
            bad = [list(c) for c in ciph]
            kk = max(1, min(gap, len(bad[jj])) // 2)
            if gap >= 1:
                bad[jj][kk] = C0[ii]
                okf, info = replay_events(C0, bad, f2_events(bad, d), True)
                sv = F2Solver(C0, bad, True)
                pair_ok = (not sv.selfbad) and all(sv.A[(u, v)] >> (d[u] - d[v] + Lmax) & 1 for u in range(9) for v in range(9) if u != v)
                pl['faults']['waiting_c0'][0] += 1
                pl['faults']['waiting_c0'][1] += (not okf) and (not pair_ok)
            # (ii) common-cut plant
            cuts = [0]
            while cuts[-1] < Lmax:
                cuts.append(min(Lmax, cuts[-1] + prng.randint(5, 40)))
            orders = []
            for a, b in zip(cuts, cuts[1:]):
                ac = [m for m in range(9) if a < LENS[m]]
                prng.shuffle(ac)
                orders.append(ac)
            ev1 = f1_events(letters, cuts, orders)
            ciph1 = encode_schedule(B, C0, letters, ev1, off, True)
            ok, _ = replay_events(C0, ciph1, f1_events(ciph1, cuts, orders), True)
            pl['f1_plants'] += 1
            pl['f1_planted_legal'] += ok
            r1 = f1_exist(C0, ciph1, True)
            pl['f1_found'] += r1['feasible']
            counted = all((a, b) in r1['_ok'] for a, b in zip(cuts, cuts[1:]))
            if counted:
                for (a, b), order in zip(zip(cuts, cuts[1:]), orders):
                    act, pred = r1['_ok'][(a, b)]
                    done = 0
                    for m in order:
                        if pred[m] & ~done:
                            counted = False
                        done |= 1 << m
            pl['f1_path_counted'] += counted
            # fault: cyclic wait in the first multi-panel segment
            a, b = cuts[0], cuts[1]
            order = orders[0]
            i, j = order[0], order[1]
            bad = [list(c) for c in ciph1]
            li = bad[i][min(b, LENS[i]) - 1]
            lj = bad[j][min(b, LENS[j]) - 1]
            # put i's leaving card inside j's chunk and j's leaving card inside i's chunk
            def put(row, lo, hi, x):
                for q in range(lo, hi - 1):
                    if row[q] != x and (q == 0 or row[q - 1] != x) and row[q + 1] != x:
                        row[q] = x
                        return True
                return False
            put(bad[j], a, min(b, LENS[j]), li)
            put(bad[i], a, min(b, LENS[i]), lj)
            act_pred = seg_preds(C0, bad, a, b, True)
            cnt = 0 if act_pred is None else count_orders(*act_pred)
            cntl = count_orders_live(C0, bad, a, b, True)
            okf, _ = replay_events(C0, bad, f1_events(bad, cuts, orders), True)
            pl['faults']['cyclic'][0] += 1
            pl['faults']['cyclic'][1] += (cnt == 0 and cntl == 0 and not okf)
out['plants'] = pl
for lang in ('EN', 'FI'):
    a_, t_ = pl['opening_agreement'][lang]
    out.setdefault('opening_agreement_rate', {})[lang] = round(a_ / t_, 4)
print('plants', pl, flush=True)

# ---------------- W672 endpoints (one-segment serial schedules)
end = {}
for s in (1, 2, 16):
    P = [r[s:] for r in wires]
    e = {}
    for retain in (True, False):
        ap = seg_preds(C0, P, 0, max(map(len, P)), retain)
        e['retain' if retain else 'release'] = 0 if ap is None else count_orders(*ap)
    e['other_c0'] = [len({x for j, x in enumerate(C0) if j != i and x in P[i]}) for i in range(9)]
    end[s] = e
out['w672_endpoints'] = end
print('w672', end)
out['seconds'] = round(time.time() - t0, 1)
json.dump(out, open(REF + 'qualify.json', 'w'), indent=1, default=str)
print('done', out['seconds'])
