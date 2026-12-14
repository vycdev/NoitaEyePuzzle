"""Independent scalar replay of the composite test and the target deck statistics."""
import csv
import json
import time
from itertools import combinations
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[3]
OUT = ROOT / 'results/work/W778'
TMP = ROOT / 'generated/work_W778'


def load(stem):
    return json.loads((OUT/(stem+'.json')).read_text())


def series():
    # Build c1 and c3 variants directly, without using the W778 libraries.
    names = ['east1', 'west1', 'east2', 'west2', 'east3', 'west3', 'east4', 'west4', 'east5']
    m = [{} for _ in names]
    with (ROOT / 'data/derived/trigrams.csv').open() as f:
        for x in csv.DictReader(f):
            m[names.index(x['message'])][int(x['index'])] = int(x['digits_base5'], 5)
    msgs = [[row[i] for i in range(len(row))] for row in m]
    decks = {}
    cards, s = list(range(83)), 234899046
    for i in reversed(range(1, 83)):
        s = 16807*s % 2147483647
        j = (2*s*i+2147483647)//4294967294
        cards[i], cards[j] = cards[j], cards[i]
        if i in (74, 1):
            decks['D9' if i == 74 else 'D'] = cards.copy()
    yield 'RF', msgs
    for name, B in decks.items():
        for frame in ('c1','c3','F2U0','F2U1','F3U0','F3U1'):
            st = 1 if frame.startswith(('c1','F3')) else 3
            vals = []
            for row in msgs:
                top = B[0] if st == 1 else row[2]
                tail = B[1:]
                if top in tail:
                    tail[tail.index(top)] = B[0]
                v = [None]*st
                for glyph in row[st:]:
                    if frame.startswith('c'):
                        r = sum(card != top for card in B[:B.index(glyph)])
                    else:
                        r = tail.index(glyph)
                        tail[r] = top
                        if frame.endswith('U1'):
                            tail = tail[r+1:] + tail[:r+1]
                    v.append(r)
                    top = glyph
                vals.append(v)
            yield name+'.'+frame, vals


def two_counts(vals, m):
    hits = set()
    for p, q in combinations(range(9), 2):
        diverged = False
        for c in range(1, min(len(m[p]), len(m[q]))):
            diverged |= m[p][c] != m[q][c]
            if ((p,q) == (0,1) and 25 <= c < 56) or (p >= 6 and 21 <= c < 43):
                continue
            if diverged and vals[p][c] == vals[q][c]:
                hits.add((p,q,c))
    return [len(hits), sum((p,q,c-1) in hits for p,q,c in hits)]


def replay():
    t0 = time.perf_counter()
    cal = load('calibration')['bands']
    ctl = load('controls')
    readers, histories = ctl['readers'], ctl['histories']
    starts = [1 if r.endswith(('c1','F3U0','F3U1')) else 3 for r in readers]
    memo = {}

    def dec(a, b):
        # Frame maximum sufficient by monotonicity of the tail.
        if (a,b) not in memo:
            p = []
            for h in histories:
                p.append(max(1 + sum(cal[f'{h}/{lang}/{s}']['A'][:k+1])
                             for s,k in ((1,a),(3,b)) if k >= 0 for lang in ['EN27','FI30']))
            f = [False]*4
            for n,i in enumerate(sorted(range(4), key=p.__getitem__)):
                if p[i]*(4-n) > 500:
                    break
                f[i] = True
            memo[a,b] = p,f
        return memo[a,b]

    def packet(row):
        return dec(*(max(k for s,k in zip(starts,row) if s == st) for st in (1,3)))

    def single(k, st):
        return dec(k,-1) if st == 1 else dec(-1,k)

    n = 0
    for typ, arr in np.load(TMP / 'nulls.npz').items():
        assert [sum(z) for z in zip(*(packet(v)[1] for v in arr[:,:,1].tolist()))] == ctl['nulls'][typ]['flags']
        for i, st in enumerate(starts):
            local = [single(k,st)[1] for k in arr[:,i,1].tolist() if k>=0]
            assert [sum(z) for z in zip(*local)] == ctl['nulls'][typ]['local'][i]
        n += len(arr)
    own = np.load(TMP/'own.npz')['counts']
    for h in range(4):
        for l in range(2):
            for i, st in enumerate(starts):
                a = own[h,l,i,:,:,1].tolist()
                assert sum(packet(row)[1][h] for row in a) == ctl['own_global'][h][l][i]
                assert sum(single(row[i],st)[1][h] for row in a) == ctl['own_local'][h][l][i]
                n += len(a)
    out = load('target')
    streams = dict(series())
    checks = {name:two_counts(v,streams['RF']) for name,v in streams.items()}
    assert checks == {k:v['counts'] for k,v in out['eyes'].items()}
    assert packet([checks[r][1] for r in readers]) == (out['raw'], out['flags'])
    result = dict(replayed=n, equalities=checks, seconds=time.perf_counter()-t0)
    (OUT/'replay.json').write_text(json.dumps(result)+'\n')
    print(result)


if __name__ == '__main__':
    replay()
