"""Actual serialized-row summaries, exact paired consumer, H depth and bootstrap."""
from common723 import *
import collections
EVENTS=('J5','C5','Q','E','E_late')
def quant(v,p):
    a=sorted(num(x) for x in v if x is not None)
    if not a:return None
    x=a[max(0,min(len(a)-1,math.ceil(p*len(a))-1))];return 'INF' if math.isinf(x) else x
def qs(v):return dict(n=len(v),defined=sum(x is not None for x in v),missing=sum(x is None for x in v),infinite=sum(x=='INF' for x in v),q025=quant(v,.025),median=quant(v,.5),q975=quant(v,.975))
def cp(k,n):
    if not n:return None
    from scipy.stats import beta
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def exact(gains,losses):
    if gains+losses==0:return 1.
    from scipy.stats import binom
    return float(binom.sf(gains-1,gains+losses,.5))
def scopes(allocation):
    return [('all',lambda a:True)]+[(lang,lambda a,lang=lang:a['language']==lang) for lang in ('en','fi')]+[(f'book:{b}',lambda a,b=b:a['source_book_index']==b) for b in range(9)]+[(f'prototype:{l}:{r}',lambda a,l=l,r=r:a['language']==l and a['replica']==r) for l in ('en','fi') for r in range(4)]+[(f'delete:{l}:{r}',lambda a,l=l,r=r:not(a['language']==l and a['replica']==r)) for l in ('en','fi') for r in range(4)]
def outside(target,ref):
    bad=[]
    for f in H_ORDER:
        lo,hi=quant([x[f] for x in ref],.025),quant([x[f] for x in ref],.975);v=target[f]
        if v is None or lo is not None and not num(lo)<=num(v)<=num(hi):bad.append(f)
    return bad
def depth(target,reference):
    ref=[r for r in reference if (r.get('id'),r.get('trial'))!=(target.get('id'),target.get('trial'))] if target.get('trial') is not None else reference
    if len(ref)<2:return dict(n_reference=len(ref),count=None,p=None,reference_count_distribution={},outliers=[])
    obs=len(outside(target,ref));counts=[len(outside(r,ref[:i]+ref[i+1:])) for i,r in enumerate(ref)]
    return dict(n_reference=len(ref),count=obs,p=(sum(c>obs for c in counts)+.5*sum(c==obs for c in counts))/len(counts),reference_count_distribution=dict(sorted(collections.Counter(map(str,counts)).items())),outliers=outside(target,ref))
def fast_depth(target,ref):
    # Sort once per feature. For a removed row, the nearest-rank endpoints
    # shift by exactly one when the removed value precedes that endpoint.
    if len(ref)<2:return depth(target,ref)
    counts=[0]*len(ref);obs=0
    for f in H_ORDER:
        values=sorted((num(r[f]),i) for i,r in enumerate(ref) if r[f] is not None);vals=[x for x,i in values];n=len(vals);ranks={i:k for k,(_,i) in enumerate(values)}
        lo,hi=quant([r[f] for r in ref],.025),quant([r[f] for r in ref],.975)
        if target[f] is None or lo is not None and not num(lo)<=num(target[f])<=num(hi):obs+=1
        for i,r in enumerate(ref):
            if r[f] is None:counts[i]+=1;continue
            nn=n-1
            if not nn:continue
            a=max(0,math.ceil(.025*nn)-1);b=max(0,math.ceil(.975*nn)-1);rank=ranks[i]
            lower=vals[a+(rank<=a)];upper=vals[b+(rank<=b)]
            counts[i]+=not lower<=num(r[f])<=upper
    return dict(n_reference=len(ref),count=obs,p=(sum(c>obs for c in counts)+.5*sum(c==obs for c in counts))/len(counts),reference_count_distribution=dict(sorted(collections.Counter(map(str,counts)).items())),outliers=outside(target,ref))
def placement(ref,target):
    z={}
    for f in H_ORDER:
        v=[r[f] for r in ref];a=[num(x) for x in v if x is not None];t=target[f];q=qs(v)
        q.update(target=t,mid_quantile=(sum(x<num(t) for x in a)+.5*sum(x==num(t) for x in a))/len(a) if a and t is not None else None,inside=(num(q['q025'])<=num(t)<=num(q['q975'])) if a and t is not None else None);z[f]=q
    return z
