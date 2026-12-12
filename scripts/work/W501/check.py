"""Third scorer, independent of both native implementations."""
import sys
from collections import defaultdict
from source import MASK, OUT, TMP
from fractions import Fraction
from functools import lru_cache
from math import comb
from itertools import combinations

@lru_cache(None)
def expected(n,k):
    if k<2:
        return Fraction()
    return Fraction(sum((n-d)*comb(n-d-1,k-2) for d in range(3,min(n,10))),comb(n,k))

def tally(rows,cls):
    g = b = 0
    e = Fraction()
    for row in rows:
        at = [i for i,c in enumerate(row) if c in cls]
        g += max(len(at)-1,0)
        b += sum(3<=j-i<=9 for i,j in zip(at,at[1:]))
        e += expected(len(row),len(at))
    return g,b,e

def greedy(packet,mask=MASK,late=False):
    rows = [[row[i:j] for i,j in m] for row,m in zip(packet,mask)]
    chosen = []
    train = (0,0,0)
    for _ in range(6):
        best = -2
        pick = None
        for c in range(83):
            if c in chosen:
                continue
            g,b,e = tally(sum(rows[:4],[]),set(chosen+[c]))
            if g>=(1 if late and len(chosen)<5 else 6) and (b-e)/g>best:
                best = (b-e)/g
                pick = c
                train = g,b,e
        if pick is None:
            break
        chosen.append(pick)
    return chosen,train,tally(sum(rows[4:],[]),set(chosen) if len(chosen)==6 else set())

def load_cases(stem):
    cases = {}
    with (TMP/(stem+'.in')).open() as f:
        for line in f:
            name,i,n,*_ = line.split()
            packet,mask = [],[]
            for j in range(9):
                size,*tail = map(int,next(f).split())
                packet.append(tail[:size])
                mask.append(list(zip(tail[size+1::2],tail[size+2::2])))
            cases[name,int(i)] = packet,mask,int(n)
    return cases

def stats(stem,verify=True):
    cases = load_cases('forced' if stem.startswith('forced_') else {'late':'plants','late_eye':'eye','late_matched':'matched'}.get(stem,stem))
    scores = defaultdict(list)
    for line in (OUT/(stem+'.txt')).read_text().splitlines():
        arm,i,*s = line.split()
        packet,mask,n = cases.pop((arm,int(i)))
        picked = [int(x) for x in s[:6] if x!='-1']
        tr,te = [(int(s[j]),int(s[j+1]),float(s[j+2])) for j in (6,9)]
        ge,valid,none,attempts,worst = map(int,s[12:])
        if verify:
            if stem=='forced_known':
                a = list(range(6))
                rows = [[row[i:j] for i,j in m] for row,m in zip(packet,mask)]
                b,c = [tally(sum(side,[]),set(a)) for side in (rows[:4],rows[4:])]
                if b[0]<6:
                    a = []
            else:
                a,b,c = greedy(packet,mask,stem.startswith("late") or stem=="forced_late")
            assert a==picked and all(x[:2]==y[:2] and abs(x[2]-y[2])<1e-10
                                     for x,y in [(b,tr),(c,te)])
        p = (ge+1)/(n+1)
        call = te[0]>=10 and te[1]>te[2] and p<=.05
        scores[arm].append(dict(picked=picked,tr=tr,te=te,p=p,call=call,valid=valid,none=none,
                                attempts=attempts,worst=worst))
    assert not cases
    return scores

def summary(stem):
    for arm,a in stats(stem).items():
        print(arm,'calls,eligible,positive,null eligible,zero fit,max tries',
              sum(x['call'] for x in a),sum(x['te'][0]>=10 for x in a),
              sum(x['te'][1]>x['te'][2] for x in a),sum(x['valid'] for x in a),
              sum(x['none'] for x in a),max(x['worst'] for x in a))
        if stem=='eye':
            print(a)

if __name__=='__main__':
    for n in range(1,14):
        for k in range(n+1):
            t = sum(sum(3<=y-x<=9 for x,y in zip(a,a[1:])) for a in combinations(range(n),k))
            assert Fraction(t,comb(n,k))==expected(n,k)
    summary(sys.argv[1])
