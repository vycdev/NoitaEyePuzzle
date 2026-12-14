"""Pair 9 residual with known missing ID. Extend exactly two masked rows."""
from collections import Counter, defaultdict
from itertools import product
from common654 import data, cpu, solve, save, digest
from audit654 import read
from prep654 import variants
from double654 import extensions
from filter654 import records, emit
from continuations import canonical

def residual(grids):
    result=[]
    for row in read('masked')['rows']:
        p=grids[row['pair']-1][0]
        for (f,k,j,g,t),count,_ in row['hits']:
            if t==(k if f==j else p['crib'][row['panel']][j]):
                assert row['pair']==9 and row['masked']==[0,4] and row['panel']==7
                result.append((row['x'],j,g,t,count))
    return sorted(result)

def states(p,m,rev):
    by=defaultdict(list)
    active=set(t for i,r in enumerate(p['crib']) for t in (r[:30] if i in (0,4) else r))
    assert active==set(range(22))|{26}
    for s,bs in records(p,m,rev):
        for sites in extensions(s,m,active,rev):
            fixed={t:sites[t] for t in active}
            raw=[v for i,(b,r) in enumerate(zip(bs,p['crib'])) if i not in (0,4) for v in emit(b,fixed,m,r[30:],rev)]
            by[canonical(raw)].append((fixed,bs[0],bs[4],raw))
    return by

def partial(p,r,x,rev):
    q=solve.change(solve.change(p,(7,32,21)),(7,33,20))
    m,n=r['offers'][x-1],r['offers'][2-x]
    A=states(p,m,rev)
    B=states(q,n,rev)
    common=sorted(A.keys()&B.keys())
    assert len(common)==4
    for code in common:
        for a,b in product(A[code],B[code]): yield m,n,a,b

def choices(m,leg,i,w,rev):
    fixed,d,e,raw=leg
    board=d if i==0 else e
    for s in extensions(fixed,m,set(w)|fixed.keys(),rev):
        u=emit(board,s,m,w,rev)
        yield canonical(raw+u),u,{t:s[t] for t in set(w)-fixed.keys()}

def join(p,r,x,rev):
    results=set()
    counts=Counter()
    for m,n,a,b in partial(p,r,x,rev):
        counts['bankPairs']+=1
        legs=[]
        for i in [0,4]:
            opts=[]
            for j,t,w in variants(p['crib'][i][30:]):
                if t>=23 and t<=25: continue
                left=defaultdict(list)
                for k,v,s in choices(m,a,i,w,rev): left[k].append((v,s))
                for k,v,s in choices(n,b,i,w,rev):
                    for u,l in left.get(k,[]): opts.append((30+j,t,u,l,v,s))
            legs.append(opts)
        counts['products']+=len(legs[0])*len(legs[1])
        for (j,t,u,l,v,s),(g,y,c,h,d,k) in product(*legs):
            names=[y] if t!=22 or y!=22 else [22,23]
            for z in names:
                if z==22 and t==22 and (l!=h or s!=k): continue
                if z==23 and (abs(l[22]-h[22])<=1 or abs(s[22]-k[22])<=1): continue
                if canonical(a[-1]+u+c)!=canonical(b[-1]+v+d): continue
                raw=a[-1][:]
                raw[:0]=u
                raw[24:24]=c
                results.add((j,t,g,z,canonical(raw)))
    return sorted(results),counts

def process():
    start=cpu()
    grids=data()
    print(residual(grids),flush=True)
    p,r=grids[8]
    obj={}
    for x in (1,2):
        (hits,c),t=solve.timed(join,p,r,x,False,limit=30)
        (also,d),u=solve.timed(join,p,r,x,True,limit=30)
        assert hits==also and c==d
        counts=Counter((j,g) for j,t,g,y,w in hits)
        print(x,len(hits),counts,c,t,u,hits[:1],flush=True)
        obj[x]=dict(cpu=[t,u],events=len(hits),counts=c,panels=sorted(counts.items()),
                    digest=digest([[j,t,g,y,w.hex()] for j,t,g,y,w in hits]))
        save('swap.json',dict(cpu=cpu()-start,rows=obj))
if __name__=='__main__': process()
