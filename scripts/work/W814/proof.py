"""Standalone 20-position check, standard Python only. Does not read search results."""
import csv
import json
import random
import time
from pathlib import Path
from collections import Counter

root=Path(__file__).resolve().parents[3]
P=2147483647
N=83
identity=tuple(range(N))

def shuffle(start,count):
    d=list(identity)
    for k in range(1,count+1):
        i=N-k
        s=234899046*pow(16807,start+k,P)%P
        j,r=divmod(i*s,P)
        j+=2*r>P
        d[i],d[j]=d[j],d[i]
    return tuple(d)

def laws():
    for stop in (9,82,83):
        b=shuffle(0,stop)
        assert b[74:]==(50,80,36,76,63,34,27,77,33)
        s=shuffle(stop,82)
        q=shuffle(stop+82,82)
        yield b,tuple(s.index(i) for i in identity),q
        yield b,s,q

def prefixes():
    a,b=[],[]
    with (root/'data/derived/trigrams.csv').open() as f:
        for x in csv.DictReader(f):
            h=x['message']
            if h not in ('east1','east3'): continue
            row=a if h=='east1' else b
            if len(row)>=(12 if h=='east1' else 10): continue
            assert int(x['index'])==len(row)
            i,j,k=map(int,x['digits_base5'])
            row.append(i*25+j*5+k)
    assert [a[0],b[0]]==[50,63] and len(a)==12 and len(b)==10
    return a[1:],b[1:]

def paths(row,b,advance,q,d):
    # State = still requested card locations, used readers, forbidden readers.
    states={(tuple(b.index(g) for g in row),0,0)}
    while states:
        other=set()
        for v,used,banned in states:
            r=v[0]
            readers=used|(1<<r)
            if readers&banned: continue
            moved=tuple(advance[j] for j in v)
            x,y=q[r],q[(r+d)%N]
            for locations in [moved,tuple(y if j==x else x if j==y else j for j in moved)]:
                forbid=banned|(1<<locations[0])
                if not readers&forbid:
                    other.add((locations[1:],readers,forbid))
        states=other
        if not states or not next(iter(states))[0]: break
    return [(u,z) for _,u,z in states]

def check(rows,head):
    counts=[]
    for base,motion,q in laws():
        b=tuple(base[i] for i in head)+base[74:]
        for skip in [0,2]:
            c=Counter()
            for d in range(1,N):
                a,e=(paths(w[skip:],b,motion,q,d) for w in rows)
                if not a and not e: c['neither']+=1
                elif not a: c['E1 fails']+=1
                elif not e: c['E3 fails']+=1
                elif any(not (u|v)&(x|y) for u,x in a for v,y in e): c['possible']+=1
                else: c['joint only']+=1
            assert sum(c.values())==82
            counts.append(c)
    return counts

def main():
    rows=prefixes()
    seed=random.Random(814).getrandbits(128)
    result={'prefixes':rows,'packets':{}}
    for arm,n in [('label',83),('head',74),('eye',0)]:
        for i in range(8 if n else 1):
            t=time.process_time()
            name=arm+str(i) if n else arm
            p=random.Random(f'814/{seed}/{name}').sample(range(n),n)
            w=[[p[x] for x in row] for row in rows] if n==83 else rows
            counts=check(w,p if n==74 else range(74))
            all_counts=sum(counts,Counter())
            result['packets'][name]=dict(counts=all_counts,cpu=time.process_time()-t)
            if not n:
                result['base']=counts
                assert not all_counts['possible']
            print(name,all_counts,flush=True)
    (root/'results/work/W814/proof.json').write_text(json.dumps(result,separators=(',',':'))+'\n')

if __name__=='__main__': main()
