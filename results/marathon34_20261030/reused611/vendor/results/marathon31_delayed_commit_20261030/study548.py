"""Frozen whole-card counters, fixture/report finalizer, pilot, and main."""
from common548 import *
import collections,copy,csv,itertools,math,statistics,subprocess,sys
import counters as C
from second548 import verify
FLOORS=C.FLOORS
def rows(p):return [json.loads(s) for s in pathlib.Path(p).read_text().splitlines() if s.strip()]
def median(xs):
    v=[x for x in xs if x is not None]
    return statistics.median(v) if v else None
def band(z):return z['S2'] is not None and 45<=z['S2']<=95
def onset(z):return z['occupancy_1_4']<=6/144 and z['occupancy_5_8']>=8/144
def corner(z):return z['joint'] and band(z) and onset(z)
def verdict(o,n,k):
    if o['doubles']:return 'DOUBLES_KILL'
    if o['joint_count']==0 and k['joint_count']>=o['n']/4:return 'FLOOR_KILL'
    if o['joint_count']>=1 and n['joint_count']>=k['joint_count'] and (band(n) or onset(n)):return 'NULL_REACHES'
    if o['corner_count']>k['corner_count'] and o['corner_count']>n['corner_count'] and o['joint_count']>=k['joint_count']:return 'CANDIDATE'
    if o['joint_count']>=k['joint_count'] and band(o) and not onset(o):return 'PARTIAL'
    if all(o[name]>=t for name,t in FLOORS.items()) and band(o) and onset(o) and o['corner_count']==0:return 'PARTIAL'
    return 'NONE'
def returns_and_runs(S):
    first=[0]*64;risk=[0]*64;lens=[];total=0;pair01=[]
    for i,j in itertools.combinations(range(9),2):
        a,b=S[i],S[j];d=C.lcp(a,b);run=0;alive=True;ll=[]
        for lag in range(1,66):
            valid=lag<=64 and 0<d<min(len(a),len(b)) and d+lag<min(len(a),len(b))
            hit=valid and a[d+lag]==b[d+lag]
            if valid and alive:risk[lag-1]+=1
            if hit:
                if alive:first[lag-1]+=1;alive=False
                run+=1;total+=1
            elif run:ll.append(run);run=0
        lens+=ll
        if (i,j)==(0,1):pair01=ll
    mask=''.join('1' if a==b else '0' for a,b in zip(S[0],S[1]))
    return dict(first_counts=first,risk_counts=risk,Lmax=max(lens,default=0),N4=sum(n>=4 for n in lens),N8=sum(n>=8 for n in lens),run13=any(n>=13 for n in lens),RF_numerator=sum(n for n in lens if n>=2),RF_denominator=total,RF=sum(n for n in lens if n>=2)/total if total else None,E1W1_mask=mask,E1W1_mask_ones=mask.count('1'),E1W1_Lmax=max(pair01,default=0),E1W1_run13=any(n>=13 for n in pair01))
def score(q):
    S=q['S'];H=q['H'];assert tuple(map(len,S))==C.LENGTHS
    assert tuple(C.lcp(a,b) for a,b in itertools.combinations(S,2))==C.PREFIX
    assert all(type(v)is int and 0<=v<83 for s in S for v in s)
    z=C.scalar_count(S,H);z.update(C.structure_count(S,H));z.update(C.lag_count(S));z.update(returns_and_runs(S))
    independent=C.independent_returns(S);assert independent['lag_counts']==z['lag_counts'] and independent['opportunities']==z['opportunities']
    assert z['RF_denominator']==sum(z['lag_counts']) and sum(z['opportunities'][:32])==1152
    for name,(a,b) in zip(('1_4','5_8','9_16','17_32','33_64'),C.EDGES):z['occupancy_'+name]=sum(z['lag_counts'][a:b])/sum(z['opportunities'][a:b])
    z['group_corner']=corner(z)
    z.update({k:q[k] for k in ('id','trial','stage','language','book','control')});return z
