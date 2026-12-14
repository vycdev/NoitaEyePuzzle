"""Exact order counts for U-fast witnesses; no key reconstruction."""
from itertools import product, permutations
from math import factorial
import subprocess
import json
import time
from trial import OUT,eyes,ALPHABET,U,V,rng,rectangle


def solve(jobs):
    data = []
    for n,rules in jobs:
        data.append(f'{n} {len(rules)}')
        data.extend(' '.join(map(str,row)) for row in sorted(rules))
    proc = subprocess.run(['generated/work_W658/orders'],input='\n'.join(data)+'\n',
                          text=True,stdout=subprocess.PIPE,check=True)
    got = list(map(int,proc.stdout.split()))
    assert len(got)==len(jobs)
    return got


def witness(rows,length,both):
    allowed = {i for i,c in enumerate(ALPHABET) if c==' ' or c.isalpha()}
    rules = set()
    for off,s in product([0,96],[1,-1]):
        k = [[s*(ord(u)-64+off)*(ord(v)-64+off) for v in V] for u in U]
        for row in rows:
            viable = [{j for j,x in enumerate(k[t%8]) if (y-prev-x)%83 in allowed}
                      for t,(prev,y) in enumerate(zip([66]+row,row))]
            for t in range(len(row)+1-length):
                slot = t//8
                parts = [set.intersection(*viable[max(t,i*8):min(t+length,i*8+8)])
                         for i in range(slot,(t+length-1)//8+1)]
                for word in product(*parts):
                    if len(set(word))<len(word):
                        continue
                    assert len(word) in [2,3]
                    tail = (-1,) if len(word)==2 else ()
                    rules.add((slot,)+word+tail)
                    if both:
                        rules.add((18-slot-len(word),)+word[::-1]+tail)
    return rules


def hit(p,rules):
    return any((i,x,y,-1) in rules or
               (i+2<len(p) and (i,x,y,p[i+2]) in rules)
               for i,(x,y) in enumerate(zip(p,p[1:])))


def longest(rows,v):
    best=0
    for code,sign in product('1a','+-'):
        k=rectangle('FU'+code+sign,v)
        for row in rows:
            prev=66
            run=0
            for y,z in zip(row,k):
                c=ALPHABET[(y-z-prev)%83]
                run=run+1 if c.isalpha() or c==' ' else 0
                best=max(best,run)
                prev=y
    return best


def main():
    start=time.monotonic()
    g=rng('orderDP',1)
    tiny=[]
    for n in range(3,9):
        for size in [0,n,3*n,10*n]:
            rules=set()
            for j in range(size):
                a,b,c=g.sample(range(n),3)
                rules.add((g.randrange(n-2),a,b,c) if j%2 else (g.randrange(n-1),a,b,-1))
            tiny.append((n,rules))
    for (n,rules),answer in zip(tiny,solve(tiny)):
        assert answer==sum(not hit(p,rules) for p in permutations(range(n)))
    rows,h,_=eyes()
    assert h==66
    jobs=[(18,witness(rows,k,k>=14)) for k in range(12,16)]
    orders=json.loads((OUT/'trial.json').read_text())['orders']
    for v in [V,V[::-1]]+orders:
        p=[V.index(c) for c in v]
        forward=longest(rows,v)
        both=max(forward,longest(rows,v[::-1]))
        for k,(_,rules) in enumerate(jobs,12):
            assert hit(p,rules)==((both if k>=14 else forward)>=k)
    results={}
    for k,((n,rules),miss) in enumerate(zip(jobs,solve(jobs)),12):
        total=factorial(n)
        assert 0<=miss<=total
        pairs=sum(c==-1 for _,_,_,c in rules)
        results[k]=dict(pairs=pairs,triples=len(rules)-pairs,avoid=miss,total=total,
                        qualifying=total-miss,fraction=(total-miss)/total)
    print(results)
    elapsed=time.monotonic()-start
    print(elapsed)
    (OUT/'orders.json').write_text(json.dumps(dict(seconds=elapsed,results=results),indent=2)+'\n')


if __name__=='__main__':
    main()
