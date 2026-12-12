"""Sharp lower bounds on exceptions via disjoint common subsequences."""
from support import *
from itertools import product

def lcs(a,b):
    dp=[0]*(len(b)+1)
    for v in a:
        prev,dp=dp,[0]
        for j,w in enumerate(b):
            dp.append(1+prev[j] if v==w else max(dp[-1],prev[j+1]))
    return dp[-1]

def local(a,b):
    target=lcs(a,b)
    for d in range(len(a)+1):
        choices=[]
        for removed in combinations(a,d):
            left=[v for v in a if v not in removed]
            right=[v for v in b if v not in removed]
            if left==right: choices.append(removed)
        if choices:
            assert len(a)-target==d
            return d,choices

def run():
    t=time.monotonic()
    assert local([0,2,1],[0,2,1])==(0,[()])
    assert local([0,2,1],[1,2,0])[0]==2
    x,fixed=load()
    sets=[{v for v in s if w.count(v)>=2} for w,s in zip(x,eligible(x,fixed))]
    seq=[sorted(s,key=w.index) for s,w in zip(sets,x)]
    seen=set()
    pairs=[]
    choices=[]
    all_choices=[]
    for i,j in combinations(range(9),2):
        names=sets[i]&sets[j]
        if len(names)<2: continue
        used=set(product([i,j],names))
        assert not used & seen
        seen.update(used)
        a,b=([v for v in seq[k] if v in names] for k in (i,j))
        d,options=local(a,b)
        rev,_=local(a,b[::-1])
        pairs.append((i,j,a,b,d,rev))
        choices.append([tuple(zip(panels,op)) for op in options for panels in product((i,j),repeat=d)])
        # All inclusion-minimal local covers, including non-minimum ones.
        covers=[]
        for size in range(len(a)+1):
            for subset in combinations(a,size):
                if any(c.issubset(subset) for c in covers): continue
                if [v for v in a if v not in subset]==[v for v in b if v not in subset]:
                    covers.append(set(subset))
        all_choices.append([tuple(zip(panels,sorted(op))) for op in covers
                            for panels in product((i,j),repeat=len(op))])
    low=sum(row[4] for row in pairs)
    tested=Counter()
    def extend(removed,remaining):
        new=[[v for v in s if (i,v) not in removed] for i,s in enumerate(seq)]
        ok=feasible(new)
        assert ok==closure(new)
        tested[len(removed)]+=1
        if ok: return removed
        if remaining==0: return None
        # Branch on one remaining cycle. Each directed edge must lose
        # at least one endpoint in its own panel for that edge to vanish.
        graph=TopologicalSorter()
        source={}
        for i,s in enumerate(new):
            for a,b in zip(s,s[1:]):
                graph.add(b,a)
                source[a,b]=i
        try:
            graph.prepare()
        except CycleError as e:
            cycle=e.args[1]
        cut=set()
        for a,b in zip(cycle,cycle[1:]):
            i=source[a,b]
            cut.update([(i,a),(i,b)])
        for site in sorted(cut):
            ans=extend(removed|{site},remaining-1)
            if ans is not None: return ans
        return None
    # At the lower bound every deletion has to be in a local optimum.
    for chosen in product(*choices):
        removed=extend(set().union(*chosen),0)
        if removed is not None: break
    if removed is None:
        # A local optimum need not be contained in a larger repair.
        # Search again from all minimal local covers to avoid assuming nesting.
        for limit in range(low+1,len(seen)+1):
            for chosen in product(*all_choices):
                base=set().union(*chosen)
                if len(base)<=limit:
                    removed=extend(base,limit-len(base))
                    if removed is not None: break
            if removed is not None: break
    assert removed is not None
    orientations=Counter()
    for flips in product([False,True],repeat=8):
        flips=(False,)+flips
        bound=sum(rev if flips[i]!=flips[j] else d for i,j,a,b,d,rev in pairs)
        oriented=[s[::-1] if f else s for s,f in zip(seq,flips)]
        assert not feasible(oriented) and not closure(oriented)
        orientations[bound]+=1
    out=dict(eligible=sum(map(len,seq)),constrained=len(seen),pairs=pairs,lower=low,minimum=len(removed),tested=tested,
             exemption=[[NAMES[i],v] for i,v in sorted(removed)],
             orientation_bounds=orientations,seconds=time.monotonic()-t)
    (OUT/'defects.json').write_text(json.dumps(out,indent=2)+'\n')
    print(out)

if __name__=='__main__': run()
