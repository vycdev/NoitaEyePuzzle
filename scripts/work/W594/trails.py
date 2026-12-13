"""Count all-letter Euler twins on development texts. No selector pruning."""
from collections import Counter,defaultdict
from itertools import permutations
import time
from draws import *

class Cap(Exception):
    pass


def enumerate_body(row,pair,limit,cut,letters):
    n=len(row)
    hist=[Counter(),Counter()]
    best=None
    nodes=0
    links=defaultdict(Counter)
    path=row.copy()
    for x,y in zip(row[cut:],row[cut+1:]):
        links[x][y]+=1
    a,b=pair
    prefix=row[:cut+1]
    decoded=audit.invert([prefix],(*pair,0))[0][1:]
    high=max(decoded,default=0)
    deck=list(range(82))
    for x in decoded:
        y=(a*x+b)%82
        deck[x],deck[y]=deck[y],deck[x]
    inv=[deck.index(i) for i in range(82)]

    def visit(i,dist,large):
        nonlocal nodes,best
        nodes+=1
        if nodes>1_000_000:
            raise Cap
        if i==n:
            if path[-1]!=row[-1]:
                return
            hist[0][dist]+=1
            if large<limit:
                hist[1][dist]+=1
            tag=dist,tuple(path)
            best=max(tag,best or tag)
            return
        prev=path[i-1]
        edges=links[prev]
        if letters:
            for x in range(29):
                y=audit.CHART[prev][(deck[x]+i*17)%82]
                if not edges[y]:
                    continue
                path[i]=y
                edges[y]-=1
                j=(a*x+b)%82
                deck[x],deck[j]=deck[j],deck[x]
                visit(i+1,dist+(row[i]!=y),max(x,large))
                deck[x],deck[j]=deck[j],deck[x]
                edges[y]+=1
        else:
            for y,m in edges.items():
                if not m:
                    continue
                z=(y-(y>prev)-i*17)%82
                x=inv[z]
                if x>=29:
                    continue
                path[i]=y
                edges[y]-=1
                w=inv.index((a*x+b)%82)
                inv[z],inv[w]=inv[w],inv[z]
                visit(i+1,dist+(row[i]!=y),max(x,large))
                inv[z],inv[w]=inv[w],inv[z]
                edges[y]+=1
    if high<29:
        visit(cut+1,0,high)
    return nodes,hist,best


def tiny():
    rng=rng_for('W594','tiny')
    nonempty=0
    for _ in range(180):
        pair=rng.choice(running.PAIRS)
        row=emit([[0]+[rng.randrange(29) for _ in range(rng.randint(6,9))]],(*pair,0))[0]
        if rng.random()<.5:
            row=[66]
            for i in range(8):
                row.append(rng.choice([x for x in range(4) if x!=row[-1]]))
        hist=[Counter(),Counter()]
        for p in set(permutations(row[3:-1])):
            new=row[:3]+list(p)+row[-1:]
            if Counter(zip(new,new[1:]))!=Counter(zip(row,row[1:])):
                continue
            large=max(running.restore(running.ranks([new])[0],pair))
            for k,lim in enumerate([29,26]):
                if large<lim:
                    hist[k][hamming([row],[new])]+=1
        for letters in [True,False]:
            assert enumerate_body(row,pair,26,2,letters)[1]==hist
        nonempty+=bool(hist[0])
    return nonempty


def convolution(a,b):
    out=Counter()
    for x,f in a.items():
        for y,g in b.items():
            out[x+y]+=f*g
    return out


def main():
    start=time.process_time()
    books,counts,replay=sources()
    checks=tiny()
    results=[]
    caps=[]
    for i,c in enumerate(generate(books,'development',False)):
        lim=26 if i<2 else 29
        best=None
        records=[]
        for p in running.PAIRS:
            wire=emit(c['plain'],(*p,c['key'][2]))
            if not samples.full(wire):
                continue
            prefix=[r[:25] for r in wire]
            ranks=running.ranks(prefix)
            for pair in running.PAIRS:
                dec=[running.restore(r,pair) for r in ranks]
                assert dec==[b[1:] for b in audit.invert(prefix,(*pair,0))]
                if max(map(max,dec))>=29:
                    continue
                panels=[]
                joint=[Counter({0:1}),Counter({0:1})]
                witness=[]
                try:
                    for row in wire:
                        left=enumerate_body(row,pair,lim,24,False)
                        right=enumerate_body(row,pair,lim,24,True)
                        assert left==right
                        nodes,h,w=left
                        panels.append([nodes,h])
                        joint=[convolution(u,v) for u,v in zip(joint,h)]
                        if w:
                            witness.append(list(w[1]))
                except Cap:
                    caps.append([i,p,pair,len(panels)])
                    continue
                if joint[0]:
                    d=max(joint[0])
                    assert hamming(wire,witness)==d
                    text=audit.invert(witness,(*pair,0))
                    assert max(map(max,text))<29 and emit(text,(*pair,0))==witness
                    if d>=199 and (best is None or d>best[0]):
                        samples.check_null(wire,witness)
                        best=d,p,pair,witness
                records.append(dict(source=p,decoder=pair,panels=panels,hist=joint))
        print(i,len(records),[max(max(r['hist'][j],default=-1) for r in records)
                              for j in range(2)],len(caps),flush=True)
        if best:
            out=running.solve(best[-1],running.tables_for(counts))
            audit.verify(best[-1],out,replay)
            best=(*best,out)
        results.append(dict(records=records,best=best))
    write(OUT/'trails.json',dict(cpu=time.process_time()-start,tiny=checks,caps=caps,cases=results))

if __name__=='__main__':
    main()