def null_verify(q,p):
    P=q['null_receipt']['P'];assert sorted(P)==list(range(83))
    for i,(s,t) in enumerate(zip(q['S'],p['S'])):
        opening=max(C.lcp(t,v) for j,v in enumerate(p['S']) if j!=i)
        assert collections.Counter(s)==collections.Counter(t) and s[:opening+1]==t[:opening+1]
        assert all(x!=y for x,y in zip(s,s[1:]))
    for h in p['H']:
        for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][start:start+h['length']]==[P[x] for x in p['S'][i][start:start+h['length']]]
def validate(r):
    assert r['S2']==sum(r['lag_counts'][:32])
    assert r['E8']==(sum(r['lag_counts'][:8])/r['S2'] if r['S2'] else None)
    assert r['joint']==all(r['hits'].values()) and r['group_corner']==corner(r)
    for name,t in FLOORS.items():assert r['hits'][name]==(r[name]>=t and not(name=='closures' and r['closure_status']=='UNKNOWN') and not(name=='triangle_agreements' and r['triangle_failures']))
    for name,(a,b) in zip(('1_4','5_8','9_16','17_32','33_64'),C.EDGES):assert r['occupancy_'+name]==sum(r['lag_counts'][a:b])/sum(r['opportunities'][a:b])
