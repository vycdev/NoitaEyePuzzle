"""Bounds from flag predecessors, distinct signs, and sign repetitions."""
from itertools import product
from time import perf_counter
from bound import *


def cost(q,r):
    if not q:return 0
    payload=max(0,q+r-2)
    distinct=max(0,q-2)
    return q+r+payload+distinct*(distinct-1)//2


def stats(y):
    d=len(set(y))
    f=sum(len({a for a,b in zip(y,y[1:]) if b==v})<=1 for v in set(y))
    # Independent check: a rank not eligible for the flag set is seen
    # after at least two different values.
    blocked={y[i] for i in range(1,len(y)) for j in range(1,i)
             if y[i]==y[j] and y[i-1]!=y[j-1]}
    assert d-len(blocked)==f
    return d,f


def relax(y):
    n=len(y)
    d,f=stats(y)
    p=len(matching(y)[0])
    rows=[]
    for q in range(d+1):
        if cost(q,0)>n:break
        cap=max(r for r in range(n+1 if q else 1) if cost(q,r)<=n)
        pairs=min(p,(d-q)//2,f-max(0,q-cap))
        rows.append([q,cap,pairs,d-q-pairs])
    simple=d-max(min(f+cap,q+f,(d+q)//2) for q,cap,_,_ in rows)
    # Rebuild the bound by looping over total sign cells. After excusing
    # two edge words, charge every complete occurrence one letter and a
    # staircase of top-ups for the required distinct full lengths.
    answer=d
    for marks in range(n+1):
        for q in range(int(marks>0),min(d,marks)+1):
            required=[i+1 for i in range(max(q-2,0))]
            if marks+sum(required)+max(0,marks-2-len(required))>n:continue
            for pairs in range(p+1):
                if 2*pairs+q>d or pairs+max(0,2*q-marks)>f:continue
                answer=min(answer,d-q-pairs)
    assert answer==min(row[3] for row in rows)
    return dict(D=d,F=f,P=p,lower=answer,withoutMatching=simple,rows=rows)


def tiny():
    vocabulary=[''.join(v) for n in (1,2) for v in product('AB',repeat=n)]
    count=0
    for words in product(vocabulary,repeat=3):
        for choices in product(('pre','post','omit'),repeat=3):
            raw=b''
            for w,ch in zip(words,choices):
                v=wordcode(w,ch,{'A':0,'B':2})
                raw+=v[:-1] if ch=='omit' else v
            for a in range(len(raw)):
                for b in range(a+1,len(raw)+1):
                    y=raw[a:b]
                    signs=[v for v in y if v>=128]
                    q=len(set(signs))
                    r=len(signs)-q
                    d,f=stats(y)
                    pairs=sum(v in y and v+1 in y for v in [0,2])
                    assert cost(q,r)<=len(y)
                    assert pairs+max(0,q-r)<=f and 2*pairs+q<=d
                    assert d-q-pairs<=2
                    count+=1
    return count


if __name__=='__main__':
    t=perf_counter()
    small=tiny()
    results=[relax(y) for y in eyes()[0]]
    print(small,[(a['D'],a['F'],a['P'],a['withoutMatching'],a['lower']) for a in results])
    dump('mixed.json',dict(tiny=small,results=results,seconds=perf_counter()-t))
