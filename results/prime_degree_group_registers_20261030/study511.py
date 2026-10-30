"""Frozen511 finalizer, serialized branch fixtures, paired power pilot and main."""
from common511 import *
import collections, copy, itertools, math, statistics, subprocess, sys
import counters as C
from physical import verify as old_verify
from scipy.stats import beta as beta_dist
def rows(p):return [json.loads(s) for s in pathlib.Path(p).read_text().splitlines() if s.strip()]
def median(v):return None if any(x is None for x in v) else statistics.median(v)
def band(z):return z['S2'] is not None and 45<=z['S2']<=95
def onset(z):return z['E8'] is not None and z['E8']<=.227 or z['occupancy_5_8']>z['occupancy_1_4']
def verdict(o,n,base):
    if o['doubles']:return 'SOLVER_INVALID'
    floor=o['joint_rate']>=base
    nr=n['joint_rate']>=base and (band(n) or onset(n)) and o['joint_count']>=1
    # Order is the user's511 order. Unlike475's amendment, a PARTIAL precedes
    # NULL_REACHES here. No post-result priority amendment is permitted.
    if floor and band(o) and onset(o) and not nr:return 'CANDIDATE'
    if floor and bool(band(o))!=bool(onset(o)):return 'PARTIAL'
    if nr:return 'NULL_REACHES'
    return 'NONE'
def runs(S):
    lens=[];ret=0
    for a,b in itertools.combinations(S,2):
        d=C.lcp(a,b);length=0
        for lag in range(1,66):
            hit=lag<=64 and 0<d<min(len(a),len(b)) and d+lag<min(len(a),len(b)) and a[d+lag]==b[d+lag]
            if hit:length+=1;ret+=1
            elif length:lens.append(length);length=0
    return dict(Lmax=max(lens,default=0),N4=sum(n>=4 for n in lens),N8=sum(n>=8 for n in lens),RF_numerator=sum(n for n in lens if n>=2),RF_denominator=ret,RF=sum(n for n in lens if n>=2)/ret if ret else None)
def score(q):
    S=q['S'];H=q['H'];assert tuple(map(len,S))==C.LENGTHS
    assert tuple(C.lcp(a,b) for a,b in itertools.combinations(S,2))==C.PREFIX
    z=C.scalar_count(S,H);z.update(C.structure_count(S,H));z.update(C.lag_count(S));z.update(runs(S))
    independent=C.independent_returns(S);assert independent['lag_counts']==z['lag_counts'] and independent['opportunities']==z['opportunities']
    assert z['RF_denominator']==sum(z['lag_counts']) and sum(z['opportunities'][:32])==1152
    z['occupancy_1_4']=sum(z['lag_counts'][:4])/sum(z['opportunities'][:4]);z['occupancy_5_8']=sum(z['lag_counts'][4:8])/sum(z['opportunities'][4:8])
    z.update({k:q[k] for k in ('id','trial','stage','language','book','control')});return z
def verify(q):
    if q['id']=='K0':return old_verify(q)
    k=q['key'];actions=[[(k['alpha']*i+b)%83 for i in range(83)] for b in k['beta']];count=0
    for pt,seq in zip(q['pt'],q['S']):
        deck=[k['D'][(k['initial'][0]*i+k['initial'][1])%83] for i in range(83)];decoded=[];out=[]
        for a,c in zip(pt,seq):
            bank=[deck[x] for x in k['read']];decoded.append(bank.index(c));out.append(bank[a]);deck=[deck[x] for x in actions[a]];count+=1
        assert decoded==pt and out==seq and all(a!=b for a,b in zip(seq,seq[1:]))
    return count
def null_verify(q,p):
    P=q['null_receipt']['P'];assert sorted(P)==list(range(83))
    for i,(s,t) in enumerate(zip(q['S'],p['S'])):
        opening=max(C.lcp(t,v) for j,v in enumerate(p['S']) if j!=i)
        assert collections.Counter(s)==collections.Counter(t) and s[:opening+1]==t[:opening+1]
        assert all(x!=y for x,y in zip(s,s[1:]))
    for h in p['H']:
        for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][start:start+h['length']]==[P[x] for x in p['S'][i][start:start+h['length']]]
