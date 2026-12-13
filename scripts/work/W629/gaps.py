"""Gaps between word slots and an upper bound with arbitrary insertions."""
from collections import Counter, defaultdict
from itertools import combinations, permutations
import time, json
from replay import data, orders, pattern, intro, tail, failure, OUT


def lcs(a,b):
    row=[0]*(len(b)+1)
    for x in a:
        new=[0]
        for j,y in enumerate(b):
            new.append(row[j]+1 if x==y else max(row[j+1],new[-1]))
        row=new
    # Bit j encodes the increase from column j to j+1.
    masks=Counter()
    for j,y in enumerate(b): masks[y]|=1<<j
    bits=0
    for x in a:
        u=masks[x]|bits
        bits=u & ~(u-((bits<<1)|1))
    assert row[-1]==bin(bits).count("1")
    return row[-1]


def blocks(v,k,lo):
    for i in range(lo,len(v)-k+1):
        block=tuple(v[i:i+k])
        if len(set(block))==k: yield i,block


def joined(a,b,k,lo):
    index=defaultdict(list)
    for j,w in blocks(b,k,lo): index[w].append(j)
    for i,w in blocks(a,k,lo):
        for j in index[w]: yield i,j,w


def first(a,b):
    out=Counter()
    for i,j,act in joined(a,b,5,7):
        out['actions']+=1
        for r,s,loc in joined(a[:i],b[:j],2,5):
            out['locations']+=1
            if set(loc)&set(act): continue
            out['both']+=1
            out['geometries']+=(r-4)*(s-4)
            for p,u in blocks(a[:r],5,0):
                for q,v in blocks(b[:s],5,0):
                    out['unique']+=1
                    if len(set(u)&set(v))!=1: continue
                    out['one']+=1
                    if u[1]==v[0]: out['NEW']+=1
                    n=orders(u+loc+act,v+loc+act)
                    out['permutations']+=n
                    if n and u[1]==v[0] and u[0]==act[1]:
                        out['printed']+=1
    return +out


def second(a,b):
    # Independent route using simultaneous position equalities, no block index.
    out=Counter()
    t=pattern([intro[0]]+tail,'words')+pattern([intro[1]]+tail,'words')
    matches={(i,j) for i,x in enumerate(a) for j,y in enumerate(b) if x==y}
    for i,j in matches:
        if min(i,j)<7 or any((i+k,j+k) not in matches for k in range(1,5)): continue
        if len(set(a[i:i+5]))!=5: continue
        out['actions']+=1
        for r in range(5,i-1):
            if a[r]==a[r+1]: continue
            for s in range(5,j-1):
                if (r,s) not in matches or (r+1,s+1) not in matches: continue
                out['locations']+=1
                w=a[r:r+2]+a[i:i+5]
                if len(set(w))<7: continue
                out['both']+=1
                for p in range(r-4):
                    for q in range(s-4):
                        out['geometries']+=1
                        u,v=a[p:p+5],b[q:q+5]
                        if len(set(u))<5 or len(set(v))<5: continue
                        out['unique']+=1
                        if len(set(u+v))!=9: continue
                        out['one']+=1
                        if u[1]==v[0]: out['NEW']+=1
                        if failure(t,u+w+v+w)[1]==24: out['printed']+=1
                        if (len(set(v+w))==12 and len(set(u+w))==11
                            and len(set(u+w[:2]))==7):
                            out['permutations']+=6912
    return +out


def main():
    start=time.monotonic()
    a=[4,5,6,7,8,90,91,9,10,92,11,4,12,13,14]
    b=[5,15,16,17,18,9,10,93,94,11,4,12,13,14]
    assert first(a,b)==second(a,b) and first(a,b)['printed']
    assert lcs(a,b)==8 and lcs([1]*39,[1]*40)==39
    x=data()
    lengths={p+q:lcs(x[p],x[q]) for p,q in combinations(x,2)}
    total=Counter()
    detail={}
    for p,q in permutations(x,2):
        s=first(x[p],x[q])
        assert s==second(x[p],x[q])
        if s: detail[p+q]=s
        total.update(s)
    result=dict(lcs=lengths,counts=detail,total=total,seconds=time.monotonic()-start)
    print(total,max(lengths.values()),result['seconds'])
    (OUT/'gaps.json').write_text(json.dumps(result,indent=1)+'\n')


if __name__=='__main__': main()
