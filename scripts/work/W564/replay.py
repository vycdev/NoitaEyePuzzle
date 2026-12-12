"""Reproduce the two primary maxima and test delay specificity."""
import csv
import json
import random
import time
from collections import Counter
from hashlib import sha256
import trial as t


def shuffle(seq, rd, take=None):
    pool = list(seq)
    if take:
        out = []
        for i in range(take):
            j = rd.randrange(len(pool))
            out.append(pool[j])
            pool[j] = pool[-1]
            pool.pop()
        return out
    for i in range(len(pool)-1,0,-1):
        j = rd.randrange(i+1)
        pool[i], pool[j] = pool[j],pool[i]
    return pool


def draw(arm, case, rows):
    rd = random.Random(int(sha256(('W564|%s|%d'%(arm,case)).encode()).hexdigest(),16))
    if arm=='Delay':
        return shuffle([(i,j) for i in range(1,40) for j in range(i+1,41) if i!=4 or j!=33],rd,199)
    if arm=='Chart':
        tab = shuffle([i for i in range(83) if i!=66],rd)
        tab.insert(66,66)
        return [[tab[c] for c in row] for row in rows]
    k = 23 if arm=='Prefix' else 0
    out = []
    for row in rows:
        while True:
            new = row[:k]+shuffle(row[k:],rd)
            if all(x!=y for x,y in zip([66]+new,new)):
                out.append(new)
                break
    return out


def scatter(row, rule, d):
    typ,a,b = rule
    s,l = d
    n = len(row)
    v = row+[0]*l
    for j in range(l):
        v[j] -= (273%83)*(b+(a if j<s else 0))
    for j,c in enumerate(row):
        v[j] %= 83
        w = v[j] if typ=='P' else c
        v[j+s] -= a*w
        v[j+l] -= b*w
    return v[:n]


def check(rows,d):
    best = [(-1,)]*3
    for r,rule in enumerate(t.M):
        lengths = [[],[]]
        for j,c in enumerate(rows):
            p = scatter(c, rule,d)
            assert p == t.transform(c,rule,d)
            x = ''.join(t.A[i] for i in p)
            for k,start in enumerate([0,66]):
                peak = (0,-j,-start)
                run = 0
                for idx in range(start,len(x)):
                    if x[idx]==' ' or x[idx].isalpha():
                        run += 1
                        if run>peak[0]:
                            peak = (run,-j,run-1-idx)
                    else:
                        run = 0
                ref = max(((len(m[0]),-j,-m.start()) for m in t.base558.PAT.finditer(x,start)),default=(0,-j,-start))
                assert peak==ref
                lengths[k].append(peak)
        for k,entry in enumerate([max(lengths[0]),max(lengths[1]),sorted(lengths[1],reverse=True)[2]]):
            best[k] = max(best[k],(entry[0],-r,*entry[1:]))
    return best


def main():
    start = time.perf_counter()
    saved = json.loads((t.DEST/'screen.json').read_text())
    with open('data/derived/trigrams.csv') as f:
        panels = {}
        for r in csv.DictReader(f):
            if int(r['index']):
                panels.setdefault(r['message'],[]).append(int(r['digits_base5'],5))
    chart = sorted(set(sum(panels.values(),[])))
    rows = [[chart.index(v) for v in x[1:]] for x in panels.values()]
    assert rows == t.base558.packet()[2]
    actual = check(rows,t.D)
    assert list(actual[0]) == max(saved['actual'])[:4]
    print('actual',actual)
    delays = draw('Delay',0,rows)
    assert list(map(list,delays)) == saved['delays']
    results = dict(actual=actual)
    for arm in ['N1','Delay','Chart','Prefix','All','Short','Long']:
        cases = []
        pairs = {'Delay':delays,'All':t.PAIRS,'Short':[d for d in t.PAIRS if d[0]==4],
                 'Long':[d for d in t.PAIRS if d[1]==33]}.get(arm,[t.D]*199)
        for i,d in enumerate(pairs):
            x = draw(arm,i,rows) if arm in ['N1','Chart','Prefix'] else rows
            peaks = check(x,d)
            if arm in ('N1','Delay'):
                assert list(peaks[0]) == saved[arm]['rows'][i]
            cases.append(peaks)
        peak = max(range(len(cases)), key=lambda i: cases[i][0])
        x = draw(arm,peak,rows) if arm in ['N1','Chart','Prefix'] else rows
        w = max(t.score(x,pairs[peak],True))
        assert w[:4] == cases[peak][0]
        if arm in ('N1','Delay'):
            assert w[4] == saved[arm]['text'] and peak==saved[arm]['peak']
        elif arm in ('All','Chart','Prefix'):
            t.show(w)
        hist = [Counter(v[k][0] for v in cases) for k in range(3)]
        counts = [(sum(v for z,v in h.items() if z>obs[0]),h[obs[0]]) for h,obs in zip(hist,actual)]
        print(arm, len(cases), counts, peak, pairs[peak], w[:4],flush=True)
        results[arm] = dict(hist=hist,counts=counts,peak=peak,pair=pairs[peak],winner=w[:4])
    results['same'] = [l for l in range(5,41) if scatter(rows[7],t.M[2],(4,l))[7:22] == scatter(rows[7],t.M[2],t.D)[7:22]]
    results['seconds'] = time.perf_counter()-start
    print(results['same'], results['seconds'])
    (t.DEST/'specificity.json').write_text(json.dumps(results)+'\n')


if __name__=='__main__':
    main()
