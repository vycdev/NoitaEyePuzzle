"""B: residue inverse, output-tree weighted propagation, separately coded kernel."""
from fractions import Fraction

def label(z,n,m): return z if not m else (pow(z,3,n)+7)%n

def weights(a,p):
    nums=([1]*a if p=='uniform' else ([2,1,1]+[b+1 for b in range(3,a)] if p=='tied' else [a-b for b in range(a)]))
    return [Fraction(v,sum(nums)) for v in nums]

def frac(x): return f'{x.numerator}/{x.denominator}'

def edge(q,b,n,l,mutation):
    j=b
    if mutation=='global': j=({1:2,2:1}).get(j,j)
    if l=='SWAP' and q==4 and mutation!='suppress': j=({1:2,2:1}).get(j,j)
    return (q+(11*j+3)%(n-1)+1)%n

def decode(w,n,m,l):
    lookup=[label(z,n,m) for z in range(n)]
    previous=0; answer=[]
    for y in w:
        current=lookup.index(y)
        digit=(((current-previous)%n-4)*pow(11,-1,n-1))%(n-1)
        if digit>=n-1: digit=-1
        if l=='SWAP' and previous==4: digit={1:2,2:1}.get(digit,digit)
        answer.append(digit); previous=current
    return answer

def build(ss,mutant='none',cap=None):
    tables=[]
    for n,a,l in sorted({(s[0],s[1],s[3]) for s in ss}):
        tables.append([n,a,l,[[edge(q,b,n,l,mutant) for b in range(a)] for q in range(n)]])
    rows=[]
    for s in ss:
        if cap is not None and len(rows)>=cap: break
        n,a,m,l,p,word=s; states=[0]
        for b in word: states.append(edge(states[-1],b,n,l,mutant))
        wire=[label(q,n,m) for q in states[1:]]
        recovered=decode(wire,n,m,l)
        back=[0]
        for b in recovered: back.append(edge(back[-1],b,n,l,'none'))
        mass=Fraction(1)
        for b in word: mass*=weights(a,p)[b]
        ident='|'.join(str(v) for v in s[:5])+'|'+','.join(str(v) for v in word)
        rows.append(dict(id=ident,spec=s,wire=wire,path=states,inverse=recovered,
                         replay=[label(q,n,m) for q in back[1:]],weight=frac(mass)))
    return rows,tables

def masses(rows):
    # Tiny law is generated from wire transitions, never by histogramming source rows.
    out=[]
    scopes=sorted({(r['spec'][0],r['spec'][1],r['spec'][2],r['spec'][4],len(r['spec'][5])) for r in rows})
    fulltiny=sum(r['spec'][0]==5 for r in rows)==480
    for n,a,m,p,k in scopes:
        distributions=[]
        for l in ('ADD','SWAP'):
            if n==5 and fulltiny:
                frontier={((),0):Fraction(1)}
                for depth in range(k):
                    nxt={}
                    for (w,q),v in frontier.items():
                        for b,pb in enumerate(weights(a,p)):
                            dest=edge(q,b,n,l,'none'); key=(w+(label(dest,n,m),),dest)
                            nxt[key]=nxt.get(key,Fraction(0))+v*pb
                    frontier=nxt
                dist={w:v for (w,q),v in frontier.items()}
            else:
                # ONLY the six literal native sources (or small control selection).
                dist={}
                for r in rows:
                    sn,sa,sm,sl,sp,sw=r['spec']
                    if (sn,sa,sm,sl,sp,len(sw))!=(n,a,m,l,p,k): continue
                    w=tuple(r['wire']); v=Fraction(1)
                    for b in decode(w,n,m,l): v*=weights(a,p)[b]
                    dist[w]=dist.get(w,Fraction(0))+v
            distributions.append(dist)
        x,y=distributions; support=set(x).union(y)
        if k: support.add((label(0,n,m),)*k)
        out.append(dict(key=[n,a,m,p,k],scope='exhaustive' if n==5 and fulltiny else 'literal_witnesses',
                        cells=[[list(w),frac(x.get(w,Fraction(0))),frac(y.get(w,Fraction(0)))] for w in sorted(support)],
                        totals=[frac(sum(x.values())),frac(sum(y.values()))]))
    return out

def kernels(tables,ss):
    lookup={(n,a,l):t for n,a,l,t in tables}; result=[]
    for n,a,m,p in sorted({(s[0],s[1],s[2],s[4]) for s in ss}):
        probabilities=weights(a,p)
        same=0; zeros=0; states=[]
        for q in range(n):
            matrices=[]
            for l in ('ADD','SWAP'):
                vector=[Fraction(0)]*n
                for b,z in enumerate(lookup[n,a,l][q]): vector[label(z,n,m)]+=probabilities[b]
                assert sum(vector)==1
                matrices.append(vector); zeros+=vector.count(Fraction(0))
            u,v=matrices; same+=u==v
            states.append([q,[[z,frac(u[z]),frac(v[z])] for z in range(n) if u[z] or v[z]]])
        result.append(dict(key=[n,a,m,p],rows=states,equal_states=same,zero_entries=zeros))
    return result