def paired(by,ids,left,right,event):
    states=[0]*4;missing=[];delta_lo=delta_hi=0
    for block in ids:
        a=by.get((block,left));b=by.get((block,right));x=None if not a or a.get('FAIL') else a[event];y=None if not b or b.get('FAIL') else b[event]
        if x is not None and y is not None:states[2*int(x)+int(y)]+=1;delta_lo+=int(x)-int(y);delta_hi+=int(x)-int(y)
        else:
            missing.append(block);xs=[0,1] if x is None else [int(x)];ys=[0,1] if y is None else [int(y)];d=[a-b for a in xs for b in ys];delta_lo+=min(d);delta_hi+=max(d)
    n=len(ids)
    # Directional paired p worst-completion extremum: every missing left=false,
    # missing right=true; best completion uses the reverse. Monotonic in each bit.
    endpoints=[]
    for worst in (False,True):
        g,l=states[2],states[1]
        for block in missing:
            a=by.get((block,left));b=by.get((block,right));x=int(a[event]) if a and not a.get('FAIL') else int(not worst);y=int(b[event]) if b and not b.get('FAIL') else int(worst)
            g+=x and not y;l+=y and not x
        endpoints.append(exact(g,l))
    return dict(allocated=n,states_00_01_10_11=states,missing=len(missing),difference=(states[2]-states[1])/n if n and not missing else None,worst_completion_difference=[delta_lo/n,delta_hi/n] if n else None,p_one_sided=endpoints[1] if n else None,p_best=endpoints[0] if n else None)
def summarize(rs,allocation,target):
    by={(r['block'],r['id']):r for r in rs};out={};pairs={}
    for name,pred in scopes(allocation):
        a=[x for x in allocation if pred(x)];ids=[x['block'] for x in a];null=[x['block'] for x in a if x['null']];out[name]={};pairs[name]={}
        for arm in ORDER:
            assigned=null if arm.endswith('_NULL') else ids;v=[by.get((i,arm)) for i in assigned];good=[r for r in v if r and not r.get('FAIL')];corner=[r for r in good if r['C5']];z=dict(allocated=len(assigned),completed=len(good),missing_rows=sum(x is None for x in v),failed=sum(bool(x and x.get('FAIL')) for x in v),corners=len(corner),events={},features={},H_placement=placement(corner,target),depth=fast_depth(target,corner))
            for f in EVENTS:
                k=sum(r[f] for r in good);m=len(assigned)-len(good);z['events'][f]=dict(count=k,denominator=len(assigned),defined=len(good),undefined=m,exact95=cp(k,len(good)),worst_completion_rate=[k/len(assigned),(k+m)/len(assigned)] if assigned else None)
            for f in FEATURES:z['features'][f]=dict(overall=qs([r[f] for r in good]),corners=qs([r[f] for r in corner]))
            out[name][arm]=z
        for left,right,support in [('DP24','K0',ids),('DP24','DP24_NULL',null),('K0','K0_NULL',null)]:pairs[name][left+'_vs_'+right]={f:paired(by,support,left,right,f) for f in EVENTS}
    deletions={}
    for lang in ('en','fi'):
        for rep in range(4):
            retained=[x for x in allocation if not(x['language']==lang and x['replica']==rep)];ids=[x['block'] for x in retained];null=[x['block'] for x in retained if x['null']]
            deletions[f'{lang}:{rep}']={left+'_vs_'+right:{f:paired(by,support,left,right,f) for f in EVENTS} for left,right,support in [('DP24','K0',ids),('DP24','DP24_NULL',null),('K0','K0_NULL',null)]}
    return dict(scopes=out,paired=pairs,single_prototype_deletions=deletions,conditional_reference=True,weights={},incomplete_rows=[dict(block=r['block'],id=r['id'],reason=r.get('reason')) for r in rs if r.get('FAIL')])
def markdown(z):
    s=['|Scope|Arm|Attempted/completed|J5|C5|Q|E|E & E8≤.227|E exact95|H corner n / outside / depth p|','|---|---|---|---:|---:|---:|---:|---:|---|---|']
    for scope,arms in z['scopes'].items():
        for arm in ORDER:
            x=arms[arm];e=x['events'];d=x['depth'];s.append('|'+ '|'.join(map(str,[scope,arm,f"{x['allocated']}/{x['completed']}",*[e[f]['count'] for f in EVENTS],e['E']['exact95'],f"{d['n_reference']}/{d['count']}/{d['p']}"]))+'|')
    s+=['','|Scope|Comparison|Event|00/01/10/11|Missing|Difference|One-sided exact p (worst completion)|','|---|---|---|---|---:|---:|---:|']
    for scope,v in z['paired'].items():
        for pair,events in v.items():
            for event,x in events.items():s.append('|'+ '|'.join(map(str,[scope,pair,event,x['states_00_01_10_11'],x['missing'],x['difference'],x['p_one_sided']]))+'|')
    return '\n'.join(s)+'\n'
def feature_markdown(z):
    s=['|Scope|Arm|Feature|Overall n/missing/INF & 2.5%/50%/97.5%|Own C5 n/missing/INF & 2.5%/50%/97.5%|Target midrank / inside (H)|','|---|---|---|---|---|---|']
    for scope,arms in z['scopes'].items():
        for arm,x in arms.items():
            for f,v in x['features'].items():
                def fmt(q):return f"{q['n']}/{q['missing']}/{q['infinite']} : {q['q025']}/{q['median']}/{q['q975']}"
                p=x['H_placement'].get(f,{});s.append('|'+ '|'.join(map(str,[scope,arm,f,fmt(v['overall']),fmt(v['corners']),f"{p.get('mid_quantile')}/{p.get('inside')}" if p else 'report-only']))+'|')
    return '\n'.join(s)+'\n'
