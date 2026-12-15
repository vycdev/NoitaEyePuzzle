"""Local substitution bounds and exhaustive decisions on untouched events."""
from itertools import product,combinations
from functools import lru_cache
from pairs import *
from test import plant

def hitting(sets):
    # Branch on the uncovered requirement with fewest remaining choices.
    @lru_cache(None)
    def H(left):
        if not left:return 0
        row=min(left,key=len)
        return 1+min(H(tuple(s for s in left if v not in s)) for v in row)
    n=H(tuple(map(frozenset,sets)))
    # Independent DP. Each position covers a mask of requirements.
    opts={bits(j for j,s in enumerate(sets) if x in s) for s in sets for x in s}
    dp={0:0}
    for cover in opts:
        for old,cost in list(dp.items()):
            dp[old|cover]=min(dp.get(old|cover,10000),cost+1)
    assert dp[(1<<len(sets))-1]==n
    return n

def footprint(p,i,f):
    # At t=1 the earlier card is supplied by the frame or deck.
    return {(p,j) for j in range(max(f,i-2),i+1)}

def reduce(c,wires,ys):
    R,edges,rev,events=groups(c,wires,ys)
    f=c.frame
    blocked=set()
    bad=[]
    for key,ev in events.items():
        if edges[key]:continue
        for p,i,_ in ev:blocked.update(footprint(p,i,f))
        subsets=[]
        for n in range(1,len(ev)+1):
            for combo in combinations(ev,n):
                if any(z.issubset(combo) for z in subsets):continue
                allowed=(1<<30)-1
                for _,_,s in combo:allowed&=s
                if allowed:continue
                subsets.append(set(combo))
                bad.append(set.union(*(footprint(p,i,f) for p,i,s in combo)))
        assert subsets
    reduced={}
    keep=set()
    for key,ev in events.items():
        for p,i,s in ev:
            if blocked.isdisjoint(footprint(p,i,f)):
                reduced[key]=reduced.get(key,(1<<30)-1)&s
                keep.add((p,i))
    # Forward lists recomputed by occurrence. Discard nearby clocks in
    # each panel independently of the position set above.
    by=defaultdict(list)
    for p,w in enumerate(wires):
        for i in range(f+1,len(w)):
            g=w[i-1]
            h=c.B[0] if i==2 else w[i-2]
            deck=list(c.B)
            deck.remove(g)
            y=deck.index(w[i])
            ok={x for x in range(30) if c.D[(x+c.tape[i-f])%30][y]>=0}
            by[g,h].append((p,i,ok))
    forbidden=set()
    for key,ev in by.items():
        assert set.intersection(*(z for p,i,z in ev))==rev[key]
        if not rev[key]:
            for p,i,s in ev:forbidden.update((p,t) for t in range(i-2,i+3))
    right={}
    for key,ev in reversed(list(by.items())):
        for p,i,S in ev:
            assert ((p,i) in keep)==((p,i) not in forbidden)
            if (p,i) in keep:right.setdefault(key,set(range(30))).intersection_update(S)
    assert reduced=={k:bits(v) for k,v in right.items()} and all(reduced.values())
    return dict(bound=hitting(bad),panels=hitting([{p for p,i in x} for x in bad]),
                cores=len(bad),blocked=len(blocked),retained=len(keep),pairs=len(right)),reduced,right,keep

def partial(c,wires,U,V,keep):
    for p,i in keep:
        w=wires[p]
        g=w[i-1]
        h=c.B[0] if i==2 else w[i-2]
        row=(U[g]-V[h]+c.tape[i-c.frame])%30
        deck=[a for a in c.B if a!=g]
        assert w[i] in {deck[c.Q[row][j]] for j in c.C}

def controls():
    r=rng('changes')
    for _ in range(400):
        sets=[set(r.sample(range(8),r.randint(1,6))) for _ in range(r.randrange(10))]
        n=next(n for n in range(9) if any(all(not q.isdisjoint(a) for q in sets)
                                              for a in combinations(range(8),n)))
        assert hitting(sets)==n
    hist=Counter()
    for cid,e in product(IDS,(1,-1)):
        c,wires,js,word,first,d,U,V=plant(cid,e,'arbitrary','changes')
        for n in (0,1,3,10,30):
            new=[w[:] for w in wires]
            changed=set(r.sample([(p,i) for p,w in enumerate(new) for i in range(4,len(w))],n))
            for p,i in sorted(changed):
                w=new[p]
                w[i]=r.choice(sorted(set(range(83))-set(w[i-1:i+2])))
            ys,_=I.traces(c,new)
            z,ed,rev,keep=reduce(c,new,ys)
            untouched={x for x in keep if changed.isdisjoint(footprint(*x,c.frame))}
            partial(c,new,U,V,untouched)
            assert z['bound']+int(keep!=untouched)<=n
            hist[n,z['bound']]+=1
    return sorted([n,b,v] for (n,b),v in hist.items())

def run(solver,other):
    I.prepare()
    report=dict(controls=controls(),cpu={},packets={})
    w,_=public()
    for name,wires,decks in packets(w):
        t=process_time()
        a=b=0.
        packet=report['packets'][name]=[]
        for cid in IDS:
            c=I.cell(cid,decks)
            ys,_=I.traces(c,wires)
            if ys is None:continue
            meta,edges,rev,keep=reduce(c,wires,ys)
            meta['cid']=cid
            budget=3 if name=='eyes' else .095
            remaining=[budget,budget]
            status=Counter()
            nodes=checked=0
            for i,(e,d) in enumerate(product((1,-1),range(30))):
                z,H=shared(solver,30,83,edges,rev,e,d,[v/(60-i) for v in remaining])
                if H is not None:partial(c,wires,*signs(H,e,d),keep)
                status[z['status']]+=1
                nodes+=z['nodes'];checked+=z['checked']
                remaining[0]-=z['a'];remaining[1]-=z['b']
                a+=z['a'];b+=z['b']
            z,uv=independent(other,30,83,edges,rev,(budget,budget))
            if uv:partial(c,wires,*uv,keep)
            a+=z['a'];b+=z['b']
            meta.update(independent=z,shared=status,nodes=nodes,checked=checked)
            packet.append(meta)
            if name=='eyes':print(meta)
        report['cpu'][name]=[process_time()-t,a,b]
        print(name,report['cpu'][name],Counter(m['independent']['status'] for m in packet),flush=True)
    save('residual',report)

if __name__=='__main__':
    with process('shared') as solver,process('rows') as other:run(solver,other)
