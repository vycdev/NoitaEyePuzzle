"""Serial synthetic marathon, pre-freeze branch rehearsal, pilot gate and main."""
import os
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import collections,copy,datetime as dt,hashlib,itertools,json,math,statistics,subprocess,sys,time
from pathlib import Path
from scipy.stats import beta
import counters as C
from physical import codec,verify,survival
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated';DESIGN=json.loads((D/'DESIGN.json').read_text());ARMS=DESIGN['arms']
START=dt.datetime.fromisoformat('2026-10-30T04:01:26+00:00');CAP=14400
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def readrows(p):return [json.loads(s) for s in Path(p).read_text().splitlines() if s.strip()]
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds();q=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=CAP-used)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    if used>=CAP:raise TimeoutError(stage)
    return CAP-used
def env():
    e=os.environ.copy();e.update(NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='475000000');return e
def node(file,*args):
    subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/file),*map(str,args)],cwd=ROOT,env=env(),check=True,timeout=max(1,CAP-(dt.datetime.now(dt.timezone.utc)-START).total_seconds()-120))
def balanced(base,n):
    x=[[],[]]
    while min(map(len,x))<n//2:
        j=0 if base%9<3 else 1
        if len(x[j])<n//2:x[j].append(base)
        base+=1
    return [q for pair in zip(*x) for q in pair]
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
    assert all(type(v)is int and 0<=v<83 for s in S for v in s)
    assert tuple(C.lcp(a,b) for a,b in itertools.combinations(S,2))==C.PREFIX
    z=C.scalar_count(S,H);z.update(C.structure_count(S,H));z.update(C.lag_count(S));z.update(runs(S))
    independent=C.independent_returns(S);assert independent['lag_counts']==z['lag_counts'] and independent['opportunities']==z['opportunities']
    assert z['RF_denominator']==sum(z['lag_counts'])
    z.update({k:q[k] for k in ('id','trial','stage','language','book','control')});return z
def null_verify(q,p):
    P=q['null_receipt']['P'];assert sorted(P)==list(range(83))
    for i,(s,t) in enumerate(zip(q['S'],p['S'])):
        opening=max(C.lcp(t,v) for j,v in enumerate(p['S']) if j!=i)
        assert collections.Counter(s)==collections.Counter(t) and s[:opening+1]==t[:opening+1]
        assert all(x!=y for x,y in zip(s,s[1:]))
    for h in p['H']:
        for i,start in ((h['i'],h['start']),(h['j'],h['other_start'])):assert q['S'][i][start:start+h['length']]==[P[x] for x in p['S'][i][start:start+h['length']]]
def interval(k,n):return [float(beta.ppf(.025,k,n-k+1)) if k else 0.,float(beta.ppf(.975,k+1,n-k)) if k<n else 1.]
def med(values):return None if any(v is None for v in values) else statistics.median(values)
def aggregate(rows,n):
    by=collections.defaultdict(list)
    for r in rows:
        for k,v in C.FLOORS.items():assert r['hits'][k]==(r[k]>=v and not(k=='closures' and r['closure_status']=='UNKNOWN') and not(k=='triangle_agreements' and r['triangle_failures']))
        assert r['joint']==all(r['hits'].values())
        assert r['S2']==sum(r['lag_counts'][:32])
        assert r['E8']==(sum(r['lag_counts'][:8])/r['S2'] if r['S2'] else None)
        by[r['id']].append(r)
    out={}
    for id,rs in sorted(by.items()):
        assert len(rs)==n and len({r['trial'] for r in rs})==n
        assert collections.Counter(r['language'] for r in rs)=={'en':n//2,'fi':n//2}
        j=sum(r['joint'] for r in rs);o=dict(n=n,joint_count=j,joint_rate=j/n,joint_cp95=interval(j,n),floor_hits={k:sum(r['hits'][k] for r in rs) for k in C.FLOORS},doubles=sum(r['doubles'] for r in rs),doubles_opportunities=n*(1027-9),undefined_E8=sum(r['E8'] is None for r in rs))
        for k in ('flatness','b','bc','T_b','T_bc','EW_b','C6','S2','E8','passages','extras','max_offsets','closures','noncommuting','triangle_agreements','Lmax','N4','N8','RF','RF_numerator','RF_denominator'):o[k]=med([r[k] for r in rs])
        o['doubles_rate']=o['doubles']/o['doubles_opportunities'];o['lag_profile']=[statistics.median(r['counts'][i] for r in rs) for i in range(5)]
        o['pooled_lag_counts']=[sum(r['lag_counts'][i] for r in rs) for i in range(64)];out[id]=o
    baseline=out['K0']['joint_rate']
    def partial(z):return z['joint_rate']>=baseline and ((z['S2'] is not None and 45<=z['S2']<=95) or (z['E8'] is not None and z['E8']<=.30))
    def full(z):return z['joint_rate']>=baseline and z['S2'] is not None and 45<=z['S2']<=95 and z['E8'] is not None and z['E8']<=.30
    for arm in ARMS:
        if arm not in out:continue
        z=out[arm];null=out[arm+'_NULL'];z['partial_criteria']=partial(z);z['full_criteria']=full(z);z['null_full_criteria']=full(null)
        z['verdict']='DOUBLES_KILL' if z['doubles'] else 'NULL_REACHES' if full(null) and z['joint_count']>=1 else 'NONE' if not partial(z) else 'CANDIDATE' if full(z) else 'PARTIAL'
    return out
def table(z):
    lines=['|Arm|E8|S2|Joint / n [binomial reference95]|Six hits|Verdict|','|---|---:|---:|---|---|---|']
    for a,x in sorted(z.items()):
        e='undefined' if x['E8'] is None else f"{x['E8']:.6f}"
        lines.append(f"|{a}|{e}|{x['S2']}|{x['joint_count']}/{x['n']} [{x['joint_cp95'][0]:.6f}, {x['joint_cp95'][1]:.6f}]|{'/'.join(str(x['floor_hits'][k]) for k in C.FLOORS)}|{x.get('verdict','control')}|")
    return '\n'.join(lines)+'\n'
def export(path,z):
    dump(path.with_suffix('.json'),z);path.with_suffix('.md').write_text(table(z))
    # Serialized report must preserve every scalar and actual branch.
    assert table(json.loads(path.with_suffix('.json').read_text()))==path.with_suffix('.md').read_text()
def seal(name):
    files=[p for p in D.iterdir() if p.suffix in ('.py','.cjs')]+[D/x for x in ('DESIGN.json','CATALOG.json','INPUT_CLOSURE.json')]
    dump(D/name,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(files)],dependency_files=json.loads((D/'INPUT_CLOSURE.json').read_text())['files']))
