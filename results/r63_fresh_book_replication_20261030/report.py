"""Production paired consumer. Used unchanged by controls, power, pilot and main."""
from common import *
import collections, itertools, math, statistics
from fractions import Fraction
import numpy as np
from scipy.stats import beta, binomtest

def probability_interval(k,n):
    if not n:return None
    return [0. if k==0 else float(beta.ppf(.025,k,n-k+1)),1. if k==n else float(beta.ppf(.975,k+1,n-k))]

def paired_test(states):
    plus=states.get('10',0);minus=states.get('01',0);discordant=plus+minus
    return dict(discordant=discordant,R_only=plus,K0_only=minus,
                one_sided_R_greater=float(binomtest(plus,discordant,.5,alternative='greater').pvalue) if discordant else 1.,
                two_sided=float(binomtest(plus,discordant,.5).pvalue) if discordant else 1.)

def paired_rows(rows,plan,identities):
    expected={j['trial']:j for j in plan};assert len(expected)==len(plan),'duplicate planned trial'
    groups=collections.defaultdict(dict)
    for r in rows:
        t,a=r['trial'],r['id'];assert t in expected and a in ARMS,'unexpected row'
        j=expected[t];assert (r['book'],r['language'])==(j['book'],j['language']),'metadata identity mismatch'
        assert a not in groups[t],'duplicate arm'
        actual={k:r[k] for k in ('source_hash','key_hash','deck_hash','core_hash')}
        assert actual==identities[f'{t}:{a}'],'source/key identity mismatch'
        groups[t][a]=r
    complete=[];missing=[]
    for t,j in expected.items():
        pair=groups[t]
        if len(pair)==2:
            r,k=(pair[a] for a in ARMS)
            assert all(r[x]==k[x] for x in ('source_hash','deck_hash','core_hash')),'paired source/core/deck mismatch'
        if set(pair)!=set(ARMS) or any(pair[a]['C5'] is None or pair[a]['J5'] is None for a in pair):
            missing.append(dict(**j,present=sorted(pair),reason='MISSING_ARM_OR_UNDEFINED'));continue
        complete.append([pair[a] for a in ARMS])
    return complete,missing

def stratum_stats(pairs,planned):
    n=len(pairs);p=len(planned);states={str(a)+str(b):sum((int(x[0]['C5']),int(x[1]['C5']))==(a,b) for x in pairs) for a,b in itertools.product((0,1),repeat=2)}
    result=dict(planned=p,n=n,missing=p-n,states=states,paired_test=paired_test(states),arms={})
    for index,arm in enumerate(ARMS):
        rr=[x[index] for x in pairs];c5=sum(r['C5'] for r in rr);j5=sum(r['J5'] for r in rr)
        s2=[r['S2'] for r in rr];e8=[r['E8'] for r in rr if r['E8'] is not None]
        result['arms'][arm]=dict(n=n,C5=c5,J5=j5,C5_rate=c5/n if n else None,C5_exact95=probability_interval(c5,n),
            J5_rate=j5/n if n else None,J5_exact95=probability_interval(j5,n),S2_sum=sum(s2),S2_mean=statistics.mean(s2) if n else None,
            S2_median=statistics.median(s2) if n else None,S2_range=[min(s2),max(s2)] if n else None,
            E8_defined=len(e8),E8_missing=n-len(e8),E8_sum=sum(e8),E8_mean=statistics.mean(e8) if e8 else None,E8_median=statistics.median(e8) if e8 else None,
            lag_hits=[sum(r['lag_hits'][k] for r in rr) for k in range(64)],
            lag_opportunities=[sum(r['lag_opportunities'][k] for r in rr) for k in range(64)],
            no_doubles=sum(r['doubles']==0 for r in rr),unknown_closures=sum(r['closure_status']=='UNKNOWN' for r in rr),
            early_pass=sum(144*sum(r['lag_hits'][:4])<=6*sum(r['lag_opportunities'][:4]) and sum(r['lag_opportunities'][:4])>0 for r in rr),
            next_pass=sum(144*sum(r['lag_hits'][4:8])>=8*sum(r['lag_opportunities'][4:8]) and sum(r['lag_opportunities'][4:8])>0 for r in rr),
            S2_pass=sum(45<=r['S2']<=95 for r in rr))
    return result

def weighted_exact(pairs,weights):
    # Exact conditional swap law. Equal weights are combined into binomials.
    groups=collections.Counter();observed=Fraction()
    for pair in pairs:
        d=int(pair[0]['C5'])-int(pair[1]['C5'])
        if d:
            w=weights[pair[0]['trial']];groups[w]+=1
            if d>0:observed+=w
    if not groups:return dict(status='EXACT',p=1.,discordant=0)
    if len(groups)>2:return dict(status='NOT_REQUESTED_FOR_MORE_THAN_TWO_DISTINCT_WEIGHTS',unweighted_exact_test_is_separate=True)
    denominator=math.lcm(*(x.denominator for x in groups));target=int(observed*denominator)
    distribution={0:1};total=0
    for weight,n in sorted(groups.items()):
        unit=int(weight*denominator);new=collections.Counter()
        for value,mass in distribution.items():
            for k in range(n+1):new[value+k*unit]+=mass*math.comb(n,k)
        distribution=new;total+=n
    numerator=sum(mass for value,mass in distribution.items() if value>=target)
    return dict(status='EXACT',p=float(Fraction(numerator,2**total)),discordant=total,distinct_weights=len(groups),
                convention='conditional independent whole-pair arm swaps, inclusive upper tail of standardized R-K statistic')

