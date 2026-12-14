"""Necessary masks when two preparations are allowed."""
from common654 import data, cpu, solve, save
from prep654 import banks, shifts
from filter654 import agree, emit
from itertools import combinations, permutations
from collections import Counter

def masktest(x,y,size,rev):
    if rev:
        forced={i for i in range(9) if not agree(x[i],y[i],True)}
    else:
        forced={i for i in range(9) if any(a!=None and b!=None and min(a,b)<83 and a!=b for a,b in zip(x[i],y[i]))}
    if len(forced)>size: return
    for extra in combinations(sorted(set(range(9))-forced),size-len(forced)):
        mask=forced|set(extra)
        u=sum([x[i] for i in range(9) if i not in mask],[])
        v=sum([y[i] for i in range(9) if i not in mask],[])
        if agree(u,v,rev): yield sorted(mask),u,v

def directed(p,m,n,A,B,rev):
    counts=Counter()
    same=set()
    away=set()
    for s,bs,x in A:
        for t,ds,y in B:
            for mask,u,v in masktest(x,y,2,rev):
                counts['masked2']+=1
                same.update(permutations(mask))
            for mask,u,v in masktest(x,y,3,rev):
                counts['masked3']+=1
                for z in mask:
                    row=p['crib'][z][30:]
                    for j,g,w,other in shifts(row):
                        if sum(k!=l for k,l in zip(row,other))<2: continue
                        raw=emit(ds[z],t,n,other,rev)
                        if any(h!=None and k!=None and min(h,k)<83 and h!=k for h,k in zip(x[z],raw)): continue
                        if agree(x[z]+u,raw+v,rev):
                            away.add((z,*sorted(set(mask)-{z}),30+j,30+g,w))
    return counts,same,away

def run():
    start=cpu()
    obj={}
    for pair,(p,r) in enumerate(data(),1):
        if len(r['offers'])<2: continue
        answers=[]
        for rev in [False,True]:
            groups={}
            times=Counter()
            counts=Counter()
            same=set()
            away=set()
            for a,m in enumerate(r['offers'],1):
                groups[a],u=solve.timed(lambda:list(banks(p,m,rev)),limit=30)
                times[a]+=u
            for a,b in permutations(groups,2):
                (c,h,d),u=solve.timed(directed,p,r['offers'][a-1],r['offers'][b-1],groups[a],groups[b],rev,limit=30)
                times[a]+=u
                counts.update(c)
                same.update((a,b,*item) for item in h)
                away.update((a,b,*item) for item in d)
            print(pair,rev,counts,len(same),len(away),max(times.values()),cpu()-start,flush=True)
            assert max(times.values())<30
            answers.append((counts,sorted(same),sorted(away),times))
        assert answers[0][:3]==answers[1][:3]
        c,h,d,_=answers[0]
        obj[pair]=dict(counts=c,same=h,away=d,times=[a[-1] for a in answers])
        save('two.json',dict(cpu=cpu()-start,rows=obj))
if __name__=='__main__': run()
