"""Run from the root with python3 -B scripts/work/W488/screen.py."""
import hashlib
import itertools
import json
import random
import sys
import time
from pathlib import Path
import history as h
sys.path.insert(0, 'scripts/work/W478')
from trial import ABC, data, score, verses

OUT = Path('results/work/W488')
MENU = list(itertools.product(('SANGUINARIUM','SANGUISEXSANGUIS'), (1,-1), 'MPC'))


def decode(c,key,s,mode,corrupt=False):
    p = []
    m = len(key)
    for t,x in enumerate(c):
        if t < m:
            k = ABC.index(key[t]) + (corrupt and t==m-1)
        elif mode == 'C':
            k = c[t-m]
        else:
            k = p[t-m] + (c[t-1] if mode=='M' else 0)
        p.append((s*(x-k))%83)
    return p


def check(c,arm):
    p = decode(c,*arm)
    text = ''.join(ABC[x] for x in p)
    assert h.strands(c,*arm)==text
    assert h.encrypt(text,*arm)==c
    return text


def plants():
    assert ABC==h.A and len(set(ABC))==83
    books = [v[:900] for v in verses()]
    stats = []
    for arm in MENU:
        key,s,mode = arm
        m = len(key)
        for text in books:
            c = h.encrypt(text,*arm)
            assert check(c,arm)==text
            x = decode(c,*arm,corrupt=True)
            diff = {i:(a-ABC.index(b))%83 for i,(a,b) in enumerate(zip(x,text)) if ABC[a]!=b}
            pred = {t:(-s)**(k+1)%83 for k,t in enumerate(range(m-1,len(c),m))
                    if k==0 or mode!='C'}
            assert diff==pred
        # Rotate all 83 ranks through each position over five key lengths.
        for r in range(83):
            p = ''.join(ABC[(t+r)%83] for t in range(5*m))
            assert check(h.encrypt(p,*arm),arm)==p
            c = [(t+r)%83 for t in range(5*m)]
            check(c,arm)
        stats.append([len(diff),max(diff)])
    return stats


def pulse(c,arm):
    ref = decode(c,*arm)
    for j in range(len(c)):
        row = c.copy()
        row[j] = (row[j]+1)%83
        p = decode(row,*arm)
        assert [(a-b)%83 for a,b in zip(p,ref)] == h.impulse(len(c),j,len(arm[0]),*arm[1:])


def shuffle(packet,marker,case):
    rng = random.Random(int.from_bytes(hashlib.sha256(f'W488|N|{case}'.encode()).digest(),'big'))
    for c in packet:
        while True:
            row = c.copy()
            rng.shuffle(row)
            if row[0]!=marker and all(x!=y for x,y in zip(row,row[1:])):
                assert sorted(row)==sorted(c)
                yield row
                break


def evaluate(packet,raw,chart,actual=False):
    results = []
    for arm in MENU:
        texts = []
        for c,row in zip(packet,raw):
            text = check(c,arm)
            if actual:
                assert [row[0],66]+[chart[i] for i in h.encrypt(text,*arm)]==row
                pulse(c,arm)
            texts.append(text)
        length,i,j = score(texts)
        results.append(dict(arm=arm,run=length,panel=-i,start=-j,text=texts))
    return results


def main():
    start = time.perf_counter()
    controls = plants()
    raw,chart,packet = data()
    assert (raw,chart)==h.carrier()
    assert all(all(x!=y for x,y in zip(row,row[1:])) for row in raw)
    actual = evaluate(packet,raw,chart,True)
    obs = max(r['run'] for r in actual)
    best = None
    null = []
    for case in range(1,100):
        sample = list(shuffle(packet,chart.index(66),case))
        runs = evaluate(sample,raw,chart)
        null.append([r['run'] for r in runs])
        win = max(runs,key=lambda r:r['run'])
        if best is None or win['run']>best['run']:
            best = dict(win,case=case)
    summary = dict(lengths=list(map(len,packet)),corruption=controls,
                   p=(1+sum(max(r)>=obs for r in null))/100,
                   distinct=len(set(tuple(r['text']) for r in actual)))
    report = dict(summary=summary,actual=actual,best=best,null=null)
    (OUT/'screen.json').write_text(json.dumps(report,ensure_ascii=False,indent=1)+'\n')
    print(summary, time.perf_counter()-start)
    for r in actual+[best]:
        i,j = r['panel'],r['start']
        print(r['arm'],r.get('case',0),r['run'],h.NAMES[i],j,repr(r['text'][i][j:j+r['run']]))


if __name__=='__main__':
    main()