def write(rs,allocation,target,dest):
    dest=pathlib.Path(dest);dest.mkdir(parents=True,exist_ok=True);z=summarize(rs,allocation,target);save(dest/'SUMMARY.json',z);(dest/'TABLES.md').write_text(markdown(z));(dest/'FEATURES.md').write_text(feature_markdown(z));return z
def bootstrap(rs,allocation,dest,draws=2000,seed=723030001):
    import numpy as np
    by={(r['block'],r['id']):r for r in rs};N=len(allocation);pos={x['block']:i for i,x in enumerate(allocation)};cells=collections.defaultdict(list)
    for a in allocation:cells[a['language'],a['source_book_index'],a['replica']].append(pos[a['block']])
    cells=[np.array(cells[k],dtype=np.int64) for k in sorted(cells)]
    scopeids={s:np.array([pos[a['block']] for a in allocation if pred(a)],dtype=np.int64) for s,pred in scopes(allocation)}
    # This bootstrap estimates event rates and paired contrasts in every stratum.
    # Conditional H feature means/ranks and undefined resamples are retained for
    # all strata separately, alongside the direct pointwise distribution bands.
    columns=[];values=[];denoms=[]
    for arm in ORDER:
        for f in EVENTS:
            v=np.zeros(N);d=np.zeros(N)
            for a in allocation:
                r=by.get((a['block'],arm));i=pos[a['block']]
                if r and not r.get('FAIL'):v[i]=r[f];d[i]=1
            columns.append((arm,'rate',f));values.append(v);denoms.append(d)
        for condition in ('overall','corners'):
            for f in FEATURES:
                v=np.zeros(N);d=np.zeros(N)
                for a in allocation:
                    r=by.get((a['block'],arm));i=pos[a['block']]
                    if r and not r.get('FAIL') and (condition=='overall' or r['C5']) and r[f] is not None and r[f]!='INF':v[i]=r[f];d[i]=1
                columns.append((arm,condition+'_finite_mean',f));values.append(v);denoms.append(d)
    V=np.asarray(values).T;Deno=np.asarray(denoms).T;rng=np.random.default_rng(seed);records={s:np.empty((draws,len(columns))) for s in scopeids};paired_draws={s:np.empty((draws,3,len(EVENTS))) for s in scopeids}
    PV=np.zeros((N,3*len(EVENTS)));PD=np.zeros_like(PV)
    for pi,(left,right) in enumerate([('DP24','K0'),('DP24','DP24_NULL'),('K0','K0_NULL')]):
        for a in allocation:
            if right.endswith('_NULL') and not a['null']:continue
            i=pos[a['block']];x=by.get((a['block'],left));y=by.get((a['block'],right))
            if x and y and not x.get('FAIL') and not y.get('FAIL'):
                for fi,f in enumerate(EVENTS):PV[i,pi*len(EVENTS)+fi]=int(x[f])-int(y[f]);PD[i,pi*len(EVENTS)+fi]=1
    cached={s:(V[ix],Deno[ix],PV[ix],PD[ix]) for s,ix in scopeids.items()}
    for b in range(draws):
        w=np.zeros(N)
        for cell in cells:
            chosen=rng.choice(cell,size=len(cell),replace=True);w+=np.bincount(chosen,minlength=N)
        for s,ix in scopeids.items():
            v,d,pv,pd=cached[s];ws=w[ix];den=ws@d;val=ws@v;records[s][b]=np.divide(val,den,out=np.full_like(val,np.nan),where=den>0)
            den=ws@pd;val=ws@pv;paired_draws[s][b]=np.divide(val,den,out=np.full_like(val,np.nan),where=den>0).reshape(3,len(EVENTS))
    out=dict(draws=draws,seed=seed,strata='fixed language/book/prototype',whole_source_block=True,pointwise=True,finite_mean_policy='INF retained in raw distribution bands; bootstrap finite means explicitly exclude INF and null',scopes={},paired={})
    for s in records:
        out['scopes'][s]={}
        for j,col in enumerate(columns):
            v=records[s][:,j];v=v[np.isfinite(v)];out['scopes'][s]['/'.join(col)]=dict(defined_resamples=len(v),undefined_resamples=draws-len(v),pointwise95=[quant(v.tolist(),.025),quant(v.tolist(),.975)])
        out['paired'][s]={}
        for pi,pair in enumerate(['DP24_vs_K0','DP24_vs_DP24_NULL','K0_vs_K0_NULL']):
            out['paired'][s][pair]={}
            for fi,f in enumerate(EVENTS):
                v=paired_draws[s][:,pi,fi];v=v[np.isfinite(v)];out['paired'][s][pair][f]=dict(defined_resamples=len(v),undefined_resamples=draws-len(v),pointwise95=[quant(v.tolist(),.025),quant(v.tolist(),.975)])
    save(dest,out);return out
