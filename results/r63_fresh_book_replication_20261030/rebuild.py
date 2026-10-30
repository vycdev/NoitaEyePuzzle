"""Independent row-to-table/bootstrap/Markdown reconstruction; no report imports."""
from common import *
import collections,itertools,math,statistics,time
from fractions import Fraction as F
import numpy as np
from scipy.stats import beta,binom

def canon(x):
    if isinstance(x,float):return round(x,10)
    if isinstance(x,dict):return {str(k):canon(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [canon(v) for v in x]
    return x

def exact_ci(k,n):return None if n==0 else [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]

def test(states):
    yes=states['10'];no=states['01'];n=yes+no
    p=float(binom.sf(yes-1,n,.5)) if n else 1.
    two=min(1.,2*float(binom.cdf(min(yes,no),n,.5))) if n else 1.
    return dict(discordant=n,R_only=yes,K0_only=no,one_sided_R_greater=p,two_sided=two)

def stats(blocks,jobs):
    n=len(blocks);states={s:0 for s in ('00','01','10','11')};arms={}
    for r,k in blocks:states[str(int(r['C5']))+str(int(k['C5']))]+=1
    for i,name in enumerate(ARMS):
        x=[p[i] for p in blocks];C=sum(int(r['C5']) for r in x);J=sum(int(r['J5']) for r in x)
        S=[r['S2'] for r in x];E=[r['E8'] for r in x if r['E8'] is not None]
        hits=[sum(r['lag_hits'][lag] for r in x) for lag in range(64)];op=[sum(r['lag_opportunities'][lag] for r in x) for lag in range(64)]
        rational_mean=F(sum(S),n) if n else None
        canonical_mean=(int(rational_mean) if rational_mean.denominator==1 else float(rational_mean)) if n else None
        arms[name]=dict(n=n,C5=C,J5=J,C5_rate=C/n if n else None,C5_exact95=exact_ci(C,n),J5_rate=J/n if n else None,J5_exact95=exact_ci(J,n),
                       S2_sum=sum(S),S2_mean=canonical_mean,S2_median=statistics.median(S) if n else None,S2_range=[min(S),max(S)] if n else None,
                       E8_defined=len(E),E8_missing=n-len(E),E8_sum=sum(E),E8_mean=sum(E)/len(E) if E else None,E8_median=statistics.median(E) if E else None,
                       lag_hits=hits,lag_opportunities=op,no_doubles=sum(r['doubles']==0 for r in x),unknown_closures=sum(r['closure_status']=='UNKNOWN' for r in x),
                       early_pass=sum(sum(r['lag_opportunities'][:4])>0 and sum(r['lag_hits'][:4])*144<=sum(r['lag_opportunities'][:4])*6 for r in x),
                       next_pass=sum(sum(r['lag_opportunities'][4:8])>0 and sum(r['lag_hits'][4:8])*144>=sum(r['lag_opportunities'][4:8])*8 for r in x),S2_pass=sum(r['S2'] in range(45,96) for r in x))
    return dict(planned=len(jobs),n=n,missing=len(jobs)-n,states=states,paired_test=test(states),arms=arms)

def weighted_test(blocks,weights):
    by=collections.defaultdict(list)
    for a,b in blocks:
        if a['C5']!=b['C5']:by[weights[a['trial']]].append(a['C5'])
    if not by:return dict(status='EXACT',p=1.,discordant=0)
    if len(by)>2:return dict(status='NOT_REQUESTED_FOR_MORE_THAN_TWO_DISTINCT_WEIGHTS',unweighted_exact_test_is_separate=True)
    groups=sorted(by);observed=sum((w*sum(by[w]) for w in groups),F());numerator=0;total=sum(len(v) for v in by.values())
    if len(groups)==1:
        n=len(by[groups[0]]);k=sum(by[groups[0]]);numerator=sum(math.comb(n,x) for x in range(k,n+1))
    else:
        a,b=groups;na,nb=len(by[a]),len(by[b])
        for x in range(na+1):
            need=(observed-a*x)/b;lo=max(0,math.ceil(need))
            if lo<=nb:numerator+=math.comb(na,x)*sum(math.comb(nb,y) for y in range(lo,nb+1))
    return dict(status='EXACT',p=float(F(numerator,2**total)),discordant=total,distinct_weights=len(by),convention='conditional independent whole-pair arm swaps, inclusive upper tail of standardized R-K statistic')

def scope(blocks,jobs,weighted):
    out=stats(blocks,jobs);planned={};by={}
    for j in jobs:planned.setdefault((j['language'],j['book']),[]).append(j)
    for pair in blocks:by.setdefault((pair[0]['language'],pair[0]['book']),[]).append(pair)
    langs=sorted({l for l,b in planned});counts=collections.Counter(l for l,b in planned)
    out['books']={str(b):dict(language=l,**stats(by.get((l,b),[]),js)) for (l,b),js in sorted(planned.items())}
    empty=[str(b) for l,b in planned if not by.get((l,b))];weights={};estimate=F();rates={a:F() for a in ARMS};lower=upper=F()
    for (l,b),js in planned.items():
        p=by.get((l,b),[]);den=len(langs)*counts[l]
        if p:
            w=F(1,den*len(p))
            for a,k in p:
                weights[a['trial']]=w;estimate+=w*(int(a['C5'])-int(k['C5']));rates[ARMS[0]]+=w*int(a['C5']);rates[ARMS[1]]+=w*int(k['C5'])
        diff=sum(int(a['C5'])-int(k['C5']) for a,k in p);missing=len(js)-len(p)
        lower+=F(diff-missing,den*len(js));upper+=F(diff+missing,den*len(js))
    d=out['states']['10']-out['states']['01'];n=len(blocks);N=len(jobs)
    out.update(status='EMPTY' if not N else 'INCOMPLETE_EMPTY_STRATUM' if empty else 'COMPLETE' if n==N else 'PARTIAL',empty_strata=empty,
               allocation_difference=str(F(d,n)) if n else None,equal_language_book_difference=None if empty else str(estimate),
               equal_language_book_arm_rates=None if empty else {a:str(rates[a]) for a in ARMS},weight_sum=str(sum(weights.values(),F())),
               planned_worst_case_equal_language_book=[str(lower),str(upper)],planned_worst_case_allocation=[str(F(d-N+n,N)),str(F(d+N-n,N))] if N else None)
    if weighted and not empty:out['standardized_exact_paired_test']=weighted_test(blocks,weights)
    return out

def reconstruct(rows,plan,identity,weighted=True):
    entries={};planned={j['trial']:j for j in plan};assert len(planned)==len(plan)
    for r in rows:
        key=r['trial'],r['id'];assert key not in entries;entries[key]=r;j=planned[r['trial']]
        assert (r['book'],r['language'])==(j['book'],j['language'])
        assert {k:r[k] for k in ('source_hash','key_hash','deck_hash','core_hash')}==identity[f"{r['trial']}:{r['id']}"]
    blocks=[];missing=[]
    for j in plan:
        p=[entries.get((j['trial'],a)) for a in ARMS]
        if all(r is not None for r in p):assert all(p[0][k]==p[1][k] for k in ('source_hash','deck_hash','core_hash'))
        if any(r is None or r['C5'] is None or r['J5'] is None for r in p):missing.append(dict(**j,present=sorted(r['id'] for r in p if r is not None),reason='MISSING_ARM_OR_UNDEFINED'))
        else:blocks.append(p)
    full=scope(blocks,plan,weighted);langs={l:scope([p for p in blocks if p[0]['language']==l],[j for j in plan if j['language']==l],weighted) for l in sorted({j['language'] for j in plan})}
    deletes={}
    for b in sorted({j['book'] for j in plan}):
        jj=[j for j in plan if j['book']!=b];s=scope([p for p in blocks if p[0]['book']!=b],jj,False)
        if {j['language'] for j in jj}!={'en','fi'}:s['status']='MISSING_LANGUAGE';s['equal_language_book_difference']=None;s['equal_language_book_arm_rates']=None
        deletes[str(b)]=s
    return dict(status='MISSING_LANGUAGE' if set(langs)!={'en','fi'} else full['status'],full=full,languages=langs,deletions=deletes,missing=missing,available_rows={a:sum(r['id']==a for r in rows) for a in ARMS}),blocks

def bootstrap(blocks,plan,seed=70720261030,draws=2000,missing=0):
    strata={}
    for p in sorted(blocks,key=lambda p:p[0]['trial']):strata.setdefault((p[0]['language'],p[0]['book']),[]).append(p)
    rng=np.random.default_rng(seed);counts={};sizes={}
    for key,pp in sorted(strata.items()):
        n=len(pp);indices=rng.integers(0,n,size=(draws,n));v=np.asarray([[int(x['C5']) for x in p] for p in pp],dtype=np.int16)
        tally=np.empty((draws,2),dtype=np.int64)
        for rep in range(draws):tally[rep]=np.bincount(indices[rep],minlength=n)@v
        counts[key]=tally;sizes[key]=n
    output={}
    specifications=[('full',None,None)]+[(f'language:{l}',l,None) for l in ('en','fi')]+[(f'delete:{b}',None,b) for b in sorted({j['book'] for j in plan})]
    def ci(x):
        # Explicit linear interpolation at the declared percentile locations.
        a=sorted(map(float,x));out=[]
        for probability in (.025,.975):
            pos=(len(a)-1)*probability;lo=math.floor(pos);hi=math.ceil(pos);out.append(a[lo]+(pos-lo)*(a[hi]-a[lo]))
        return out
    for name,language,drop in specifications:
        keys=[k for k in sorted(strata) if (language is None or k[0]==language) and k[1]!=drop]
        expected={(j['language'],j['book']) for j in plan if (language is None or j['language']==language) and j['book']!=drop}
        if set(keys)!=expected or not keys:output[name]=dict(status='EMPTY_OR_MISSING_STRATUM');continue
        langs=sorted({k[0] for k in keys});eq=np.zeros((draws,2));alloc=np.zeros((draws,2));n=sum(sizes[k] for k in keys)
        for l in langs:
            kk=[k for k in keys if k[0]==l]
            for k in kk:eq+=counts[k]/(len(langs)*len(kk)*sizes[k])
        for k in keys:alloc+=counts[k]/n
        def band(array):return dict(difference=ci(array[:,0]-array[:,1]),arm_rates={a:ci(array[:,i]) for i,a in enumerate(ARMS)})
        output[name]=dict(status='COMPLETE_AVAILABLE_PAIRS',n=n,allocation=band(alloc),equal_language_book=band(eq))
    return dict(seed=seed,draws=draws,missing_blocks=missing,unit='whole paired block, fixed language/book strata; same stratum draws for all deletions',intervals=output)

def render(t,b):
    text='# Step 707 paired C5 tables\n\nAll arm counts below use complete pairs; planned/missing counts remain visible. Paired states are 00/01/10/11. Exact paired p is the unweighted one-sided discordance test; standardized conditional test is in JSON.\n\n'
    text+='| Scope | Planned / complete / missing | J5 R / K0 | C5 R / K0 | Paired states | Allocation R−K0 | Equal-language/book R−K0 | Bootstrap equal 95% |\n|---|---:|---:|---:|---|---:|---:|---|\n'
    queue=[('full',t['full'])]+[('language:'+l,s) for l,s in t['languages'].items()]+[('book:'+book,s) for book,s in t['full']['books'].items()]+[('delete:'+book,s) for book,s in t['deletions'].items()]
    for name,s in queue:
        r=s['arms']['R_6_3'];k=s['arms']['K0'];raw=s.get('allocation_difference');eq=s.get('equal_language_book_difference')
        if name.startswith('book:'):raw=eq=str(F(s['states']['10']-s['states']['01'],s['n'])) if s['n'] else None
        bounds=b['intervals'].get(name,{}).get('equal_language_book',{}).get('difference');state='/'.join(str(s['states'][x]) for x in ['00','01','10','11'])
        text+='| {} | {} / {} / {} | {} / {} | {} / {} | {} | {} | {} | {} |\n'.format(name,s['planned'],s['n'],s['missing'],r['J5'],k['J5'],r['C5'],k['C5'],state,raw,eq,bounds)
    return text

def audit(directory,plan_path=None,seed=70720261030,weighted=True):
    started=time.monotonic();rows=get(directory/'rows.json');plan=get(plan_path or directory/'plan.json');identities=get(directory/'identities.json')
    actual,blocks=reconstruct(rows,plan,identities,weighted);actual=canon(actual);expected=get(directory/'TABLES.json')
    if actual!=expected:
        put(directory/'REBUILD_DIFFERENT_TABLES.json',actual);raise AssertionError('independent full point/deletion tables differ')
    boot=canon(bootstrap(blocks,plan,seed,missing=len(actual['missing'])))
    if boot!=get(directory/'BOOTSTRAP.json'):
        put(directory/'REBUILD_DIFFERENT_BOOTSTRAP.json',boot);raise AssertionError('independent full bootstrap differs')
    md=render(actual,boot);assert md==(directory/'TABLES.md').read_text(),'independent Markdown differs'
    # Serialize using the same documented canonical JSON whitespace, not producer code.
    serialized=json.dumps(actual,ensure_ascii=False,sort_keys=True,indent=2,allow_nan=False)+'\n'
    assert serialized==(directory/'TABLES.json').read_text()
    return dict(status='PASS',rows=len(rows),blocks=len(blocks),point_deletion_json_exact=True,bootstrap_json_exact=True,canonical_markdown_exact=True,seconds=time.monotonic()-started)

if __name__=='__main__':
    import sys
    directory=pathlib.Path(sys.argv[1]);print(json.dumps(audit(directory)))
