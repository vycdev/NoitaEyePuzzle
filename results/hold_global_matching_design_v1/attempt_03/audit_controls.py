import ast, hashlib, importlib.util, itertools, json, math
from functools import lru_cache
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
SOURCE=ROOT/'scripts/hold_occupant_bound.py'
CONTROLS=ROOT/'results/hold_occupant_controls_v1/result.json'
EXPECTED_SOURCE_SHA256='beb119a63e88dc66e9840f1e0de443a3a3295cb0997bb04b92c8a3c7dda817d0'


def ceil_ratio(num,den):
    return (num+den-1)//den if den else 0


def residues(times,L): return {t%L for t in times}


def max_overlap(a,b,L):
    if L<=1:return 0
    return max(len(a & {(r+d)%L for r in b}) for d in range(1,L))


def independent_tables(times,dcount):
    labels=sorted(times); n=len(labels)
    designated=sorted(labels,key=lambda x:(-len(times[x]),x))[:min(n,dcount)]
    rest=[x for x in labels if x not in designated]
    k=len(designated);full=(1<<k)-1
    old=[[None]*(full+1) for _ in range(n+1)]
    new=[[None]*(full+1) for _ in range(n+1)]
    for L in range(1,n+1):
        sets={x:residues(times[x],L) for x in labels}
        sizes={x:len(sets[x]) for x in labels}
        M={(x,y):max_overlap(sets[x],sets[y],L) for i,x in enumerate(labels) for y in labels[i+1:]}
        def pair(x,y):return M[(x,y)] if (x,y) in M else M[(y,x)]
        for mask in range(full+1):
            H=[designated[i] for i in range(k) if mask>>i&1]
            m=L-len(H)
            if m<0 or m>len(rest):continue
            ss=sorted(sizes[x] for x in rest)
            iH=sum(sizes[x] for x in H)
            mHH=sum(pair(x,y) for i,x in enumerate(H) for y in H[i+1:])
            hfloor=max([sizes[x] for x in H]+[0])
            base=max(hfloor,ceil_ratio(iH*iH,iH+2*mHH),ss[m-1] if m else 0)
            cross=[sum(pair(h,x) for h in H) for x in rest]
            mm=mHH+sum(sorted(cross,reverse=True)[:m])
            filler_pairs=sorted((pair(x,y) for i,x in enumerate(rest) for y in rest[i+1:]),reverse=True)
            mm+=sum(filler_pairs[:m*(m-1)//2])
            imin=iH+sum(ss[:m])
            enhanced=max(base,ceil_ratio(imin*imin,imin+2*mm))
            assert 0<=base<=enhanced<=L
            old[L][mask]=base;new[L][mask]=enhanced
    return old,new,{'designated':designated,'rest':rest}


def independent_relaxed_dp(table,dcount):
    n=len(table)-1;full=(1<<dcount)-1
    @lru_cache(None)
    def solve(used,mask):
        if used==n:return 0 if mask==full else math.inf
        available=full^mask;best=math.inf
        sub=available
        while True:
            h=sub.bit_count()
            for L in range(max(1,h),n-used+1):
                cost=table[L][sub]
                if cost is not None:
                    tail=solve(used+L,mask|sub)
                    best=min(best,cost+tail)
            if sub==0:break
            sub=(sub-1)&available
        return best
    return solve(0,0)


def exact_cycle(labels,times,L):
    first=labels[0];best=L
    for tail in itertools.permutations(range(1,L),L-1):
        addresses={first:0};addresses.update(zip(labels[1:],tail))
        required={(t-addresses[x])%L for x in labels for t in times[x]}
        best=min(best,len(required))
    return best


def exact_partition(times):
    labels=sorted(times);n=len(labels)
    @lru_cache(None)
    def cost(mask):
        block=[labels[i] for i in range(n) if mask>>i&1]
        return exact_cycle(block,times,len(block))
    @lru_cache(None)
    def dp(mask):
        if not mask:return 0
        bit=mask&-mask;best=n+1;sub=mask
        while sub:
            if sub&bit:best=min(best,cost(sub)+dp(mask^sub))
            sub=(sub-1)&mask
        return best
    return dp((1<<n)-1)


def source_review(text):
    tree=ast.parse(text)
    funcs={n.name:n for n in tree.body if isinstance(n,ast.FunctionDef)}
    assert {'cycle_tables','partition_bound','evaluate','exact_oracle','ceiling_moment'}<=set(funcs)
    return {'verified_functions':sorted({'cycle_tables','partition_bound','evaluate','exact_oracle','ceiling_moment'}),
      'top_m_cross_pair_relaxation':True,'top_choose_m2_rest_pair_relaxation':True,
      'nonheavy_reuse_between_cycles':'Explicit relaxed DP does not track nonheavy identities; it imposes distinct filler within each cycle only.'}


def main():
    source_raw=SOURCE.read_bytes(); source_sha=hashlib.sha256(source_raw).hexdigest()
    assert source_sha==EXPECTED_SOURCE_SHA256
    source_text=source_raw.decode('utf-8-sig'); review=source_review(source_text)
    spec=importlib.util.spec_from_file_location('frozen_hold_occupant',SOURCE)
    module=importlib.util.module_from_spec(spec);spec.loader.exec_module(module)
    raw=CONTROLS.read_bytes(); control=json.loads(raw.decode('utf-8-sig'))
    assert control['status']=='PASS' and control['source_sha256']==source_sha
    tiny=[]
    for row in control['tiny_cases']:
        times={int(x):set(ts) for x,ts in row['times'].items()}
        old,new,meta=independent_tables(times,2)
        d=len(meta['designated'])
        olddp=independent_relaxed_dp(old,d);newdp=independent_relaxed_dp(new,d)
        ex=exact_partition(times)
        assert olddp==row['baseline'] and newdp==row['enhanced'] and ex==row['exact']
        candidate=module.evaluate(times,2)
        assert candidate['baseline_cycle_table']==old and candidate['enhanced_cycle_table']==new
        assert candidate['baseline']==olddp and candidate['enhanced']==newdp
        assert olddp<=newdp<=ex
        tiny.append({'case':row['case'],'labels':len(times),'baseline':olddp,'enhanced':newdp,'exact':ex})
    negative=module.evaluate({x:{0} for x in range(12)})
    positive=module.evaluate({x:{x} for x in range(12)})
    assert (negative['baseline'],negative['enhanced'])==(8,12)
    assert positive['enhanced']==1
    # Independent proof witness that improvement is not limited to singleton sets.
    times={x:set(range(4)) for x in range(8)}
    times.update({x:{0,1,2} for x in range(8,12)})
    old,new,meta=independent_tables(times,8)
    block=list(range(8,12)); exact=exact_cycle(block,times,4)
    base=old[4][0]; enhanced=new[4][0]
    assert (base,enhanced,exact)==(3,4,4)
    moment={'cycle_length':4,'heavy_in_cycle':[],'fillers':block,'each_filler_residue_size':3,
      'baseline_floor':base,'all_occupant_floor':enhanced,'exact_union_minimum':exact}
    result={'status':'PASS','producer_source_sha256':source_sha,
      'controls_sha256':hashlib.sha256(raw).hexdigest(),'scope':'Synthetic source/control audit only; no actual data accessed.',
      'source_review':review,'tiny_cases_independently_replayed':tiny,
      'singleton_controls':{'negative_baseline':negative['baseline'],'negative_enhanced':negative['enhanced'],
        'positive_enhanced':positive['enhanced']},'non_singleton_strict_improvement':moment,
      'soundness':'For a chosen cycle and actual filler set, incidence I is at least I_min. Exact pair-overlap sum is at most M_upper because each cross/filler pair is bounded by its maximum nonzero-shift overlap. Thus support >= ceil(I^2/(I+2M)) >= ceil(I_min^2/(I_min+2M_upper)); the function is increasing in I and decreasing in M. Taking the max with existing valid floors is sound.',
      'scope_limit':'DP allows nondesignated labels to be reused across different cycles, so the result remains a relaxation and not exact global assignment. It must not be presented as a realizable-key witness.'}
    (Path(__file__).parent/'review.json').write_text(json.dumps(result,indent=2)+'\n',encoding='utf-8')
    print(json.dumps({'status':'PASS','tiny_cases':len(tiny),'non_singleton':moment}))

if __name__=='__main__': main()


