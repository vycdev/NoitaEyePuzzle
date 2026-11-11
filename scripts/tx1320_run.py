"""LEGALMIX1320: synthetic card-puzzle warm starts; no Eye inputs.

Historical inputs are read only. Every child has a deadline and is reaped;
numerical work is single threaded, with at most two children at once.
"""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, ctypes, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time, statistics
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
ROOT = Path(__file__).resolve().parents[1]
G=ROOT/'generated/tx1320'; R=ROOT/'results/legalmix_1320_20261111'
OG=ROOT/'generated/tc1309'; JG=ROOT/'generated/tj1316'
START=dt.datetime.fromisoformat('2026-11-11T13:49:59+00:00'); LIMIT=12600
PY='/Users/vycdev/eyeloop/venv/bin/python'; L=[98,102,117,101,136,123,118,119,113]
for d in ('tmp','cache','inputs','answers','outputs'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest())
    tmp.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,launch=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw));assert elapsed<LIMIT,'TASK_TIME_LIMIT'
    if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def priority():
    try:os.nice(10)
    except PermissionError:pass
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos:qos(9,0)
def defs(path,names):
    ns=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in ns}==set(names);exec(compile(ast.Module(body=ns,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'})
base_certificate=certificate
defs(ROOT/'scripts/tq1283_child.py',{'parse'})
defs(ROOT/'scripts/ti1301_run.py',{'violations','propagated','native_input'})
def certificate(p,key,text):return base_certificate(p,key,text) and not violations(text,p['ties'])
def active():
    aa={}
    for line in (R/'CHILDREN.jsonl').read_text().splitlines() if (R/'CHILDREN.jsonl').exists() else []:
        e=json.loads(line)
        if e['event']=='launch':aa[e['pid']]=e
        else:aa.pop(e['pid'],None)
    return aa
def launch(args,tag,cap):
    assert len(active())<2,'TWO_WORKER_LIMIT';clock('launch_'+tag,launch=True)
    fd=(G/'tmp'/(tag+'.log')).open('w');beg=time.monotonic()
    c=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT)
    event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,args=list(map(str,args)),cap=cap))
    return tag,c,fd,beg,min(cap,LIMIT-clock('deadline')-150)
def reap(job):
    tag,c,fd,beg,cap=job
    try:c.wait(timeout=max(1,cap-(time.monotonic()-beg)))
    finally:
        if c.poll() is None:c.kill();c.wait()
        fd.close();event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,seconds=time.monotonic()-beg))
    assert c.returncode==0,(tag,c.returncode,(G/'tmp'/(tag+'.log')).read_text()[-2000:])
def batch(calls):
    assert len(calls)<=2;jobs=[]
    try:
        for args,tag,cap in calls:jobs.append(launch(args,tag,cap))
        for j in jobs:reap(j)
    finally:
        for tag,c,fd,beg,cap in jobs:
            if c.poll() is None:
                c.kill();c.wait();fd.close();event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,seconds=time.monotonic()-beg))
def child(args,tag,cap=60):batch([(args,tag,cap)])
def keyfile(path,key):Path(path).write_text(' '.join(map(str,key['q']+sum(key['T'],[])))+'\n')
def loadkey(path):
    z=list(map(int,Path(path).read_text().split()));assert len(z)==29*28
    return dict(q=z[:29],T=[z[29+j*29:29+(j+1)*29] for j in range(27)])
def metrics(p,o,a):
    correct=sum(x==y for rr,tt in zip(a['plaintext'],o['plaintext']) for x,y in zip(rr,tt))
    cert=certificate(p,o['key'],o['plaintext'])
    return dict(correct=correct,names=sum(x==y for x,y in zip(a['key']['q'],o['key']['q'])),moves=sum(x==y for x,y in zip(a['key']['T'],o['key']['T'])),certificate=cert,pass_rule=cert and correct>=1007,reader_hits=o['reader_hits'],objective=o['objective'])
