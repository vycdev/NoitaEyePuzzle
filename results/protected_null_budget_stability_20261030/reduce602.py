"""Task-owned scientific reducers and separate invariant/physical consumer.

No historical counter, generator, null implementation or detector is imported.
Canonical passage discovery is the expressly shared JavaScript detector.
"""
import collections,hashlib,itertools,json,math,statistics
import numpy as np
from scipy.stats import beta
FAMILIES=('K0','QT_TC6_3');HS=(512,2048,8192,32768)
NAMES=('S2','nc_normalized','joint5','corner582');MARGINS=(5.,.10,.10,.05)
FLOORS=dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25)
AE={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
PREFIX=(24,24,2,2,2,2,2,2,24,2,2,2,2,2,2,2,2,2,2,2,2,5,5,5,5,5,5,9,9,9,5,5,5,20,20,20)
def lcp(a,b):
    i=0
    while i<min(len(a),len(b)) and a[i]==b[i]:i+=1
    return i
def tree(S):return [lcp(a,b) for a,b in itertools.combinations(S,2)]
def lag(S):
    counts=[0]*64;opps=[0]*64;first=[]
    for a,b in itertools.combinations(S,2):
        fork=lcp(a,b);seen=False
        if fork==0 or fork==min(len(a),len(b)):continue
        for k in range(1,65):
            if fork+k>=min(len(a),len(b)):break
            opps[k-1]+=1
            if a[fork+k]==b[fork+k]:
                counts[k-1]+=1
                if k<=32 and not seen:first.append(k);seen=True
    bounds=((0,4),(4,8),(8,16),(16,32),(32,64));c=[sum(counts[a:b]) for a,b in bounds];o=[sum(opps[a:b]) for a,b in bounds]
    return dict(S2=sum(counts[:32]),lag_counts=counts,opportunities=opps,bin_counts=c,bin_opportunities=o,
      occupancy=[a/b if b else None for a,b in zip(c,o)],E8=sum(c[:2])/sum(c[:4]) if sum(c[:4]) else None,
      median_onset=statistics.median(first) if first else None,pairs_with_returns=len(first))
def graph(S,H,node_cap=20000000):
    def extra(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) not in AE
    maps=[dict(h['arrows']) for h in H];nc=0
    for i,f in enumerate(maps):
        for j in range(i):
            if not extra(H[i]) and not extra(H[j]):continue
            g=maps[j]
            for a in f.keys()&g.keys():
                x=f.get(g[a]);y=g.get(f[a])
                if x is not None and y is not None:nc+=x!=y
    edges=[];adj=collections.defaultdict(list);offsets=collections.defaultdict(set)
    for n,(h,f) in enumerate(zip(H,maps)):
        i,j=h['i'],h['j'];d=h['other_start']-h['start'];offsets[i,j].add(d)
        for e in ((i,j,h['start'],h['start']+h['length'],d,f,2*n),
                  (j,i,h['other_start'],h['other_start']+h['length'],-d,{b:a for a,b in f.items()},2*n+1)):
            edges.append(e);adj[e[0]].append(e)
    triangle=conflicts=0
    for a,b,start,end,d,f,code in edges:
        for e in adj[b]:
            if e[1]==a:continue
            for z in adj[e[1]]:
                if z[1]!=a or d+e[4]+z[4]:continue
                lo=max(start,e[2]-d,z[2]-d-e[4]);hi=min(end,e[3]-d,z[3]-d-e[4])
                if lo>=hi:continue
                xs=set(S[a][lo:hi]);bad=sum(z[5][e[5][f[x]]]!=x for x in xs)
                conflicts+=bad
                if not bad:triangle=max(triangle,len(xs))
    # Count undirected simple-body cycles once, using the least body and
    # directed-edge order. Stop only at the declared sufficient floor69.
    closures=nodes=0;unknown=False
    for root in range(len(S)):
        stack=[]
        for e in adj[root]:
            if e[1]>root:stack.append((e[1],frozenset((root,e[1])),e[4],e[2],e[3],e[6],e[6],1))
        while stack and closures<69:
            at,visited,delta,lo,hi,first,last,depth=stack.pop();nodes+=1
            if nodes>node_cap:unknown=True;break
            for e in adj[at]:
                if e[6]==(last^1):continue
                lower=max(lo,e[2]-delta);upper=min(hi,e[3]-delta)
                if lower>=upper:continue
                if e[1]==root:
                    if depth+1<=8 and delta+e[4]==0 and first<(e[6]^1):closures+=1
                    if closures>=69:break
                elif depth+1<8 and e[1]>root and e[1] not in visited:
                    stack.append((e[1],visited|{e[1]},delta+e[4],lower,upper,first,e[6],depth+1))
        if unknown or closures>=69:break
    z=dict(passages=len(H),extras=sum(map(extra,H)),max_offsets=max(map(len,offsets.values()),default=0),closures=min(69,closures),
      closure_status='UNKNOWN' if unknown else 'AT_LEAST' if closures>=69 else 'EXACT',noncommuting=nc,triangle_agreements=triangle,triangle_conflicts=conflicts)
    z['hits']={k:z[k]>=v and not(k=='closures' and unknown) and not(k=='triangle_agreements' and conflicts) for k,v in FLOORS.items()}
    z['joint5']=int(all(z['hits'].values()));z['joint6']=int(z['joint5'] and z['max_offsets']>=4)
    return z
def score(S,H):
    z=lag(S);z.update(graph(S,H));o=z['occupancy'];onset=o[0] is not None and o[1] is not None and o[0]<=6/144 and o[1]>=8/144
    band=45<=z['S2']<=95
    z.update(corner582=int(z['joint5'] and band and onset),corner5=int(z['joint5'] and band and onset),corner582_sixfloor=int(z['joint6'] and band and onset),doubles=sum(a==b for s in S for a,b in zip(s,s[1:])))
    # Scalar histogram diagnostics, independent of production implementations.
    def pearson(xs,bins):
        c=collections.Counter(xs);n=sum(c.values());return (bins*sum(v*v for v in c.values())-n*n)/n if n else None
    cuts=(24,24,24,5,9,5,20,20,20)
    z['flatness']=pearson(itertools.chain.from_iterable(S),83)
    z['b']=pearson((x for s,c in zip(S,cuts) for x in s[c:]),83)
    protected=[set() for _ in S]
    for h in H:
        for i,t in ((h['i'],h['start']),(h['j'],h['other_start'])):protected[i].update(range(t,t+h['length']))
    z['bc']=pearson((x for i,s in enumerate(S) for t,x in enumerate(s) if t>=cuts[i] and t not in protected[i]),83)
    return z
def original_spans(p):
    for h in p['H']:
        a=p['S'][h['i']][h['start']:h['start']+h['length']];b=p['S'][h['j']][h['other_start']:h['other_start']+h['length']]
        assert len(a)==len(b)==h['length']
        pairs=set(zip(a,b));f=dict(pairs)
        assert len(f)==len(pairs)==len({y for x,y in pairs}) and sorted(map(list,pairs))==h['arrows'],'original arrows'
def validate_null(p,z):
    assert sorted(z['P'])==list(range(83)),'bijection'
    assert sum(z['ticks'].values())==z['h'] and z['placement_calls']==2*z['h'],'tick count'
    assert z['from_start_verified']
    if z['status']=='FAIL':
        assert z['S'] is None and z['failed_attempts']==100000 and len(z['attempts'])==z['failed_body'];return
    assert z['status']=='SUCCESS' and len(z['attempts'])==9
    assert tree(z['S'])==tree(p['S']),'forks'
    P=z['P'];cover=[set() for _ in p['S']]
    for h in p['H']:
        for i,t in ((h['i'],h['start']),(h['j'],h['other_start'])):cover[i].update(range(t,t+h['length']))
    for i,(a,b) in enumerate(zip(p['S'],z['S'])):
        assert len(a)==len(b) and collections.Counter(a)==collections.Counter(b),'histogram'
        assert all(type(x)is int and 0<=x<83 for x in b),'label'
        end=max(lcp(a,c) for j,c in enumerate(p['S']) if j!=i)
        assert a[:end+1]==b[:end+1],'opening/fork'
        assert all(x!=y for x,y in zip(b,b[1:])),'double'
        assert all(b[t]==P[a[t]] for t in cover[i]),'protection'
def physical(p):
    k=p['key'];n=len(k['deck']);A=len(k['read']);inverses=[]
    for u in [k['S'],*k['actions']]:
        assert sorted(u)==list(range(n));v=[0]*n
        for i,j in enumerate(u):v[j]=i
        inverses.append(v)
    for plain,cipher in zip(p['pt'],p['S']):
        pos=[0]*n
        for site,label in enumerate(k['deck']):pos[label]=site
        queue=[None]*k['d'];last=None;decoded=[];reencrypted=[]
        for expected,c in zip(plain,cipher):
            shift=0 if k['kind']=='K0' else sum(a+1 for a in queue if a is not None)
            sites=[k['read'][(a+shift)%A] for a in range(A)]
            sites=[k['spare'] if last is not None and pos[last]==t else t for t in sites]
            a=sites.index(pos[c]);decoded.append(a);reencrypted.append(pos.index(sites[expected]))
            delayed=a if k['kind']=='K0' else queue.pop(0)
            move=inverses[0 if delayed is None else delayed+1];pos=[move[t] for t in pos]
            if k['d']:queue.append(a)
            last=c
        assert decoded==plain and reencrypted==cipher,'physical replay'
    return sum(map(len,p['S']))
def diagnostics(p,z):
    P=z['P'];links=collections.defaultdict(set)
    for h in p['H']:
        for a,b in h['arrows']:links[a].add(b);links[b].add(a)
    components=[];left=set(links)
    while left:
        todo=[min(left)];component=set()
        while todo:
            a=todo.pop()
            if a in component:continue
            component.add(a);todo.extend(links[a]-component)
        left-=component;components.append(component)
    protected={(i,t) for h in p['H'] for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])) for t in range(start,start+h['length'])}
    return dict(placement_hamming=sum(a!=b for a,b in enumerate(P)),protected_labels=len(links),
      protected_label_moved=sum(P[a]!=a for a in links),protected_components=len(components),
      components_with_movement=sum(any(P[a]!=a for a in c) for c in components),
      protected_positions=len(protected),protected_position_moved=sum(P[p['S'][i][t]]!=p['S'][i][t] for i,t in protected),
      completion_attempts=sum(z['attempts'])+z['failed_attempts'],completion_max_attempts=max([*z['attempts'],z['failed_attempts']],default=0),
      output_changed=sum(x!=y for a,b in zip(p['S'],z['S']) for x,y in zip(a,b)) if z['S'] is not None else None)
