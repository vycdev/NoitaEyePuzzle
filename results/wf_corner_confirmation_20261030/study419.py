from common419 import *
from physical419 import verify,codec,action_check
from triangle419 import triangle_audit
C=load('canonical419',ROOT/'results/canonical_saved_card_census_20261029/counters.py')
MARGINALS=list(C.MARGINAL_NAMES)
def score(q):
    z=C.packet_score(q,q['H']);z.update({k:q[k] for k in ['id','trial','stage','control','language','book']})
    for k,v in zip(MARGINALS,z.pop('marginals')):z[k]=v
    t=triangle_audit(q);assert t['best']==z['triangle_agreements'] and t['bad']*6==z['triangle_failures']
    z['geometric_triangles']=len(t['triangles']);z['max_triangle_overlap']=max((x['overlap_length'] for x in t['triangles']),default=0)
    return clean(z)
def cell(ss):
    out=dict(n=len(ss),languages=dict(collections.Counter(s['language'] for s in ss)),joint=sum(s['joint'] for s in ss),doubles=sum(s['doubles'] for s in ss),triangle_conflicts=sum(s['triangle_failures'] for s in ss),floor_hits={k:sum(s['hits'][k] for s in ss) for k in FLOORS})
    for k in ['S2','E8','b','bc',*MARGINALS,'triangle_agreements','max_triangle_overlap']:
        values=[s[k] for s in ss];finite=[x for x in values if x is not None]
        out[k]=dict(median=statistics.median(finite) if finite else None,central95=nearest95(values),missing=len(values)-len(finite))
        if k in TARGETS:out[k]['contains_reference']=contains(out[k]['central95'],TARGETS[k])
    out['lag_profile_medians']=[statistics.median(s['counts'][j] for s in ss) for j in range(5)]
    out['lag_profile_pooled']=[sum(s['counts'][j] for s in ss) for j in range(5)]
    return out
def gates(c):
    late=c['E8']['median'] is not None and c['E8']['median']<=.227 and c['E8']['contains_reference']
    return dict(late=late,S2=55<=c['S2']['median']<=80,triangle=c['triangle_agreements']['median']>=25 and c['triangle_conflicts']==0,joint=c['joint']>=10,b=c['b']['contains_reference'],marginals=all(c[k]['contains_reference'] for k in MARGINALS),zero_doubles=c['doubles']==0)
def decision(cs,arms):
    gg={a:gates(cs[a]) for a in arms};escape=[a for a in arms if all(gg[a].values())]
    partial=[a for a in arms if (cs[a]['E8']['median'] is not None and cs[a]['E8']['median']<=.30 and cs[a]['joint']>=10 and not all(gg[a].values())) or (all(gg[a][k] for k in ['S2','triangle','joint','b','marginals','zero_doubles']) and not gg[a]['late'])]
    return dict(verdict='STRUCTURED_ESCAPE' if escape else 'STRUCTURED_PARTIAL' if partial else 'NONE',escape=escape,partial=partial,gates=gg)
def finalizer(ss,arms,main=False):
    ss=json.loads(json.dumps(clean(ss),allow_nan=False));trials=sorted({s['trial'] for s in ss});aa=BASE+arms
    expected={(a+suffix,t) for a in aa for suffix in ('','_NULL') for t in trials}
    assert len(ss)==len(expected) and {(s['id'],s['trial']) for s in ss}==expected,'missing/duplicate'
    for s in ss:
        assert s['S2']==sum(s['lag_counts'][:32])
        assert s['E8']==(sum(s['lag_counts'][:8])/s['S2'] if s['S2'] else None)
        assert s['counts']==[sum(s['lag_counts'][lo:hi]) for lo,hi in C.EDGES]
        assert s['hits']=={k:s[k]>=v and not(k=='triangle_agreements' and s['triangle_failures']) and not(k=='closures' and s['closure_status']=='UNKNOWN') for k,v in FLOORS.items()}
        assert s['joint']==all(s['hits'].values())
    if main:
        assert len(trials)==32
        for a in aa:assert collections.Counter(s['language'] for s in ss if s['id']==a)==dict(en=16,fi=16)
    cs={a:cell([s for s in ss if s['id']==a]) for a in [b+s for b in aa for s in ('','_NULL')]}
    z=dict(cells=cs,arms=arms,n=len(trials),main=main)
    if main:z.update(decision(cs,arms))
    return z
