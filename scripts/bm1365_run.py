"""BLANKMAX1365: bounded synthetic practice-puzzle refill capacity study.
Only the four open 1346 development plants are allowed. No Eye input access.
"""
import os, sys
sys.dont_write_bytecode=True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[k]='1'
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]; G=ROOT/'generated/bm1365'; R=ROOT/'results/blankmax_1365_20261117'; LANE=Path('/Users/vycdev/code/NoitaEyePuzzle'); PY='/Users/vycdev/eyeloop/venv/bin/python'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def awake():return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def read(p):return json.loads(Path(p).read_text())
def write(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def event(name,**x):
    with (R/(name+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def pin(p):
    p=Path(p);raw=p.read_bytes();return dict(path=str(p),bytes=len(raw),sha256=hashlib.sha256(raw).hexdigest())
def clock(stage,launch=False):
    elapsed=awake()-read(R/'START.json')['start_awake'];free=shutil.disk_usage(ROOT).free
    event('CLOCK',stage=stage,awake_seconds=elapsed,free_bytes=free)
    assert elapsed<10800,'THREE_HOUR_LIMIT'
    if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed

def timed(args,tag,cap):
    clock('before_'+tag,True);start=awake();child=None
    with (G/'tmp'/(tag+'.log')).open('w') as f:
        try:
            child=subprocess.Popen(list(map(str,args)),stdout=f,stderr=subprocess.STDOUT)
            event('CHILDREN',event='launch',tag=tag,pid=child.pid,cap=cap,args=list(map(str,args)))
            try:child.wait(timeout=cap)
            except subprocess.TimeoutExpired:child.kill()
        finally:
            if child is not None:
                if child.poll() is None:child.kill()
                child.wait();event('CHILDREN',event='reap',tag=tag,pid=child.pid,returncode=child.returncode,seconds=awake()-start)
    assert child.returncode in (0,-9),(tag,(G/'tmp'/(tag+'.log')).read_text()[-3000:])
    clock('after_'+tag);return dict(returncode=child.returncode,seconds=awake()-start)

def checkpoint(name,**x):write(R/(name+'.json'),dict(utc=utc(),awake_seconds=clock('checkpoint_'+name),**x))
def defs(path,names,ns):
    src=Path(path).read_text();nodes=[n for n in ast.parse(src).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)

def common():
    defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'},globals())
    defs(ROOT/'scripts/tq1283_replay.py',{'physical'},globals())
    defs(ROOT/'scripts/ln1350_run.py',{'prefix','serialize','decode','asout'},globals())
    import numpy as np
    globals()['np']=np
    defs(ROOT/'scripts/pf1360_common.py',{'tables_for','assess'},globals());globals()['_TABLES']={}

def verify(cfgpath):
    common();cfg=read(cfgpath);p=read(cfg['packet']);ans=read(cfg['answer']) if cfg.get('answer') else None
    if cfg.get('roundtrip'):
        key=ans['key'];pt=ans['plaintext'];assert certificate(p,key,pt);assert physical(pt,key,p['n'])==p['ciphertext']
        report=dict(status='PASS',characters=sum(map(len,pt)),assess=assess(p,dict(key=key,plaintext=pt),-2.46))
    else:
        data=read(cfg['output']);report={}
        for field in ('best','certified_best'):
            if not data.get(field):continue
            out=asout(data[field]);assert legal(out['key'],p['n'],p['a']);cert=certificate(p,out['key'],out['plaintext'])
            if field=='certified_best':assert cert
            rec=dict(certified=cert)
            if p['a']==27:
                rec.update(accept_rule=assess(p,out,-2.46))
                if cert:assert rec['accept_rule']['exact_reencrypt']
            if ans:
                correct=sum(x==y for rr,ss in zip(out['plaintext'],ans['plaintext']) for x,y in zip(rr,ss));total=sum(map(len,ans['plaintext']))
                rec.update(correct=correct,total=total,accuracy=correct/total,names_right=sum(x==y for x,y in zip(out['key']['q'],ans['key']['q'])),rows_right=sum(x==y for x,y in zip(out['key']['T'],ans['key']['T'])))
                if cert:assert physical(ans['plaintext'],ans['key'],p['n'])==physical(out['plaintext'],out['key'],p['n'])==p['ciphertext'];rec['equivalence_two_legal_witnesses']=True
            report[field]=rec
        if cfg.get('expected_certificate'):
            old=read(cfg['expected_certificate'])['certified_best'];new=data['certified_best']
            assert new is not None
            for k in ('q','T','plaintext','lm','objective','reader_hits','crib_hits'):assert new[k]==old[k],k
            report['exact_saved_certificate_reproduced']=True
    write(cfg['report'],report)

def refill(cfg,log='LADDER'):
    common();tag=cfg['tag'];cp=G/'inputs'/(tag+'_CONFIG.json');write(cp,cfg)
    ip=serialize(cfg);op=G/'outputs'/(tag+'.json')
    run=timed([G/'refill',ip,op,'keys'],tag,cfg['cap']);data=read(op) if op.exists() else dict(status='CAPPED_NO_OUTPUT')
    rec={k:v for k,v in data.items() if k not in ('solutions','root_domains','best','certified_best')}
    rec.update(tag=tag,plant=cfg.get('plant'),k=len(cfg['B']),blank_rows=cfg['B'],effective_nonidentity_rows=len([x for x in cfg['B'] if x]),blank_names=len(cfg['N']),cap=cfg['cap'],kind=cfg.get('kind'),**run)
    if op.exists():
        rec['output']=pin(op);vp=G/'inputs'/(tag+'_VERIFY.json');rp=G/'outputs'/(tag+'_VERIFIED.json')
        write(vp,dict(packet=str(ROOT/cfg['packet']),answer=str(ROOT/cfg['answer']) if cfg.get('answer') else None,output=str(op),report=str(rp),expected_certificate=cfg.get('expected_certificate')))
        timed([PY,'-B',__file__,'verify',vp],tag+'_verify',45);rec.update(read(rp))
    cb=rec.get('certified_best')
    if cb:
        rec['outcome']=('CERTIFIED_CORRECT' if cb['accuracy']>=.98 else 'CERTIFIED_WRONG') if 'accuracy' in cb else 'CERTIFIED_UNGRADED'
        if rec['outcome']=='CERTIFIED_WRONG':write(R/(tag+'_WRONG_KEY.json'),dict(key={k:data['certified_best'][k] for k in ('q','T')},accuracy=cb.get('accuracy'),accept_rule=cb.get('accept_rule'),input=pin(ROOT/cfg['packet'])))
    else:rec['outcome']='PROVEN_NONE' if data['status'] in ('ALL','UNSAT') else 'CAPPED'
    event(log,**rec);print(json.dumps(dict(tag=tag,outcome=rec['outcome'],prefix_completions=rec.get('prefix_completions'),certified_completions=rec.get('certified_completions'),certified_best=cb,seconds=run['seconds'])),flush=True)
    return rec

def setup():
    for d in ('tmp','cache','inputs','answers','states','outputs'):(G/d).mkdir(parents=True,exist_ok=True)
    (G/'.gitignore').write_text('*\n')
    if not (R/'START.json').exists():write(R/'START.json',dict(start_utc='2026-11-17T09:44:16Z',start_awake=awake()-max(0,(dt.datetime.now(dt.timezone.utc)-dt.datetime(2026,11,17,9,44,16,tzinfo=dt.timezone.utc)).total_seconds()),hard_cap_seconds=10800,free_bytes=shutil.disk_usage(ROOT).free,workers=1,threads=1))
    clock('stage0_start');pins=[]
    def copy(src,dst,expected=None):
        got=pin(src)
        if expected:assert got['sha256']==expected['sha256'] and got['bytes']==expected['bytes']
        shutil.copyfile(src,dst);assert pin(dst)['sha256']==got['sha256'];pins.append(dict(source=got,local=pin(dst)))
    freeze=ROOT/'results/portfolio_1360_20261117/FREEZE.json';oldpins=read(ROOT/'results/wrongcert_1364_20261117/PINS.json')
    assert pin(freeze)['sha256']==oldpins['freeze_sha256'];pins.append(dict(kind='freeze',**pin(freeze)))
    frozen=read(freeze)
    for old in oldpins['pins']:
        if old['kind']=='source':
            p=ROOT/'scripts'/Path(old['path']).name;assert pin(p)['sha256']==old['sha256'];pins.append(pin(p))
    for lang in ('en','fi'):
        for ext in ('npz','bin'):
            expected=next(x for x in frozen['pins'] if x['path']==f'generated/pf1360/lm_{lang}.{ext}')
            copy(LANE/f'generated/rg1346/lm_{lang}.{ext}',G/f'lm_{lang}.{ext}',expected)
    replays=read(ROOT/'results/lnsrepair_1350_20261117/REPLAY.json')['rows']
    olddev=read(ROOT/'results/wrongcert_1364_20261117/PINS.json')['pins']
    for tag in ('en0','en1','fi0','fi1'):
        for sub in ('inputs','answers'):
            expected=next(x['expected'] for x in olddev if x.get('source')==str(LANE/f'generated/rg1346/{sub}/{tag}_r716.json'))
            copy(LANE/f'generated/rg1346/{sub}/{tag}_r716.json',G/sub/(tag+'.json'),expected)
        write(G/'states'/(tag+'_true.json'),dict(key=read(G/'answers'/(tag+'.json'))['key']))
    for row in replays:copy(LANE/row['state']['path'],G/'states'/(row['tag']+'.json'),row['state'])
    expected=read(ROOT/'results/lnsrepair_1350_20261117/ORACLE_en0_r716_s0.json')['output']
    copy(LANE/expected['path'],G/'outputs/SAVED_ORACLE.json',expected)
    timed(['clang++','-O3','-std=c++17',ROOT/'scripts/ln1350_refill.cpp','-o',G/'refill'],'build',120)
    built=pin(G/'refill');original=pin(LANE/'generated/ln1350/refill');assert built['sha256']==original['sha256']
    pins.extend([dict(kind='refill_source',**pin(ROOT/'scripts/ln1350_refill.cpp')),dict(kind='rebuilt',**built),dict(kind='lane1_binary',**original)])
    # Pin the unchanged1298 binary without accessing forbidden pf1360 storage.
    original=pin(LANE/'generated/ln1350/search');assert original['sha256']=='a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba';pins.append(original)
    write(R/'PINS.json',dict(status='PASS',base_commit='a2b702ed6',threshold=frozen['threshold'],pins=pins,no_sealed_or_eye_access=True))
    p=read(G/'inputs/en0.json');rng=random.Random(13659999);null=json.loads(json.dumps(p));attempts=[]
    for cr,ct in zip(null['crib'],null['ciphertext']):
        first=next(i for i,x in enumerate(cr) if x is None);original=ct[first:];suffix=original[:]
        for trial in range(100000):
            rng.shuffle(suffix)
            if suffix!=original and suffix[0]!=ct[first-1] and all(x!=y for x,y in zip(suffix,suffix[1:])):break
        else:raise RuntimeError('NULL_SHUFFLE_FAILED')
        ct[first:]=suffix;attempts.append(trial+1)
    write(G/'inputs/null_en0.json',null)
    write(R/'NULL.json',dict(seed=13659999,input=pin(G/'inputs/null_en0.json'),matched=pin(G/'inputs/en0.json'),attempts=attempts,prefixes_intact=True,suffix_multisets_preserved=True,no_adjacent_repeats=True))
    checkpoint('SETUP',status='PASS')

def tiny_brute():
    """Repeat the exhaustive toy comparison inside one timed/reaped child."""
    common();p=read(G/'inputs/tiny.json');key=read(G/'states/tiny.json')['key'];n=p['n'];a=p['a'];rs=p['readers']
    rows=[[list(t) for t in itertools.permutations(range(n)) if defect(t) in (0,2) and all((t[r]+1)%n!=rs[x] for r in rs)] for x in (1,2)]
    got={tuple(f) for f in read(G/'outputs/TINY.json')['solutions']};wanted=set();trials=0
    for names in itertools.permutations(key['q'][:3]):
        q=key['q'][:];q[:3]=names
        for t1,t2 in itertools.product(*rows):
            trials+=1;k=dict(q=q,T=[list(range(n)),t1,t2])
            if all(encrypt([r[:3]],k,n,a)[0]==ct[:3] for r,ct in zip(p['crib'],p['ciphertext'])):wanted.add(tuple((v+1)%n for row in k['T'] for v in row)+tuple(q))
    assert got==wanted and trials==102966 and len(got)==23
    write(R/'TINY_CHILD.json',dict(status='PASS',candidates=trials,completions=len(got),exact_sets_equal=True,timed_child=True))

def stage0():
    clock('stage0_correctness');common()
    # Same seven-card brute-force check as1350, with exact set agreement.
    n,a=7,3;rs=readers(n,a);rows=[]
    for x in (1,2):rows.append([list(p) for p in itertools.permutations(range(n)) if defect(p) in (0,2) and all((p[r]+1)%n!=rs[x] for r in rs)])
    rng=random.Random(135000);key=dict(q=list(range(n)),T=[list(range(n)),rng.choice(rows[0]),rng.choice(rows[1])]);rng.shuffle(key['q'])
    text=[[1,2,1,0,2,1],[2,1,0,1,2,0]];p=dict(n=n,a=a,readers=rs,language='en',crib=[r[:3]+[None]*3 for r in text],ciphertext=encrypt(text,key,n,a))
    write(G/'inputs/tiny.json',p);write(G/'states/tiny.json',dict(key=key))
    cfg=dict(tag='TINY',packet=str((G/'inputs/tiny.json').relative_to(ROOT)),state=str((G/'states/tiny.json').relative_to(ROOT)),B=[1,2],N=[0,1,2],cap=120,keepall=True)
    refill(cfg,'CHECKS');data=read(G/'outputs/TINY.json');assert data['status']=='ALL'
    timed([PY,'-B',__file__,'tiny_brute'],'tiny_brute',45)
    write(R/'TINY.json',read(R/'TINY_CHILD.json'))
    rounds=[]
    for tag in ('en0','en1','fi0','fi1'):
        vp=G/'inputs'/(tag+'_ROUNDTRIP.json');rp=G/'outputs'/(tag+'_ROUNDTRIP.json')
        write(vp,dict(packet=str(G/'inputs'/(tag+'.json')),answer=str(G/'answers'/(tag+'.json')),roundtrip=True,report=str(rp)))
        timed([PY,'-B',__file__,'verify',vp],tag+'_roundtrip',45);rounds.append(dict(tag=tag,**read(rp)))
    old=read(ROOT/'results/lnsrepair_1350_20261117/ORACLE_en0_r716_s0.json')
    cfg=dict(tag='ORACLE_REPLAY',plant='en0',packet=str((G/'inputs/en0.json').relative_to(ROOT)),state=str((G/'states/en0_r716_s0.json').relative_to(ROOT)),answer=str((G/'answers/en0.json').relative_to(ROOT)),B=old['B'],N=old['N'],cap=300,expected_certificate=str(G/'outputs/SAVED_ORACLE.json'))
    row=refill(cfg,'CHECKS');assert row['exact_saved_certificate_reproduced'] and row['certified_best']['correct']==1015
    checkpoint('STAGE0',status='PASS',roundtrips=rounds,toy=pin(R/'TINY.json'),oracle=row)

def freeze():
    assert read(R/'STAGE0.json')['status']=='PASS' and read(R/'TINY_CHILD.json')['status']=='PASS';clock('stage1_freeze')
    cases=[]
    for plant in ('en0','fi0'):
        p=read(G/'inputs'/(plant+'.json'));counts=collections.Counter(x for row in p['crib'] for x in row if x is not None)
        for k in (16,19,22,24,25,27):
            for j in range(4):
                seed=13650000+(plant=='fi0')*10000+k*10+j
                B=sorted(random.Random(seed).sample(range(27),k)) if j<3 else sorted(sorted(range(27),key=lambda x:(-counts[x],x))[:k])
                cases.append(dict(tag=f'{plant}_k{k}_{j}',plant=plant,k=k,kind='random' if j<3 else 'most_used_known',seed=seed,B=B,N=list(range(29)),cap=50 if k<=22 else 100,packet=str((G/'inputs'/(plant+'.json')).relative_to(ROOT)),state=str((G/'states'/(plant+'_true.json')).relative_to(ROOT)),answer=str((G/'answers'/(plant+'.json')).relative_to(ROOT))))
    write(R/'LADDER_FREEZE.json',dict(utc=utc(),cases=cases,uniform_cap_factor=1/12,requested_caps=[600,1200],actual_caps=[50,100],worst_case_refill_seconds=3600,rationale='Reserve4500s blind LNS+1500s changed-budget control, correctness replay, generation and closeout inside10800s.',row_population=list(range(27)),identity_row_still_forced_by_model=True,all_names_blank=29,kmax='largest k with >=2/3 random sets certified and accuracy>=.98 per plant',climb='next k only if at least one of four preceding sets certified on that plant',accept_rule=pin(ROOT/'scripts/pf1360_common.py'),threshold=-2.46,binary=pin(G/'refill'),sources=[pin(Path(__file__))]))
    checkpoint('FROZEN',status='PASS',freeze=pin(R/'LADDER_FREEZE.json'))

def ladder():
    clock('stage1_before');fr=read(R/'LADDER_FREEZE.json');assert pin(G/'refill')==fr['binary'];rows=[];per={}
    for plant in ('en0','fi0'):
        climb=True
        for k in (16,19,22,24,25,27):
            if not climb:break
            group=[]
            for cfg in [c for c in fr['cases'] if c['plant']==plant and c['k']==k]:group.append(refill(cfg))
            rows.extend(group);climb=any(r.get('certified_completions',0)>0 for r in group)
            checkpoint('PROGRESS_'+plant+'_k'+str(k),status='PASS',rows=group,climb=climb)
        certified=[k for k in (16,19,22,24,25,27) if sum(r['plant']==plant and r['k']==k and r['kind']=='random' and r['outcome']=='CERTIFIED_CORRECT' for r in rows)>=2]
        per[plant]=dict(k_max=max(certified) if certified else None,tested_k=sorted(set(r['k'] for r in rows if r['plant']==plant)),largest_any_certified=max([r['k'] for r in rows if r['plant']==plant and r.get('certified_completions',0)>0],default=None))
    go=any((x['k_max'] or 0)>=22 for x in per.values());full=any(r['k']==27 and r['outcome']=='CERTIFIED_CORRECT' for r in rows)
    checkpoint('STAGE1',status='GO' if go else 'STOP',plants=per,full_blank_correct=full,rows=rows,stage2_eligible=go,stage3_eligible=full)

def lns_freeze():
    """Only usable after the predeclared capacity trigger; no selectors."""
    s=read(R/'STAGE1.json');assert s['stage2_eligible'];clock('stage2_freeze')
    k=max(x['k_max'] or 0 for x in s['plants'].values())
    cases=[dict(plant=p,state=f'{p}_r716_s1',packet=p,seed=13657000+i,cap=1500) for i,p in enumerate(('en0','en1'))]
    cases.append(dict(plant='null',state='en0_r716_s1',packet='null_en0',seed=13657002,cap=1500))
    write(R/'LNS_FREEZE.json',dict(utc=utc(),k=k,refill_cap=50 if k<=22 else 100,cases=cases,rows='uniform sample without replacement from all27 row IDs independently each draw',names='1350 name_block: selected-letter emissions and prefix-dispute name slots',accept='unchanged1360 exact nine-message legal certificate and suffix mean>=-2.46; retain original start until accepted; no annealer between draws',success='at least one EN accepted at>=.98 accuracy, null neither certified nor accepted',changed_budget_control=dict(state='en0_r716_s1',cap=1500,seed=13657999),source=pin(Path(__file__))))

def lns():
    f=read(R/'LNS_FREEZE.json');assert pin(Path(__file__))==f['source'];clock('stage2_before');common()
    defs(ROOT/'scripts/ln1350_lns.py',{'name_block'},globals());results=[]
    for case in f['cases']:
        beg=awake();rng=random.Random(case['seed']);p=read(G/'inputs'/(case['packet']+'.json'));key=read(G/'states'/(case['state']+'.json'))['key'];draws=[]
        while case['cap']-(awake()-beg)>50:
            remain=case['cap']-(awake()-beg);B=sorted(rng.sample(range(27),f['k']));N=name_block(p,key,B)
            cfg=dict(tag=f'LNS_{case["plant"]}_{len(draws):03d}',plant=case['plant'],kind='blind',packet=str((G/'inputs'/(case['packet']+'.json')).relative_to(ROOT)),state=str((G/'states'/(case['state']+'.json')).relative_to(ROOT)),B=B,N=N,cap=min(f['refill_cap'],remain-46),seed=case['seed']+len(draws))
            if case['plant']!='null':cfg['answer']=str((G/'answers'/(case['plant']+'.json')).relative_to(ROOT))
            row=refill(cfg,'LNS');draws.append(row)
            if row.get('certified_best',{}).get('accept_rule',{}).get('accepted'):break
        accepted=[r for r in draws if r.get('certified_best',{}).get('accept_rule',{}).get('accepted')]
        results.append(dict(plant=case['plant'],draws=len(draws),accepted=bool(accepted),correct=accepted[0]['certified_best'].get('correct') if accepted else None,any_certificate=any(r.get('certified_completions',0)>0 for r in draws),seconds=awake()-beg))
        checkpoint('LNS_'+case['plant'],**results[-1])
    # The historical arms had900s; rerun exactly one plain continuation at1500s.
    defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals());shutil.copyfile(LANE/'generated/ln1350/search',G/'search')
    assert pin(G/'search')['sha256']=='a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba'
    control=f['changed_budget_control'];p=read(G/'inputs/en0.json');key=read(G/'states'/(control['state']+'.json'))['key'];ip=G/'inputs/CONTROL.native';op=G/'outputs/CONTROL.native';warm=G/'inputs/CONTROL.warm';native_input(p,ip);warm.write_text(' '.join(map(str,key['q']+sum(key['T'],[])))+'\n')
    run=timed([G/'search',ip,G/'lm_en.bin',op,1498.5,control['seed'],warm],'plain_control',1500);out=parse(op)
    wrapped=G/'outputs/CONTROL.json';write(wrapped,dict(best=dict(q=out['key']['q'],T=out['key']['T'],**{k:v for k,v in out.items() if k!='key'})))
    vp=G/'inputs/CONTROL_VERIFY.json';rp=G/'outputs/CONTROL_VERIFIED.json';write(vp,dict(packet=str(G/'inputs/en0.json'),answer=str(G/'answers/en0.json'),output=str(wrapped),report=str(rp)))
    timed([PY,'-B',__file__,'verify',vp],'control_verify',45);c=read(rp);null=next(x for x in results if x['plant']=='null');go=any(x['plant']!='null' and x['accepted'] and x['correct']>=1007 for x in results) and not null['accepted'] and not null['any_certificate']
    checkpoint('STAGE2',status='GO' if go else 'STOP',results=results,control=dict(**c,**run),historical_plain_continuation='0/6 at900s; one changed-budget1500s rerun above')

if __name__=='__main__':
    if sys.argv[1]=='verify':verify(sys.argv[2])
    else:globals()[sys.argv[1]]()
