"""Finite erasure certificates. Masks index held cells panel-major."""
from itertools import combinations
from functools import lru_cache
from time import process_time as cpu
from collections import defaultdict
from math import comb
from separate import load,save,flat,forward,restrict,align,difference,bits,minimal,witness,replay

U=(1<<54)-1
def masks(x,y,free,allowed):
    # For two projected observations the only possible conflicts are
    # unequal fixed labels or inequivalent fresh-label equality patterns.
    forced=0
    fresh=[]
    for c in allowed:
        if x[c] in free and y[c] in free: fresh.append(c)
        elif x[c]!=y[c]: forced|=1<<c
    pairs=[(1<<a)|(1<<b) for a,b in combinations(fresh,2)
           if (x[a]==x[b])!=(y[a]==y[b])]
    def cover(mask):
        e=next((e for e in pairs if not e&mask),None)
        if e is None:
            yield mask
        else:
            for c in bits(e): yield from cover(mask|(1<<c))
    return minimal(cover(forced))

def count(edges):
    # Polynomial in number of retained cells. Free positions contribute (1+z).
    @lru_cache(None)
    def visit(edges,n):
        if not edges: return tuple(comb(n,k) for k in range(n+1))
        if not edges[0]: return (0,)*(n+1)
        v=1<<max(bits(edges[0]),key=lambda c:sum((m>>c)&1 for m in edges))
        yes=visit(tuple(m for m in edges if not m&v),n-1)
        rest={m&~v for m in edges}
        no=visit(minimal(rest) if 0 not in rest else (0,),n-1)
        return tuple(a+b for a,b in zip((0,)+yes,no+(0,)))
    return visit(tuple(edges),54)

def transversals(edges):
    out={0}
    for e in edges:
        more={m if m&e else m|(1<<c) for m in out for c in bits(e)}
        out=set(minimal(more))
    return sorted(out,key=lambda m:(m.bit_count(),m))

def verified(i,x,j,y,data,free,text,wire,moves):
    cells=list(range(54))
    for q,r in ((i,x),(j,y)):
        sig=restrict(r,cells,free)
        w=witness(text,wire,moves[q],data[q][sig],cells,r)
        replay(text,wire,r,moves[q],w)

def losses(data,groups,free,old,text,wire,moves,kind):
    allmoves=kind=='all'
    init=load('separation.json')[kind]['clauses']
    proof={d:(i,bytes.fromhex(x),j,bytes.fromhex(y)) for d,i,x,j,y in init}
    def covered(d): return any(not (e&~d) for e in proof)
    def add(i,x,j,y):
        d=difference(x,y)
        if not covered(d):
            assert d
            for z in list(proof):
                if z&d==d: del proof[z]
            proof[d]=(i,x,j,y)
    # First pass constructs missing clauses cheaply on concrete representatives.
    residual=[]
    for i,j in combinations(range(len(groups)),2):
        if not allmoves and not i<8<=j: continue
        for a,x in groups[i].items():
            for b,y in groups[j].items():
                for d in masks(x,y,free,old):
                    if covered(d): continue
                    z=align(x,y,list(bits(U^d)),free)
                    add(i,x,j,z)
                    if not covered(d): residual.append((d,i,a,j,b))
    print(kind,'partial',len(proof),len(residual),flush=True)
    bygroup=defaultdict(list)
    for i,records in enumerate(data):
        for x in records:
            bygroup[i,restrict(x,old,free)].append(x)
    new=[c for c in range(54) if c not in old]
    calls=0
    for d,i,a,j,b in residual:
        for sz in range(4):
            for extra in combinations(new,sz):
                erase=d|sum(1<<c for c in extra)
                if covered(erase): continue
                calls+=1
                keep=list(bits(U^erase))
                avail={restrict(x,keep,free):x for x in bygroup[i,a]}
                for y in bygroup[j,b]:
                    key=restrict(y,keep,free)
                    if key in avail:
                        x=avail[key]
                        add(i,x,j,align(x,y,keep,free))
                        assert covered(erase)
                        break
    edges=minimal(proof)
    assert len(edges)==len(proof)
    for d,(i,x,j,y) in proof.items():
        assert difference(x,y)==d
        verified(i,x,j,y,data,free,text,wire,moves)
    totals=count(edges)
    print(kind,'edges',len(edges),calls,'minimum',next((k,n) for k,n in enumerate(totals) if n),flush=True)
    ts=transversals(edges)
    assert len([m for m in ts if m.bit_count()==ts[0].bit_count()])==totals[ts[0].bit_count()]
    print(kind,'transversals',len(ts),flush=True)
    return dict(clauses=[[d,i,x.hex(),j,y.hex()] for d in edges for i,x,j,y in [proof[d]]],
                totals=totals,transversals=ts,joins=calls)

def actual(data,free,erase,text,wire,moves):
    keep=list(bits(U^erase))
    counts=defaultdict(int)
    example=None
    for i,records in enumerate(data):
        for x in records:
            key=restrict(x,keep,free)
            if i<8:
                counts[key]|=1<<i
            elif key in counts:
                counts[key]|=1<<8
                if example is None and (counts[key]&255).bit_count()==1:
                    j=(counts[key]&255).bit_length()-1
                    y=next(y for y in data[j] if restrict(y,keep,free)==key)
                    z=align(x,y,keep,free)
                    assert difference(x,z)&~erase==0
                    verified(i,x,j,z,data,free,text,wire,moves)
                    example=[i,x.hex(),j,z.hex()]
    cross=sum(v>=256 for v in counts.values())
    false=sum(v>=256 and v.bit_count()==2 for v in counts.values())
    return dict(erase=list(bits(erase)),cross=cross,false=false,example=example)

def main():
    start=cpu()
    p=load('inputs.json')
    text,wire,moves=p['text'],p['wire'],p['offers']+p['off']
    free=sorted(set(range(83))-set(flat(wire)))
    old=[i for i,t in enumerate(flat([r[30:] for r in text])) if t not in (20,21)]
    data,groups=forward(text,wire,moves,old,free)
    out={}
    for kind in ('cross','all'):
        out[kind]=losses(data,groups,free,old,text,wire,moves,kind)
        save('loss.json',out)
    edges=[r[0] for r in out['cross']['clauses']]
    test=[d for d in edges if d.bit_count()==2]+[63<<(6*i) for i in range(9)]
    out['tests']=[]
    for erase in test:
        if not any(d&erase==d for d in edges): continue
        r=actual(data,free,erase,text,wire,moves)
        assert r['cross']
        print(r['erase'],r['cross'],r['false'],flush=True)
        out['tests'].append(r)
    out['cpu']=cpu()-start
    save('loss.json',out)
    print(out['cpu'])
if __name__=='__main__': main()
