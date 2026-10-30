"""Independent column-first saved-row consumer. Imports no producer reducers/report."""
from common723 import *
import collections
E=('J5','C5','Q','E','E_late')
def q(values,p):
    ordered=sorted([math.inf if v=='INF' else v for v in values if v is not None]);n=len(ordered)
    if not n:return None
    index=min(n,max(1,math.ceil(n*p)))-1;v=ordered[index];return 'INF' if v==math.inf else v
def stat(values):
    return {'n':len(values),'defined':len([v for v in values if v is not None]),'missing':values.count(None),'infinite':values.count('INF'),'q025':q(values,.025),'median':q(values,.5),'q975':q(values,.975)}
def ci(k,n):
    from scipy.special import betaincinv
    if not n:return None
    # Same exact beta quantiles; ppf is used for canonical float compatibility.
    from scipy.stats import beta
    return [0. if k==0 else float(beta.ppf(.025,k,n-k+1)),1. if k==n else float(beta.ppf(.975,k+1,n-k))]
def tail(a,b):
    from scipy.special import bdtr
    if a+b==0:return 1.
    from scipy.stats import binom
    return float(binom.sf(a-1,a+b,.5))
def scope_members(allocation):
    groups=collections.OrderedDict();groups['all']=[a['block'] for a in allocation]
    for l in ('en','fi'):groups[l]=[a['block'] for a in allocation if a['language']==l]
    for b in range(9):groups['book:'+str(b)]=[a['block'] for a in allocation if a['source_book_index']==b]
    for l in ('en','fi'):
        for r in range(4):groups[f'prototype:{l}:{r}']=[a['block'] for a in allocation if (a['language'],a['replica'])==(l,r)]
    for l in ('en','fi'):
        for r in range(4):groups[f'delete:{l}:{r}']=[a['block'] for a in allocation if (a['language'],a['replica'])!=(l,r)]
    return groups
def depth_and_placement(ref,target):
    columns={f:[r[f] for r in ref] for f in H_ORDER};n=len(ref);placement={};out=[]
    for f,col in columns.items():
        st=stat(col);defined=[num(v) for v in col if v is not None];t=target[f];st['target']=t
        st['mid_quantile']=(sum(v<num(t) for v in defined)+sum(v==num(t) for v in defined)/2)/len(defined) if defined and t is not None else None
        st['inside']=num(st['q025'])<=num(t)<=num(st['q975']) if defined and t is not None else None;placement[f]=st
        if t is None or defined and not st['inside']:out.append(f)
    if n<2:return dict(n_reference=n,count=None,p=None,reference_count_distribution={},outliers=[]),placement
    # Compute endpoint ranks from sorted values and count ties by value, rather
    # than copying the producer's row-rank endpoint update.
    counts=[0]*n
    for f,col in columns.items():
        vals=sorted(num(v) for v in col if v is not None)
        for i,v in enumerate(col):
            if v is None:counts[i]+=1;continue
            value=num(v);nn=len(vals)-1
            if nn==0:continue
            loindex=min(nn,max(1,math.ceil(.025*nn)))-1;hiindex=min(nn,max(1,math.ceil(.975*nn)))-1
            from bisect import bisect_left
            removed=bisect_left(vals,value);low=vals[loindex+(removed<=loindex)];high=vals[hiindex+(removed<=hiindex)]
            counts[i]+=int(value<low or value>high)
    observed=len(out);hist=collections.Counter(str(c) for c in counts);p=sum((1 if c>observed else .5 if c==observed else 0) for c in counts)/n
    return dict(n_reference=n,count=observed,p=p,reference_count_distribution=dict(sorted(hist.items())),outliers=out),placement
def pair_table(index,ids,left,right,event):
    states=collections.Counter();unknown=[];lo=hi=0
    for block in ids:
        pair=[]
        for arm in (left,right):
            r=index.get((arm,block));pair.append(None if r is None or r.get('FAIL') else int(r[event]))
        a,b=pair
        if None not in pair:states[a,b]+=1;lo+=a-b;hi+=a-b
        else:
            unknown.append(pair);poss=[x-y for x in ([0,1] if a is None else [a]) for y in ([0,1] if b is None else [b])];lo+=min(poss);hi+=max(poss)
    ps=[]
    for worst in (0,1):
        g=states[1,0];l=states[0,1]
        for a,b in unknown:
            a=1-worst if a is None else a;b=worst if b is None else b;g+=a==1 and b==0;l+=a==0 and b==1
        ps.append(tail(g,l))
    n=len(ids)
    return dict(allocated=n,states_00_01_10_11=[states[a,b] for a,b in [(0,0),(0,1),(1,0),(1,1)]],missing=len(unknown),difference=(states[1,0]-states[0,1])/n if n and not unknown else None,worst_completion_difference=[lo/n,hi/n] if n else None,p_one_sided=ps[1] if n else None,p_best=ps[0] if n else None)