def verify_null(q,p):
    S,T,P=q['S'],p['S'],q['null_receipt']['P'];assert sorted(P)==list(range(83))
    for i in range(9):
        assert collections.Counter(S[i])==collections.Counter(T[i]) and S[i][:OPEN[i]+1]==T[i][:OPEN[i]+1]
        assert all(a!=b for a,b in zip(S[i],S[i][1:]))
    inherited=[]
    for h in p['H']:
        for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert S[i][start:start+h['length']]==[P[x] for x in T[i][start:start+h['length']]]
        hh=copy.deepcopy(h);hh['arrows']=sorted([[P[x],P[y]] for x,y in h['arrows']]);inherited.append(hh)
    a=triangle_audit(p);b=triangle_audit(dict(S=S,H=inherited))
    assert (a['best'],a['bad'],len(a['triangles']))==(b['best'],b['bad'],len(b['triangles']))
    return dict(id=q['id'],trial=q['trial'],changed=q['null_receipt']['changed'],parent_triangle=a['best'],inherited_triangle=b['best'])
def validate(qs,ss,arms,trials):
    expected={(a+s,t) for a in BASE+arms for s in ('','_NULL') for t in trials}
    assert len(qs)==len(ss)==len(expected) and {(q['id'],q['trial']) for q in qs}=={(s['id'],s['trial']) for s in ss}==expected
    by={(q['id'],q['trial']):q for q in qs};chars=0;nulls=[]
    for q,s in zip(qs,ss):
        assert (q['id'],q['trial'])==(s['id'],s['trial'])
        r=C.independent_returns(q['S']);assert r['lag_counts']==s['lag_counts'] and r['opportunities']==s['opportunities']
        t=triangle_audit(q);assert t['best']==s['triangle_agreements'] and t['bad']*6==s['triangle_failures']
        for k,v in zip(MARGINALS,r['marginals']):
            v=clean(v);assert v==s[k] or (v is not None and s[k] is not None and abs(v-s[k])<1e-10)
        if q['control']:nulls.append(verify_null(q,by[q['parent_id'],q['trial']]))
        else:
            chars+=verify(q)
            assert hashlib.sha256(json.dumps(q['pt'],separators=(',',':')).encode()).hexdigest()==q['source_hash']
    for t in trials:assert len({by[a,t]['source_hash'] for a in BASE+arms})==1
    finalizer(ss,arms)
    return dict(status='PASS',groups=len(trials),originals=len(qs)//2,nulls=len(qs)//2,physical_characters=chars,independent_returns_and_triangle_packets=len(qs),null_provenance=nulls)
def table(z,title):
    out=[title,'','|Arm|E8|S2|Triangle median; hits|Joint floors|Six floor hit counts|','|---|---:|---:|---:|---:|---|']
    for a,c in z['cells'].items():
        fmt=lambda x:'undefined' if x is None else f'{x:.6g}'
        out.append(f"|{a}|{fmt(c['E8']['median'])}|{fmt(c['S2']['median'])}|{fmt(c['triangle_agreements']['median'])}; {c['floor_hits']['triangle_agreements']}/{c['n']}|{c['joint']}/{c['n']}|{'/'.join(str(c['floor_hits'][k]) for k in FLOORS)}|")
    return '\n'.join(out)+'\n'
def stage(name,base,n,arms,seconds):
    checkpins();checkpins('SAMPLER_SEAL.json') if name!='rehearsal' else None
    begin=clock(name+' before exporter');trials=balanced(base,n);jobs=[dict(id=a,trial=t,stage=name,control=False,make_null=True) for t in trials for a in BASE+arms]
    src=GEN/(name+'_jobs.json');dst=GEN/(name+'_packets.jsonl');assert not dst.exists();src.write_text(json.dumps(jobs)+'\n')
    save(name.upper()+'_PROTOCOL.json',dict(before_draw=True,utc=dt.datetime.now(dt.timezone.utc).isoformat(),trials=trials,arms=BASE+arms,budget_seconds=seconds))
    node('worker419.cjs',[src,dst,time.time()+seconds],GEN/(name+'.log'),timeout=seconds)
    qs=rows(dst);ss=[]
    for q in qs:
        assert clock(name+' before score '+q['id']+' '+str(q['trial']))-begin<seconds
        ss.append(score(q))
    sp=GEN/(name+'_scores.jsonl');stream(sp,ss)
    save(name.upper()+'_CLOSED_SEAL.json',dict(before_aggregate=True,pins=[pin(dst),pin(sp)]))
    val=validate(qs,ss,arms,trials);save(name.upper()+'_VALIDATION.json',val)
    node('detector419.cjs',[dst,GEN/(name+'_detector.json')],GEN/(name+'_detector.log'),timeout=max(60,seconds-(clock(name+' before detector')-begin)))
    z=finalizer(rows(sp),arms,name=='main');save(name.upper()+'.json',z);(GEN/(name+'_table.md')).write_text(table(z,name))
    clock(name+' complete');return z,ss,qs
def witness(relabel_index=None):
    raw=json.loads((ROOT/'results/support_lateness_tradeoff_20261030/CONSTRUCTIVE.json').read_text());results=[]
    for v in raw['cases']:
        if v['N']!=83:continue
        k=dict(v['key'],deck=list(range(83)),S=v['key']['Q'],id='K0',H=0)
        if relabel_index is not None:
            import random
            r=random.Random(419400000+relabel_index);a=r.randrange(1,83);b=r.randrange(83);k['deck']=[(a*x+b)%83 for x in range(83)]
        def deck_engine(pt):
            deck=k['deck'][:];out=[]
            for a in pt:out.append(deck[k['read'][a]]);deck=[deck[x] for x in k['actions'][a]]
            return out
        q=dict(key=k,pt=v['plaintext'],S=[deck_engine(s) for s in v['plaintext']])
        chars=verify(q)
        if relabel_index is None:assert q['S']==v['outputs']
        # General geometric support without the detector's distinct-repeat filter.
        seqs=[s[2:] for s in q['S']];support=min(len(set(s)) for s in seqs)
        maps=[dict(zip(seqs[0],s)) for s in seqs[1:]]
        assert all(len(m)==32 and len(set(m.values()))==32 for m in maps)
        H=[]
        for i,j in itertools.combinations(range(3),2):
            H.append(dict(i=i,j=j,start=2,end=34,other_start=2,other_end=34,offset=0,length=32,arrows=sorted(map(list,dict(zip(seqs[i],seqs[j])).items()))))
        tri=triangle_audit(dict(S=q['S'],H=H));assert tri['best']==32 and tri['bad']==0
        stats=C.lag_count(q['S']);assert stats['E8']==0 and stats['S2']==66 and support==32
        origins=[codec(dict(k,deck=list(range(83))),s)[2:] for s in v['plaintext']]
        assert all(len(set(s))==32 for s in origins)
        results.append(dict(A=v['A'],support=support,E8=stats['E8'],S2=stats['S2'],characters=chars,physical_deck_and_inverse_agree=True,all_lag_window_novelty=True))
    return results
def bootstrap(ss,arms):
    import numpy as np
    clock('main before 2000 whole-group bootstrap');trials=sorted({s['trial'] for s in ss});by={(s['id'],s['trial']):s for s in ss}
    en=np.array([j for j,t in enumerate(trials) if by['K0',t]['language']=='en']);fi=np.array([j for j,t in enumerate(trials) if by['K0',t]['language']=='fi']);assert len(en)==len(fi)==16
    r=np.random.default_rng(419300000);ix=np.concatenate([r.choice(en,(2000,16)),r.choice(fi,(2000,16))],axis=1);stream(GEN/'bootstrap_indices.jsonl',ix.tolist());out={};reps={}
    for a in [a+s for a in BASE+arms for s in ('','_NULL')]:
        out[a]={};reps[a]={};ss0=[by[a,t] for t in trials]
        for k in ['S2','E8','b','bc',*MARGINALS,*FLOORS,'joint']:
            values=[s[k] for s in ss0];fun=np.sum if k=='joint' else np.median
            if any(x is None for x in values):out[a][k]=dict(missing=True);continue
            v=np.array(values,dtype=float);rep=fun(v[ix],axis=1);reps[a][k]=rep;out[a][k]=dict(estimate=float(fun(v)),bootstrap95=np.quantile(rep,[.025,.975]).tolist())
    paired={}
    for a,b in [(a,'K0') for a in arms]+[(a+'_NULL',a) for a in BASE+arms]:
        paired[a+'_minus_'+b]={k:dict(bootstrap95=np.quantile(reps[a][k]-reps[b][k],[.025,.975]).tolist()) for k in reps[a] if k in reps[b]}
    save('BOOTSTRAP.json',dict(resamples=2000,seed=419300000,unit='Whole matched group, language-stratified16EN/16FI, shared indices across arms and own nulls',metrics=out,paired=paired))
