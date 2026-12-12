"""Parity-stratified controls plus independent pair-set menu replay."""
from collections import Counter, defaultdict
from itertools import combinations
import csv
import json
import time
from log import OUT, NAMES, L, cases, rng, null, replay, scan


def csv_packet():
    raw=defaultdict(list)
    with open('data/derived/trigrams.csv') as f:
        for r in csv.DictReader(f):
            v=raw[r['message']]
            assert int(r['index'])==len(v)
            v.append(int(r['digits_base5'],5))
    rows=[raw[('east' if n[0]=='E' else 'west')+n[1]][1:] for n in NAMES]
    assert list(map(len,rows))==L and {v[0] for v in rows}=={66}
    abc=sorted(set(sum(rows,[])))
    return [[abc.index(x) for x in v] for v in rows]


def shuffle(i):
    d=cases()
    r=rng('parity',i)
    for a in d['short'][0],d['full'][0],d['short'][1]:
        for j in [0,1]:
            slots=[p for p in range(j,len(a),2) if a[p]!='LANGUAGE']
            ws=[a[p] for p in slots]
            r.shuffle(ws)
            for p,w in zip(slots,ws):
                a[p]=w
    assert d['full'][1] is d['short'][1]
    return d


def pairs(v):
    where=defaultdict(list)
    for i,x in enumerate(v):
        where[x].append(i)
    return {p for ids in where.values() for p in combinations(ids,2)}


def menu(d,parts,parity,burden):
    total=hits=0
    for name,(a,b) in parts.items():
        ws=a+b
        t=replay(' '.join(ws))
        target=pairs(t)
        burden[name][len(target)]+=1
        for word,c in Counter(ws).items():
            if c>1:
                assert c==2
                ix=[str(j%2) for j,w in enumerate(ws) if w==word]
                parity[name][word][''.join(ix)]+=1
        for v in d:
            for end in range(len(t),len(v)):
                total+=1
                hits+=pairs(v[end-len(t)+1:end+1])==target
        m=sum(map(len,a))
        for left,right in zip(d,d[1:]):
            obs=left[1:][-m:]+right[1:][:len(t)-m]
            if len(obs)==len(t):
                total+=1
                hits+=pairs(obs)==target
    assert total==25
    return hits


if __name__=='__main__':
    start=time.monotonic()
    d=csv_packet()
    out={}
    for arm in ['actual','N1','words','parity']:
        parity=defaultdict(lambda:defaultdict(Counter))
        burden=defaultdict(Counter)
        hist=Counter()
        for i in range(1 if arm=='actual' else 999):
            v=null(d,i) if arm=='N1' else d
            parts=shuffle(i) if arm=='parity' else cases(i if arm=='words' else None)
            h=menu(v,parts,parity,burden)
            if arm=='parity':
                for name,(a,b) in cases().items():
                    assert Counter(replay(' '.join(a+b)))==Counter(replay(' '.join(sum(parts[name],[]))))
                assert h==scan(v,parts)
            hist[h]+=1
        if arm!='parity':
            original=json.loads((OUT/'test.json').read_text())
            assert (hist==Counter([original['hits']]) if arm=='actual'
                    else {str(x):n for x,n in hist.items()}==original[arm]['hist'])
        out[arm]=dict(hits=hist,parity=parity,pairs=burden)
        print(arm,hist,{k:(min(z),max(z)) for k,z in burden.items()},flush=True)
    out['seconds']=time.monotonic()-start
    (OUT/'control.json').write_text(json.dumps(out,indent=2)+'\n')