def aggregate(rs,n):
    groups=collections.defaultdict(list)
    for r in rs:
        assert r['joint']==all(r['hits'].values()) and r['S2']==sum(r['lag_counts'][:32]);groups[r['id']].append(r)
    out={}
    for id,vs in groups.items():
        assert len(vs)==n and len({v['trial'] for v in vs})==n
        j=sum(v['joint'] for v in vs)
        z=dict(n=n,joint_count=j,joint_rate=j/n,joint_binomial_reference95=[float(beta_dist.ppf(.025,j,n-j+1)) if j else 0.,float(beta_dist.ppf(.975,j+1,n-j)) if j<n else 1.],doubles=sum(v['doubles'] for v in vs),floor_hits={k:sum(v['hits'][k] for v in vs) for k in C.FLOORS})
        for k in ('S2','E8','occupancy_1_4','occupancy_5_8','noncommuting','Lmax','N4','N8','RF'):z[k]=median([v[k] for v in vs])
        z['lag_bins']=[median([v['counts'][i] for v in vs]) for i in range(5)]
        z['pooled_lag_counts']=[sum(v['lag_counts'][i] for v in vs) for i in range(64)];out[id]=z
    base=out['K0']['joint_rate']
    for id in [a for a in groups if not a.endswith('_NULL')]:out[id]['verdict']=verdict(out[id],out[id+'_NULL'],base)
    return out
def seal(name):
    files=[p for p in D.iterdir() if p.suffix in ('.py','.cjs','.cpp')]+[D/x for x in ('SCOPE.json','CELLS.json','BOOKS.json','PIPELINE_INPUT_CLOSURE.json','DESIGN511.json')]
    save(name,dict(files=[pin(p) for p in sorted(files)],dependencies=json.loads((D/'PIPELINE_INPUT_CLOSURE.json').read_text())['files']))
def checkseal(name):
    s=json.loads((D/name).read_text())
    for p in s['files']+s['dependencies']:assert pin(ROOT/p['path'])==p,p['path']
def balanced(base,n):
    qs=[[],[]]
    while min(map(len,qs))<n//2:
        j=0 if base%9<3 else 1
        if len(qs[j])<n//2:qs[j].append(base)
        base+=1
    return [q for pair in zip(*qs) for q in pair]
def fixture(name,s2=70,e8=.2,early=.02,late=.03,joint=16,doubles=0):return dict(id=name,S2=s2,E8=e8,occupancy_1_4=early,occupancy_5_8=late,joint_count=joint,joint_rate=joint/32,doubles=doubles)
def rehearse():
    clock('stage3_rehearsal_before');mc=json.loads((D/'MONTE_CARLO.json').read_text());assert mc['status']=='PASS'
    exact=json.loads((D/'EXACT_LAWS.json').read_text());arms=exact['selected'];assert 0<len(arms)<=2
    save('DESIGN511.json',dict(arms=['K0']+arms,source='unchanged475 TB3/A+BE3 public-book generator; EDIT_NAMESPACE511000000; fixed cell per alphabet, fresh initial group state and label permutation',selection=arms,pilot_n=16,main_n=32,pilot_base=511010000,main_base=511100000,positive_trial=511090000,pilot_gate='paired exact two-sided noncommuting-count sign-flip p<=.05 AND abs mean count gap>=2 whole-group SE AND abs mean S2 gap>=2 whole-group SE; one independent K0 positive must hit119 noncommutations; two-sided gaps are sensitivity tests, not candidate-direction evidence',verdict_order=['CANDIDATE','PARTIAL','NULL_REACHES','NONE'],null_reach='joint rate>=freshK0 and (S2 band OR onset); require >=1 original joint hit',onset='median E8<=.227 OR median occupancy5-8>median occupancy1-4',S2_band=[45,95],exact_menu_limitation=True))
    tests=[];base=.5
    for arm in arms:
        cases=[('CANDIDATE',fixture(arm),fixture(arm+'_NULL',joint=0)),('PARTIAL',fixture(arm,e8=.4,early=.04,late=.02),fixture(arm+'_NULL',joint=0)),('PARTIAL',fixture(arm,s2=100),fixture(arm+'_NULL',joint=0)),('NULL_REACHES',fixture(arm),fixture(arm+'_NULL')),('NONE',fixture(arm,s2=100,e8=.4,early=.04,late=.02),fixture(arm+'_NULL',joint=0)),('NONE',fixture(arm,s2=0,e8=None,early=0,late=0,joint=0),fixture(arm+'_NULL',joint=0)),('SOLVER_INVALID',fixture(arm,doubles=1),fixture(arm+'_NULL',joint=0)),('CANDIDATE',fixture(arm,e8=None,early=.01,late=.02),fixture(arm+'_NULL',joint=0)),('PARTIAL',fixture(arm,e8=.4,early=.04,late=.02),fixture(arm+'_NULL'))]
        for i,(want,o,n) in enumerate(cases):
            name=f'generated/fixture_{arm}_{i}.json';save(name,dict(original=o,null=n,base=base,want=want));z=json.loads((D/name).read_text());got=verdict(z['original'],z['null'],z['base']);assert got==want,(i,want,got);tests.append(dict(arm=arm,fixture=pin(D/name),want=want,got=got))
    guarantees=[]
    for group,k in (('C83',1),('D83',2),('F83_41',41),('AGL83',82)):
        size=83*k;commuting=83*(82+k*k)
        guarantees.append(dict(group=group,ordered_G_element_pairs=size*size,commuting=commuting,noncommuting=size*size-commuting,interpretation='abstract guaranteed full-label maps; not the detected-window counter nor its sampling distribution'))
    save('GUARANTEED_NONCOMMUTATION.json',guarantees)
    save('FINALIZER_REHEARSAL.json',dict(status='PASS',fixtures=tests,inherited475_finalizer_pins=[pin(ROOT/'results/marathon28_game_dev_ciphers_20261030'/x) for x in ('study.py','amended.py')],adaptation='511 thresholds and verdict order explicitly override475; no inherited result rows loaded'))
    seal('PILOT_FREEZE511.json');clock('stage3_rehearsal_checkpoint')
