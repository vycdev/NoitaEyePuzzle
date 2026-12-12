"""Exact shared-word parses. No unknown labels or key search."""
from run import *
from itertools import combinations
from functools import lru_cache

def candidates(rows,runs,cross):
    bag=defaultdict(list)
    for j,rs in enumerate(runs):
        for a,b in rs:
            for i in range(a,b):
                for k in range(i+2,b+1):
                    bag[rows[j][i:k]].append((j,i))
    groups=[]
    for w,occ in bag.items():
        valid=[]
        for k in range(2,len(occ)+1):
            for subset in combinations(occ,k):
                if len({(j>=6 if cross else j) for j,i in subset})<2: continue
                cells=frozenset((j,u) for j,i in subset for u in range(i,i+len(w)))
                if len(cells)==k*len(w):
                    valid.append((w,subset,cells))
        if valid: groups.extend(valid)
    return groups

def verify(rows,runs,cross,chosen):
    labels=set()
    used=set()
    gains=[0,0,0]
    for w,where in chosen:
        assert w not in labels
        labels.add(w)
        assert len({j>=6 if cross else j for j,i in where})>=2
        for j,i in where:
            assert any(a<=i and i+len(w)<=b for a,b in runs[j])
            assert rows[j][i:i+len(w)]==w
            gains[0]+=len(w)
            gains[1]+=len(w)-1
            if j>=6: gains[2]+=len(w)
            for k in range(i,i+len(w)):
                assert (j,k) not in used
                used.add((j,k))
    return gains

def solve(rows,runs,cross=False):
    items=candidates(rows,runs,cross)
    gains=[(len(c),len(c)-len(s),sum(j>=6 for j,k in c)) for w,s,c in items]
    incident=defaultdict(set)
    for k,(w,s,c) in enumerate(items):
        for p in c: incident[p].add(k)
        incident[w].add(k)
    conflicts=[set() for _ in items]
    for g in incident.values():
        for k in g: conflicts[k].update(g)
    left=set(range(len(items)))
    comps=[]
    while left:
        comp={next(iter(left))}
        while True:
            bigger=set.union(*(conflicts[k] for k in comp))
            if comp==bigger: break
            comp=bigger
        left-=comp
        comps.append(comp)

    def component(comp):
        # Exhaustive canonical earliest-cell branching. Every feasible parse
        # skips the cell or uses exactly one of its possible bundles.
        visits=0
        def walk(v):
            nonlocal visits
            visits+=1
            if visits>10**7: raise RuntimeError('cap')
            if not v: return [(0,())]*3
            p=min(min(items[k][2]) for k in v)
            opts=v&incident[p]
            best=walk(v-opts)
            for k in opts:
                sub=walk(v-conflicts[k])
                for i,(val,wit) in enumerate(sub):
                    best[i]=max(best[i],(val+gains[k][i],wit+(k,)))
            return best
        sol=walk(comp)
        # Second computation by individual vertex deletion with memoization.
        @lru_cache(None)
        def mwis(v):
            if not v: return (0,0,0)
            k=max(v,key=lambda a:len(conflicts[a]&v))
            omit=mwis(v-{k})
            take=mwis(v-conflicts[k])
            return tuple(max(x,y+z) for x,y,z in zip(omit,take,gains[k]))
        assert mwis(frozenset(comp))==tuple(s for s,w in sol)
        mwis.cache_clear()
        return visits,sol
    solutions=[component(v) for v in comps]
    result=[]
    for i in range(3):
        value=sum(s[i][0] for _,s in solutions)
        wit=[items[k][:2] for _,s in solutions for k in s[i][1]]
        assert verify(rows,runs,cross,wit)[i]==value
        result.append(dict(value=value,witness=[[list(w),pos] for w,pos in wit]))
    # Independent singleton certificate using only digraph panel support.
    pairs=defaultdict(set)
    for j,rs in enumerate(runs):
        for a,b in rs:
            for k in range(a,b-1):
                pairs[rows[j][k:k+2]].add(j>=6 if cross else j)
    forced={}
    inventory=set()
    possible=set()
    for j,rs in enumerate(runs):
        for a,b in rs:
            for i in range(a,b):
                t=rows[j][i]
                inventory.add(t)
                if not any(a<=k<b-1 and len(pairs[rows[j][k:k+2]])>=2 for k in (i-1,i)):
                    forced[t]=(j,i)
                else: possible.add((j,i))
    assert possible=={p for w,s,c in items for p in c}
    return dict(words=len({w for w,s,c in items}),options=len(items),possible=len(possible),
                inventory=sorted(inventory),forced=forced,components=sorted(map(len,comps)),
                visits=sum(n for n,v in solutions),opt=result)

def check():
    # Directly enumerate cut masks, without constructing candidate bundles.
    for values in product(range(2),repeat=8):
        rows=[bytes(values[:4]),bytes(values[4:])]
        best=[0,0]
        for x,y in product(range(8),repeat=2):
            sets=[]
            counts=[0,0]
            for row,mask in zip(rows,[x,y]):
                cuts=[0]+[k+1 for k in range(3) if mask>>k&1]+[4]
                words=[row[a:b] for a,b in zip(cuts,cuts[1:]) if b-a>1]
                sets.append(set(words))
                counts[0]+=sum(map(len,words))
                counts[1]+=sum(len(w)-1 for w in words)
            if sets[0]==sets[1]:
                best=[max(a,b) for a,b in zip(best,counts)]
        assert best==[s['value'] for s in solve(rows,[[(0,4)]]*2)['opt'][:2]]
    return 256

if __name__=='__main__':
    start=time.monotonic()
    _,rows=load()
    info={'tiny':check()}
    for name,runs in [('main',RUNS),('suffix',[[(24,n)] for n in LENS])]:
        for cross in (False,True):
            v=solve(rows,runs,cross)
            assert len(v['forced'])==len(v['inventory'])
            print(name,cross,v['words'],v['possible'],len(v['forced']),
                  [r['value'] for r in v['opt']],v['visits'])
            info[name+str(int(cross))]=v
    info['seconds']=time.monotonic()-start
    print(info['seconds'])
    save('coverage.json',info)