def make_rows(originals,nulls):
    lookup={(p['trial'],p['id']):p for p in originals};parents={};rows=[]
    for key,p in lookup.items():
        original_spans(p);assert tuple(tree(p['S']))==PREFIX;physical(p)
        v=score(p['S'],p['H']);v['nc_normalized']=v['noncommuting']/max(1,v['noncommuting']);parents[key]=v
        rows.append(dict(trial=p['trial'],family=p['id'],language=p['language'],book=p['book'],h=0,stream=-1,status='ORIGINAL',**v))
    seen=set();seeds=collections.defaultdict(set);previous_placements={}
    for z in nulls:
        ident=(z['trial'],z['family'],z['stream'],z['h']);assert ident not in seen,'duplicate stream';seen.add(ident)
        seeds[z['trial'],z['family'],z['stream']].add(z['initial_state'])
        key=z['trial'],z['family'];p=lookup[key];validate_null(p,z)
        v=score(z['S'],z['H']) if z['S'] is not None else dict(S2=None,noncommuting=None,joint5=0,corner582=0)
        v['nc_normalized']=v['noncommuting']/max(1,parents[key]['noncommuting']) if v['noncommuting'] is not None else None
        chain=z['trial'],z['family'],z['stream'];prev=previous_placements.get(chain,list(range(83)))
        d=diagnostics(p,z);d['placement_hamming_since_previous_horizon']=sum(a!=b for a,b in zip(prev,z['P']));previous_placements[chain]=z['P']
        rows.append({k:z[k] for k in ('trial','family','language','book','h','stream','status','initial_state','ticks','completion_calls')}|v|d)
    for trial,family in lookup:
        assert len({next(iter(seeds[trial,family,s])) for s in range(4)})==4,'duplicate seeds'
        assert all((trial,family,s,h) in seen for s in range(4) for h in HS),'missing stream'
    return rows
