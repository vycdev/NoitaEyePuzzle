"""Run from repository root with python3 -B scripts/work/W564/trial.py."""
import hashlib
import json
import random
import sys
import time
from itertools import product, combinations
from math import comb
from pathlib import Path
from collections import Counter
import struct

sys.path.insert(1, 'scripts/work')
from W558 import trial as base558

A = base558.A
M = list(product('CP', (-1, 1), (-1, 1)))
D = (4, 33)
PAIRS = [d for d in combinations(range(1, 41), 2) if d != D]
DEST = Path('results/work/W564')
NAMES = 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split()
L = [i for i, x in enumerate(A) if x.isalpha() or x == ' ']


def rng(arm, i):
    return random.Random(int.from_bytes(hashlib.sha256(f'W564|{arm}|{i}'.encode()).digest(), 'big'))


def transform(x, rule, d=D, enc=False, seed=24):
    kind, a, b = rule
    u, v = d
    y = []
    z = y if (kind == 'C') == enc else x
    for t, w in enumerate(x):
        shift = a*(z[t-u] if t >= u else seed) + b*(z[t-v] if t >= v else seed)
        y.append((w + shift if enc else w - shift) % 83)
    return y


def matrix(n, rule, d=D, enc=False):
    """Columns are input coefficients followed by the coefficient of prehistory."""
    kind, a, b = rule
    s, l = d
    h = [0]*n
    sign = 1 if enc else -1
    recursive = (kind == 'P' and not enc) or (kind == 'C' and enc)
    for i in range((n-1)//s+1):
        for j in range((n-1-s*i)//l+1):
            if recursive or i+j <= 1:
                h[s*i+l*j] += comb(i+j, i)*(sign*a)**i*(sign*b)**j % 83
    h = [x%83 for x in h]
    forcing = [sign*(a*(k<s) + b*(k<l))%83 for k in range(n)]
    kernel = pack(h)
    return kernel, convolve(kernel, forcing) if recursive else forcing, h


# Kronecker substitution. 135 * 82**2 < 2**32, so no carries.
def pack(x):
    return int.from_bytes(struct.pack(f'<{len(x)}I', *x),'little')


def convolve(kernel,x):
    data = (kernel*pack(x)).to_bytes(4*(135+len(x)), 'little')
    return [v%83 for v in struct.unpack_from(f'<{len(x)}I',data)]


def apply(mat, x, seed=24):
    return [(v+seed*b)%83 for v,b in zip(convolve(mat[0],x),mat[1])]


def controls():
    count = 0
    proofs = []
    for r, rule in enumerate(M):
        for enc in (False, True):
            mat = matrix(135, rule, enc=enc)
            for k in range(136):
                x = [int(i == k) for i in range(135)]
                assert transform(x, rule, enc=enc, seed=int(k==135)) == (mat[1] if k==135 else [0]*k+mat[2][:135-k])
            proofs.append(dict(rule=rule, enc=enc, impulse=mat[2][:70], seed=mat[1][:70]))
        for text in [None, *base558.verse()]:
            pos = 0
            rnd = rng('Rank', r)
            for length in base558.LENS:
                n = length-1
                while True:
                    if text is None:
                        p = rnd.sample(range(83), 83) + rnd.choices(range(83), k=n-83)
                    else:
                        p = text[pos:pos+n]
                        pos += 1
                        assert len(p) == n
                    c = transform(p, rule, enc=True)
                    if base558.legal(c):
                        break
                pos += n-1
                assert transform(c, rule) == p
                assert apply(matrix(n,rule), c) == p and apply(matrix(n,rule,enc=True), p) == c
                y = base558.damage(c, n//2)
                assert base558.legal(y) and transform(y, rule) != p
                assert transform(y,rule) == apply(matrix(n,rule),y)
                count += 1
    return count, proofs


def score(x, d=D, verify=False):
    rows = []
    for i, rule in enumerate(M):
        if verify:
            inv = matrix(135, rule, d)
            fwd = matrix(135, rule, d, True)
        group = []
        best = (0,0,0)
        for j, c in enumerate(x):
            p = transform(c, rule, d)
            if verify:
                assert apply(inv,c) == p and apply(fwd,p) == c
            text = ''.join(map(A.__getitem__,p))
            group.append(text)
            for m in base558.PAT.finditer(text):
                best = max(best, (len(m[0]), -j, -m.start()))
        rows.append((best[0], -i, best[1], best[2], group))
    return rows


def show(row):
    print(row[:4])
    for name,p in zip(NAMES,row[4]):
        print(name, '|'+p+'|')


def run():
    start = time.perf_counter()
    count, proofs = controls()
    raw, chart, x = base558.packet()
    assert all(map(base558.legal,x))
    actual = score(x, verify=True)
    for row in actual:
        show(row)
        fwd = matrix(135,M[-row[1]],enc=True)
        for v,p in zip(raw,row[4]):
            assert v == v[:2]+[chart[j] for j in apply(fwd,list(map(A.index,p)))]
    record = dict(alphabet=A, rules=M, legal_panels=count, checks=proofs, actual=actual)
    delays = rng('Delay',0).sample(PAIRS,199)
    for arm in ['N1','Delay']:
        trials = []
        for i in range(199):
            rd = rng(arm,i)
            xx = [base558.shuffled(c,rd) for c in x] if arm=='N1' else x
            d = delays[i] if arm=='Delay' else D
            trials.append(max(score(xx,d,True)))
        peak = max(range(199),key=lambda j: trials[j][:4])
        k = sum(t[0] >= max(actual)[0] for t in trials)
        print(arm,peak,k,Counter(t[0] for t in trials))
        show(trials[peak])
        record[arm] = dict(rows=[t[:4] for t in trials],peak=peak,text=trials[peak][4],exceed=k)
    record['delays'] = delays
    record['seconds'] = time.perf_counter()-start
    print(record['seconds'])
    (DEST/'screen.json').write_text(json.dumps(record,ensure_ascii=False)+'\n')


if __name__ == '__main__':
    run()
