"""Separate CSV-only reconstruction. Use collision counts and all-pair checks."""
import csv
import hashlib
import itertools as it
import json
import random
import time
from collections import Counter
from pathlib import Path

OUT = Path('results/work/W560')
W = 'PLEASE JUST TAKE US ALL HOME'.split()


def read():
    wire = {}
    for r in csv.DictReader(open('data/derived/trigrams.csv')):
        p = r['message'][0].upper()+r['message'][-1]
        if int(r['index'])>=2:
            wire.setdefault(p,[]).append(int(r['value']))
    return wire


def routes():
    for order in ['E1 W1 E2 W2 E3 W3 E4 W4 E5','E1 E2 E3 E4 E5 W1 W2 W3 W4']:
        a = order.split()
        for rev in [False,True]:
            for i in range(4):
                yield tuple(a[i:i+6])
            a.reverse()


def collisions(x):
    return sum(c*(c-1)//2 for c in Counter(x).values())


def windows(b,ps,end,d,words):
    for p,w in zip(ps,words):
        a = b[p][::-1] if end else b[p]
        x = a[d:d+len(w)]
        yield x[::-1] if end else x


def check(b):
    summary = json.loads((OUT/'primary.json').read_text())
    rows = list(csv.DictReader(open(OUT/'placements.csv')))
    table = list(csv.DictReader(open(OUT/'orders.csv')))
    assert len(table)==720 and len(rows)==832
    # For each geometry, score the 720 orders via a within/between slot decomposition.
    totals = [Counter() for _ in table]
    orders = list(it.permutations(W))
    for k,(ps,end,d,double) in enumerate(it.product(routes(),[False,True],range(13),['ALl','AL'])):
        labels = [double if w=='ALL' else w for w in W]
        slices = [[tuple(next(windows(b,[p],end,d,[w]))) for w in labels] for p in ps]
        def dist(t,x):
            return collisions(t)+collisions(x)-2*collisions(zip(t,x))
        single = [[dist(w,x) for w,x in zip(labels,row)] for row in slices]
        cross = {}
        for i,j in it.combinations(range(6),2):
            for u,v in it.permutations(range(6),2):
                score = dist(labels[u]+labels[v],slices[i][u]+slices[j][v])
                cross[i,j,u,v] = score-single[i][u]-single[j][v]
        for z,a in enumerate(it.permutations(range(6))):
            s = sum(single[i][u] for i,u in enumerate(a))
            s += sum(cross[i,j,a[i],a[j]] for i,j in it.combinations(range(6),2))
            totals[z][s]+=1
            if z==0:
                x = sum((slices[i][i] for i in range(6)),())
                t = ''.join(labels)
                bad = [(i,j) for i,j in it.combinations(range(len(t)),2)
                       if (x[i]==x[j])!=(t[i]==t[j])]
                r = rows[k]
                assert s==len(bad)==int(r['misses'])
                assert (bad[0] if bad else ('',''))==tuple(int(r[c]) if r[c] else ''
                                                          for c in ('first_i','first_j'))
                assert r['panels']=='-'.join(ps) and r['form']==double
                assert r['edge']==('end' if end else 'start') and int(r['skip'])==d
                assert list(map(int,r['body_starts'].split(',')))==[
                    len(b[p])+1-d-len(w) if end else d+1 for p,w in zip(ps,labels)]
    for o,h,row in zip(orders,totals,table):
        assert row['order']==' '.join(o)
        assert [int(row[c]) for c in ('placements','hits','minimum','ties_at_minimum')]==[
            sum(h.values()),h[0],min(h),h[min(h)]]
    assert totals[0]==Counter({int(k):v for k,v in summary['distances'].items()})
    return summary


def nulls(b):
    hist = Counter()
    for i in range(999):
        r = random.Random(int(hashlib.sha256(f'W560|N1|{i}'.encode()).hexdigest(),16))
        y = {}
        for p in 'E1 W1 E2 W2 E3 W3 E4 W4 E5'.split():
            a = b[p].copy()
            r.shuffle(a)
            while a[0]==66 or any(u==v for u,v in zip(a,a[1:])):
                r.shuffle(a)
            y[p] = a
        count = 0
        for ps,end,d in it.product(routes(),[False,True],range(13)):
            first = next(windows(y,ps,end,d,W))
            if first[2]!=first[5]:
                continue
            for form in ('AL','ALl'):
                ws = W[:4]+[form,W[5]]
                x = sum(windows(y,ps,end,d,ws),[])
                t = ''.join(ws)
                count += all((x[i]==x[j])==(t[i]==t[j]) for i,j in it.combinations(range(len(t)),2))
        hist[str(count)]+=1
    return hist


if __name__=='__main__':
    start = time.monotonic()
    b = read()
    summary = check(b)
    assert nulls(b)==summary['N1_hits']
    print('Replay OK',time.monotonic()-start)
