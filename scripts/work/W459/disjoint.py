"""Nonoverlapping source fragments with disjoint training and held runos."""
import json
from time import perf_counter
from collections import Counter
import random
from plants import words, source, L, OUT
from host import strata, distribution
from replicate import independent, recurrence
from screen import MID


def fragments(src,lengths):
    start = 0
    out = [[] for _ in lengths]
    while True:
        row = []
        for n in lengths:
            seq = ''
            while len(seq)<n:
                if start==len(src):
                    return out
                seq += src[start][0]
                start += 1
            row.append(seq[:n])
        for group,text in zip(out,row):
            group.append(text)


def make(lang,rng):
    stats,src = source(lang)
    split = len(src)-len(words(lang,33)[1])
    columns = fragments(src[:split],L[:6])+fragments(src[split:],L[6:])
    for col in columns:
        rng.shuffle(col)
    print(lang,split,[len(c) for c in columns])
    for texts in zip(*columns):
        ranks = rng.sample(range(83),83)
        key = {c.upper():[k] for c,k in zip(stats['top'],ranks)}
        cnt = Counter(''.join(texts))
        letters = sorted(set(cnt)-set(key))
        rng.shuffle(letters)
        key.update({c:[] for c in letters})
        for x,c in zip(ranks[4:],(c for i in range(79) for c in letters if cnt[c]>i)):
            key[c].append(x)
        assert sorted(sum(key.values(),[]))==list(range(83))
        for mode in ('continuous','rotated'):
            rows = []
            phase = Counter()
            for s in texts:
                if mode=='rotated':
                    phase = Counter({c:rng.randrange(len(key[c])) for c in letters})
                a = []
                for c in s:
                    a.append(key[c][phase[c]%len(key[c])])
                    phase[c] += 1
                rows.append(a)
            yield mode,rows,ranks[:4],key


def combine(a,b):
    out = Counter()
    for i,x in a.items():
        for j,y in b.items():
            out[i+j] += x*y
    return out


def tail(a,k):
    return sum(x for i,x in a.items() if i>=k)/sum(a.values())


if __name__ == '__main__':
    begin = perf_counter()
    rng = random.Random(45910)
    report = {}
    for lang in ['EN','FI']:
        data = list(make(lang,rng))
        for mode in ('continuous','rotated'):
            for mask,mid in [('mask',MID),('full',[range(1,n-1) for n in L])]:
                totals = Counter()
                dist = Counter({0:1})
                for k,rows,res,key in data:
                    if k!=mode:
                        continue
                    totals['packets'] += 1
                    totals['incomplete'] += len(set(sum(rows,[])))!=83
                    totals['adjacent'] += any(x==y for a in rows for x,y in zip([66]+a,a))
                    args = rows,res,key,set(),mid,True
                    strata1 = list(strata(*args))
                    assert strata1==[(w,o) for _,w,o in independent(*args)]
                    obs = 0
                    packet = Counter({0:1})
                    for w,o in strata1:
                        obs += sum(o)
                        packet = combine(packet,recurrence(w,len(o)))
                    dist = combine(dist,packet)
                    totals['observed'] += obs
                    exposed = sum(any(rows[j][i] in res for i in mid[j]) for j in range(6,9))
                    totals['two'] += exposed>=2
                    totals['individual'] += tail(packet,obs)<=.05 and exposed>=2
                totals['expected'] = sum(k*v for k,v in dist.items())/sum(dist.values())
                totals['p'] = tail(dist,totals['observed'])
                label = lang+'_'+mode+'_'+mask
                report[label] = totals
                print(label,dict(totals))
    (OUT/'disjoint.json').write_text(json.dumps(report))
    print(perf_counter()-begin)
