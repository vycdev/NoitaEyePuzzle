"""Count the title-null event exactly without decoding or returning any alternate key."""
from collections import Counter
from functools import lru_cache, reduce
from itertools import product, permutations
from fractions import Fraction
from operator import mul
from math import factorial
import time, json
import trial570 as t
import replay as r

def boxes(xs,k,width):
    letters=sorted(set(k))
    m=len(k)
    allow=[sum(1<<j for j,c in enumerate(letters)
               if t.pat.fullmatch(t.A[(i-t.A.index(c))%83])) for i in range(83)]
    constraints=set()
    for b,x in product(t.routes,xs):
        v=[allow[x[i]] for i in t.inverse(len(x),b)]
        for s in range(len(x)-width+1):
            masks=[(1<<len(letters))-1]*m
            for j in range(s,s+width):
                masks[j%m]&=v[j]
                if not masks[j%m]: break
            else:
                constraints.add(tuple(masks))
    return sorted(constraints)

def number(counts):
    return factorial(sum(counts))//reduce(mul,map(factorial,counts),1)

def live_dp(k,patterns):
    counts=tuple(k.count(c) for c in sorted(set(k)))
    all_live=(1<<len(patterns))-1
    test=[[sum(1<<j for j,row in enumerate(patterns) if row[i]>>a&1)
           for a in range(len(counts))] for i in range(len(k))]
    test.sort(key=lambda col:sum(bin(x).count('1') for x in col))
    @lru_cache(None)
    def visit(left,mask):
        if not mask: return 0
        if not sum(left): return 1
        col=test[len(k)-sum(left)]
        total=0
        for a,v in enumerate(left):
            if v and mask&col[a]:
                total+=visit(left[:a]+(v-1,)+left[a+1:],mask&col[a])
        return total
    result=visit(counts,all_live)
    size=visit.cache_info().currsize
    visit.cache_clear()
    return result,size

def other_boxes(xs,k,width):
    # Scatter physical indices and test individual character classes by direct addition.
    m=len(k)
    eligible={i:set() for i in range(83)}
    for c in k:
        for j,y in enumerate(r.alphabet):
            if y.isalpha() or y==' ':
                eligible[(j+ord(c)-65)%83].add(c)
    result=set()
    for x in xs:
        for b in t.routes:
            v=[None]*len(x)
            for i,z in zip(t.route(len(x),b),x): v[i]=eligible[z]
            for s in range(len(x)-width+1):
                row=tuple(frozenset.intersection(frozenset(k),*v[s+(j-s)%m:s+width:m]) for j in range(m))
                if all(row): result.add(row)
    return result

def half(k,constraints):
    # For each partition of letters, form histograms of compatible windows per half.
    letters=sorted(set(k))
    full=tuple(k.count(c) for c in letters)
    width=len(k)//2
    table=[{c:sum(1<<i for i,row in enumerate(constraints) if c in row[j])
            for c in letters} for j in range(len(k))]
    def histogram(start,counts):
        hist=Counter()
        rem=list(counts)
        def walk(i,bits):
            if i==start+sum(counts):
                hist[bits]+=1
                return
            for j,c in enumerate(letters):
                if rem[j] and bits&table[i][c]:
                    rem[j]-=1
                    walk(i+1,bits&table[i][c])
                    rem[j]+=1
        walk(start,(1<<len(constraints))-1)
        return hist
    hits=total=0
    for a in product(*(range(v+1) for v in full)):
        if sum(a)!=width: continue
        b=tuple(v-u for u,v in zip(a,full))
        total+=number(a)*number(b)
        x=histogram(0,a)
        if not x: continue
        y=histogram(width,b)
        hits+=sum(n*l for p,n in x.items() for q,l in y.items() if p&q)
    return hits,total

def main():
    before=time.monotonic()
    report=json.loads((t.out/'screen.json').read_text())
    width=max(row['score'] for row in report['actual'])
    xs=r.source()
    miss=Fraction(1)
    records=[]
    decisions=[False]*199
    for idx,k in enumerate(t.keys):
        a=boxes(xs,k,width)
        b=other_boxes(xs,k,width)
        letters=sorted(set(k))
        assert a==sorted(tuple(sum(1<<letters.index(c) for c in group) for group in row) for row in b)
        count,n=live_dp(k,a)
        print(k,len(a),count,n,flush=True)
        other,total=half(k,list(b))
        assert count==other and total==number(Counter(k).values())
        if len(k)==6:
            assert count==sum(any(all(c in group for c,group in zip(w,row)) for row in b)
                              for w in set(permutations(k)))
        for i in range(199):
            w=r.draw(xs,'Title',i)[1][idx]
            decisions[i]|=any(all(c in group for c,group in zip(w,row)) for row in b)
        records.append(dict(key=k,boxes=len(a),states=n,count=count,total=total,p=count/total))
        miss*=Fraction(total-count,total)
    assert decisions==[row['score']>=width for row in report['Title']['summary']]
    d=dict(rows=records,exact=str(1-miss),p=float(1-miss),seconds=time.monotonic()-before)
    print(d)
    (t.out/'exact.json').write_text(json.dumps(d)+'\n')

if __name__=='__main__': main()
