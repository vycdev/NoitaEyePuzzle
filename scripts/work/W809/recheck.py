"""Small independent Eye proof checker. Python standard library only."""
import csv
import json
import time
from pathlib import Path
from functools import lru_cache

ROOT=Path(__file__).resolve().parents[3]
DEST=ROOT/'results/work/W809'
P=2147483647
scale=10**9

def inputs():
    rows={x:[] for x in 'east1 west1 east2 west2 east3 west3 east4 west4 east5'.split()}
    with open(ROOT/'data/derived/trigrams.csv') as f:
        for record in csv.DictReader(f):
            a,b,c=map(int,record['digits_base5'])
            v=rows[record['message']]
            assert len(v)==int(record['index'])
            v.append((a*5+b)*5+c)
    return list(rows.values())

def observations(ws,j,f):
    B=list(range(83)); S=234899046
    for i in range((9,82,83)[j]):
        p=82-i
        S=(16807*S)%P
        h=(2*p*S+P)//(2*P)
        B[p],B[h]=B[h],B[p]
    assert B[74:]==[w[0] for w in ws]
    data=[]
    for w in ws:
        prior=B[0] if f==1 else w[f-1]
        state=S
        for c in w[f:]:
            state=16807*state%P
            deck=B.copy()
            deck.remove(prior)
            # d is the number of ranks AFTER the current glyph in the linear list.
            d=deck[::-1].index(c)
            x=B.index(prior)
            data.append((x,d,state))
            prior=c
    return data

def verify(data,row):
    L=row['length']
    order=[z[0] for z in row['levels']]
    assert sorted(order)==list(range(L))
    attempts=[0]*L; kept=[0]*L
    # Count the copies that must be AFTER b, independent of stored masks.
    @lru_cache(None)
    def after(state,m):
        if row['s']=='F':return m-1-(state*m)//P
        return m-1-(2*state*(m-1)+P)//(2*P)
    @lru_cache(120000)
    def charge(visits):
        if not visits:return scale//56
        points=sorted(visits)
        # Fill the positions after b in order. A gap of d accepts 0..d copies.
        for m in range(56,1,-1):
            prev=seen=0
            for d,t in points:
                q=after(t,m)
                if q<seen or q>seen+d-prev:break
                prev,seen=d,q
            else:
                if m-1<=seen+81-prev:return scale//m
        return scale
    groups=[[] for _ in range(L)]
    for x,d,t in data:groups[x%L].append((x,d,t))
    def visit(depth,known):
        assert depth<L
        r=order[depth]
        for w in range(81,-1,-1) if depth else (0,):
            attempts[depth]+=1
            buckets=known[:]
            for x,d,t in groups[r]:
                # Last d places are the complement after b. a=b+d+1.
                b=(x+w-d-1)%82
                buckets[b]=buckets[b]+((d,t),)
            total=sum(map(charge,buckets))
            if total<=37*scale:
                kept[depth]+=1
                visit(depth+1,buckets)
    visit(0,[()]*82)
    assert attempts==[z[1] for z in row['levels']] and kept==[z[2] for z in row['levels']]
    return sum(attempts),sum(kept)

def main():
    start=time.process_time()
    ws=inputs()
    rows=json.loads((DEST/'decision_eye.json').read_text())['rows']
    assert len(rows)==84
    expected={(j,f,s,l) for j in range(3) for f in (1,3) for s in 'RF' for l in range(2,9)}
    assert {(r['stop'],r['frame'],r['s'],r['length']) for r in rows}==expected
    checks=[]
    for row in rows:
        assert row['status']=='NO'
        checks.append(verify(observations(ws,row['stop'],row['frame']),row))
    print(len(checks),sum(x for x,y in checks),sum(y for x,y in checks),time.process_time()-start)
    (DEST/'recheck.json').write_text(json.dumps(dict(checked=checks,cpu=time.process_time()-start))+'\n')

if __name__=='__main__':main()
