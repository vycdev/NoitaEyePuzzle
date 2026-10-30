"""One serial worker, owned outputs, stage clocks and pre-Eye controls."""
import os
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[name]='1'
import datetime as dt, hashlib, importlib.util, json, pathlib, subprocess, sys, time, collections
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1];G=D/'generated'
from stats650 import *
START=dt.datetime.fromisoformat(json.loads((D/'START.json').read_text())['start_utc'])
OLD=D/'vendor632/reused611/vendor/results/marathon31_delayed_commit_20261030'
def module(name,path):
    spec=importlib.util.spec_from_file_location(name,path);m=importlib.util.module_from_spec(spec);spec.loader.exec_module(m);return m
C=module('counter650',OLD/'counters.py');V=module('second_ref650',D/'vendor632/reused611/second599.py');Own=module('second_own650',D/'second650.py')
def save(name,q):
    p=D/name;p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(q,sort_keys=True,indent=2,allow_nan=False)+'\n')
def clock(stage,delivery=False):
    now=dt.datetime.now(dt.timezone.utc);used=(now-START).total_seconds();left=14400-used-(0 if delivery else 1200)
    q=dict(stage=stage,utc=now.isoformat(),charged_awake_seconds=used,research_seconds_left=left)
    with (D/'CLOCK.jsonl').open('a') as f:f.write(json.dumps(q)+'\n')
    print(json.dumps(q),flush=True)
    if left<=0:raise TimeoutError(stage)
    return left
def environment():
    return dict(os.environ,PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),EDIT_NAMESPACE='650000000',NOITA_DATA_ROOT=str(G/'public'))
def node(file,*args):subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/file),*map(str,args)],check=True,cwd=ROOT,env=environment(),timeout=clock('node_'+file))
def balanced(base,n):
    groups=[[],[]]
    while min(map(len,groups))<n//2:
        j=int(base%9>=3)
        if len(groups[j])<n//2:groups[j].append(base)
        base+=1
    return [t for pair in zip(*groups) for t in pair]
def pin(p):
    b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def freeze(name):
    paths=[p for p in D.iterdir() if p.suffix in ('.py','.cjs') or p.name in ('PROTOCOL.json','THEORY.md','MENU.json','INPUTS.json')]
    save(name,dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(p) for p in sorted(paths)]))
def checkfreeze(name):
    for q in json.loads((D/name).read_text())['files']:assert pin(ROOT/q['path'])==q,q['path']
def rows(path):return [json.loads(s) for s in path.read_text().splitlines() if s]
def generate(stage,n,base,arms,nulls=True):
    path=G/stage;path.mkdir(exist_ok=False)
    jobs=[dict(id=a,trial=t,stage=stage,nulls=nulls) for t in balanced(base,n) for a in arms]
    save('generated/'+stage+'/jobs.json',jobs);before=time.monotonic()
    node('worker650.cjs',path/'jobs.json',path/'packets.jsonl',START.timestamp()+13200)
    return rows(path/'packets.jsonl'),time.monotonic()-before
def null_verify(n,p):
    Pn=n['null_receipt']['P'];assert sorted(Pn)==list(range(83))
    for i,(a,b) in enumerate(zip(n['S'],p['S'])):
        opening=max(lcp(b,v) for j,v in enumerate(p['S']) if i!=j)
        assert collections.Counter(a)==collections.Counter(b) and a[:opening+1]==b[:opening+1]
        assert all(x!=y for x,y in zip(a,a[1:]))
    for h in p['H']:
        for i,start in [(h['i'],h['start']),(h['j'],h['other_start'])]:assert n['S'][i][start:start+h['length']]==[Pn[x] for x in p['S'][i][start:start+h['length']]]
def score(q):
    S=q['S'];assert tuple(map(len,S))==C.LENGTHS
    assert tuple(lcp(a,b) for a,b in itertools.combinations(S,2))==C.PREFIX
    z=C.scalar_count(S,q['H']);z.update(C.structure_count(S,q['H']));z.update(C.lag_count(S));z.update(routes(S))
    z['hits'].pop('max_offsets');z['joint']=all(z['hits'].values());z['corner']=bool(z['joint'] and 45<=z['S2']<=95 and sum(z['lag_counts'][:4])/144<=6/144 and sum(z['lag_counts'][4:8])/144>=8/144)
    z.update({k:q[k] for k in ('id','trial','language','book','control')});z['phase']=residues(q['H']);return z