def rebuild(data,allocation,target):
    index={(r['id'],r['block']):r for r in data};nulls={a['block'] for a in allocation if a['null']};summaries={};paired={}
    for scope,ids in scope_members(allocation).items():
        support=[i for i in ids if i in nulls];summaries[scope]={};paired[scope]={}
        for arm in ORDER:
            assigned=support if arm.endswith('_NULL') else ids;present=[index.get((arm,i)) for i in assigned];valid=[r for r in present if r is not None and not r.get('FAIL')];corners=[r for r in valid if r['C5']];dep,place=depth_and_placement(corners,target)
            events={}
            for event in E:
                k=len([r for r in valid if r[event]]);n=len(assigned);m=n-len(valid);events[event]=dict(count=k,denominator=n,defined=len(valid),undefined=m,exact95=ci(k,len(valid)),worst_completion_rate=[k/n,(k+m)/n] if n else None)
            features={f:dict(overall=stat([r[f] for r in valid]),corners=stat([r[f] for r in corners])) for f in FEATURES}
            summaries[scope][arm]=dict(allocated=len(assigned),completed=len(valid),missing_rows=sum(r is None for r in present),failed=sum(r is not None and bool(r.get('FAIL')) for r in present),corners=len(corners),events=events,features=features,H_placement=place,depth=dep)
        for left,right,which in [('DP24','K0',ids),('DP24','DP24_NULL',support),('K0','K0_NULL',support)]:paired[scope][left+'_vs_'+right]={f:pair_table(index,which,left,right,f) for f in E}
    deletions={f'{l}:{r}':paired[f'delete:{l}:{r}'] for l in ('en','fi') for r in range(4)}
    return dict(scopes=summaries,paired=paired,single_prototype_deletions=deletions,conditional_reference=True,weights={},incomplete_rows=[dict(block=r['block'],id=r['id'],reason=r.get('reason')) for r in data if r.get('FAIL')])
def md_tables(z):
    out=['|Scope|Arm|Attempted/completed|J5|C5|Q|E|E & E8≤.227|E exact95|H corner n / outside / depth p|','|---|---|---|---:|---:|---:|---:|---:|---|---|']
    for scope in z['scopes']:
        for arm in ORDER:
            x=z['scopes'][scope][arm];d=x['depth'];cells=[scope,arm,str(x['allocated'])+'/'+str(x['completed'])]+[str(x['events'][f]['count']) for f in E]+[str(x['events']['E']['exact95']),str(d['n_reference'])+'/'+str(d['count'])+'/'+str(d['p'])];out.append('|'+'|'.join(cells)+'|')
    out.extend(['','|Scope|Comparison|Event|00/01/10/11|Missing|Difference|One-sided exact p (worst completion)|','|---|---|---|---|---:|---:|---:|'])
    for s,pairs in z['paired'].items():
        for p,events in pairs.items():
            for e,x in events.items():out.append('|'+'|'.join(str(v) for v in (s,p,e,x['states_00_01_10_11'],x['missing'],x['difference'],x['p_one_sided']))+'|')
    return '\n'.join(out)+'\n'
def md_features(z):
    out=['|Scope|Arm|Feature|Overall n/missing/INF & 2.5%/50%/97.5%|Own C5 n/missing/INF & 2.5%/50%/97.5%|Target midrank / inside (H)|','|---|---|---|---|---|---|']
    for s,arms in z['scopes'].items():
        for a in ORDER:
            x=arms[a]
            for f in FEATURES:
                vals=[]
                for c in ('overall','corners'):
                    t=x['features'][f][c];vals.append('/'.join(str(t[k]) for k in ('n','missing','infinite'))+' : '+'/'.join(str(t[k]) for k in ('q025','median','q975')))
                p=x['H_placement'].get(f);place=str(p['mid_quantile'])+'/'+str(p['inside']) if p else 'report-only';out.append('|'+'|'.join([s,a,f,*vals,place])+'|')
    return '\n'.join(out)+'\n'
def write(data,allocation,target,dest):
    z=rebuild(data,allocation,target);dest=pathlib.Path(dest);dest.mkdir(parents=True,exist_ok=False);save(dest/'SUMMARY.json',z);(dest/'TABLES.md').write_text(md_tables(z));(dest/'FEATURES.md').write_text(md_features(z));return z