def checkseal(name):
    s=json.loads((D/name).read_text())
    for q in s['files']+s['dependency_files']:assert pin(ROOT/q['path'])==q,q['path']
def rehearse():
    clock('stage2_controls_before');g=G/'controls';g.mkdir(exist_ok=False)
    node('controls.cjs',g/'toys.json');qs=json.loads((g/'toys.json').read_text());summary=[]
    for q in qs:
        k=q['k'];assert codec(k,q['roundtrip'])==q['cipher'] and codec(k,q['cipher'],True)==q['roundtrip']
        a=codec(k,q['p']+q['w'])[len(q['p']):];b=codec(k,q['q']+q['w'])[len(q['q']):]
        assert a==q['c'] and b==q['d'] and survival(a,b)==q['predicted_survival']
        assert q['global_symmetry']==[(x+17)%83 for x in q['cipher']]
        summary.append({k:q[k] for k in ('id','plant','predicted_survival')})
    # Synthetic count rows, deliberately algebraic rather than physical power evidence.
    def fixture(arm,joint,s2=70,early=14,doubles=0):
        rs=[]
        for i in range(32):
            vals={k:v if i<joint else 0 for k,v in C.FLOORS.items()};lc=[0]*64;lc[0]=early;lc[8]=s2-early
            hits={k:vals[k]>=v for k,v in C.FLOORS.items()}
            rs.append(dict(id=arm,trial=i,language='en' if i%2==0 else 'fi',**vals,hits=hits,joint=all(hits.values()),closure_status='AT_LEAST' if i<joint else 'EXACT',triangle_failures=0,doubles=doubles,lag_counts=lc,S2=s2,E8=early/s2 if s2 else None,flatness=100,b=110,bc=90,T_b=6806,T_bc=6806,EW_b=.1,C6=30,Lmax=3,N4=0,N8=0,RF=0,RF_numerator=0,RF_denominator=s2,counts=[early,0,s2-early,0,0]))
        return rs
    cases=[('DOUBLES_KILL',24,70,14,1,24,70,14),('NULL_REACHES',1,70,28,0,24,70,14),('NONE',0,70,14,0,24,70,14),('PARTIAL',24,70,28,0,0,70,14),('CANDIDATE',24,70,14,0,0,70,14),('PARTIAL',24,100,20,0,0,70,14),('NONE',24,100,40,0,0,70,14),('NONE',0,0,0,0,0,0,0),('CANDIDATE',16,45,9,0,0,70,14)]
    tests=[]
    for j,(want,h,s,e,d,nh,ns,ne) in enumerate(cases):
        rows=fixture('K0',16,100,40)+fixture('K0_NULL',0,100,40)+fixture('SUM83',h,s,e,d)+fixture('SUM83_NULL',nh,ns,ne)
        p=g/f'branch{j}.json';dump(p,rows);r=json.loads(p.read_text());z=aggregate(r,32);assert z['SUM83']['verdict']==want,(j,want,z)
        export(g/f'branch{j}_result',z);tests.append(dict(fixture=j,want=want,got=z['SUM83']['verdict']))
    dump(D/'CONTROLS.json',dict(toy_plants=summary,independent_python_roundtrips=15,branch_fixtures=tests,definition='theorem paired-map recursion versus independent pairwise equality-kernel oracle; SUM/AFF also require full160 survival; numerical branch rows are not physical population evidence'))
    clock('stage2_controls_checkpoint');seal('PILOT_FREEZE.json')
