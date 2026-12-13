"""Ambiguity within the finite development source, outside the G selector."""
from draws import *
import time,itertools
from collections import defaultdict

def pairs(records):
    out=defaultdict(set)
    for group in records:
        for i,j in itertools.combinations(sorted(group),2):
            if i[1]!=j[1]:
                out[i[:2],j[:2]].add((i,j))
    return out

def adjacent(windows,k):
    group=[]
    prev=None
    for s,token in windows:
        if len(s)<k:continue
        if prev is None or any(s[j]!=prev[j] for j in range(k)):
            if len(group)>1:yield group
            group=[]
        group.append(token)
        prev=s
    if len(group)>1:yield group

def packing(tokens):
    take=[]
    for token in sorted(set(tokens)):
        if not take or token[:-1]!=take[-1][:-1] or token[-1]>=take[-1][-1]+98:take.append(token)
    return len(take)

def schedules(matches,runos):
    def row(t,n):
        return list(runos[t[0],t[2]][t[3]:t[3]+n])
    count=0
    chosen=[]
    def visit():
        nonlocal count
        count+=1
        if count>1000000:return 'cap'
        if len(chosen)==9:
            left=[row(x,n) for n,x,y in sorted(chosen,key=lambda z:LENGTHS.index(z[0]))]
            right=[row(y,n) for n,x,y in sorted(chosen,key=lambda z:LENGTHS.index(z[0]))]
            for a,b in running.PAIRS:
                wire=emit(left,(a,b,left[0][0]))
                if samples.full(wire):
                    assert wire==audit.forward(right,(a,b,right[0][0]))
                    return [chosen.copy(),a,b]
            return None
        n=sorted(LENGTHS,reverse=True)[len(chosen)]
        def inside(t,u,m):
            return t[:3]==u[:3] and t[3]<u[3]+m and u[3]<t[3]+n
        for x,y in sorted(matches):
            if len(row(x,n))<n or row(x,n)[1:]!=row(y,n)[1:]:continue
            if any(inside(x,u,m) or inside(y,v,m) for m,u,v in chosen):continue
            chosen.append((n,x,y))
            res=visit()
            if res:return res
            chosen.pop()
    result=visit()
    return [count,result]

def main():
    start=time.process_time()
    books=sources()[0]
    runos={(i,r):books[lang][r] for i,(lang,band) in enumerate(itertools.product(['EN','FI'],DEVELOPMENT)) for r in band}
    ordered=sorted((t[s+1:s+136],(i,t[s],r,s)) for (i,r),t in runos.items() for s in range(len(t)-97))
    tests=[]
    for k in [97,135]:
        d=defaultdict(list)
        for (i,r),t in runos.items():
            for s in range(len(t)-k):
                d[t[s+1:s+k+1]].append((i,t[s],r,s))
        direct=pairs(v for v in d.values() if len(v)>1)
        assert direct==pairs(adjacent(ordered,k))
        tests.append(direct)
    short,long=tests
    rows=[]
    for key,options in sorted(short.items()):
        count=len(long.get(key,()))
        packs=[packing(x) for x in zip(*options)]
        check=schedules(options,runos) if count and min(packs)>=9 else None
        rows.append([key,len(options),count,packs,check])
    print(len(ordered),len(rows),sum(len(v) for v in short.values()),sum(len(v) for v in long.values()),rows[:6],flush=True)
    write(OUT/'corpus_heads.json',dict(records=rows,starts=len(ordered),cpu=time.process_time()-start))
if __name__=='__main__':main()