def independent_bootstrap(data,allocation,destination,draws=2000,seed=723030001,fault=None):
    import numpy as np
    index={(r['id'],r['block']):r for r in data};ids=[a['block'] for a in allocation];N=len(ids);ordinal={v:i for i,v in enumerate(ids)}
    cells=collections.defaultdict(list)
    for i,a in enumerate(allocation):cells[a['language'],a['source_book_index'],a['replica']].append(i)
    groups=[np.array(cells[k]) for k in sorted(cells)]
    if fault=='pooled':groups=[np.arange(N)]
    columns=[]
    for arm in ORDER:
        columns.extend((arm,'rate',e) for e in E)
        for condition in ('overall','corners'):columns.extend((arm,condition+'_finite_mean',f) for f in FEATURES)
    numer=np.zeros((N,len(columns)));denom=np.zeros_like(numer)
    for j,(arm,typ,f) in enumerate(columns):
        for i,block in enumerate(ids):
            r=index.get((arm,block))
            if r is None or r.get('FAIL'):continue
            if typ=='corners_finite_mean' and not r['C5']:continue
            v=r[f]
            if v is None or v=='INF':continue
            numer[i,j]=v;denom[i,j]=1
    pairs=[('DP24','K0'),('DP24','DP24_NULL'),('K0','K0_NULL')];diff=np.zeros((N,15));both=np.zeros_like(diff)
    for i,a in enumerate(allocation):
        for pi,(left,right) in enumerate(pairs):
            if right.endswith('_NULL') and not a['null']:continue
            x=index.get((left,a['block']));y=index.get((right,a['block']))
            if not x or not y or x.get('FAIL') or y.get('FAIL'):continue
            for j,e in enumerate(E):diff[i,5*pi+j]=int(x[e])-int(y[e]);both[i,5*pi+j]=1
    scopes=scope_members(allocation);ixs={s:np.array([ordinal[b] for b in blockids],dtype=np.int64) for s,blockids in scopes.items()};samples={s:np.empty((draws,len(columns))) for s in scopes};ps={s:np.empty((draws,15)) for s in scopes};rng=np.random.default_rng(seed)
    cache={s:(numer[ix],denom[ix],diff[ix],both[ix]) for s,ix in ixs.items()}
    for b in range(draws):
        weights=np.zeros(N)
        for g in groups:
            drawn=rng.choice(g,len(g),replace=True);weights+=np.bincount(drawn,minlength=N)
        for s,ix in ixs.items():
            nn,dd,df,bb=cache[s];w=weights[ix];nv=w@nn;dv=w@dd;pv=w@df;pd=w@bb
            samples[s][b]=np.divide(nv,dv,out=np.full_like(nv,np.nan),where=dv>0);ps[s][b]=np.divide(pv,pd,out=np.full_like(pv,np.nan),where=pd>0)
    out=dict(draws=draws,seed=seed,strata='fixed language/book/prototype',whole_source_block=True,pointwise=True,finite_mean_policy='INF retained in raw distribution bands; bootstrap finite means explicitly exclude INF and null',scopes={},paired={})
    for s in samples:
        out['scopes'][s]={};out['paired'][s]={}
        for j,col in enumerate(columns):
            v=[float(x) for x in samples[s][:,j] if np.isfinite(x)];out['scopes'][s]['/'.join(col)]=dict(defined_resamples=len(v),undefined_resamples=draws-len(v),pointwise95=[q(v,.025),q(v,.975)])
        for pi,(left,right) in enumerate(pairs):
            label=left+'_vs_'+right;out['paired'][s][label]={}
            for j,e in enumerate(E):
                v=[float(x) for x in ps[s][:,5*pi+j] if np.isfinite(x)];out['paired'][s][label][e]=dict(defined_resamples=len(v),undefined_resamples=draws-len(v),pointwise95=[q(v,.025),q(v,.975)])
    save(destination,out);return out
def compare_files(a,b):
    witness=[]
    for n in ('SUMMARY.json','TABLES.md','FEATURES.md'):
        if (a/n).read_bytes()!=(b/n).read_bytes():witness.append(n)
    assert not witness,('reconstruction discrepancies',witness)
if __name__=='__main__':
    import sys
    data=list(rows(sys.argv[1]));allocation=load(sys.argv[2]);dest=pathlib.Path(sys.argv[3]);write(data,allocation,load(D/'PUBLISHED_H.json'),dest)