def contrast_matrix(rows,horizons=(2048,8192)):
    trials=sorted({r['trial'] for r in rows});by={(r['trial'],r['family'],r['h'],r['stream']):r for r in rows};columns=[];margins=[];data=[];den=[]
    for family in FAMILIES:
        for h in horizons:
            for name,m in zip(NAMES,MARGINS):columns.append(f'{family}:{h}-32768:{name}');margins.append(m)
    for t in trials:
        v=[];counts=[]
        for family in FAMILIES:
            for h in horizons:
                for name in NAMES:
                    ds=[]
                    for s in range(4):
                        a=by[t,family,h,s];b=by[t,family,32768,s]
                        if name in ('joint5','corner582') or (a['status']=='SUCCESS' and b['status']=='SUCCESS'):
                            if a.get(name) is not None and b.get(name) is not None:ds.append(a[name]-b[name])
                    v.append(statistics.mean(ds) if ds else np.nan);counts.append(len(ds))
        data.append(v);den.append(counts)
    langs=[next(r['language'] for r in rows if r['trial']==t) for t in trials]
    return np.array(data,float),columns,np.array(margins),langs,trials,den
def indices(rng,langs,B,n=None):
    groups=[np.flatnonzero(np.array(langs)==l) for l in ('en','fi')];n=n or len(langs)
    return np.concatenate([rng.choice(g,(B,n//2),replace=True) for g in groups],axis=1)
def simultaneous(x,m,langs,seed,B=20000):
    if np.any(np.all(~np.isfinite(x),axis=0)):return dict(status='UNDEFINED',mean=[None]*x.shape[1],intervals=[None]*x.shape[1])
    rng=np.random.default_rng(seed);mu=np.nanmean(x,axis=0)
    sample=x[indices(rng,langs,B)];counts=np.isfinite(sample).sum(axis=1)
    if np.any(counts==0):return dict(status='UNDEFINED',mean=mu.tolist(),intervals=[None]*x.shape[1],reason='bootstrap replicate has no successful matched parent')
    draw=np.nansum(sample,axis=1)/counts
    q=float(np.quantile(np.max(np.abs(draw-mu)/m,axis=1),.95,method='higher'))
    return dict(status='DEFINED',mean=mu.tolist(),intervals=np.column_stack((mu-q*m,mu+q*m)).tolist(),critical_margin_units=q,
      resamples=B,seed=seed,defined_parents=np.isfinite(x).sum(axis=0).tolist(),constant_columns=np.flatnonzero(np.nanmax(x,axis=0)==np.nanmin(x,axis=0)).tolist())
def verdict(ci,margins,control=True,power=True,runtime=True):
    if not control:return 'FAILED_CONTROL'
    if not power:return 'UNPOWERED'
    if not runtime:return 'RUNTIME_STOP'
    if ci['status']!='DEFINED':return 'UNRESOLVED'
    if any(a>m or b<-m for (a,b),m in zip(ci['intervals'],margins)):return 'BUDGET_DRIFT'
    if all(a>-m and b<m for (a,b),m in zip(ci['intervals'],margins)):return 'OBSERVABLES_STABLE'
    return 'UNRESOLVED'
def cp(k,n):
    return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def power(x,m,langs):
    if not np.all(np.isfinite(x)):return dict(status='UNPOWERED',reason='undefined pilot contrast')
    rng=np.random.default_rng(602703);centered=x-x.mean(axis=0);success=np.zeros(x.shape[1],int)
    for simulation in range(2000):
        y=centered[indices(rng,langs,1,32)[0]]+2*m
        # The first16 observations are EN and last16 FI after resampling.
        ci=simultaneous(y,m,['en']*16+['fi']*16,int(rng.integers(1,2**32)),1000)
        success+=np.array([ab[0]>v for ab,v in zip(ci['intervals'],m)])
    powers=success/2000
    return dict(status='PASS' if min(powers)>=.8 else 'UNPOWERED',simulations=2000,n=32,power=powers.tolist(),
      detected=success.tolist(),power_CP95=[cp(int(v),2000) for v in success],minimum=float(min(powers)),
      plant='centered whole-parent contrast noise plus2*margin in each column; positive simultaneous support beyond margin',seed=602703)
def distribution(xs):
    good=[float(x) for x in xs if x is not None and math.isfinite(x)]
    return dict(n=len(xs),defined=len(good),undefined=len(xs)-len(good),mean=statistics.mean(good) if good else None,
      quantiles=np.quantile(good,[0,.25,.5,.75,1]).tolist() if good else None)
def summaries(rows,seed=602704):
    out={};rng=np.random.default_rng(seed)
    keys=sorted({(r['family'],r['h']) for r in rows})
    metrics=(*NAMES,'noncommuting','passages','extras','closures','triangle_agreements','triangle_conflicts','max_offsets','joint6','corner5','corner582_sixfloor',
      'flatness','b','bc','E8','median_onset','placement_hamming','placement_hamming_since_previous_horizon','protected_label_moved','components_with_movement','protected_position_moved','completion_attempts','completion_max_attempts','completion_calls','output_changed')
    for family,h in keys:
        vs=[r for r in rows if r['family']==family and r['h']==h];good=[r for r in vs if r['status']!='FAIL'];trials=sorted({r['trial'] for r in vs})
        fail=[sum(r['status']=='FAIL' for r in vs if r['trial']==t)/sum(r['trial']==t for r in vs) for t in trials]
        boot=np.array(fail)[rng.integers(0,len(fail),(20000,len(fail)))].mean(axis=1)
        z=dict(n=len(vs),parents=len(trials),failures=len(vs)-len(good),parent_any_failure=sum(x>0 for x in fail),
          parent_any_failure_CP95=cp(sum(x>0 for x in fail),len(fail)),stream_failure_rate=statistics.mean(fail),stream_failure_cluster95=np.quantile(boot,[.025,.975]).tolist(),
          conditional_success={m:distribution([r.get(m) for r in good]) for m in metrics},
          unconditional_binary={m:distribution([r.get(m,0) for r in vs]) for m in ('joint5','joint6','corner582','corner5','corner582_sixfloor')},
          floor_hits={m:sum(r.get('hits',{}).get(m,False) for r in vs) for m in FLOORS},
          languages={l:dict(n=sum(r['language']==l for r in vs),failures=sum(r['language']==l and r['status']=='FAIL' for r in vs),
            metrics={m:distribution([r.get(m) for r in good if r['language']==l]) for m in metrics}) for l in ('en','fi')},
          books=dict(collections.Counter(str(r['book']['id']) if isinstance(r['book'],dict) else str(r['book']) for r in vs)))
        if h:
            z['ticks']={m:sum(r['ticks'][m] for r in vs) for m in ('accepted','self','must','rejected')}
            z['acceptance_rate']=z['ticks']['accepted']/(len(vs)*h)
            z['between_stream_sd']={m:distribution([statistics.stdev([r[m] for r in good if r['trial']==t and r.get(m) is not None])
                if sum(r['trial']==t and r.get(m) is not None for r in good)>1 else None for t in trials]) for m in NAMES}
        out[f'{family}:{h}']=z
    return out