def aggregate(rs,n):
    groups=collections.defaultdict(list)
    for r in rs:validate(r);groups[r['id']].append(r)
    out={}
    for id,vs in groups.items():
        assert len(vs)==n and len({x['trial'] for x in vs})==n
        assert collections.Counter(v['language'] for v in vs)==dict(en=n//2,fi=n//2)
        j=sum(v['joint'] for v in vs);c=sum(v['group_corner'] for v in vs)
        z=dict(n=n,joint_count=j,joint_rate=j/n,corner_count=c,corner_rate=c/n,doubles=sum(v['doubles'] for v in vs),floor_hits={k:sum(v['hits'][k] for v in vs) for k in FLOORS},undefined_E8=sum(v['E8'] is None for v in vs),run13_count=sum(v['run13'] for v in vs),run13_rate=sum(v['run13'] for v in vs)/n,E1W1_run13_count=sum(v['E1W1_run13'] for v in vs),E1W1_distinct_masks=len({v['E1W1_mask'] for v in vs}),closure_UNKNOWN=sum(v['closure_status']=='UNKNOWN' for v in vs))
        for name in (*FLOORS,'flatness','b','bc','T_b','T_bc','EW_b','C6','S2','E8','median_onset','Lmax','N4','N8','RF','E1W1_Lmax','E1W1_mask_ones',*[f'occupancy_{s}' for s in ('1_4','5_8','9_16','17_32','33_64')]):z[name]=median([v[name] for v in vs])
        z['pooled_lag_counts']=[sum(v['lag_counts'][i] for v in vs) for i in range(64)];z['pooled_first_counts']=[sum(v['first_counts'][i] for v in vs) for i in range(64)];z['pooled_risk_counts']=[sum(v['risk_counts'][i] for v in vs) for i in range(64)]
        f=z['pooled_first_counts'];r=z['pooled_risk_counts'];early=sum(f[:4])/sum(r[:4]) if sum(r[:4]) else None;late=sum(f[4:8])/sum(r[4:8]) if sum(r[4:8]) else None
        z['first_event_early_hazard']=early;z['first_event_late_hazard']=late;z['first_event_H']=late/early if early else None
        z['first_event_hazards']=[a/b if b else None for a,b in zip(f,r)]
        z['E1W1_mask_equal_counts']=[sum(v['E1W1_mask'][i]=='1' for v in vs) for i in range(98)]
        z['languages']={lang:dict(n=n//2,joints=sum(v['joint'] for v in vs if v['language']==lang),corners=sum(v['group_corner'] for v in vs if v['language']==lang)) for lang in ('en','fi')}
        out[id]=z
    for id in list(groups):
        if not id.endswith('_NULL'):out[id]['verdict']=verdict(out[id],out[id+'_NULL'],out['K0'])
    return out
def fmt(v):return 'undefined' if v is None else f'{v:.6f}' if isinstance(v,float) else str(v)
def table(z):
    lines=['|Arm|Six floor hits P/X/O/C/NC/T|Joints|Corners|S2|E8|Occ1–4 /5–8|Verdict|','|---|---|---:|---:|---:|---:|---|---|']
    for name,v in sorted(z.items()):lines.append(f"|{name}|{'/'.join(str(v['floor_hits'][k]) for k in FLOORS)}|{v['joint_count']}/{v['n']}|{v['corner_count']}/{v['n']}|{fmt(v['S2'])}|{fmt(v['E8'])}|{fmt(v['occupancy_1_4'])} / {fmt(v['occupancy_5_8'])}|{v.get('verdict','control')}|")
    return '\n'.join(lines)+'\n'
def prose(z):
    return '\n'.join(f"{name}: {v.get('verdict','control')}; joints {v['joint_count']}/{v['n']}, corners {v['corner_count']}/{v['n']}, S2 {fmt(v['S2'])}, E8 {fmt(v['E8'])}, occupancy {fmt(v['occupancy_1_4'])}/{fmt(v['occupancy_5_8'])}." for name,v in sorted(z.items()))+'\n'
def export(prefix,z):
    save(str(prefix)+'.json',z);p=D/(str(prefix)+'.json');reload=json.loads(p.read_text());assert reload==z
    (D/(str(prefix)+'.md')).write_text(table(z)+'\n'+prose(z));assert (D/(str(prefix)+'.md')).read_text()==table(reload)+'\n'+prose(reload)
def balanced(base,n):
    z=[[],[]]
    while min(map(len,z))<n//2:
        j=0 if base%9<3 else 1
        if len(z[j])<n//2:z[j].append(base)
        base+=1
    return [t for pair in zip(*z) for t in pair]
def stage(name,base,n,arms):
    clock('stage_'+name+'_before');checkseal('PILOT_FREEZE.json' if name=='pilot' else 'MAIN_FREEZE.json')
    g=G/name;g.mkdir(exist_ok=False);jobs=[dict(id=a,trial=t,stage=name) for t in balanced(base,n) for a in ['K0']+arms];save('generated/'+name+'/jobs.json',jobs)
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker548.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(START.timestamp()+RESEARCH_CAP)],check=True,cwd=ROOT,env=env(),timeout=clock(name+'_generate'))
    qs=rows(g/'packets.jsonl');by={(q['trial'],q['id']):q for q in qs};scores=[];chars=0
    for i,q in enumerate(qs):
        if not q['control']:chars+=verify(q)
        else:null_verify(q,by[q['trial'],q['parent_id']])
        scores.append(score(q))
        if (i+1)%16==0:clock(f'{name}_scored_{i+1}')
    with (g/'scores.jsonl').open('w') as f:
        for r in scores:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
    z=aggregate(scores,n);export(name.upper()+'_SUMMARY',z)
    with (D/(name.upper()+'_FEATURES.csv')).open('w') as f:
        fields=['id','trial','language','book',*FLOORS,'joint','group_corner','doubles','S2','E8','occupancy_1_4','occupancy_5_8','occupancy_9_16','occupancy_17_32','occupancy_33_64','flatness','b','bc','Lmax','run13','E1W1_Lmax','E1W1_run13','E1W1_mask']
        w=csv.DictWriter(f,fields,extrasaction='ignore');w.writeheader();w.writerows(scores)
    save(name.upper()+'_CHECKPOINT.json',dict(status='COMPLETE',n=n,arms=arms,packet_rows=len(qs),independently_reencrypted_and_decoded_characters=chars,detectors='both implementations agree on every original/null',lag_counter='both independent implementations agree',nulls='all protected-block, histogram, prefix, and no-double constraints replayed',files=[pin(g/x) for x in ('jobs.json','packets.jsonl','packets.jsonl.IO.json','scores.jsonl')]))
    clock('stage_'+name+'_checkpoint');return scores,z
def gap(xs,ys):
    d=[x-y for x,y in zip(xs,ys)];mean=statistics.mean(d);nz=[x for x in d if x];obs=abs(sum(nz));p=sum(abs(sum(x*s for x,s in zip(nz,sgn)))>=obs-1e-10 for sgn in itertools.product((-1,1),repeat=len(nz)))/2**len(nz)
    se=statistics.stdev(d)/math.sqrt(len(d));need=max(6,math.ceil(4*statistics.variance(d)/(mean*mean))) if mean else None
    return dict(differences=d,mean_difference=mean,standard_error=se,exact_two_sided_sign_flip_p=p,needed_groups_2SE_observed_effect=need,planning_caveat='Observed-effect plug-in, not guaranteed power. At least6 nonzero pairs needed for two-sided exact p<=.05.')
def early_power(xs,ys):
    # Exact empirical bootstrap distribution: all8^8 ordered resamples,
    # compressed into the6435 count vectors with multinomial multiplicities.
    d=[x-y for x,y in zip(xs,ys)];n=len(d);assert n==8
    distribution=[];factorial=math.factorial(n)
    def visit(left,counts):
        if len(counts)==n-1:
            c=counts+[left];w=factorial//math.prod(math.factorial(z) for z in c)
            distribution.append((sum(v*z for v,z in zip(d,c))/n,w));return
        for c in range(left+1):visit(left-c,counts+[c])
    visit(n,[]);distribution.sort();assert sum(w for _,w in distribution)==n**n
    def quantile(p):
        threshold=math.ceil(p*n**n);total=0
        for value,w in distribution:
            total+=w
            if total>=threshold:return value
    lo=quantile(.025);hi=quantile(.975);width=hi-lo;mean=statistics.mean(d)
    return dict(differences=d,mean_difference=mean,interval95=[lo,hi],interval_width=width,pass_gate=abs(mean)>width,needed_groups_observed_width=max(6,math.ceil(n*(width/abs(mean))**2)) if mean else None,bootstrap_count_vectors=len(distribution),ordered_resamples=n**n,scope='Exact empirical whole-group bootstrap; conditional observed-effect planning, no universal power claim.')
def pilot():
    design=json.loads((D/'DESIGN.json').read_text());ss,z=stage('pilot',design['pilot_base'],8,design['arms']);by={(r['id'],r['trial']):r for r in ss};ts=balanced(design['pilot_base'],8)
    tests={name:gap([int(by['K0',t][field]) for t in ts],[int(by['K0_NULL',t][field]) for t in ts]) for name,field in (('joint_floor','joint'),('noncommuting','noncommuting'))}
    baseline_powered=any(x['exact_two_sided_sign_flip_p']<=.05 for x in tests.values());surv=[];kills={}
    for arm in design['arms']:
        v=z[arm];kill='DOUBLES_KILL' if v['doubles'] else 'FLOOR_KILL' if v['joint_count']==0 and z['K0']['joint_count']>=2 else None
        if kill:kills[arm]=kill
        else:surv.append(arm)
    early={arm:early_power([by[arm,t]['occupancy_1_4'] for t in ts],[by['K0',t]['occupancy_1_4'] for t in ts]) for arm in design['arms']}
    powered=baseline_powered and all(early[a]['pass_gate'] for a in surv)
    gate=dict(status='PASS' if powered else 'UNPOWERED',baseline_powered=baseline_powered,tests=tests,early_contrasts=early,K0_joint_count=z['K0']['joint_count'],surviving_arms=surv if powered else [],eligible_before_power=surv,pilot_kills=kills,rule=design['power'],n=8)
    save('PILOT_GATE.json',gate)
    if powered:seal('MAIN_FREEZE.json')
    clock('stage3_pilot_gate_checkpoint');print(json.dumps(gate,indent=2))
def main():
    gate=json.loads((D/'PILOT_GATE.json').read_text());assert gate['status']=='PASS'
    design=json.loads((D/'DESIGN.json').read_text());arms=gate['surviving_arms']
    if arms:stage('main',design['main_base'],32,arms)
    else:save('MAIN_CHECKPOINT.json',dict(status='NOT_RUN',reason='Every arm hit the mandatory pilot kill gate; no unplanned replacement.',pilot_kills=gate['pilot_kills']))
if __name__=='__main__':{'pilot':pilot,'main':main}[sys.argv[1]]()
