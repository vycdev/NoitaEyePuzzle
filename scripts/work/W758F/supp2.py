"""W758F supplement S, post-hoc sensitivity (written after the primary S result): use each pair's OBSERVED common
opening (from c1) as its shared span, and give the simulated plaintexts the same opening tree. Everything else as
supp.py. Usage: python -I supp2.py [n]"""
import json
import random
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w758flib as L
import supp

NAMES = supp.NAMES


def prefix_spans(rows):
    S = {}
    for i in range(9):
        for j in range(i + 1, 9):
            s = 0
            while rows[i][s + 1] == rows[j][s + 1]:
                s += 1
            S[(i, j)] = s
    S[(0, 1)] = 49  # E1/W1 copy with two forks
    S[(6, 8)] = 31  # E4/E5 copy with two forks
    return S


def positions(lens, S):
    return [(i, j, c) for (i, j), s in S.items() for c in range(s + 1, min(lens[i], lens[j]))]


def plaintexts(rng, text, plen, S):
    P = {}
    for n in range(9):
        best, m = 0, None
        for k in range(n):
            s = S[(k, n)] if (k, n) not in ((0, 1), (6, 8)) else min(S[(k, n)], 24 if k == 0 else 20)
            if s > best:
                best, m = s, k
        while True:
            t = supp.excerpt(rng, text, plen[NAMES[n]])
            if m is None:
                break
            t[:best] = P[NAMES[m]][:best]
            # the first letter after the shared opening must differ from every earlier panel sharing exactly that opening
            sharers = [k for k in range(n) if (S[(k, n)] if (k, n) not in ((0, 1), (6, 8)) else min(S[(k, n)], 24 if k == 0 else 20)) == best]
            if all(P[NAMES[k]][best] != t[best] for k in sharers):
                break
        P[NAMES[n]] = t
    E1, E4 = P['E1'], P['E4']
    W1 = E1[:49]
    supp.substitute(rng, text, W1, 25, 4)
    supp.substitute(rng, text, W1, 33, 4)
    P['W1'] = W1 + P['W1'][49:]
    E5 = E4[:31]
    supp.substitute(rng, text, E5, 21, 4)
    supp.substitute(rng, text, E5, 28, 1)
    P['E5'] = E5 + P['E5'][31:]
    return P


def packet(rng, rule, lang, A, alloc, plen, pos, S):
    text, al = L.book(lang)
    while True:
        P = plaintexts(rng, text, plen, S)
        ctx = L.make_ctx(rng, lang, A, alloc)
        if any(x == y and len(ctx.PL[x]) == 1 for t in P.values() for x, y in zip(t, t[1:])):
            continue
        st0 = L.init_state(rule, ctx, rng)
        rows = [[-1] + L.encode(rule, ctx, L.copy_state(rule, st0), P[n]) for n in NAMES]
        return supp.count_equal(rows, pos)


def task(arg):
    rule, (lang, A, alloc), n, plen, pos, S = arg
    rng = random.Random(f'758010/{rule}/{lang}/{A}/{alloc}')
    return dict(rule=rule, lang=lang, A=A, alloc=alloc,
                counts=[packet(rng, rule, lang, A, alloc, plen, pos, S) for _ in range(n)])


def uniform_packet(rng, lens, S):
    rows = []
    for n, l in enumerate(lens):
        r = [-1]
        for _ in range(l - 1):
            v = rng.randrange(83)
            while v == r[-1]:
                v = rng.randrange(83)
            r.append(v)
        rows.append(r)
    # impose the eyes' own sharing structure: copy every equality the eyes show inside the shared spans
    return rows


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    t0 = time.time()
    rows = supp.eye_rows()
    lens = [len(r) for r in rows]
    plen = {nm: l - 1 for nm, l in zip(NAMES, lens)}
    S = prefix_spans(rows)
    pos = positions(lens, S)
    eye = supp.count_equal(rows, pos)
    tasks = [(r, c, n, plen, pos, S) for r in L.RULES for c in L.CELLS]
    tasks.sort(key=lambda t: t[0] != 'T3')
    with Pool(2) as pool:
        out = pool.map(task, tasks, chunksize=1)
    res = dict(n=n, positions=len(pos), eye_count=eye,
               spans={f'{NAMES[i]}/{NAMES[j]}': s for (i, j), s in S.items() if s != 2}, cells=[])
    for d in sorted(out, key=lambda d: (L.RULES.index(d['rule']), L.CELLS.index((d['lang'], d['A'], d['alloc'])))):
        cs = sorted(d['counts'])
        le = sum(c <= eye for c in cs)
        ge = sum(c >= eye for c in cs)
        res['cells'].append(dict(rule=d['rule'], lang=d['lang'], A=d['A'], alloc=d['alloc'], mean=sum(cs) / len(cs),
                                 q01=cs[len(cs) // 100], median=cs[len(cs) // 2], q99=cs[-len(cs) // 100],
                                 p_le=(le + 1) / (len(cs) + 1), p_ge=(ge + 1) / (len(cs) + 1)))
    # uniform labels; panels sharing an opening get identical glyphs there (copied from the eyes' tree by construction)
    rng = random.Random(758011)
    null = []
    for _ in range(4000):
        rr = uniform_packet(rng, lens, S)
        for (i, j), s in S.items():  # copy openings so the tree matches; spans are excluded from the count anyway
            for c in range(1, s + 1):
                if rows[i][c] == rows[j][c]:
                    rr[j][c] = rr[i][c]
        null.append(supp.count_equal(rr, pos))
    null.sort()
    res['uniform_null'] = dict(mean=sum(null) / len(null), q01=null[40], q99=null[-41],
                               p_ge_eye=(sum(c >= eye for c in null) + 1) / (len(null) + 1))
    for r in L.RULES:
        cells = [c for c in res['cells'] if c['rule'] == r]
        res.setdefault('rules', {})[r] = dict(p_le_max=max(c['p_le'] for c in cells), p_ge_max=max(c['p_ge'] for c in cells),
                                              mean_range=[round(min(c['mean'] for c in cells), 1),
                                                          round(max(c['mean'] for c in cells), 1)])
    res['seconds'] = round(time.time() - t0, 1)
    json.dump(res, open(L.OUT / 'crosstalk_sensitivity.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'cells'}, indent=1))
