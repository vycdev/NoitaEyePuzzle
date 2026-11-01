"""A: chronological physical runs, dictionary inverse, source histograms."""
from collections import defaultdict
from fractions import Fraction as F
from spec import prior,ratio,rowid

def rho(q,n,name): return q if name==0 else (q*q*q+7)%n

def table(n,a,law,mutant='none'):
    steps=[1+(11*b+3)%(n-1) for b in range(a)]
    out=[]
    for q in range(n):
        row=[]
        for b in range(a):
            x=b
            if mutant=='global' and x in (1,2): x=3-x
            if law=='SWAP' and q==steps[0] and mutant!='suppress' and x in (1,2): x=3-x
            row.append((q+steps[x])%n)
        out.append(row)
    return out

def forward(word,n,name,t):
    q=0; path=[0]; wire=[]
    for a in word:
        q=t[q][a]; path.append(q); wire.append(rho(q,n,name))
    return wire,path

def inverse(wire,n,name,t):
    atlas={rho(q,n,name):q for q in range(n)}
    q=0; source=[]
    for y in wire:
        target=atlas[y]; inv={v:k for k,v in enumerate(t[q])}
        source.append(inv.get(target,-1)); q=target
    return source

def build(ss,mutant='none',cap=None):
    keys=sorted({(s[0],s[1],s[3]) for s in ss})
    physical={k:table(*k,mutant) for k in keys}
    # Expected inverse is analytical from the legal step dictionary; do not build another kernel.
    rows=[]
    for s in ss:
        if cap is not None and len(rows)>=cap: break
        n,a,name,law,p,word=s; t=physical[n,a,law]
        wire,path=forward(word,n,name,t)
        # Retain the ORIGINAL inverse under physical mutants.
        legal_steps={1+(11*b+3)%(n-1):b for b in range(a)}
        invrho={rho(q,n,name):q for q in range(n)}
        q=0; decoded=[]
        for y in wire:
            nq=invrho[y]; b=legal_steps.get((nq-q)%n,-1)
            if law=='SWAP' and q==1+3%(n-1) and b in (1,2): b=3-b
            decoded.append(b); q=nq
        q=0; replay=[]
        for b in decoded:
            if b<0: replay.append(-1); continue
            x=3-b if law=='SWAP' and q==1+3%(n-1) and b in (1,2) else b
            q=(q+1+(11*x+3)%(n-1))%n; replay.append(rho(q,n,name))
        weight=F(1)
        for b in word: weight*=prior(a,p)[b]
        rows.append({'id':rowid(s),'spec':s,'wire':wire,'path':path,'inverse':decoded,
                     'replay':replay,'weight':ratio(weight)})
    return rows,[[n,a,law,physical[n,a,law]] for n,a,law in keys]

def masses(rows):
    h=defaultdict(lambda:defaultdict(F))
    fulltiny=sum(r['spec'][0]==5 for r in rows)==480
    for r in rows:
        n,a,nm,law,p,w=r['spec']; key=(n,a,nm,p,len(w),law)
        h[key][tuple(r['wire'])]+=F(r['weight'])
    out=[]
    groups=sorted({k[:-1] for k in h})
    for n,a,nm,p,length in groups:
        aa=h[n,a,nm,p,length,'ADD']; bb=h[n,a,nm,p,length,'SWAP']
        union=set(aa)|set(bb)
        if length: union.add((rho(0,n,nm),)*length)
        cells=[[list(w),ratio(aa[w]),ratio(bb[w])] for w in sorted(union)]
        out.append({'key':[n,a,nm,p,length],'scope':'exhaustive' if n==5 and fulltiny else 'literal_witnesses',
                    'cells':cells,'totals':[ratio(sum(aa.values())),ratio(sum(bb.values()))]})
    return out

def kernels(tables,ss):
    d={(n,a,l):t for n,a,l,t in tables}; out=[]
    for n,a,nm,p in sorted({(s[0],s[1],s[2],s[4]) for s in ss}):
        weights=prior(a,p); rows=[]; zero=0; equal=0
        for q in range(n):
            left={rho(dest,n,nm):weights[b] for b,dest in enumerate(d[n,a,'ADD'][q])}
            right={rho(dest,n,nm):weights[b] for b,dest in enumerate(d[n,a,'SWAP'][q])}
            # Visit EVERY zero and nonzero output entry, separately from source rows.
            assert sum(left.get(y,F(0)) for y in range(n))==1
            assert sum(right.get(y,F(0)) for y in range(n))==1
            zero+=sum(left.get(y,F(0))==0 for y in range(n))
            zero+=sum(right.get(y,F(0))==0 for y in range(n))
            equal+=all(left.get(y,F(0))==right.get(y,F(0)) for y in range(n))
            union=sorted(set(left)|set(right))
            rows.append([q,[[y,ratio(left.get(y,F(0))),ratio(right.get(y,F(0)))] for y in union]])
        out.append({'key':[n,a,nm,p],'rows':rows,'equal_states':equal,'zero_entries':zero})
    return out