def initial(p,wp,stem):
    native_input(p,str(stem)+'.in')
    child([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.initial',0,p['seed'],wp],Path(stem).name+'_initial',15)
    return parse(str(stem)+'.initial')
def tags(arms=('NONE','TRUE','SHUFFLED'),fraction=25):return [f'{la}_{fraction}_{arm}_{s}' for la in ('en','fi') for arm in arms for s in (1309001,1309002)]
def stage0():
    priority();clock('stage0_before',True)
    dump('START',dict(start_utc=START.isoformat(),initial_free_bytes=127200000*1024,hard_awake_seconds=LIMIT,workers=2,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),synthetic_only=True,owned=['scripts/tx1320*','generated/tx1320','results/legalmix_1320_20261111','notes/LEGALMIX_20261111.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','data/research-map.json','research map outputs','.gitignore'],input_allowlist='Exact tc1309 and tj1316 plants, answers, soft tables and receipts; exact inherited scripts; ledger/map and pending rows only. No Eye, private fixture, tw1318/readerbr1318, ip1319/idprior1319, or tctime1298.'))
    pins=[]
    for f in ('search','search.cpp','lm_en.bin','lm_fi.bin','lm_en.npz','lm_fi.npz'):
        assert (OG/f).read_bytes()==(JG/f).read_bytes();shutil.copyfile(OG/f,G/f);pins.append(pin(OG/f))
    os.chmod(G/'search',0o755)
    for la in ('en','fi'):
        for folder in ('inputs','answers'):
            src=OG/folder/f'p29_{la}.json';shutil.copyfile(src,G/folder/src.name);pins.append(pin(src))
        p=read(G/f'inputs/p29_{la}.json');p['ties']=[[[b,t]]for b,row in enumerate(p['ciphertext'])for t in range(len(row))];p['seed']=1309001
        a=read(G/f'answers/p29_{la}.json');keyfile(G/f'answers/true_{la}.warm',a['key'])
        o=initial(p,G/f'answers/true_{la}.warm',G/f'outputs/roundtrip_{la}')
        assert o['plaintext']==a['plaintext'] and certificate(p,o['key'],o['plaintext'])
    rows=[]
    for tag in tags(('NONE','TRUE')):
        p=read(OG/'inputs'/(tag+'.json'));a=read(G/f'answers/p29_{p["language"]}.json');old=read(OG/'outputs'/(tag+'.warm.json'))
        o=initial(p,OG/'outputs'/(tag+'.'+old['selected']+'.warm'),G/'outputs'/('replay_'+tag))
        assert o['key']==old['key'] and o['plaintext']==old['plaintext'] and o['objective']==old['objective']
        rows.append(dict(tag=tag,selected=old['selected'],**metrics(p,o,a)))
    tag=tags(('NONE',))[0];soft=OG/'outputs'/(tag+'.prefix.soft.txt');wp=G/'outputs/reproduced.warm'
    child([G/'search','--round',soft,wp],'saved_round',30)
    assert wp.read_bytes()==(OG/'outputs'/(tag+'.prefix.warm')).read_bytes()
    dump('RESTORE',dict(pins=pins,saved_round=pin(soft),binary_unchanged=True))
    dump('STAGE0',dict(status='PASS',known_key_correct=[1027,1027],exact_reencryption=True,saved_round_bitwise=True,rows=rows,pooled_median_names=statistics.median(r['names']for r in rows),pooled_median_moves=statistics.median(r['moves']for r in rows)))
    clock('stage0_checkpoint');print(json.dumps(read(R/'STAGE0.json')),flush=True)
def stage1_prepare():
    clock('stage1_before',True);s=read(R/'STAGE0.json');rows=[]
    # A single corruption direction per part/language, frozen before annealing.
    # Nearest attainable count: a permutation cannot have exactly one wrong name.
    for la in ('en','fi'):
        warm=[r for r in s['rows']if r['tag'].startswith(la)]
        targetn=math.floor(statistics.median(r['names']for r in warm));targetm=math.floor(statistics.median(r['moves']for r in warm))
        p=read(OG/'inputs'/f'{la}_25_NONE_1309001.json');a=read(G/f'answers/p29_{la}.json')
        for part in ('names','moves'):
            tag=f'basin_{la}_{part}';key=json.loads(json.dumps(a['key']));rng=random.Random(1320001+(la=='fi')*10+(part=='moves'))
            if part=='names':
                bad=29-targetn;assert bad!=1
                sites=rng.sample(range(29),bad)
                for i,r in enumerate(sites):key['q'][r]=a['key']['q'][sites[(i+1)%bad]]
            else:
                # Keep the mandated fixed identity move; corrupt whole variable rows.
                for j in rng.sample(list(range(1,27)),27-targetm):
                    while True:
                        sites=rng.sample(range(29),4);t=list(range(29))
                        if rng.randrange(2):
                            for r,v in zip(sites,sites[1:3]+sites[:1]+sites[3:]):t[r]=v
                        else:
                            for r,v in zip(sites,[sites[1],sites[0],sites[3],sites[2]]):t[r]=v
                        if t!=key['T'][j] and all((t[r]+1)%29!=p['readers'][j]for r in p['readers']):key['T'][j]=t;break
            assert legal(key,29);stem=G/'outputs'/tag;keyfile(str(stem)+'.warm',key);write(G/'inputs'/(tag+'.json'),p)
            o=initial(p,str(stem)+'.warm',stem);rows.append(dict(tag=tag,language=la,part=part,**metrics(p,o,a)))
    dump('BASIN_STARTS',dict(rows=rows,median_scope='Per-language four saved NONE/TRUE warm keys; floor for integer corruption targets (EN16.5 names to16).',annealer_proposals=8392960,annealer_seed=1309001,corruption_seeds=[1320001,1320002,1320011,1320012]))
    print(json.dumps(read(R/'BASIN_STARTS.json')),flush=True)
def anneal_tags(tt):
    calls=[]
    for tag in tt:
        p=read(G/'inputs'/(tag+'.json'));stem=G/'outputs'/tag
        calls.append(([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.native',-8392960,p['seed'],str(stem)+'.warm'],tag,3600))
    batch(calls)
    dump('SEAL_'+'_'.join(tt),dict(outputs=[pin(G/'outputs'/(t+'.native'))for t in tt]))
    rows=[]
    for tag in tt:
        p=read(G/'inputs'/(tag+'.json'));a=read(G/f'answers/p29_{p["language"]}.json');o=parse(G/'outputs'/(tag+'.native'))
        assert o['proposals']==8392960 and legal(o['key'],29) and not violations(o['plaintext'],p['ties'])
        rows.append(dict(tag=tag,language=p['language'],**metrics(p,o,a)))
    dump('GRADE_'+'_'.join(tt),dict(rows=rows));clock('anneal_batch_checkpoint');print(json.dumps(rows),flush=True)
def stage1():
    clock('stage1_annealer_before')
    for part in ('names','moves'):anneal_tags([f'basin_{la}_{part}'for la in ('en','fi')])
    rows=[r for part in ('names','moves')for r in read(R/f'GRADE_basin_en_{part}_basin_fi_{part}.json')['rows']]
    dump('STAGE1',dict(rows=rows,starts=read(R/'BASIN_STARTS.json'),scope='Four oracle key-space direction tests, not a universal basin bound.'))
    clock('stage1_checkpoint')
def setup_soft():
    defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'})
    defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step'})
    defs(ROOT/'scripts/tc1309_soft.py',{'chronological'})
def soft_api(la):
    return dict(npz=np.load(G/f'lm_{la}.npz'),Path=Path,write=write,violations=violations,**{k:globals()[k]for k in ('evidence','initialise','bootstrap','joint_step','sinkhorn','chronological')})
def soft_job(tag,temperature,iterations,source_tag=None):
    """One numerical worker; its parent owns the inclusive deadline."""
    priority();setup_soft();clock('soft_job_before',True)
    from tx1320_soft import smooth
    source_tag=source_tag or tag;p=propagated(read(OG/'inputs'/(source_tag+'.json')))
    saved={label:OG/'outputs'/(source_tag+'.'+label+'.soft.txt')for label in ('prefix','chronological')}
    config=dict(temperature=float(temperature),iterations=int(iterations))
    smooth(p,G/'outputs'/tag,saved,config,soft_api(p['language']))
    clock('soft_job_checkpoint',tag=tag)
def round_job(tag,source_tag=None):
    p=read(OG/'inputs'/((source_tag or tag)+'.json'));candidates=[]
    for label in ('prefix','chronological'):
        stem=G/'outputs'/(tag+'.'+label);soft=str(stem)+'.soft.txt';wp=str(stem)+'.warm'
        child([G/'search','--round',soft,wp],tag+'_'+label+'_round',30)
        o=initial(p,wp,stem);assert legal(o['key'],29) and not violations(o['plaintext'],p['ties'])
        candidates.append(dict(label=label,output=o))
    certs=[c for c in candidates if certificate(p,c['output']['key'],c['output']['plaintext'])]
    choice=max(certs or candidates,key=lambda c:c['output']['objective'])
    write(G/'outputs'/(tag+'.warm.json'),dict(selected=choice['label'],**choice['output']))
def basin_requirements():
    s=read(R/'STAGE1.json');br={r['tag']:r for r in s['rows']};starts={r['tag']:r for r in s['starts']['rows']};out={}
    for la in ('en','fi'):
        npass=br[f'basin_{la}_names']['pass_rule'];mpass=br[f'basin_{la}_moves']['pass_rule']
        if npass and not mpass:out[la]=dict(component='moves',moves=27,names=starts[f'basin_{la}_names']['names'])
        elif mpass and not npass:out[la]=dict(component='names',moves=starts[f'basin_{la}_moves']['moves'],names=29)
        else:out[la]=dict(component='both',moves=27,names=29)
    return out
def calibration():
    clock('stage2_before',True)
    dump('CALIBRATION_PLAN',dict(utc=utc(),temperatures=[.1,.7,1.4,2.8],iterations=80,source_tag='positive1',source_known_percent=75,selection='Highest temperature among calibrations that retain1027 characters, preserving the broadest mixture allowed by the75% control. If no passing configuration, diagnose on75 only before25 grading.',formulation='For each letter enumerate78562 identity/3cycle/two-swap permutations; discard reader-forbidden moves. Gibbs weights exp(sum row log(expected transition count + inherited prior)/temperature). P is the exact weighted average of legal pull permutations; damped updates remain convex. Resume saved1309 prefix/chronological tables after mixture projection. Names, cribs, classes, chronology, LM, damping and rounding unchanged.',source=pin(ROOT/'scripts/tx1320_soft.py')))
    rows=[]
    for temp in (.1,.7,1.4,2.8):
        tag='cal_'+str(temp).replace('.','p')
        child([PY,'-B',__file__,'soft_job',tag,temp,80,'positive1'],tag,900)
        round_job(tag,'positive1');p=read(OG/'inputs/positive1.json');o=read(G/'outputs'/(tag+'.warm.json'));a=read(G/'answers/p29_en.json')
        mt=metrics(p,o,a);rows.append(dict(tag=tag,temperature=temp,iterations=80,**mt))
        dump('CALIBRATION',dict(rows=rows));print(json.dumps(rows[-1]),flush=True)
    good=[r for r in rows if r['correct']==1027]
    assert good,'75_CONTROL_NEEDS_REPAIR_BEFORE_25'
    choice=max(good,key=lambda r:(r['temperature'],r['objective']))
    dump('FREEZE',dict(utc=utc(),config={k:choice[k]for k in ('temperature','iterations')},calibration_rows=rows,basin_requirements=basin_requirements(),formulation=read(R/'CALIBRATION_PLAN.json'),success='Pooled8 NONE/TRUE warm median >=435.5 (1316 median375.5+60), OR >=2/8 meet the frozen component basin thresholds, including at least the tolerated accuracy in the other component; SHUFFLED gain no larger than NONE pooled and per language. Four25% NONE pilots only on success; >=2/4 admits10% NONE one seed/language.',source=pin(ROOT/'scripts/tx1320_soft.py'),runner=pin(Path(__file__)),grade_scope='Reused synthetic development, no fresh cohort, no owner gate or Eye credit. Outputs sealed before grades.'))
    clock('stage2_calibration_checkpoint')
def onehot():
    clock('stage2_onehot_before',True);from tx1320_soft import LegalMixture
    config=read(R/'FREEZE.json')['config'];rows=[]
    for la in ('en','fi'):
        p=read(G/f'inputs/p29_{la}.json');a=read(G/f'answers/p29_{la}.json')
        p.update(crib=a['plaintext'],ties=[[[b,t]]for b,row in enumerate(p['ciphertext'])for t in range(len(row))],seed=1309001)
        mix=LegalMixture(p['readers']);n=29;Q=np.eye(n)[inverse(a['key']['q'])];P=np.zeros((27,n,n))
        for j,t in enumerate(a['key']['T']):
            original=np.full((n,n),1e-12);original[np.arange(n),(np.asarray(t)+1)%n]=1.
            P[j]=original if j==0 else mix.project(original,j,config['temperature'])
        stem=G/'outputs'/('onehot_'+la);soft=str(stem)+'.soft.txt';wp=str(stem)+'.warm'
        Path(soft).write_text(' '.join(map(str,[n,27,*p['readers'],*Q.ravel(),*P[:,:,(np.arange(n)+1)%n].ravel()]))+'\n')
        child([G/'search','--round',soft,wp],'onehot_'+la+'_round',30)
        o=initial(p,wp,stem);assert o['key']==a['key'] and o['plaintext']==a['plaintext'] and certificate(p,o['key'],o['plaintext'])
        # Independent full-matrix scores agree with sparse scoring on legal moves.
        rng=np.random.default_rng(1320000+(la=='fi'));z=rng.random((n,n))+.01;lp=np.log(z)
        for idx in rng.choice(78562,128,replace=False):
            pull=(np.arange(n)+1)%n
            for r,v,on in zip(mix.sites[idx],mix.dest[idx],mix.active[idx]):
                if on:pull[r]=v
            sparse=lp[np.arange(n),(np.arange(n)+1)%n].sum()+((lp[mix.sites[idx],mix.dest[idx]]-lp[mix.sites[idx],mix.base[idx]])*mix.active[idx]).sum()
            assert abs(sparse-lp[np.arange(n),pull].sum())<1e-10
            assert sorted(pull)==list(range(n))
        rows.append(dict(language=la,**metrics(p,o,a),true_key=True,full_vs_sparse_scores=128,mixtures=mix.metadata()))
    dump('ONEHOT',dict(status='PASS',rows=rows));clock('stage2_onehot_checkpoint');print('ONEHOT2/2 PASS',flush=True)
def stage2():
    clock('stage2_grade_run_before',True);assert read(R/'ONEHOT.json')['status']=='PASS';freeze=read(R/'FREEZE.json');config=freeze['config']
    tt=tags();inputs=[]
    for tag in tt:
        for folder,suffix in [('inputs','.json'),('outputs','.prefix.soft.txt'),('outputs','.chronological.soft.txt'),('outputs','.warm.json')]:inputs.append(pin(OG/folder/(tag+suffix)))
        inputs.append(pin(JG/'outputs'/(tag+'.joint.json')))
    dump('STAGE2_INPUTS',dict(pins=inputs,freeze=pin(R/'FREEZE.json')))
    for i in range(0,len(tt),2):
        batch([([PY,'-B',__file__,'soft_job',tag,config['temperature'],config['iterations']],tag+'_soft',1200)for tag in tt[i:i+2]])
        for tag in tt[i:i+2]:round_job(tag)
        clock('stage2_pair_checkpoint',tags=tt[i:i+2])
    dump('STAGE2_SEAL',dict(outputs=[pin(G/'outputs'/(tag+'.warm.json'))for tag in tt]))
    rows=[]
    thresholds=freeze['basin_requirements'];required={la:t['component']for la,t in thresholds.items()}
    for tag in tt:
        p=read(OG/'inputs'/(tag+'.json'));a=read(G/f'answers/p29_{p["language"]}.json');o=read(G/'outputs'/(tag+'.warm.json'))
        old=read(OG/'outputs'/(tag+'.warm.json'));joint=read(JG/'outputs'/(tag+'.joint.json'));mt=metrics(p,o,a);om=metrics(p,old,a);jm=metrics(p,joint,a)
        component=required[p['language']]
        atbasin=mt['moves']>=thresholds[p['language']]['moves'] and mt['names']>=thresholds[p['language']]['names']
        rows.append(dict(tag=tag,language=p['language'],arm=p['arm'],seed=p['seed'],selected=o['selected'],**mt,old_correct=om['correct'],joint_correct=jm['correct'],gain_over_joint=mt['correct']-jm['correct'],gain_over_old=mt['correct']-om['correct'],required_component=component,reaches_component_basin=atbasin))
    aggregates=[]
    for la in ('en','fi'):
        for arm in ('NONE','TRUE','SHUFFLED'):
            rr=[r for r in rows if r['language']==la and r['arm']==arm]
            aggregates.append(dict(language=la,arm=arm,counts=[r['correct']for r in rr],names=[r['names']for r in rr],moves=[r['moves']for r in rr],median=statistics.median(r['correct']for r in rr),joint_median=statistics.median(r['joint_correct']for r in rr),old_median=statistics.median(r['old_correct']for r in rr),gain_joint=statistics.median(r['correct']for r in rr)-statistics.median(r['joint_correct']for r in rr),gain_old=statistics.median(r['correct']for r in rr)-statistics.median(r['old_correct']for r in rr)))
    def pooled(arms):
        rr=[r for r in rows if r['arm']in arms];new=statistics.median(r['correct']for r in rr);joint=statistics.median(r['joint_correct']for r in rr);old=statistics.median(r['old_correct']for r in rr)
        return dict(legalmix=new,joint=joint,old=old,gain_joint=new-joint,gain_old=new-old)
    main=pooled(('NONE','TRUE'));none=pooled(('NONE',));shuffled=pooled(('SHUFFLED',))
    gain=main['legalmix']>=435.5;component=sum(r['reaches_component_basin']for r in rows if r['arm']!='SHUFFLED')>=2
    langcontrols={la:next(r['gain_joint']for r in aggregates if r['language']==la and r['arm']=='SHUFFLED')<=next(r['gain_joint']for r in aggregates if r['language']==la and r['arm']=='NONE')for la in ('en','fi')}
    controls=shuffled['gain_joint']<=none['gain_joint'] and all(langcontrols.values())
    dump('STAGE2',dict(status='PASS'if (gain or component)and controls else 'FAIL_CLOSE_LANE1_LINE',rows=rows,aggregate=aggregates,pooled=dict(main=main,NONE=none,SHUFFLED=shuffled),gain_rule=gain,component_rule=component,component_basin_hits=sum(r['reaches_component_basin']for r in rows if r['arm']!='SHUFFLED'),required_component=required,shuffled_control_rule=controls,language_controls=langcontrols,control_reference='Difference of medians relative to1316; also report1309 gains.'))
    clock('stage2_checkpoint');print(json.dumps(read(R/'STAGE2.json')),flush=True)
def pilot():
    clock('stage3_before');s=read(R/'STAGE2.json')
    if s['status']!='PASS':
        dump('STAGE3',dict(status='SKIPPED_RULE',calls=0,passes=0,reason='Stage2 warm/component or shuffled-control criterion failed; lane1 line closed after1309,1316,1320.'));clock('stage3_checkpoint');return
    rows=[]
    for frac,seeds in [(25,(1309001,1309002)),(10,(1309001,))]:
        if frac==10 and sum(r['pass_rule']for r in rows)<2:break
        for seed in seeds:
            tt=[]
            for la in ('en','fi'):
                source=f'{la}_{frac}_NONE_{seed}';tag=f'pilot_{la}_{frac}_{seed}';p=read(OG/'inputs'/(source+'.json'))
                if frac==10:
                    c=read(R/'FREEZE.json')['config'];child([PY,'-B',__file__,'soft_job',source,c['temperature'],c['iterations']],source+'_soft10',1200);round_job(source)
                o=read(G/'outputs'/(source+'.warm.json'));stem=G/'outputs'/tag;keyfile(str(stem)+'.warm',o['key']);native_input(p,str(stem)+'.in');write(G/'inputs'/(tag+'.json'),p);tt.append(tag)
            anneal_tags(tt);rows.extend(read(R/('GRADE_'+'_'.join(tt)+'.json'))['rows']);dump('STAGE3_PROGRESS',dict(rows=rows))
    dump('STAGE3',dict(status='COMPLETE',rows=rows,calls=len(rows),passes=sum(r['pass_rule']for r in rows),baseline_1309='0/4 at25% NONE'))
    clock('stage3_checkpoint')
if __name__=='__main__':
    priority();globals()[sys.argv[1]](*sys.argv[2:])