def stage(name,base,n,kill=False):
    clock(name+'_before');checkseal('PILOT_FREEZE.json' if name=='pilot' else 'MAIN_FREEZE.json');g=G/name;g.mkdir(exist_ok=False)
    trials=balanced(base,n);jobs=[dict(id=a,trial=t,stage=name,kill=kill) for t in trials for a in ARMS];dump(g/'jobs.json',jobs)
    begin=time.monotonic();node('worker.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-300)
    qs=readrows(g/'packets.jsonl');expected={(t,a) for t in trials for arm in ARMS for a in (arm,arm+'_NULL')}
    if kill:expected|={(t,'K0_KILL') for t in trials}
    by={(q['trial'],q['id']):q for q in qs};assert len(qs)==len(expected) and set(by)==expected
    ss=[];chars=0
    with (g/'scores.jsonl').open('w') as f:
        for q in qs:
            if not q['control']:chars+=verify(q)
            elif q['id'].endswith('_NULL'):null_verify(q,by[q['trial'],q['parent_id']])
            z=score(q);ss.append(z);f.write(json.dumps(z,sort_keys=True,allow_nan=False)+'\n')
    dump(D/(name.upper()+'_SEAL.json'),dict(files=[pin(g/x) for x in ('jobs.json','packets.jsonl','scores.jsonl')],trials=trials,characters_physically_replayed=chars,originals=n*len(ARMS),nulls=n*len(ARMS),elapsed_seconds=time.monotonic()-begin))
    z=aggregate(ss,n);export(D/name.upper(),z);clock(name+'_checkpoint');return qs,ss,z,time.monotonic()-begin
def exact_test(a,b):
    d=[x-y for x,y in zip(a,b)];observed=abs(sum(d));nonzero=[x for x in d if x];n=len(nonzero)
    count=sum(abs(sum(v*s for v,s in zip(nonzero,signs)))>=observed-1e-12 for signs in itertools.product((-1,1),repeat=n))
    return dict(p=count/2**n,mean_difference=sum(d)/len(d),nonzero=n,original=a,control=b)
def family(rows,other):
    by={(r['id'],r['trial']):r for r in rows};trials=sorted(t for a,t in by if a=='K0');out={}
    for key in ('passages','extras','triangle_agreements'):out[key]=exact_test([by['K0',t][key] for t in trials],[by[other,t][key] for t in trials])
    ordered=sorted(out,key=lambda k:out[k]['p']);alive=True
    for i,k in enumerate(ordered):
        alive=alive and out[k]['p']<=.05/(3-i);out[k]['holm_reject']=alive
    return dict(metrics=out,detected=any(z['holm_reject'] for z in out.values()))
def pilot():
    q,s,z,elapsed=stage('pilot',475010000,8,True);a=family(s,'K0_NULL');b=family(s,'K0_KILL');passed=a['detected'] and b['detected']
    remaining=clock('stage3_gate_before');forecast=elapsed*4*2
    result=dict(status='PASS' if passed and forecast+900<remaining else 'PILOT_STOP',separation=a,planted_kill=b,one_worker_pilot_seconds=elapsed,doubled_main_forecast_seconds=forecast,remaining_seconds=remaining,runtime_ok=forecast+900<remaining,excluded_groups=8,calibration424=dict(joint='30/64',E8=.4187878787878788,S2=79.5),window422_K0_n8_median95=[.338647,.539044],window_note='393 empirical n8 E8 window, not an outcome gate; ec83b5fb historical table version as directed')
    dump(D/'PILOT_GATE.json',result);clock('stage3_pilot_checkpoint')
    if result['status']=='PASS':seal('MAIN_FREEZE.json')
    print(json.dumps(result),flush=True)
def main():
    assert json.loads((D/'PILOT_GATE.json').read_text())['status']=='PASS'
    stage('main',475100000,32);clock('stage4_main_checkpoint')
def replay():
    name='main' if (D/'MAIN.json').exists() else 'pilot';clock('audit_before');checkseal('MAIN_FREEZE.json' if name=='main' else 'PILOT_FREEZE.json');g=G/name;dst=g/'replayed_packets.jsonl'
    node('worker.cjs',g/'jobs.json',dst,START.timestamp()+CAP-180)
    assert dst.read_bytes()==(g/'packets.jsonl').read_bytes()
    old=readrows(g/'scores.jsonl');new=[score(q) for q in readrows(dst)];assert old==new
    z=aggregate(new,32 if name=='main' else 8);assert z==json.loads((D/(name.upper()+'.json')).read_text())
    export(g/'replay_summary',z);assert (g/'replay_summary.md').read_text()==(D/(name.upper()+'.md')).read_text()
    dump(D/'REPLAY.json',dict(stage=name,packet_bytes='exact match',all_score_rows='exact match',aggregate='exact match',prose='exact match',rows=len(new),checks='two independent detectors, supplied-key Python inverse and forward, null histogram/opening/block permutation and no-double constraints, independent lag recount',packet_pin=pin(dst)))
    clock('audit_checkpoint')
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='controls':rehearse()
    elif mode=='pilot':pilot()
    elif mode=='main':main()
    elif mode=='replay':replay()
    elif mode=='clock':clock(sys.argv[2])
