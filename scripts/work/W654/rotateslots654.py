"""Resolve both pair-9 masks by comparing possible card labels at each site."""
from collections import Counter, defaultdict
from itertools import product
from common654 import data, cpu, allmoves, solve, save, restore
from prep654 import banks, variants
from audit654 import read
from residual654 import schedules

def rotate(a,j,g): return restore(a[:j-30]+a[j-29:],g-30,a[j-30])

def profiles(p,m,rev):
    table=schedules(m,rev)
    for s,bs,x in banks(p,m,rev):
        assert all(t is not None for r in x[:7] for t in r)
        raw=sum(x[:7],[])
        names={}
        key=bytes(names.setdefault(t,83+len(names)) if t>=83 else t for t in raw)
        boards=[bytes(names.get(t,170+t-83) if t>=83 else t for t in b) for b in bs[7:]]
        free=tuple(x for x in range(83) if m[x]!=82 and not any((x+i)%83 in s.values() for i in (-1,0,1)))
        yield key,s,free,boards,table

def match(A,B,idx,w,v):
    _,s,f,bs,table=A
    _,u,h,ds,other=B
    for t,k,d,e in zip(w,v,table(bs[idx],w),other(ds[idx],v)):
        if t in s and k in u:
            if min(d[s[t]],170)!=min(e[u[k]],170): return False
        elif t in s:
            if all(min(d[s[t]],170)!=min(e[y],170) for y in h): return False
        elif k in u:
            if all(min(d[x],170)!=min(e[u[k]],170) for x in f): return False
        elif not {min(d[x],170) for x in f}&{min(e[y],170) for y in h}: return False
    return True

def filter_options(p,m,n,same,diff,rev):
    a=p['crib'][7][30:]
    b=p['crib'][8][30:]
    survived=set()
    counts=Counter()
    for A,B in product(profiles(p,m,rev),profiles(p,n,rev)):
        if A[0]!=B[0]: continue
        counts['prefix']+=1
        if match(A,B,0,a,a):
            for f,k,j,g in same:
                w=b[:]
                w[f-30]=k
                if match(A,B,1,w,rotate(w,j,g)):
                    survived.add((8,f,k,j,g))
        edits=[]
        for f,k,w in variants(b):
            if k in (23,24,25): continue
            if match(A,B,1,w,w): edits.append((30+f,k))
        if edits:
            counts['edits']+=len(edits)
            for j,g in diff:
                if match(A,B,0,a,rotate(a,j,g)):
                    survived.update((7,f,k,j,g) for f,k in edits)
    return sorted(survived),counts

def run():
    start=cpu()
    p,r=data()[8]
    moves,_=allmoves(9,r)
    q=read('rotatefilter')['rows']['9']
    same=defaultdict(list)
    diff=defaultdict(list)
    for x,y,z,f,k,j,g in q['same']:
        assert z==8
        same[x,y].append((f,k,j,g))
    for x,y,z,i,j,g in q['different']:
        assert (z,i)==(7,8)
        diff[x,y].append((j,g))
    rows=[]
    for x,y in sorted(same.keys()|diff.keys()):
        args=p,moves[x-1],moves[y-1],same[x,y],diff[x,y]
        a,t=solve.timed(filter_options,*args,False,limit=30)
        b,u=solve.timed(filter_options,*args,True,limit=30)
        assert a==b
        if len(rows)<2 or len(rows)%20==0: print(x,y,len(a[0]),a[1],t,u,cpu()-start,flush=True)
        rows.append([x,y,a[0],a[1],t,u])
    save('rotateslots.json',dict(cpu=cpu()-start,rows=rows))
if __name__=='__main__': run()
