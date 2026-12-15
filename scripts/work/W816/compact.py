"""A short contradiction for arbitrary fixed functions of two printed cards."""
from itertools import combinations
from functools import lru_cache
from pairs import *

def physical(cid,decks,material):
    # Rebuild the generator independently for every cell from the draw number.
    slot=cid//16
    B,Q,inv=material[slot]
    if decks:
        B=list(decks['D9' if slot==0 else 'D'])
    if cid&8:Q=inv
    m=30 if cid&4 else 27
    cols=range(m) if not cid&2 else [82*j//m for j in range(m)]
    start=(9,82,83)[slot]+81*(m+1)
    tape=[]
    for i in range(160):
        s=234899046*pow(16807,start+i+1,V.P)%V.P
        tape.append(((m-1)*s+V.P//2)//V.P)
    return B,Q[:m+1],cols,tape,3 if cid&1 else 1

def observations(wires):
    obs=defaultdict(list)
    for p,w in enumerate(wires):
        for i in range(4,len(w)):
            obs[w[i-1],w[i-2]].append((p,i))
    return obs

def build(wires,decks):
    obs=observations(wires)
    material=list(V.material())
    masks=defaultdict(list)
    for cid in range(48):
        c=L.Cell(cid,decks)
        deck,Q,C,tape,f=physical(cid,decks,material)
        assert tuple(deck)==c.B and tuple(map(tuple,Q))==c.Q and tape==c.tape
        assert list(C)==c.C and f==c.frame
        for (g,h),ev in obs.items():
            ranks=list(deck)
            ranks.remove(g)
            for p,i in ev:
                y=ranks.index(wires[p][i])
                masks[p,i].append(bits((a-tape[i-f])%c.A for a in range(c.A) if c.D[a][y]>=0))
    groups=[]
    for key,events in obs.items():
        # If all observations retain a common residue, every subset also does.
        active=[cid for cid in range(48) if fails(masks,events,cid)]
        if not active:continue
        group={}
        for n in range(1,len(events)+1):
            for combo in combinations(events,n):
                block=bits(cid for cid in active if fails(masks,combo,cid))
                if block:group.setdefault(block,combo)
        groups.append(group)
    return groups

def fails(masks,events,cid):
    common=-1
    for v in events:common &= masks[v][cid]
    return not common

def cover(groups,target):
    # Only one subset per pair is needed. The union of two would dominate.
    pool={}
    dp={0:()}
    suffix=[0]
    for group in reversed(groups):
        more=suffix[-1]
        for x in group:more|=x&target
        suffix.append(more)
    goal=suffix.pop()
    for group in groups:
        new=dp.copy()
        for block,combo in group.items():
            x=block&target
            if not x:continue
            if x not in pool or len(combo)<len(pool[x]):pool[x]=combo
            for mask,sel in dp.items():
                code=mask|x
                if code not in new or len(new[code])>len(sel)+len(combo):new[code]=sel+combo
        need=goal&~suffix.pop()
        dp={k:v for k,v in new.items() if k&need==need}
    reachable=0
    for mask in pool:reachable|=mask
    # Independent weighted cover recursion allowing (and charging for)
    # multiple subsets of one pair. This relaxation suffices as a lower bound.
    by={i:[s for s in pool if s>>i&1] for i in members(reachable)}
    @lru_cache(None)
    def cost(left):
        if not left:return 0
        v=min(members(left),key=lambda j:len(by[j]))
        return min(len(pool[s])+cost(left&~s) for s in by[v])
    answer=dp[reachable]
    assert len(set(answer))==len(answer)==cost(reachable)
    return dict(observations=answer,uncovered=list(members(target&~reachable)),states=len(dp),
                subproblems=cost.cache_info().currsize)

def check(wires,decks,sel,target):
    obs=defaultdict(list)
    for p,i in sel:
        assert i>=4
        obs[wires[p][i-1],wires[p][i-2]].append((p,i))
    material=list(V.material())
    evidence=[]
    for cid in members(target):
        deck,Q,C,tape,f=physical(cid,decks,material)
        m=len(C)
        for (g,h),ev in obs.items():
            fixed=deck[:]
            fixed.remove(g)
            # Directly emit every letter for each candidate pair value.
            permitted=[]
            for p,i in ev:
                possible=[]
                for x in range(m):
                    row=Q[(x+tape[i-f])%m]
                    if wires[p][i] in [fixed[row[col]] for col in C]:possible.append(x)
                permitted.append(possible)
            if not set.intersection(*map(set,permitted)):
                evidence.append(dict(cid=cid,g=g,h=h,ev=ev,allowed=permitted))
                break
        else:raise AssertionError(cid)
    return evidence

def tiny():
    r=rng('cover')
    for _ in range(250):
        groups=[]
        for i in range(3):
            masks=[[r.randrange(16) for _ in range(6)] for j in range(3)]
            selected={}
            for n in range(1,4):
                for sub in combinations(range(3),n):
                    block=bits(cid for cid in range(6) if fails(masks,sub,cid))
                    if block:selected.setdefault(block,tuple(i*3+j for j in sub))
            groups.append(selected)
        a=cover(groups,63)
        full=63^bits(a['uncovered'])
        for n in range(10):
            if any(full==union(sub,groups) for sub in combinations(range(9),n)):break
        assert len(a['observations'])==n

def union(sub,groups):
    done=0
    for group in groups:
        for x,S in group.items():
            if set(S)<=set(sub):done|=x
    return done

if __name__=='__main__':
    tiny()
    I.prepare(True)
    w=V.source()
    results={}
    import signal
    signal.setitimer(signal.ITIMER_PROF,25)
    for name,wires,decks in packets(w):
        if name=='eyes':signal.setitimer(signal.ITIMER_PROF,60)
        t=process_time()
        groups=build(wires,decks)
        summary={}
        for label,target in (('twelve',bits(IDS)),('all',(1<<48)-1)):
            a=cover(groups,target)
            E=check(wires,None if name=='eyes' else decks,a['observations'],target^bits(a['uncovered']))
            if name=='eyes':a['evidence']=E
            summary[label]=a
        summary['cpu']=process_time()-t
        print(name,[(k,len(summary[k]['observations']),summary[k]['uncovered']) for k in ('twelve','all')],summary['cpu'])
        results[name]=summary
        if name=='eyes':
            for e in summary['twelve']['evidence']:print(e)
    save('compact',results)