def point(pairs,plan,do_weighted_test=False):
    by=collections.defaultdict(list);planned=collections.defaultdict(list)
    for j in plan:planned[j['language'],j['book']].append(j)
    for pair in pairs:by[pair[0]['language'],pair[0]['book']].append(pair)
    languages=sorted({l for l,b in planned});bookcounts={l:sum(k[0]==l for k in planned) for l in languages}
    out=stratum_stats(pairs,plan);out['books']={str(b):dict(language=l,**stratum_stats(by[l,b],jobs)) for (l,b),jobs in sorted(planned.items())}
    weights={pair[0]['trial']:Fraction(1,len(languages)*bookcounts[l]*len(v)) for (l,b),v in by.items() for pair in v}
    empty=[str(b) for (l,b) in planned if not by[l,b]]
    estimate=sum((weights[p[0]['trial']]*(int(p[0]['C5'])-int(p[1]['C5'])) for p in pairs),Fraction())
    raw=Fraction(out['states']['10']-out['states']['01'],len(pairs)) if pairs else None
    std_rates={a:sum((weights[p[0]['trial']]*int(p[i]['C5']) for p in pairs),Fraction()) for i,a in enumerate(ARMS)}
    low=Fraction();high=Fraction()
    for (l,b),jobs in planned.items():
        observed=sum(int(p[0]['C5'])-int(p[1]['C5']) for p in by[l,b]);m=len(jobs)-len(by[l,b]);den=len(languages)*bookcounts[l]*len(jobs)
        low+=Fraction(observed-m,den);high+=Fraction(observed+m,den)
    out.update(status='EMPTY' if not plan else 'INCOMPLETE_EMPTY_STRATUM' if empty else 'COMPLETE' if len(pairs)==len(plan) else 'PARTIAL',
               empty_strata=empty,allocation_difference=str(raw) if raw is not None else None,
               equal_language_book_difference=None if empty else str(estimate),
               equal_language_book_arm_rates=None if empty else {a:str(v) for a,v in std_rates.items()},
               weight_sum=str(sum(weights.values(),Fraction())),
               planned_worst_case_equal_language_book=[str(low),str(high)],
               planned_worst_case_allocation=[str(Fraction(out['states']['10']-out['states']['01']-len(plan)+len(pairs),len(plan))),str(Fraction(out['states']['10']-out['states']['01']+len(plan)-len(pairs),len(plan)))] if plan else None)
    if do_weighted_test and not empty:out['standardized_exact_paired_test']=weighted_exact(pairs,weights)
    return out

def table(rows,plan,identities,weighted=True):
    pairs,missing=paired_rows(rows,plan,identities)
    if not plan:return dict(status='EMPTY',full=point([],[]),languages={},deletions={},missing=[])
    full=point(pairs,plan,weighted);bylang={l:point([p for p in pairs if p[0]['language']==l],[j for j in plan if j['language']==l],weighted) for l in sorted({j['language'] for j in plan})}
    drops={str(b):point([p for p in pairs if p[0]['book']!=b],[j for j in plan if j['book']!=b]) for b in sorted({j['book'] for j in plan})}
    for b,s in drops.items():
        if {j['language'] for j in plan if j['book']!=int(b)}!={'en','fi'}:
            s['status']='MISSING_LANGUAGE';s['equal_language_book_difference']=None;s['equal_language_book_arm_rates']=None
    return dict(status='MISSING_LANGUAGE' if set(bylang)!={'en','fi'} else full['status'],full=full,languages=bylang,deletions=drops,missing=missing,
                available_rows={a:sum(r['id']==a for r in rows) for a in ARMS})

def interval(array):return [float(x) for x in np.quantile(array,[.025,.975])]

