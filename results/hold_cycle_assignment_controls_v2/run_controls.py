import itertools, json, random, sys
from functools import lru_cache

# Exact cycle-address cost for one label subset; cycle length is subset size.
def cycle_cost(block, times):
    L=len(block); first=block[0]; best=L+1; best_addr=None
    for rest in itertools.permutations(range(1,L)):
        addr={first:0}; addr.update(zip(block[1:],rest))
        support=set()
        for x in block:
            support.update((t-addr[x])%L for t in times[x])
        if len(support)<best: best=len(support); best_addr=addr.copy()
    return best,best_addr

def optimized(labels,times):
    n=len(labels); full=(1<<n)-1; cache={}
    def cost(mask):
        if mask not in cache:
            block=tuple(i for i in range(n) if mask>>i&1)
            cache[mask]=cycle_cost(block,times)[0]
        return cache[mask]
    @lru_cache(None)
    def dp(mask):
        if not mask:return (0,())
        anchor=(mask&-mask).bit_length()-1
        best=(10**9,())
        sub=mask
        while sub:
            if sub>>anchor&1:
                c,parts=dp(mask^sub); total=c+cost(sub)
                if total<best[0]:best=(total,(sub,)+parts)
            sub=(sub-1)&mask
        return best
    score,blocks=dp(full)
    detail=[]
    for mask in blocks:
        block=tuple(i for i in range(n) if mask>>i&1)
        c,addr=cycle_cost(block,times)
        detail.append({'labels':list(block),'length':len(block),'cost':c,'addresses':addr})
    return score,detail

# Independent oracle: enumerate unordered set partitions, then each cycle's
# distinct offsets directly, without using the optimized mask-DP or cache.
def brute_cycle(block,times):
    L=len(block); best=L+1; witness=None
    for offsets in itertools.product(range(L), repeat=L):
        if len(set(offsets))!=L: continue
        if offsets[0]!=0: continue
        union=set()
        for x,a in zip(block,offsets):
            for t in times[x]: union.add((t-a)%L)
        if len(union)<best: best=len(union); witness=offsets
    return best,witness

def brute_global(remaining,times):
    if not remaining:return 0,()
    anchor=remaining[0]; best=(10**9,())
    tail=set(remaining[1:])
    for size in range(1,len(remaining)+1):
        for rest in itertools.combinations(sorted(tail),size-1):
            block=(anchor,)+rest
            left=tuple(x for x in remaining if x not in block)
            c,_=brute_cycle(block,times); d,parts=brute_global(left,times)
            if c+d<best[0]:best=(c+d,(block,)+parts)
    return best

def relaxation(labels,times):
    n=len(labels); cycle_costs={}
    for L in range(1,n+1):
        counts=sorted(len({t%L for t in times[x]}) for x in labels)
        cycle_costs[L]=counts[L-1]
    @lru_cache(None)
    def f(total):
        if total==0:return 0
        return min(cycle_costs[L]+f(total-L) for L in range(1,total+1))
    return f(n)

def check_case(labels,times):
    fast,witness=optimized(labels,times)
    slow,parts=brute_global(tuple(labels),times)
    if fast!=slow: raise RuntimeError(('oracle mismatch',labels,times,fast,slow))
    for cyc in witness:
        if len(cyc['addresses'].values())!=cyc['length'] or sorted(cyc['addresses'].values())!=list(range(cyc['length'])):
            raise RuntimeError(('address collision',cyc))
    return fast,slow,relaxation(labels,times)

def four_heavy_bound(labels,times):
    """Independent small-N form of the recorded four-heavy relaxation."""
    if len(labels)<4: raise ValueError('four-heavy relaxation requires at least four labels')
    heavy=tuple(sorted(labels,key=lambda x:(-len(times[x]),x))[:4])
    light=tuple(x for x in labels if x not in heavy)
    allmask=(1<<4)-1
    @lru_cache(None)
    def heavy_cost(mask,L):
        block=tuple(heavy[i] for i in range(4) if mask>>i&1)
        if len(block)>L: return L+1
        if not block:return 0
        best=L+1
        for rest in itertools.permutations(range(1,L),len(block)-1):
            addr={block[0]:0}; addr.update(zip(block[1:],rest)); u=set()
            for x in block:u.update((t-addr[x])%L for t in times[x])
            best=min(best,len(u))
        return best
    light_counts={L:sorted(len({t%L for t in times[x]}) for x in light) for L in range(1,len(labels)+1)}
    @lru_cache(None)
    def dp(mask,total):
        if total==0:return 0 if mask==0 else 10**9
        best=10**9
        for L in range(1,total+1):
            for sub in range(16):
                if sub&mask!=sub:continue
                h=sub.bit_count(); q=L-h
                if h>L or q>len(light):continue
                light_cost=light_counts[L][q-1] if q else 0
                cc=max(heavy_cost(sub,L),light_cost)
                best=min(best,cc+dp(mask^sub,total-L))
        return best
    return dp(allmask,len(labels))

