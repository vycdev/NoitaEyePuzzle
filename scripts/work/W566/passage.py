"""Finite conditional power envelope under one marked plateau of known width."""
from collections import defaultdict
from itertools import permutations
from math import factorial
from fractions import Fraction
from main import eyes, FREE, OUT, P, save, json, time

def graph(w,f):
    slots=[i for i in f if w.count(w[i])<4]
    labels=sorted(set(w[i] for i in slots))
    # Keep every color that can conflict with a fixed neighbor identifiable throughout.
    bans=[set(w[t] for t in (i-1,i+1) if t not in slots and 0<=t<len(w)) for i in slots]
    unique=[x for x in labels if w.count(x)==1]
    named=[x for x in labels if any(x in b for b in bans)]
    plain=[x for x in labels if x not in unique and x not in named]
    supply=lambda x:sum(w[i]==x for i in slots)
    counts=list(map(supply,plain))
    init=(len(unique),counts.count(1),counts.count(2),counts.count(3),*map(supply,named))
    assert sum(map(supply,unique))==len(unique) and not set(unique)&set(named)
    current={(init,-1):0}
    layers=[]
    for j,t in enumerate(slots):
        nxt={}
        arcs=[]
        cont=j+1<len(slots) and slots[j+1]==t+1
        for (c,ban),a in current.items():
            for kind,m in enumerate(c):
                if not m: continue
                new=list(c)
                new[kind]-=1
                last=-1
                if kind>=4:
                    if kind==ban or named[kind-4] in bans[j]: continue
                    ways=1
                    if m>1: last=kind
                else:
                    ways=m-int(kind==ban)
                    if not ways: continue
                    if kind>1:
                        last=kind-1
                        new[last]+=1
                b=nxt.setdefault((tuple(new),last if cont else -1),len(nxt))
                arcs.append((a,b,ways,kind==0))
        layers.append((len(nxt),arcs,cont))
        current=nxt
    return layers,(factorial(len(slots)).bit_length()+1)

def frequencies(layers,width,q):
    # For each inventory and truncated streak store polynomial in number of complete q-windows.
    active=[[1]+[0]*(q-1)]
    for n,arcs,cont in layers:
        after=[[0]*q for i in range(n)]
        totals=list(map(sum,active))
        for a,b,ways,marked in arcs:
            dst=after[b]
            if not marked:
                dst[0]+=ways*totals[a]
            else:
                src=active[a]
                if cont:
                    for j in range(q-1):
                        dst[j+1]+=ways*src[j]
                    dst[-1]+=(ways*src[-1])<<width
                else:
                    dst[0]+=ways*(totals[a]-src[-1]+(src[-1]<<width))
        active=after
    v=sum(map(sum,active))
    out=[]
    while v:
        out.append(v% (1<<width))
        v>>=width
    return out

def brute(w,f,q):
    cells=[i for i in f if w.count(w[i])<=3]
    counts=[0]*(len(w)+1)
    for perm in set(permutations(w[i] for i in cells)):
        b=list(w)
        for i,x in zip(cells,perm): b[i]=x
        if any(x==y for x,y in zip(b,b[1:])): continue
        r=''.join('1' if i in f and b.count(x)==1 else '0' for i,x in enumerate(b))
        counts[sum(r.startswith('1'*q,i) for i in range(len(r)))]+=1
    while counts and not counts[-1]: counts.pop()
    return counts

def envelope(h):
    total=sum(h)
    weight=sum(x*n for x,n in enumerate(h))
    assert weight
    remaining=Fraction(total,20)
    hit=0
    for x in reversed(range(len(h))):
        take=min(h[x],remaining)
        hit+=x*take
        remaining-=take
        if not remaining: break
    return dict(mean=weight/total,any=1-h[0]/total,locate=(total-h[0])/weight,
                threshold=x,randomize=float(take/h[x]),power=float(hit/weight),
                existence_power=1 if (total-h[0])*20<=total else None)

def run():
    t=time.perf_counter()
    widths=range(2,9)
    checks=0
    for w in ['abcdefg','abcadebf','abacadae','abacbc','abcdeafa','abcabcd']:
        for f in [range(len(w)),range(1,len(w)),[i for i in range(len(w)) if i!=3]]:
            g=graph(w,f)
            for q in widths:
                assert frequencies(*g,q)==brute(w,f,q)
                checks+=1
    ref=json.loads((OUT/'exact.json').read_text())['low']
    pooled={q:[1] for q in widths}
    panels=[]
    for p,w,f,row in zip(P,eyes(),FREE,ref['panels']):
        layers,width=graph(w,f)
        record={}
        for q in widths:
            h=frequencies(layers,width,q)
            if q==2: assert h==row['hist']
            assert sum(h)==sum(row['hist'])
            new=[0]*(len(pooled[q])+len(h)-1)
            for i,a in enumerate(pooled[q]):
                for j,b in enumerate(h): new[i+j]+=a*b
            pooled[q]=new
            record[q]=h
        panels.append(record)
        print(p,sum(len(arcs) for n,arcs,cont in layers),time.perf_counter()-t,flush=True)
    assert pooled[2]==ref['hist']
    power={q:envelope(h) for q,h in pooled.items()}
    save('passage',dict(tiny=checks,panels=panels,power=power,seconds=time.perf_counter()-t))
    print(power)
if __name__=='__main__': run()