def resample(rows,plan,identities,seed=70720261030,draws=2000,save_indices=None):
    pairs,missing=paired_rows(rows,plan,identities);by=collections.defaultdict(list)
    for p in sorted(pairs,key=lambda p:p[0]['trial']):by[p[0]['language'],p[0]['book']].append(p)
    rng=np.random.default_rng(seed);sums={};sizes={};indices={}
    for key,p in sorted(by.items()):
        values=np.array([[int(r['C5']) for r in pair] for pair in p],dtype=np.int16)
        ix=rng.integers(0,len(p),size=(draws,len(p)));indices[key]=ix;sums[key]=values[ix].sum(axis=1);sizes[key]=len(p)
    if save_indices:
        np.savez_compressed(save_indices,**{f'{l}_{b}':v for (l,b),v in indices.items()})
    results={};sample_arrays={}
    scopes=[('full',None,None)]+[(f'language:{l}',None,l) for l in ('en','fi')]+[(f'delete:{b}',b,None) for b in sorted({j['book'] for j in plan})]
    for name,drop,lang in scopes:
        keys=[key for key in sorted(by) if key[1]!=drop and (lang is None or key[0]==lang)]
        planned_keys={(j['language'],j['book']) for j in plan if j['book']!=drop and (lang is None or j['language']==lang)}
        if set(keys)!=planned_keys or not keys:results[name]=dict(status='EMPTY_OR_MISSING_STRATUM');continue
        langs=sorted({l for l,b in keys});B={l:sum(k[0]==l for k in keys) for l in langs}
        n=sum(sizes[k] for k in keys);allocation=sum(sums[k] for k in keys)/n
        equal=sum(sums[k]/(len(langs)*B[k[0]]*sizes[k]) for k in keys)
        results[name]=dict(status='COMPLETE_AVAILABLE_PAIRS',n=n,allocation=dict(difference=interval(allocation[:,0]-allocation[:,1]),arm_rates={a:interval(allocation[:,i]) for i,a in enumerate(ARMS)}),
                           equal_language_book=dict(difference=interval(equal[:,0]-equal[:,1]),arm_rates={a:interval(equal[:,i]) for i,a in enumerate(ARMS)}))
        sample_arrays[name]=(allocation,equal)
    return dict(seed=seed,draws=draws,missing_blocks=len(missing),unit='whole paired block, fixed language/book strata; same stratum draws for all deletions',intervals=results),sample_arrays

def book_sensitivity(rows,plan,identities,seed=70720261031,draws=2000):
    pairs,_=paired_rows(rows,plan,identities);by=collections.defaultdict(list)
    for r,k in pairs:by[r['language'],r['book']].append(int(r['C5'])-int(k['C5']))
    rng=np.random.default_rng(seed);samples=[]
    for l in ('en','fi'):
        values=np.array([sum(v)/len(v) for (lang,b),v in sorted(by.items()) if lang==l]);samples.append(values[rng.integers(0,len(values),size=(draws,len(values)))].mean(axis=1))
    return dict(label='EXPLORATORY; very few purposively selected books, not random literature samples',seed=seed,draws=draws,equal_language_book95=interval((samples[0]+samples[1])/2),
                language95={l:interval(samples[i]) for i,l in enumerate(('en','fi'))},books={str(b):dict(language=l,n=len(v),difference=sum(v)/len(v)) for (l,b),v in sorted(by.items())})

def rounded(x):
    if isinstance(x,float):return round(x,10)
    if isinstance(x,dict):return {str(k):rounded(v) for k,v in x.items()}
    if isinstance(x,(list,tuple)):return [rounded(v) for v in x]
    return x

def markdown(tab,boot):
    lines=['# Step 707 paired C5 tables','','All arm counts below use complete pairs; planned/missing counts remain visible. Paired states are 00/01/10/11. Exact paired p is the unweighted one-sided discordance test; standardized conditional test is in JSON.','','| Scope | Planned / complete / missing | J5 R / K0 | C5 R / K0 | Paired states | Allocation R−K0 | Equal-language/book R−K0 | Bootstrap equal 95% |','|---|---:|---:|---:|---|---:|---:|---|']
    scopes=[('full',tab['full'])]+[(f'language:{l}',v) for l,v in tab['languages'].items()]+[(f'book:{b}',v) for b,v in tab['full']['books'].items()]+[(f'delete:{b}',v) for b,v in tab['deletions'].items()]
    for name,s in scopes:
        r,k=(s['arms'][a] for a in ARMS);bb=boot['intervals'].get(name,{}).get('equal_language_book',{}).get('difference')
        raw=s.get('allocation_difference');eq=s.get('equal_language_book_difference')
        if name.startswith('book:'):raw=eq=str(Fraction(s['states']['10']-s['states']['01'],s['n'])) if s['n'] else None
        lines.append(f"| {name} | {s['planned']} / {s['n']} / {s['missing']} | {r['J5']} / {k['J5']} | {r['C5']} / {k['C5']} | {'/'.join(str(s['states'][a]) for a in ('00','01','10','11'))} | {raw} | {eq} | {bb} |")
    return '\n'.join(lines)+'\n'

def write(rows,plan,identities,dest,weighted=True,seed=70720261030,draws=2000):
    dest.mkdir(parents=True,exist_ok=True);tab=rounded(table(rows,plan,identities,weighted));boot,arrays=resample(rows,plan,identities,seed,draws,dest/'bootstrap_indices.npz');boot=rounded(boot)
    put(dest/'TABLES.json',tab);put(dest/'BOOTSTRAP.json',boot);(dest/'TABLES.md').write_text(markdown(tab,boot))
    return tab,boot,arrays
