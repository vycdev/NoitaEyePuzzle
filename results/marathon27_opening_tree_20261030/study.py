"""Frozen serial research driver, physical validation and real verdict aggregator."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import copy, datetime as dt, hashlib, itertools, json, math, random, statistics, subprocess, sys, time
from collections import Counter,defaultdict
from pathlib import Path
import numpy as np
from scipy.stats import beta, binom
import counters as C
from physical import verify

D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
START=dt.datetime.fromisoformat('2026-10-30T03:27:53+00:00');CAP=14400
DESIGN=json.loads((D/'DESIGN.json').read_text());ARMS=DESIGN['arms'];ALPHA=.05/3
TARGET_DEPTHS=list(C.PREFIX);TARGET_CLADES={frozenset(x) for x in [(0,1,2),(3,4,5,6,7,8),(4,6,7,8),(6,7,8)]}
MASK=[True]*24+[False]*4+[True]*4+[False]*4+[True]*13

def clean(x):
    if isinstance(x,np.generic):return clean(x.item())
    if isinstance(x,float) and not math.isfinite(x):return None
    if isinstance(x,dict):return {str(k):clean(v) for k,v in x.items()}
    if isinstance(x,(tuple,list)):return [clean(v) for v in x]
    return x
def dump(p,x):Path(p).write_text(json.dumps(clean(x),sort_keys=True,indent=2,allow_nan=False)+'\n')
def rows(p):return [json.loads(x) for x in Path(p).read_text().splitlines() if x.strip()]
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds()
    q=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=CAP-used)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    if used>=CAP:raise TimeoutError(stage)
    return used
def balanced(base,n):
    x=[[],[]]
    while min(map(len,x))<n//2:
        j=0 if base%9<3 else 1
        if len(x[j])<n//2:x[j].append(base)
        base+=1
    return [q for pair in zip(*x) for q in pair]
def env():
    e=os.environ.copy();e.update(NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='271000000');return e
def tree(S):
    depths=[C.lcp(a,b) for a,b in itertools.combinations(S,2)];nodes=[]
    def descend(members,lower):
        if len(members)<2:return
        end=min(len(S[i]) for i in members);d=lower
        while d<end and len({S[i][d] for i in members})==1:d+=1
        groups=defaultdict(list)
        for i in members:groups[S[i][d] if d<len(S[i]) else -1].append(i)
        if len(groups)<2:return
        children=list(groups.values());nodes.append(dict(members=members,depth=d,arity=len(children),children=children,symbols=list(groups),concentration=sum((len(g)/len(members))**2 for g in children)))
        for g in children:descend(g,d+1)
    descend(list(range(9)),0)
    clades={frozenset(n['members']) for n in nodes if 1<len(n['members'])<9}
    rf=len(clades.symmetric_difference(TARGET_CLADES));distance=rf+sum(abs(x-y) for x,y in zip(depths,TARGET_DEPTHS))/36/32
    return dict(depths=depths,nodes=nodes,clades=[sorted(x) for x in sorted(clades,key=lambda x:(len(x),sorted(x)))],topology_rf=rf,tree_distance=distance,binary_fraction=sum(n['arity']==2 for n in nodes)/len(nodes) if nodes else 0,internal_nodes=len(nodes),fork_depths=sorted(n['depth'] for n in nodes),arities=sorted(n['arity'] for n in nodes),root_depth=min(depths),largest_fanout=max((n['arity'] for n in nodes),default=0),mean_concentration=statistics.mean(n['concentration'] for n in nodes) if nodes else None)

def coset(S,H):
    # Necessary finite-cycle constraints only, never a completion or a fitted key.
    by={}
    for h in H:
        if (h['i'],h['j'])==(1,2) and (h['offset'] not in by or h['length']>by[h['offset']]['length']):by[h['offset']]=h
    selected=[by[x] for x in sorted(by)[:4]]
    if len(selected)<4:return dict(status='UNAVAILABLE',offsets=sorted(by),reason='fewer than four distinct detected offsets')
    ks=[h['offset'] for h in selected];maps=[dict(h['arrows']) for h in selected]
    nodes=set().union(*(set(f) for f in maps));adj=defaultdict(list)
    for i,f in enumerate(maps):
        for j,g in enumerate(maps[:i]):
            rev={v:k for k,v in g.items()}
            for x,v in f.items():
                if v in rev:
                    y=rev[v];delta=ks[j]-ks[i]
                    adj[y].append((x,delta));adj[x].append((y,-delta))
    seen=set();components=[]
    for root in sorted(nodes):
        if root in seen:continue
        potential={root:0};stack=[root];seen.add(root)
        while stack:
            x=stack.pop()
            for y,delta in adj[x]:
                if y not in potential:potential[y]=potential[x]+delta;seen.add(y);stack.append(y)
        admissible=[];arrows=[(potential[x]+ks[i],v) for i,f in enumerate(maps) for x,v in f.items() if x in potential]
        for d in range(1,84):
            if len({t%d for t in potential.values()})!=len(potential):continue
            if any((potential[y]-potential[x]-delta)%d for x in potential for y,delta in adj[x]):continue
            ok=True;forward={};reverse={}
            for t,v in arrows:
                t%=d
                if (t in forward and forward[t]!=v) or (v in reverse and reverse[v]!=t):ok=False;break
                forward[t]=v;reverse[v]=t
            if ok:admissible.append(d)
        components.append(dict(size=len(potential),admissible=admissible))
    return dict(status='REFUTED_NECESSARY' if any(not c['admissible'] for c in components) else 'UNRESOLVED',single83='REFUTED_NECESSARY' if any(83 not in c['admissible'] for c in components) else 'UNRESOLVED',offsets=ks,components=components)

def score(q):
    S=q['S'];H=q['H'];assert list(map(len,S))==list(C.LENGTHS)
    assert all(type(v)is int and 0<=v<83 for s in S for v in s)
    z=C.scalar_count(S,H);z.update(C.structure_count(S,H));z.update(C.lag_count(S))
    a=C.independent_returns(S);assert a['lag_counts']==z['lag_counts'] and a['opportunities']==z['opportunities']
    tr=tree(S);z.update({k:tr[k] for k in ['tree_distance','binary_fraction','root_depth','largest_fanout','internal_nodes']});z['tree']=tr
    z['aligned_iso_length']=sum(h['length'] for h in H if h['offset']==0 and h['start']>=C.lcp(S[h['i']],S[h['j']]))
    z['post_divergence_passages']=sum(h['start']>=C.lcp(S[h['i']],S[h['j']]) for h in H)
    offsets=defaultdict(set)
    for h in H:offsets[h['i'],h['j']].add(h['offset'])
    z['signed_offsets']={str(k):sorted(v) for k,v in offsets.items()}
    agree=conflict=opportunities=0
    for i,h in enumerate(H):
        f=dict(h['arrows'])
        for g in H[:i]:
            if (h['i'],h['j'])!=(g['i'],g['j']):continue
            other=dict(g['arrows'])
            for x in f.keys()&other.keys():
                opportunities+=1;agree+=f[x]==other[x];conflict+=f[x]!=other[x]
    z['passage_map_covariance']=dict(agreements=agree,conflicts=conflict,opportunities=opportunities)
    z['coset']=coset(S,H)
    equality=[S[0][t]==S[1][t] for t in range(49)]
    z['mask_agreement']=sum(x==y for x,y in zip(equality,MASK));z['mask_exact']=equality==MASK;z['mask49']=''.join('=' if x else '!' for x in equality)
    masks=[max(C.lcp(s,t) for j,t in enumerate(S) if j!=i) for i,s in enumerate(S)]
    remaining=[x for i,s in enumerate(S) for x in s[masks[i]:]];z['b_generated_open']=C.flat(remaining,83)
    if not q['control']:
        z['source_tree']=tree(q['pt']);z['semantic_forks']=[dict(members=n['members'],at=n['depth'],distinct_inputs=len({q['pt'][i][n['depth']] for i in n['members']})) for n in tr['nodes']]
    z.update({k:q[k] for k in ['id','trial','stage','control','language','book']})
    return clean(z)

def null_verify(q,p):
    assert q['trial']==p['trial'];P=q['null_receipt']['P'];assert sorted(P)==list(range(83))
    for i,(s,t) in enumerate(zip(q['S'],p['S'])):
        opening=max(C.lcp(t,v) for j,v in enumerate(p['S']) if j!=i)
        assert Counter(s)==Counter(t) and s[:opening+1]==t[:opening+1]
        assert all(x!=y for x,y in zip(s,s[1:]))
    for h in p['H']:
        for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][start:start+h['length']]==[P[x] for x in p['S'][i][start:start+h['length']]]
    assert tree(q['S'])==tree(p['S'])

def validate(qs,ss,trials,arms):
    expected={(t,a) for t in trials for arm in arms for a in (arm,arm+'_NULL')}
    assert len(qs)==len(ss)==len(expected)
    by={(q['trial'],q['id']):q for q in qs};assert set(by)==expected
    assert {(s['trial'],s['id']) for s in ss}==expected
    chars=0
    for q,s in zip(qs,ss):
        assert (q['trial'],q['id'])==(s['trial'],s['id']) and score(q)==s
        assert s['doubles']==0
        if q['control']:null_verify(q,by[q['trial'],q['parent_id']])
        else:
            chars+=verify(q)
            if q['id']=='B0':assert s['tree']['depths']==TARGET_DEPTHS and s['tree_distance']==0
        assert q['language']==('en' if q['trial']%9<3 else 'fi')
    return dict(status='PASS',originals=sum(not q['control'] for q in qs),nulls=sum(q['control'] for q in qs),physical_characters=chars,independent_lag_counts=len(qs),exact_null_invariants=sum(q['control'] for q in qs))

def stage(name,base,n,arms,d=None):
    clock(name+' before');d=d or G/name;d.mkdir(parents=True,exist_ok=True)
    trials=balanced(base,n);jobs=[dict(trial=t,id=a,stage=name,control=False,make_null=True) for t in trials for a in arms]
    dump(d/'jobs.json',jobs)
    limit=max(1,min(1800,CAP-clock(name+' generation')-900))
    with (d/'worker.log').open('w') as log:
        subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker.cjs'),str(d/'jobs.json'),str(d/'packets.jsonl'),str(time.time()+limit)],cwd=ROOT,env=env(),stdout=log,stderr=log,check=True,timeout=limit+5)
    qs=rows(d/'packets.jsonl');ss=[score(q) for q in qs]
    (d/'scores.jsonl').write_text(''.join(json.dumps(s,sort_keys=True,separators=(',',':'),allow_nan=False)+'\n' for s in ss))
    dump(d/'SEAL.json',dict(before_aggregation=True,pins=[pin(d/'packets.jsonl'),pin(d/'scores.jsonl')]))
    audit=validate(qs,ss,trials,arms);dump(d/'AUDIT.json',audit);clock(name+' checkpoint')
    return qs,ss,trials,audit

def dist(xs,eye=None):
    x=sorted(v for v in xs if v is not None);n=len(x)
    if not n:return dict(n=0,missing=len(xs),central95=None,inside=None)
    # Inclusive order-statistic central95, fixed before any draw.
    lo=x[max(0,math.ceil(.025*n)-1)];hi=x[math.ceil(.975*n)-1]
    return dict(n=n,missing=len(xs)-n,mean=statistics.mean(x),median=statistics.median(x),central95=[lo,hi],eye=eye,inside=None if eye is None else lo<=eye<=hi)
def sign(ds):
    wins=sum(d>0 for d in ds);losses=sum(d<0 for d in ds);m=wins+losses
    return dict(wins=wins,losses=losses,ties=len(ds)-m,p=float(binom.sf(wins-1,m,.5)) if m else 1.)
def interval(x,n):
    return [float(beta.ppf(.025,x,n-x+1)) if x else 0.,float(beta.ppf(.975,x+1,n-x)) if x<n else 1.]
def bootstrap(ds,langs,seed=461900000,reps=2000,size=None):
    v=np.array(ds);r=np.random.default_rng(seed);pools=[np.array([i for i,l in enumerate(langs) if l==lang],dtype=int) for lang in ('en','fi')]
    indices=np.concatenate([r.choice(p,(reps,size//2 if size else len(p)),replace=True) for p in pools],axis=1)
    samples=v[indices];means=np.mean(samples,axis=1)
    result=dict(mean=float(np.mean(v)),ci95=list(np.quantile(means,[.025,.975])),reps=reps)
    if size:
        wins=(samples>0).sum(axis=1);m=(samples!=0).sum(axis=1);p=binom.sf(wins-1,m,.5);passed=(p<ALPHA)&(means>0)
        count=int(passed.sum());result.update(projected_detection=count/reps,simulation_binomial95=interval(count,reps),planned_n=size)
    return clean(result)
def cell(ss):
    n=len(ss);floor={k:sum(s['hits'][k] for s in ss) for k in C.FLOORS}
    return dict(n=n,six_hits=floor,six_hit_reference95={k:interval(v,n) for k,v in floor.items()},joint=sum(s['joint'] for s in ss),joint_reference95=interval(sum(s['joint'] for s in ss),n),floor_loss=any(n-v>n/2 for v in floor.values()),doubles=sum(s['doubles'] for s in ss),card={k:dist([s[k] for s in ss],v) for k,v in C.SCALARS.items()},tree={k:dist([s[k] for s in ss],v) for k,v in [('tree_distance',0),('binary_fraction',.4),('root_depth',2),('internal_nodes',5),('largest_fanout',3)]},aligned_iso_length=dist([s['aligned_iso_length'] for s in ss]),mask_agreement=dist([s['mask_agreement'] for s in ss],49),exact_masks=sum(s['mask_exact'] for s in ss),passages=dist([s['passages'] for s in ss]),extras=dist([s['extras'] for s in ss]),max_offsets=dist([s['max_offsets'] for s in ss]),S2=dist([s['S2'] for s in ss]),E8=dist([s['E8'] for s in ss]),coset=dict(Counter(s['coset']['status'] for s in ss)))

def aggregate(ss,arms,primary=None,controls=True):
    ss=json.loads(json.dumps(ss,allow_nan=False));primary=primary or DESIGN['primary'];by={(s['trial'],s['id']):s for s in ss};trials=sorted({s['trial'] for s in ss})
    assert len(by)==len(ss)==len(trials)*len(arms)*2
    assert set(by)=={(t,a) for t in trials for arm in arms for a in [arm,arm+'_NULL']}
    cells={a:cell([by[t,a] for t in trials]) for arm in arms for a in [arm,arm+'_NULL']};out={}
    for arm in arms:
        if arm=='B0':continue
        spec=primary[arm];metric=spec['statistic'];direction=spec['direction'];eye=spec['eye']
        a=[by[t,arm][metric] for t in trials];b=[by[t,'B0'][metric] for t in trials];nu=[by[t,arm+'_NULL'][metric] for t in trials]
        ds=[direction*(x-y) for x,y in zip(a,b)];dn=[direction*(x-y) for x,y in zip(nu,b)];langs=[by[t,arm]['language'] for t in trials]
        test=sign(ds);null_test=sign(dn);effect=bootstrap(ds,langs);null_effect=bootstrap([x-y for x,y in zip(a,nu)],langs)
        sep=test['p']<ALPHA and effect['mean']>0
        null_reaches=null_test['p']<ALPHA and statistics.mean(dn)>0 and abs(statistics.mean(a)-statistics.mean(nu))<=.1*abs(statistics.mean(a)-statistics.mean(b))
        ad=dist(a,eye);bd=dist(b,eye)
        placement='UNAVAILABLE' if eye is None else 'INSIDE_BOTH' if ad['inside'] and bd['inside'] else 'INSIDE_MECHANISM_ONLY' if ad['inside'] else 'INSIDE_B0_ONLY' if bd['inside'] else 'OUTSIDE_BOTH'
        flags=dict(failed_control=not controls or cells[arm]['doubles']>0,null_reaches=null_reaches,floor_loss=cells[arm]['floor_loss'],indistinguishable=not sep,candidate=sep and ad['inside'] is True and bd['inside'] is False)
        verdict=next((v for v,k in [('FAILED_CONTROL','failed_control'),('NULL_REACHES','null_reaches'),('FLOOR_LOSS','floor_loss'),('INDISTINGUISHABLE','indistinguishable'),('CANDIDATE','candidate')] if flags[k]),'EYE_CONSISTENT_BOTH')
        out[arm]=dict(verdict=verdict,primary=spec,paired=test,mean_difference_bootstrap95=effect,own_null_paired=null_test,own_null_difference_bootstrap95=null_effect,arm=ad,B0=bd,placement=placement,flags=flags)
    return dict(cells=cells,mechanisms=out,alpha=ALPHA,controls=controls,scope='Conditional synthetic laws; whole groups are units. Reference binomial intervals assume exchangeability; fixed book quotas are heterogeneous.')

def report_text(z,title):
    out=['# '+title,'','No readable unknown plaintext was sought.','', '|Arm|Verdict|Primary mean difference [bootstrap95]|One-sided p|Eye placement|','|---|---|---|---:|---|']
    for a,v in z['mechanisms'].items():
        b=v['mean_difference_bootstrap95'];out.append(f"|{a}|{v['verdict']}|{b['mean']:.6g} {b['ci95']}|{v['paired']['p']:.6g}|{v['placement']}|")
    out+=['','|Arm|Six floor hits|Joint|v3 card coverage|S2 median|','|---|---|---:|---:|---:|']
    for a,c in z['cells'].items():out.append(f"|{a}|{'/'.join(map(str,c['six_hits'].values()))}|{c['joint']}/{c['n']}|{sum(v['inside'] for v in c['card'].values())}/6|{c['S2']['median']}|")
    return '\n'.join(out)+'\n'

def export(d,z,name):
    dump(d/(name+'.json'),z);(d/(name+'.md')).write_text(report_text(z,name))
    loaded=json.loads((d/(name+'.json')).read_text());assert loaded==clean(z) and report_text(loaded,name)==(d/(name+'.md')).read_text()

def fixture_rows(pairs):
    # Each role references a fully realized physical original and its actual null.
    ss=[]
    for i,(base,arm,nu) in enumerate(pairs):
        for name,s in [('B0',base),('B0_NULL',base),('TEST',arm),('TEST_NULL',nu)]:
            q=copy.deepcopy(s);q.update(trial=i,id=name,language='en' if i%2==0 else 'fi',control=name.endswith('_NULL'));ss.append(q)
    return ss

def rehearse(qs,ss,trials,audit):
    clock('stage1 branch rehearsal before');by={(s['trial'],s['id']):s for s in ss};full=[s for s in ss if not s['control'] and s['joint']];base=[s for s in ss if s['id']=='B0']
    selected=None
    for a in full:
        nu=by[a['trial'],a['id']+'_NULL']
        for b in base:
            if nu['S2']<=b['S2']<a['S2'] and abs(a['S2']-nu['S2'])>.1*(a['S2']-b['S2']):selected=(b,a,nu);break
        if selected:break
    assert selected,'No realizable S2 capability triple'
    b,a,nu=selected;spec={'TEST':dict(statistic='S2',direction=1,eye=a['S2'])};cases={};sources={}
    def run(label,pairs,expected,target=None,controls=True):
        sp=copy.deepcopy(spec)
        if target is not None:sp['TEST']['eye']=target
        sr=fixture_rows(pairs);result=aggregate(sr,['B0','TEST'],sp,controls)
        assert result['mechanisms']['TEST']['verdict']==expected,(label,result['mechanisms']['TEST'])
        d=G/'branch_fixtures';d.mkdir(exist_ok=True);dump(d/(label+'_rows.json'),sr);export(d,result,label)
        assert aggregate(json.loads((d/(label+'_rows.json')).read_text()),['B0','TEST'],sp,controls)==result
        cases[label]=dict(verdict=expected,pins=[pin(d/(label+'_rows.json')),pin(d/(label+'.json')),pin(d/(label+'.md'))])
    run('candidate',[selected]*32,'CANDIDATE')
    run('failed_control',[selected]*32,'FAILED_CONTROL',controls=False)
    run('indistinguishable',[(a,a,nu)]*32,'INDISTINGUISHABLE')
    # Two realizable baseline packets place the synthetic reference inside both.
    run('both',[selected]*30+[(b,b,by[b['trial'],'B0_NULL'])]*2,'EYE_CONSISTENT_BOTH',target=b['S2'])
    loss=None
    for bad in [s for s in ss if not s['control'] and any(not v for v in s['hits'].values())]:
        nn=by[bad['trial'],bad['id']+'_NULL']
        for bb in base:
            if nn['S2']<=bb['S2']<bad['S2'] and abs(bad['S2']-nn['S2'])>.1*(bad['S2']-bb['S2']):loss=(bb,bad,nn);break
        if loss:break
    assert loss,'No realizable floor-loss triple';run('floor_loss',[loss]*32,'FLOOR_LOSS',target=loss[1]['S2'])
    # A protected opening-tree signature is an exact null invariant.
    rr=next(s for s in ss if s['id']=='RI3' and s['tree_distance']>0);nn=by[rr['trial'],'RI3_NULL'];bb=base[0]
    sr=fixture_rows([(bb,rr,nn)]*32);sp={'TEST':dict(statistic='tree_distance',direction=1,eye=rr['tree_distance'])};z=aggregate(sr,['B0','TEST'],sp)
    assert z['mechanisms']['TEST']['verdict']=='NULL_REACHES';d=G/'branch_fixtures';dump(d/'null_reaches_rows.json',sr);export(d,z,'null_reaches');cases['null_reaches']=dict(verdict='NULL_REACHES',pins=[pin(d/'null_reaches_rows.json'),pin(d/'null_reaches.json'),pin(d/'null_reaches.md')])
    # The control flag above represents this independently exercised replay failure.
    q=next(q for q in qs if not q['control']);bad=copy.deepcopy(q);bad['key']['deck'][0],bad['key']['deck'][1]=bad['key']['deck'][1],bad['key']['deck'][0]
    try:verify(bad)
    except (AssertionError,ValueError):pass
    else:raise AssertionError('wrong-key fixture not rejected')
    faults=[]
    for fault in ['missing','duplicate','altered_score','null_histogram','null_map']:
        qq=copy.deepcopy(qs[:2]);zz=copy.deepcopy(ss[:2]);tt=[trials[0]];aa=[ARMS[0]]
        if fault=='missing':qq.pop();zz.pop()
        elif fault=='duplicate':qq[-1]=copy.deepcopy(qq[0]);zz[-1]=copy.deepcopy(zz[0])
        elif fault=='altered_score':zz[0]['S2']+=1
        elif fault=='null_histogram':qq[1]['S'][0][-1]=(qq[1]['S'][0][-1]+1)%83
        elif fault=='null_map':qq[1]['null_receipt']['P']=[0]*83
        try:validate(qq,zz,tt,aa)
        except (AssertionError,ValueError):faults.append(fault)
        else:raise AssertionError(fault)
    sources=dict(candidate=[{k:s[k] for k in ['trial','id','S2','joint']} for s in selected],floor_loss=[{k:s[k] for k in ['trial','id','S2','joint']} for s in loss])
    receipt=dict(status='PASS',physical=audit,branches=cases,source_rows=sources,rejected_faults=faults+['wrong_key'],scope='Correlated repeated realizable encoded packets and actual paired nulls; synthetic S2 reference targets only. No invented scalar carrier rows or population-power credit. B0_NULL is a duplicate legal baseline carrier in branch-only instruments, never a scientific null claim.')
    dump(D/'REHEARSAL.json',receipt);clock('stage1 branch rehearsal checkpoint');return receipt

def freeze():
    names=['DESIGN.json','CATALOG.json','INPUT_CLOSURE.json','worker.cjs','study.py','physical.py','physical_base.py','source.cjs','tc109.cjs','core.cjs','encoders.cjs','block_null.cjs','counters.py','REHEARSAL.json']
    dump(D/'FREEZE.json',dict(before_pilot=True,pins=[pin(D/n) for n in names]+json.loads((D/'INPUT_CLOSURE.json').read_text())['files']))
    clock('stage1 frozen checkpoint')
def checkfreeze():
    for q in json.loads((D/'FREEZE.json').read_text())['pins']:assert pin(ROOT/q['path'])==q,q['path']
def pilot():
    checkfreeze();clock('stage2 power pilot before');tic=time.monotonic();qs,ss,trials,audit=stage('pilot',461010000,8,ARMS)
    by={(s['trial'],s['id']):s for s in ss};power={}
    for arm,spec in DESIGN['primary'].items():
        ds=[spec['direction']*(by[t,arm][spec['statistic']]-by[t,'B0'][spec['statistic']]) for t in trials]
        power[arm]=bootstrap(ds,[by[t,arm]['language'] for t in trials],size=32);power[arm]['paired_eight']=sign(ds);power[arm]['differences']=ds;power[arm]['advance']=power[arm]['projected_detection']>=.8 and power[arm]['mean']>0
    seconds=time.monotonic()-tic;selected=[a for a in DESIGN['primary'] if power[a]['advance']]
    forecast=2*seconds*4*(len(selected)+1)/4+900
    result=dict(power=power,selected=selected,pilot_seconds=seconds,forecast_seconds=forecast,remaining_seconds=CAP-clock('stage2 power pilot checkpoint'),audit=audit,aggregate=aggregate(ss,ARMS))
    assert forecast<result['remaining_seconds'] or not selected
    dump(D/'PILOT.json',result);export(G/'pilot',result['aggregate'],'pilot_summary');return result
def main(selected):
    checkfreeze();arms=['B0']+selected;clock('stage3 main before');q,s,t,a=stage('main',461100000,32,arms)
    result=aggregate(s,arms);export(D,result,'MAIN');dump(D/'MAIN_AUDIT.json',a);clock('stage3 main checkpoint');return result

if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='rehearse':
        clock('stage1 engines and controls before');q,s,t,a=stage('rehearsal',461000000,16,ARMS);rehearse(q,s,t,a);freeze()
    elif mode=='pilot':pilot()
    elif mode=='main':main(json.loads((D/'PILOT.json').read_text())['selected'])
    else:raise ValueError(mode)