def controls():
    clock('stage1_before_freeze');freeze('FREEZE.json');clock('stage1_checkpoint')
    clock('stage2_before');node('controls650.cjs')
    detectors=detector_controls();save('DETECTOR_FIXTURES.json',detectors)
    final=finalizer_controls();save('FINALIZER_CONTROLS.json',final)
    qs,elapsed=generate('physical',2,650000100,['K0','QT_TC6_3','R_6_3']+ARMS)
    by={(q['id'],q['trial']):q for q in qs};chars=0;ss=[]
    for q in qs:
        if q['control']:null_verify(q,by[q['parent_id'],q['trial']])
        else:chars+=(Own.verify(q) if q['id'] in ARMS else V.verify(q))
        rr=score(q);slow_routes(q['S']);assert rr['doubles']==0;ss.append(rr)
    save('PHYSICAL_CONTROLS.json',dict(status='PASS',groups_per_arm=2,packets=len(qs),independent_characters=chars,detectors='canonical independent implementations on all originals/nulls',protected_nulls='all pass independent block/histogram/opening/no-double checks',mask_and_concentration_slow='all28 whole physical carriers',elapsed_seconds=elapsed,rows=ss))
    # Authenticate every copied code/book again before reference groups and target.
    auth=json.loads((D/'INPUTS.json').read_text())
    for q in auth['code']+auth['books']:assert pin(ROOT/q['destination'])['sha256']==q['sha256']
    checkfreeze('FREEZE.json')
    save('CONTROLS.json',dict(status='PASS',logic_numerical_repairs=1,formatting_repairs=0,pre_freeze_setup_path_fix=1,inherited_priority=os.getpriority(os.PRIO_PROCESS,0),priority='Inherited nice10 meets below-normal requirement. Attempting an additional nice10 was rejected; no setting changed.',mechanical='MECHANICAL_CONTROLS.json',detectors='DETECTOR_FIXTURES.json',finalizer='FINALIZER_CONTROLS.json',physical='PHYSICAL_CONTROLS.json',input_authentication='PASS',clock_condition='Same-phase covariance only; cross-phase violations preserved.'))
    clock('stage2_controls_checkpoint')
def reference():
    clock('stage2_reference_before');assert json.loads((D/'CONTROLS.json').read_text())['status']=='PASS';checkfreeze('FREEZE.json')
    qs,elapsed=generate('phase_reference',64,650100000,['K0'],False)
    rr=[dict(trial=q['trial'],language=q['language'],book=q['book'],**residues(q['H'])) for q in qs]
    vals=sorted(r['concentration'] for r in rr);ref=dict(n=64,rows=rr,central95=[vals[1],vals[62]],statistic=P['eye']['statistic'],elapsed_seconds=elapsed,read_before_eye=True)
    save('PHASE_REFERENCE.json',ref);save('PRE_EYE_SEAL.json',dict(reference=pin(D/'PHASE_REFERENCE.json'),freeze=pin(D/'FREEZE.json'),controls=pin(D/'CONTROLS.json'),utc=dt.datetime.now(dt.timezone.utc).isoformat()))
    clock('stage2_reference_checkpoint')
def eye():
    clock('stage2_eye_before');checkfreeze('FREEZE.json')
    seal=json.loads((D/'PRE_EYE_SEAL.json').read_text())
    for name in ('reference','freeze','controls'):assert pin(ROOT/seal[name]['path'])==seal[name]
    with (D/'EYE_STARTED.json').open('x') as f:f.write(json.dumps(dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),counts_only=True))+'\n')
    node('eye650.cjs',D/'EYE_RESIDUES.json')
    e=json.loads((D/'EYE_RESIDUES.json').read_text());assert e['passages']==18
    ref=json.loads((D/'PHASE_REFERENCE.json').read_text());c=e['counts'];survive=e['concentration']>ref['central95'][1] and c[0]>max(c[1:])
    gate=dict(status='PHASE_FOOTHOLD' if survive else 'NO_COVARIANT_ARM',kept=ARMS if survive else [],eye=e,K0_central95=ref['central95'],K0_add_one_upper_tail=(1+sum(r['concentration']>=e['concentration'] for r in ref['rows']))/65,rule=P['eye']['keep'])
    save('PHASE_GATE.json',gate);clock('stage2_checkpoint')
    if not survive:
        save('PILOT.json',dict(status='NOT_RUN',reason='Frozen phase gate dropped every conditional-covariance arm.',n=0))
        save('MAIN.json',dict(status='NOT_RUN',reason='NO_COVARIANT_ARM before pilot release.',n=0,counts_not_zero_estimates=True))
        save('VERDICT.json',dict(verdict='NO_COVARIANT_ARM',weights={},mask='CONSTRUCTIVE_REACH_ONLY_NO_NATURAL_RATE',concentration='UNASSESSED_NO_NATURAL_COHORT',readable_unknown_text=False,gate_credit=0,kept=[],stage2_arms=ARMS))
    return survive
if __name__=='__main__':{'controls':controls,'reference':reference,'eye':eye}[sys.argv[1]]()