def stage(name,base,n,positive=False):
    clock('stage3_'+name+'_before');checkseal('PILOT_FREEZE511.json' if name=='pilot' else 'MAIN_FREEZE511.json')
    design=json.loads((D/'DESIGN511.json').read_text());g=GEN/name;g.mkdir(exist_ok=False);jobs=[dict(id=a,trial=t,stage=name) for t in balanced(base,n) for a in design['arms']]
    if positive:jobs.append(dict(id='K0',trial=design['positive_trial'],stage='positive',positive=True))
    save('generated/'+name+'/jobs.json',jobs)
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker511.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(START.timestamp()+CAP-300)],cwd=ROOT,check=True,env=env(),timeout=max(1,clock(name+'_generation')-300))
    qs=rows(g/'packets.jsonl');by={(q['trial'],q['id']):q for q in qs};ss=[];chars=0;pos=None
    for q in qs:
        if not q['control']:chars+=verify(q)
        else:null_verify(q,by[q['trial'],q['parent_id']])
        r=score(q)
        if q.get('positive'):pos=r
        else:ss.append(r)
    with (g/'scores.jsonl').open('w') as f:
        for r in ss:f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
    z=aggregate(ss,n);save(name.upper()+'_SUMMARY.json',z)
    save(name.upper()+'_SEAL511.json',dict(files=[pin(g/x) for x in ('jobs.json','packets.jsonl','scores.jsonl','packets.jsonl.IO.json')],originals=n*len(design['arms'])+bool(positive),nulls=n*len(design['arms']),physically_replayed_characters=chars,positive=pos))
    clock('stage3_'+name+'_checkpoint');return ss,z,pos
def gap(a,b):
    d=[x-y for x,y in zip(a,b)];mean=statistics.mean(d);se=statistics.stdev(d)/math.sqrt(len(d));v=[x for x in d if x]
    p=sum(abs(sum(x*s for x,s in zip(v,sign)))>=abs(sum(v))-1e-10 for sign in itertools.product((-1,1),repeat=len(v)))/2**len(v)
    need=math.ceil(4*statistics.variance(d)/(mean*mean)) if mean else None
    return dict(mean_difference=mean,standard_error=se,gap_at_least_2SE=abs(mean)>=2*se and bool(mean),exact_two_sided_sign_flip_p=p,needed_groups_for_2SE_at_observed_effect=need,cell=a,K0=b)
def pilot():
    ss,z,pos=stage('pilot',511010000,16,True);design=json.loads((D/'DESIGN511.json').read_text());by={(r['id'],r['trial']):r for r in ss};trials=balanced(511010000,16);tests=[]
    positive=pos['noncommuting']>=119
    for arm in design['arms'][1:]:
        nc=gap([by[arm,t]['noncommuting'] for t in trials],[by['K0',t]['noncommuting'] for t in trials]);s2=gap([by[arm,t]['S2'] for t in trials],[by['K0',t]['S2'] for t in trials])
        passed=positive and nc['gap_at_least_2SE'] and nc['exact_two_sided_sign_flip_p']<=.05 and s2['gap_at_least_2SE']
        tests.append(dict(arm=arm,status='PASS' if passed else 'PILOT_STOP',noncommutation=nc,S2=s2))
    passed=all(t['status']=='PASS' for t in tests)
    save('PILOT_GATE511.json',dict(status='PASS' if passed else 'PILOT_STOP',positive_noncommutations=pos['noncommuting'],positive_pass=positive,tests=tests,independence_unit='whole paired source/key group; windows are not resampled independently'))
    if passed:seal('MAIN_FREEZE511.json')
    clock('stage3_pilot_gate_checkpoint');print(json.dumps(json.loads((D/'PILOT_GATE511.json').read_text()),indent=2))
def main():
    assert json.loads((D/'PILOT_GATE511.json').read_text())['status']=='PASS'
    stage('main',511100000,32)
if __name__=='__main__':{'rehearse':rehearse,'pilot':pilot,'main':main}[sys.argv[1]]()
