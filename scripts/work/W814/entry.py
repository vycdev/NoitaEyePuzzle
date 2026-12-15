"""Existence of a short prefix entering a universal subbank. No output paths."""
import time
import itertools as it
from setup814 import A, deals, packets, eyes, save, rng
from universal import closure, analytic, direct
from refine import Limit, Cap

def paths(b,s,q,core,w,route,lim):
    n=len(b)
    pos=bytes(s.index(i) for i in range(n))
    keep={}
    def rec(state,t,need,ban,path):
        r=state[0] if route else state.index(w[t])
        if r in core:
            keep.setdefault((need,ban),path)
            return
        if t==len(w)-1 or r in ban: return
        bank=need|{r}
        if len(bank)>37: return
        anchor=q[r]
        if route:
            future=tuple(pos[i] for i in state)
            # Unless the anchor holds a watched card, only partners
            # holding watched cards can change any relevant position.
            choices=range(n) if anchor in future else {anchor,*future}
            for h,y in enumerate(choices):
                if h: lim.split()
                z=anchor^y^future[0] if future[0] in (anchor,y) else future[0]
                if z in bank: continue
                new=tuple(anchor^y^v if v in (anchor,y) else v for v in future[1:])
                rec(new,t+1,bank,ban|{z},path+[(r,y)])
        else:
            deck=bytearray(state[j] for j in s)
            watch=set(w[t:])
            seen=set()
            for d in range(n):
                y=q[(r+d)%n]
                i,j=deck[anchor],deck[y]
                # All swaps of two unwatched cards have the same effect.
                if d and i not in watch and j not in watch: continue
                deck[anchor],deck[y]=j,i
                landing=deck.index(w[t])
                key=landing,tuple(deck.index(g) for g in w[t+1:])
                if key not in seen:
                    if seen: lim.split()
                    seen.add(key)
                    if landing not in bank:
                        rec(bytes(deck),t+1,bank,ban|{landing},path+[(r,y)])
                deck[anchor],deck[y]=i,j
    start=tuple(b.index(g) for g in w) if route else b
    rec(start,0,core,frozenset(pos[r] for r in core),[])
    return keep

def test(b,s,q,core,obs,L,lim):
    assert core.isdisjoint(s.index(r) for r in core)
    layers=[]
    # Only identical *complete* tested prefixes may use a copied path.
    for row in sorted(set(r[:L+1] for r in obs)):
        p=paths(b,s,q,core,row,0,lim[0])
        v=paths(b,s,q,core,row,1,lim[1])
        assert p.keys()==v.keys()
        if not p: return False
        layers.append((row,p,v))
    def verify(trace,bank):
        assert len(bank)<=37 and core<=bank
        for row,path in trace:
            deck=b
            for t,(r,y) in enumerate(path):
                assert r in bank-core and deck[r]==row[t]
                deck=[deck[j] for j in s]
                deck[q[r]],deck[y]=deck[y],deck[q[r]]
                assert deck.index(row[t]) not in bank
            start=deck.index(row[len(path)])
            assert start in core
        # One more step from **each** C reader to every nonrepeat.
        # Test in a deck labelled by previous position, independent of history.
        for r in core:
            for g in range(len(b)):
                if g==r: continue
                d=list(s)
                x,y=q[r],s.index(g)
                if y not in core: d[x],d[y]=d[y],d[x]
                assert d.index(r) not in bank and d.index(g) in core
    def join(route):
        order=sorted(layers,key=lambda z:len(z[1]),reverse=bool(route))
        def loop(i,bank,ban,trace):
            if i==len(layers):
                verify(trace,bank)
                return True
            row=order[i][0]
            options=order[i][route+1]
            first=True
            for (reads,lands),p in options.items():
                if len(bank|reads)>37: continue
                if route:
                    if not (bank|reads).isdisjoint(ban|lands): continue
                elif reads&ban or bank&lands: continue
                if not first: lim[route].split()
                first=False
                if loop(i+1,bank|reads,ban|lands,trace+[(row,p)]): return True
            return False
        return loop(0,core,frozenset(),[])
    ans=join(0)
    assert ans==join(1)
    return ans

def tiny():
    rand=rng('entry/tiny')
    total=yes=0
    n=6;b=bytes(range(n))
    for _ in range(16):
        core=frozenset({0,1})
        while True:
            s=bytes(rand.sample(range(n),n))
            if core.isdisjoint(s[:2]): break
        q=bytes(rand.sample(range(2),2)+rand.sample(range(2,n),n-2))
        for w in it.product(b,repeat=3):
            if w[0]==w[1] or w[1]==w[2]: continue
            truth=False
            for ds in it.product(b,repeat=2):
                live=b;R=set(core);land={s.index(i) for i in core}
                for t,g in enumerate(w):
                    r=live.index(g)
                    if r in core:
                        truth|=R.isdisjoint(land)
                        break
                    if t==2: break
                    R.add(r)
                    live=[live[j] for j in s]
                    a,c=q[r],q[(r+ds[t])%n]
                    live[a],live[c]=live[c],live[a]
                    land.add(live.index(g))
            assert test(b,s,q,core,[bytes(w)],2,[Limit(),Limit()])==truth
            total+=1;yes+=truth
    return [total,yes]

def supplied(models):
    checks=0
    for m,core in models:
        b,s,q=deals()[m]
        rand=rng('entry/'+str(m)+'/'+str(len(core)))
        for _ in range(8):
            # A true transient reader with safe unmarked landing.
            x=rand.choice([i for i in range(83) if i not in core and i not in {s.index(r) for r in core}
                           and s.index(i) not in core|{i}])
            rows=[]
            for h in range(9):
                r=rand.choice(sorted(core))
                pair=bytes([b[x],b[s[r]]])
                assert pair[0]!=pair[1]
                row=bytearray(pair)
                for j in range(4): row.append((row[-1]+rand.randrange(1,83))%83)
                rows.append(bytes(row))
            assert not test(b,s,q,core,rows,0,[Limit(),Limit()])
            assert test(b,s,q,core,rows,1,[Limit(),Limit()])
            checks+=1
    return checks

if __name__=='__main__':
    st=time.process_time()
    models=[]
    for m,(b,s,q) in enumerate(deals()):
        for c in closure(q,37):
            if c.isdisjoint(s.index(i) for i in c):
                assert analytic(s,q,c) and direct(s,q,c,range(1,83))
                models.append((m,c))
    out=dict(tiny=tiny(),supplied=supplied(models),eligible=len(models),checks_cpu=time.process_time()-st)
    print(out,flush=True)
    stats=out['packets']={}
    rows,_=eyes()
    for name,laws,obs in packets(rows):
        results=[]
        st=time.process_time()
        for m,c in models:
            for f in [1,3]:
                body=[w[f:] for w in obs]
                assert all(not A.edits.has_double(w) for w in body)
                limits=[Limit(),Limit()]
                try:
                    value=next((k for k in range(6) if test(*laws[m],c,body,k,limits)),None)
                except Cap:
                    value='cap'
                results.append([m,len(c),f,value,*[z.splits for z in limits]])
        stats[name]=dict(cpu=time.process_time()-st,cells=results)
        print(name,stats[name]['cpu'],[x[3] for x in results],flush=True)
        save('entry',out)