def main():
    if sys.flags.optimize: raise RuntimeError('optimized Python forbidden')
    labels=list(range(6)); weak={x:{0} for x in labels}
    score,oracle,relax=check_case(labels,weak)
    heavy_bound=four_heavy_bound(labels,weak)
    if (score,oracle,relax,heavy_bound)!=(6,6,1,4): raise RuntimeError(('fixed case unexpected',score,oracle,relax,heavy_bound))
    # A planted positive assignment: arbitrary 2+4 cycle partition with
    # distinct offsets; singleton time residues produce a literal support set.
    planted_blocks=((0,1),(2,3,4,5)); planted={}
    for block in planted_blocks:
        for a,x in enumerate(block): planted[x]={a}
    pscore,poracle,prelax=check_case(labels,planted)
    if pscore!=2 or poracle!=2: raise RuntimeError(('known planted support-2 control mismatch',pscore,poracle))
    witness_support=0; witness_cycles=[]
    for block in planted_blocks:
        L=len(block); addresses={x:i for i,x in enumerate(block)}
        residues={x:{(t-addresses[x])%L for t in planted[x]} for x in block}
        union=set().union(*residues.values())
        if sorted(addresses.values())!=list(range(L)) or any(len(r)!=1 for r in residues.values()) or len(union)!=1:
            raise RuntimeError(('explicit planted cycle invalid',block,addresses,residues,union))
        witness_support+=len(union); witness_cycles.append({'labels':list(block),'addresses':{str(k):v for k,v in addresses.items()},'residue_union':sorted(union),'support':len(union)})
    if witness_support!=2: raise RuntimeError(('planted witness support mismatch',witness_support))
    # A frozen set of small random differential cases.
    rng=random.Random(20261005); random_count=30; random_scores=[]
    for _ in range(random_count):
        n=rng.randrange(1,7); labs=list(range(n)); ts={}
        for x in labs:
            ts[x]={t for t in range(6) if rng.randrange(2)}
            if not ts[x]:ts[x]={rng.randrange(6)}
        random_scores.append(check_case(labs,ts))
    result={
      'status':'PASS','seed':20261005,'random_cases':random_count,
      'fixed_weak_relaxation_case':{'labels':6,'times':'all six labels have T_x={0}','exact_min_support':score,'independent_oracle':oracle,'quantile_reuse_relaxation':relax,'four_heavy_relaxation':heavy_bound,'support_le_5':'EXCLUDED_BY_EXACT_ASSIGNMENT','support_6':'COMPATIBLE'},
      'planted_positive_case':{'partition':[list(b) for b in planted_blocks],'times':{str(k):sorted(v) for k,v in planted.items()},'exact_min_support':pscore,'oracle':poracle,'relaxation':prelax,'planted_support_upper_bound':witness_support,'explicit_cycles':witness_cycles},
      'random_exact_oracle_agreements':len(random_scores),
      'random_min_max_exact_support':[min(v[0] for v in random_scores),max(v[0] for v in random_scores)],
      'algorithm':'Enumerate each block’s exact minimum union over injective addresses (rotation-gauge one address to zero), then subset DP over all label partitions; cycle length equals block size.',
      'scope':'Synthetic only; no Eye numeric values or actual-input files were read.'}
    with open('results/hold_cycle_assignment_controls_v2/result.json','w',encoding='utf-8',newline='\n') as f:json.dump(result,f,indent=2);f.write('\n')
    print(json.dumps(result,indent=2))
if __name__=='__main__': main()
