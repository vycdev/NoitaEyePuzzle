"""Synthetic exact suffix census and deterministic-stream replay, step 439."""
import collections, hashlib, itertools, json, os, time
from pathlib import Path
from law439 import FAMILIES, bank, geometry, inv

READ=(0,2,4); PAIRS=((0,1),(0,2),(1,2)); MASK=(1<<64)-1

def sm64(state):
    state=(state+0x9E3779B97F4A7C15)&MASK
    z=state
    z=((z^(z>>30))*0xBF58476D1CE4E5B9)&MASK
    z=((z^(z>>27))*0x94D049BB133111EB)&MASK
    return state,(z^(z>>31))&MASK

def direct(u,n,word,verify=True):
    decks=[list(u[a]) for a in range(3)]
    # sigma is an invertible fixed face relabelling.
    sigma=[(2*x+1)%n for x in range(n)] if n%2 else [(x+1)%n for x in range(n)]
    relabel=[[sigma[x] for x in deck] for deck in decks]
    masks=[0,0,0]; totals=[0,0,0]; early=0; ticks=0
    for t,a in enumerate(word):
        vals=[d[READ[a]] for d in decks]
        for k,v in enumerate(vals): masks[k]|=1<<v
        for k,(i,j) in enumerate(PAIRS):
            eq=vals[i]==vals[j]; totals[k]+=eq
            if t<2: early+=eq
        if verify:
            assert [d[READ[a]] for d in relabel]==[sigma[v] for v in vals]
        decks=[[d[x] for x in u[a]] for d in decks]
        if verify:
            relabel=[[d[x] for x in u[a]] for d in relabel]
            assert all(relabel[k]==[sigma[x] for x in decks[k]] for k in range(3))
            ticks+=3
    return (early,sum(totals),sum(x>0 for x in totals),min(x.bit_count() for x in masks)),ticks

def inverse_machine(u,n,word):
    # Locations of each output label, updated by inverse position action.
    locations=[inv(u[a]) for a in range(3)]; inverses=[inv(p) for p in u]
    observed=[[],[],[]]
    for a in word:
        for k in range(3):
            observed[k].append(locations[k].index(READ[a]))
            locations[k]=[inverses[a][loc] for loc in locations[k]]
    eqs=[[int(observed[i][t]==observed[j][t]) for t in range(len(word))] for i,j in PAIRS]
    return (sum(sum(row[:2]) for row in eqs),sum(map(sum,eqs)),sum(any(row) for row in eqs),min(len(set(row)) for row in observed))

def distance(p):
    seen=set(); cycles=0
    for i in range(len(p)):
        if i not in seen:
            cycles+=1; j=i
            while j not in seen: seen.add(j); j=p[j]
    return len(p)-cycles

def audit_bank(f,n,a,b):
    u=bank(f,n,a,b)
    for k in range(3):
        g,q=geometry(f,n,k,a,b)
        for p in (g,q,u[k]): assert sorted(p)==list(range(n))
        assert distance(g)%2==0 and distance(g)<=8
        assert all(u[k][r]!=READ[k] for r in READ)
    return u

def exact(f,n,a,b):
    u=audit_bank(f,n,a,b); table=[]; hist=[collections.Counter() for _ in range(4)]; ticks=0
    for word in itertools.product(range(3),repeat=8):
        answer,t=direct(u,n,word)
        assert answer==inverse_machine(u,n,word), (f,n,a,b,word)
        table.append(answer); ticks+=t
        for i,x in enumerate(answer): hist[i][x]+=1
    return table,[dict(sorted(h.items())) for h in hist],ticks

def seeded(table,seed,draws):
    hs=[collections.Counter() for _ in range(4)]; state=seed
    for _ in range(draws):
        index=0
        for _ in range(8):
            state,z=sm64(state); index=index*3+z%3
        row=table[index]
        for j,x in enumerate(row): hs[j][x]+=1
    return [dict(sorted(h.items())) for h in hs]

def sums(h): return [sum(int(k)*v for k,v in row.items()) for row in h]

def calculate(f,n,a,b,draws=100000,seedbase=426010000):
    start=time.monotonic(); table,h,ticks=exact(f,n,a,b)
    seed=seedbase+FAMILIES.index(f)*10000+a*1000+b*100+n
    sample=seeded(table,seed,draws)
    return dict(family=f,N=n,A=a,B=b,seed=seed,exact=h,seeded=sample,
                exact_sums=sums(h),seeded_sums=sums(sample),
                exact_physical_ticks=ticks,seconds=round(time.monotonic()-start,3))

def dump(path,obj):
    path=Path(path); path.parent.mkdir(parents=True,exist_ok=True)
    path.write_text(json.dumps(obj,indent=2,sort_keys=True)+'\n')

def cells(): return [(f,n,a,b) for f in FAMILIES for a in range(2) for b in range(2) for n in (7,8,9)]

def control():
    # Enumeration with one letter has just one path; explicit expected outcome.
    u=bank('DS',7,0,0)
    for size in (0,1,2,3):
        for word in itertools.product(range(3),repeat=size):
            x,_=direct(u,7,word); assert x==inverse_machine(u,7,word)
    assert direct([list(range(7))]*3,7,[0,1])[0]==(6,6,3,2)
    assert direct([list(range(7))]*3,7,[0,0])[0]==(6,6,3,1)
    assert sm64(0)==(0x9E3779B97F4A7C15,0xE220A8397B1DCDAF)
    for cell in cells(): audit_bank(*cell)
    # The cap collapses the low/high DS generator for these three rail sizes.
    for n in (7,8,9):
        for a in range(3): assert geometry('DS',n,a,0,0)[0]==geometry('DS',n,a,1,0)[0]
    return {'short_words':40,'cells':120,'prng_known_vector':True,'normalization_and_support_hand_checks':True}

if __name__=='__main__':
    import sys
    if sys.argv[1]=='control': print(json.dumps(control(),sort_keys=True))
    elif sys.argv[1]=='cell':
        f,n,a,b=sys.argv[2:6]; print(json.dumps(calculate(f,int(n),int(a),int(b))))
