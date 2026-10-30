"""Step489 pre-Eye calibration and binding numerical lower-bound/power gate."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[name]='1'
import collections,datetime as dt,hashlib,json,math,statistics,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
START=dt.datetime.fromisoformat('2026-10-30T04:29:09+00:00');CAP=12600
ANCHOR=time.monotonic();INITIAL=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
OPEN=[24,24,24,5,9,5,20,20,20];LENGTHS=[98,102,117,101,136,123,118,119,113]
LEVELS=[0,5,10,20,40]
def dump(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def read(p):return json.loads(Path(p).read_text())
def rows(p):
    with Path(p).open() as f:
        for line in f:
            if line.strip():yield json.loads(line)
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage):
    now=dt.datetime.now(dt.timezone.utc);used=max((now-START).total_seconds(),INITIAL+time.monotonic()-ANCHOR)
    z=dict(stage=stage,utc=now.isoformat(),charged_seconds=used,remaining_seconds=CAP-used)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(z)+'\n')
    print(json.dumps(z),flush=True)
    if CAP-used<120:raise TimeoutError('delivery reserve reached')
    return CAP-used
def score(h):return h['length']*h['strength']
def estimate(H,threshold):
    accepted=[h for h in H if score(h)>=threshold];mask=[set() for _ in range(9)];edges=set()
    starts=[];n=0
    for L in LENGTHS:starts.append(n);n+=L
    for h in accepted:
        for t in range(h['length']):
            a,b=h['start']+t,h['other_start']+t;mask[h['i']].add(a);mask[h['j']].add(b)
            edges.add(tuple(sorted((starts[h['i']]+a,starts[h['j']]+b))))
    par=list(range(n))
    def root(a):
        while par[a]!=a:par[a]=par[par[a]];a=par[a]
        return a
    for a,b in edges:par[root(a)]=root(b)
    sizes=collections.Counter(root(x) for x in range(n));classes=[v for v in sizes.values() if v>1]
    alln=sum(map(len,mask));post=sum(sum(t>OPEN[i] for t in m) for i,m in enumerate(mask))
    return dict(all=alln,post=post,R_all=alln/1027,R_post=post/867,accepted=len(accepted),direct_pairs=len(edges),closure_pairs=sum(v*(v-1)//2 for v in classes),merges=sum(v-1 for v in classes))
def aggregate(per_group):
    out={}
    for level in LEVELS:
        rs=[r for r in per_group if r['level']==level];assert len(rs)==8 and len({r['trial'] for r in rs})==8
        valid=sum(r['all']<=r['truth_all'] and r['post']<=r['truth_post'] for r in rs)
        out[str(level)]=dict(n=8,valid=valid,valid_rate=valid/8,median_all=statistics.median(r['all'] for r in rs),median_post=statistics.median(r['post'] for r in rs),max_all=max(r['all'] for r in rs),truth_all=sorted(set(r['truth_all'] for r in rs)))
    zero=sorted(r['all'] for r in per_group if r['level']==0);q95=zero[math.ceil(.95*len(zero))-1]
    validity=all(x['valid_rate']>=.95 for x in out.values());power=all(out[str(k)]['median_all']>q95 for k in (10,20))
    return dict(levels=out,zero_q95_all=q95,validity_pass=validity,power_pass=power,verdict='ESTIMATOR_INVALID' if not validity else 'UNPOWERED' if not power else 'PASS')
def verdict(pilot,eye=None,reference=None):
    if pilot['verdict']!='PASS':return pilot['verdict']
    if eye is None:return 'AWAITING_REFERENCE_AND_EYE'
    if sum(eye<=r['contiguous_q95'] for r in reference)>=6:return 'WITHIN_NATURAL'
    if any(eye<=max(r['chapter_q95'],r['template_q95']) for r in reference):return 'SAME_SOURCE_ONLY'
    return 'EXCEEDS_NATURAL'
def export(name,rs,reference=None,eye=None):
    # The same real exporter/aggregator/finalizer is used by fixtures and pilot.
    dump(G/(name+'_rows.json'),rs);z=aggregate(read(G/(name+'_rows.json')));z['final_verdict']=verdict(z,eye,reference)
    dump(D/(name+'.json'),z);back=read(D/(name+'.json'));assert back==z
    return z
def rehearse():
    clock('stage1_design_before');cases=[]
    for case in ('ESTIMATOR_INVALID','UNPOWERED','PASS','WITHIN_NATURAL','SAME_SOURCE_ONLY','EXCEEDS_NATURAL'):
        rs=[]
        for level in LEVELS:
            for j in range(8):
                x=0 if case=='UNPOWERED' or level==0 else level
                truth=100
                if case=='ESTIMATOR_INVALID' and level==5 and j==0:x=101
                rs.append(dict(trial=489900000+j+level*100,level=level,all=x,post=x,truth_all=truth,truth_post=truth))
        reference=[dict(contiguous_q95=10,chapter_q95=20,template_q95=25) for _ in range(9)]
        eye={'WITHIN_NATURAL':10,'SAME_SOURCE_ONLY':25,'EXCEEDS_NATURAL':26}.get(case)
        z=export('REHEARSAL_'+case,rs,reference,eye);want='AWAITING_REFERENCE_AND_EYE' if case=='PASS' else case
        assert z['final_verdict']==want,(case,z)
        cases.append(dict(case=case,got=z['final_verdict']))
    # Overlap union and transitive pair count: three copies of one position.
    h=[dict(i=0,j=1,start=30,other_start=30,length=24,strength=3),dict(i=1,j=2,start=30,other_start=30,length=24,strength=3)]
    e=estimate(h,72);assert (e['all'],e['direct_pairs'],e['closure_pairs'],e['merges'])==(72,48,72,48)
    assert estimate(h,73)['all']==0
    dump(D/'FINALIZER_REHEARSAL.json',dict(cases=cases,serialized_real_aggregator=True,union_graph_boundary_check=e,not_population_power=True))
    clock('stage1_design_checkpoint')
def seal(name):
    dump(D/name,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(D.iterdir()) if p.suffix in ('.py','.cjs')]+[pin(D/'DESIGN.json'),pin(D/'INPUT_CLOSURE.json')]))
def checkseal(name):
    for q in read(D/name)['files']:assert pin(ROOT/q['path'])==q,q['path']
def runjobs(name,jobs):
    g=G/name;g.mkdir(exist_ok=False);dump(g/'jobs.json',jobs)
    env=os.environ.copy();env.update(NOITA_DATA_ROOT=str(ROOT),PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='489000000')
    subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(D/'worker489.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(START.timestamp()+CAP-300)],cwd=ROOT,env=env,check=True,timeout=clock(name+'_worker_before')-180)
    dump(D/(name+'_SEAL.json'),dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(g/'jobs.json'),pin(g/'packets.jsonl'),pin(g/'packets.jsonl.IO.json')]))
    return g
def calibrate():
    clock('stage1_calibration_before');checkseal('CALIBRATION_FREEZE.json');N=1999
    g=runjobs('calibration',[dict(mode='calibration',trial=489000000+i) for i in range(N)])
    maxima=[];distribution=collections.Counter();edits=[];chars=0
    for q in rows(g/'packets.jsonl'):
        maxima.append(max(map(score,q['H']),default=0));edits.append(q['erasure_edits']);chars+=q['physical_characters']
        for h in q['H']:distribution[h['length'],h['strength']]+=1
    # Conformal-style rank: reject at strictly greater than order ceil(.99*(N+1)).
    rank=math.ceil(.99*(N+1));cut=sorted(maxima)[rank-1];threshold=cut+1
    z=dict(n=N,alpha=.01,score='length*strength',order_rank=rank,order_maximum=cut,threshold=threshold,rule='accept score >= threshold; score greater than calibration order statistic',calibration_exceedances=sum(x>=threshold for x in maxima),finite_rank_tail=(N+1-rank)/(N+1),maxima_histogram=dict(sorted(collections.Counter(maxima).items())),length_strength_counts=[dict(length=L,strength=s,count=c) for (L,s),c in sorted(distribution.items())],erasure_edits=dict(min=min(edits),median=statistics.median(edits),max=max(edits)),physical_packets=N,physical_characters=chars,doubles=0,conditional_only='finite-rank FWER for exchangeable repeat-erased source/key draws; no universal all-language or all-key guarantee')
    dump(D/'CALIBRATION.json',z);clock('stage1_calibration_checkpoint');seal('PILOT_FREEZE.json')
def pilot(pass_number):
    clock('stage2_pilot'+str(pass_number)+'_before');checkseal('PILOT_FREEZE.json')
    threshold=read(D/'CALIBRATION.json')['threshold'] if pass_number==1 else read(D/'REPAIR_FREEZE.json')['threshold']
    if pass_number==2:assert read(D/'PILOT1.json')['verdict']=='ESTIMATOR_INVALID'
    base=489010000 if pass_number==1 else 489020000
    # Eight fresh groups at each level; same public-book balance EN4/FI4.
    trials=[];j=base
    for language in ('en','fi'):
        selected=[]
        while len(selected)<4:
            if (j%9<3)==(language=='en'):selected.append(j)
            j+=1
        trials+=selected
    jobs=[dict(mode='pilot',level=level,trial=t+1000*k) for k,level in enumerate(LEVELS) for t in trials]
    # Offset by 1008, divisible by9, to retain each level's language balance.
    jobs=[dict(mode='pilot',level=level,trial=t+1008*k) for k,level in enumerate(LEVELS) for t in trials]
    g=runjobs('pilot'+str(pass_number),jobs);rs=[];packets=[]
    for q in rows(g/'packets.jsonl'):
        e=estimate(q['H'],threshold);truth=q['incidental'] if q['level']==0 else dict(all=q['planted_all'],post=q['planted_post'])
        rs.append(dict(trial=q['trial'],level=q['level'],book=q['book'],language=q['language'],**e,truth_all=truth['all'],truth_post=truth['post'],actual_repeat=q['actual_repeat'],physical_characters=q['physical_characters'],doubles=q['doubles']))
        packets.append(q)
    assert all(collections.Counter(r['language'] for r in rs if r['level']==k)==dict(en=4,fi=4) for k in LEVELS)
    z=export('PILOT'+str(pass_number),rs);z['threshold']=threshold;z['physical_packets']=len(packets);z['physical_characters']=sum(q['physical_characters'] for q in packets);dump(D/('PILOT'+str(pass_number)+'.json'),z)
    clock('stage2_pilot'+str(pass_number)+'_checkpoint')
    if pass_number==1 and z['verdict']=='ESTIMATOR_INVALID':
        # Sole predeclared repair: raise only the scalar threshold until every
        # old pilot group has numerical coverage <= its frozen truth comparator.
        candidates=sorted({threshold}|{score(h)+1 for q in packets for h in q['H'] if score(h)>=threshold})
        for candidate in candidates:
            if all(estimate(q['H'],candidate)['all']<=r['truth_all'] and estimate(q['H'],candidate)['post']<=r['truth_post'] for q,r in zip(packets,rs)):break
        dump(D/'REPAIR_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),threshold=candidate,previous_threshold=threshold,method='smallest observed score breakpoint satisfying all original pilot numerical validity comparisons; no source/solver/score changes; fresh namespace489020000+',pilot1=pin(D/'PILOT1.json'),code=pin(D/'study489.py')))
    return z
if __name__=='__main__':
    mode=sys.argv[1]
    if mode=='rehearse':rehearse();seal('CALIBRATION_FREEZE.json')
    elif mode=='calibrate':calibrate()
    elif mode=='pilot':print(json.dumps(pilot(int(sys.argv[2]))),flush=True)
    elif mode=='clock':clock(sys.argv[2])
