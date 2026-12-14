"""W758F supplement S (crosstalk): nine panels from one common state, the eyes' copy structure, otherwise independent
Kalevala excerpts; count aligned equal glyphs between panels outside their shared spans. Compare with the eyes.
Usage: python -I supp.py [n]   (default 2000 packets per (rule, cell)). Two worker processes."""
import json
import random
import sys
import time
from multiprocessing import Pool
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import w758flib as L

NAMES = ['E1', 'W1', 'E2', 'W2', 'E3', 'W3', 'E4', 'W4', 'E5']
KEYS = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
SHARED = {('E1', 'W1'): 49, ('E1', 'E2'): 24, ('W1', 'E2'): 24, ('E4', 'E5'): 31, ('E4', 'W4'): 20, ('W4', 'E5'): 20}


def eye_rows():
    msg = json.loads(L.IN['messages.json'].read_bytes())['messages']
    return [msg[k]['values'] for k in KEYS]


ROWS_LEN = None


def pairs_positions(lens):
    """All (i, j, c) compared: clocks c in [S+1, min(len)-1] with S the pair's shared span (2 = the common 66,5)."""
    out = []
    for i in range(9):
        for j in range(i + 1, 9):
            S = SHARED.get((NAMES[i], NAMES[j]), 2)
            for c in range(S + 1, min(lens[i], lens[j])):
                out.append((i, j, c))
    return out


def count_equal(rows, pos):
    return sum(rows[i][c] == rows[j][c] for i, j, c in pos)


def excerpt(rng, text, n):
    o = rng.randrange(len(text) - n - 1)
    return list(text[o:o + n])


def substitute(rng, text, t, start, k):
    """t is the payload list (index 0 = clock 1). Replace clocks start..start+k-1 as in the edit model."""
    e = start - 1
    while True:
        r = rng.randrange(len(text) - k)
        rep = text[r:r + k]
        if rep[0] != t[e] and rep[-1] != t[e + k - 1]:
            break
    t[e:e + k] = rep


def plaintexts(rng, text, plen):
    P = {n: excerpt(rng, text, plen[n]) for n in NAMES}
    E1, E4 = P['E1'], P['E4']
    W1 = E1[:49]
    substitute(rng, text, W1, 25, 4)
    substitute(rng, text, W1, 33, 4)
    P['W1'] = W1 + P['W1'][49:]
    P['E2'] = E1[:24] + P['E2'][24:]
    E5 = E4[:31]
    substitute(rng, text, E5, 21, 4)
    substitute(rng, text, E5, 28, 1)
    P['E5'] = E5 + P['E5'][31:]
    P['W4'] = E4[:20] + P['W4'][20:]
    for n in NAMES:  # all nine share their first two letters (the common 66, 5)
        P[n][:2] = E1[:2]
    return P


def packet(rng, rule, lang, A, alloc, plen, pos):
    text, al = L.book(lang)
    while True:
        P = plaintexts(rng, text, plen)
        ctx = L.make_ctx(rng, lang, A, alloc)
        if any(x == y and len(ctx.PL[x]) == 1 for t in P.values() for x, y in zip(t, t[1:])):
            continue
        st0 = L.init_state(rule, ctx, rng)
        rows = []
        for n in NAMES:
            st = L.copy_state(rule, st0)
            rows.append([-1] + L.encode(rule, ctx, st, P[n]))  # index = clock (c0 external)
        return count_equal(rows, pos)


def task(arg):
    rule, (lang, A, alloc), n, plen, pos = arg
    rng = random.Random(f'758008/{rule}/{lang}/{A}/{alloc}')
    return dict(rule=rule, lang=lang, A=A, alloc=alloc, counts=[packet(rng, rule, lang, A, alloc, plen, pos) for _ in range(n)])


if __name__ == '__main__':
    n = int(sys.argv[1]) if len(sys.argv) > 1 else 2000
    t0 = time.time()
    rows = eye_rows()
    lens = [len(r) for r in rows]
    plen = {nm: l - 1 for nm, l in zip(NAMES, lens)}
    pos = pairs_positions(lens)
    tasks = [(r, c, n, plen, pos) for r in L.RULES for c in L.CELLS]
    tasks.sort(key=lambda t: t[0] != 'T3')
    with Pool(2) as pool:
        out = pool.map(task, tasks, chunksize=1)
    eye = count_equal(rows, pos)
    res = dict(n=n, positions=len(pos), eye_count=eye, seconds=None, cells=[])
    for d in sorted(out, key=lambda d: (L.RULES.index(d['rule']), L.CELLS.index((d['lang'], d['A'], d['alloc'])))):
        cs = sorted(d['counts'])
        le = sum(c <= eye for c in cs)
        res['cells'].append(dict(rule=d['rule'], lang=d['lang'], A=d['A'], alloc=d['alloc'],
                                 mean=sum(cs) / len(cs), q01=cs[len(cs) // 100], median=cs[len(cs) // 2],
                                 min=cs[0], n_le_eye=le, p_addone=(le + 1) / (len(cs) + 1)))
    # descriptive null: uniform labels with no adjacent doubles (expected rate 1/82 per compared clock is ~ that)
    rng = random.Random(758009)
    null = []
    for _ in range(2000):
        rr = []
        for l in lens:
            r = [-1]
            for _ in range(l - 1):
                v = rng.randrange(83)
                while v == r[-1]:
                    v = rng.randrange(83)
                r.append(v)
            rr.append(r)
        null.append(count_equal(rr, pos))
    null.sort()
    res['uniform_null'] = dict(mean=sum(null) / len(null), q01=null[20], q99=null[-21],
                               p_ge_eye=(sum(c >= eye for c in null) + 1) / (len(null) + 1),
                               p_le_eye=(sum(c <= eye for c in null) + 1) / (len(null) + 1))
    for r in L.RULES:
        cells = [c for c in res['cells'] if c['rule'] == r]
        pc = max(c['p_addone'] for c in cells)
        res.setdefault('rules', {})[r] = dict(corrected_p=pc, excluded=pc < 0.001,
                                              mean_range=[round(min(c['mean'] for c in cells), 1), round(max(c['mean'] for c in cells), 1)])
    res['seconds'] = round(time.time() - t0, 1)
    json.dump(res, open(L.OUT / 'crosstalk.json', 'w'), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != 'cells'}, indent=1))
