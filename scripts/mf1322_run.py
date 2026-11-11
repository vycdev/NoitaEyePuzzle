"""MOVESFIRST1322: synthetic card-puzzle beam and move-only search controls."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS'):
    os.environ[k] = '1'
import ast, collections, ctypes, datetime as dt, hashlib, itertools, json, math, random, shutil, subprocess, time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/mf1322'; R=ROOT/'results/movesfirst_1322_20261111'
OG=ROOT/'generated/tx1320'; TC=ROOT/'generated/tc1309'
START=dt.datetime.fromisoformat('2026-11-11T14:54:18+00:00'); LIMIT=12600
PY='/Users/vycdev/eyeloop/venv/bin/python'; L=[98,102,117,101,136,123,118,119,113]
for d in ('tmp','cache','inputs','answers','outputs'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);tmp=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest());tmp.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def event(n,x):
    with (R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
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
    nn=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef))and n.name in names]
    assert {n.name for n in nn}==set(names);exec(compile(ast.Module(body=nn,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'})
base_certificate=certificate
defs(ROOT/'scripts/tq1283_child.py',{'parse'})
defs(ROOT/'scripts/ti1301_run.py',{'violations','native_input'})
def certificate(p,key,text):return base_certificate(p,key,text)and not violations(text,p['ties'])
def keyfile(path,key):Path(path).write_text(' '.join(map(str,key['q']+sum(key['T'],[])))+'\n')
def batch(calls):
    assert len(calls)<=2;jobs=[]
    try:
        for args,tag,cap in calls:
            clock('launch_'+tag,True);fd=(G/'tmp'/(tag+'.log')).open('w');beg=time.monotonic()
            c=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT)
            event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,args=list(map(str,args)),cap=cap));jobs.append((tag,c,fd,beg,cap))
        for tag,c,fd,beg,cap in jobs:c.wait(timeout=max(1,cap-(time.monotonic()-beg)))
    finally:
        for tag,c,fd,beg,cap in jobs:
            if c.poll()is None:c.kill();c.wait()
            fd.close();event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,seconds=time.monotonic()-beg))
    for tag,c,fd,beg,cap in jobs:assert c.returncode==0,(tag,c.returncode,(G/'tmp'/(tag+'.log')).read_text()[-2000:])
def child(args,tag,cap=60):batch([(args,tag,cap)])
def metrics(p,o,a):
    correct=sum(x==y for rr,tt in zip(a['plaintext'],o['plaintext'])for x,y in zip(rr,tt))
    cert=certificate(p,o['key'],o['plaintext'])
    return dict(correct=correct,names=sum(x==y for x,y in zip(a['key']['q'],o['key']['q'])),moves=sum(x==y for x,y in zip(a['key']['T'],o['key']['T'])),certificate=cert,pass_rule=cert and correct>=1007)
def setup():
    priority();clock('stage0_restore_before',True)
    dump('START',dict(start_utc=START.isoformat(),hard_awake_seconds=LIMIT,initial_free_bytes=127200000*1024,workers=2,synthetic_only=True,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),owned=['scripts/mf1322*','generated/mf1322','results/movesfirst_1322_20261111','notes/MOVESFIRST_20261111.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','research map outputs'],input_allowlist=['generated/tx1320 exact inherited code, tables, basin and plant files','generated/tc1309/inputs/en_25_NONE_1309001.json','generated/tc1309/inputs/fi_25_NONE_1309001.json','generated/tc1309/inputs/positive1.json','named historical reports and receipts','inherited model scripts','ledger/map and pending rows'],forbidden=['Eye inputs','private fixture','generated/hw1321','heavymove_1321','generated/ip1319','idprior_1319','tctime1298 clone']))
    pins=[]
    for name in ('search','search.cpp','lm_en.bin','lm_fi.bin','lm_en.npz','lm_fi.npz'):
        shutil.copyfile(OG/name,G/name);pins.append(pin(OG/name))
    os.chmod(G/'search',0o755)
    for la in ('en','fi'):
        for folder in ('inputs','answers'):
            src=OG/folder/f'p29_{la}.json';shutil.copyfile(src,G/folder/src.name);pins.append(pin(src))
        src=TC/'inputs'/f'{la}_25_NONE_1309001.json';shutil.copyfile(src,G/'inputs'/f'{la}_25.json');pins.append(pin(src))
        a=read(G/f'answers/p29_{la}.json');keyfile(G/f'answers/true_{la}.warm',a['key'])
    shutil.copyfile(TC/'inputs/positive1.json',G/'inputs/en_75.json');pins.append(pin(TC/'inputs/positive1.json'))
    rows=[]
    for la in ('en','fi'):
        p=read(G/f'inputs/{la}_25.json');stem=G/'outputs'/f'roundtrip_{la}';native_input(p,str(stem)+'.in')
        child([G/'search',str(stem)+'.in',G/f'lm_{la}.bin',str(stem)+'.out',0,1309001,G/f'answers/true_{la}.warm'],'roundtrip_'+la)
        o=parse(str(stem)+'.out');a=read(G/f'answers/p29_{la}.json');mt=metrics(p,o,a);assert mt['correct']==1027 and mt['certificate'];rows.append(dict(language=la,**mt))
    dump('RESTORE',dict(pins=pins,roundtrips=rows,unchanged_binary=pin(G/'search')['sha256']==pin(OG/'search')['sha256']))
    p=read(OG/'inputs/basin_en_names.json');shutil.copyfile(OG/'outputs/basin_en_names.warm',G/'outputs/basin_en_names.warm');write(G/'inputs/basin_en_names.json',p)
    native_input(p,G/'outputs/basin_en_names.in')
    child([G/'search',G/'outputs/basin_en_names.in',G/'lm_en.bin',G/'outputs/basin_en_names.initial',0,1309001,G/'outputs/basin_en_names.warm'],'basin_initial')
    initial=parse(G/'outputs/basin_en_names.initial');assert metrics(p,initial,read(G/'answers/p29_en.json'))['correct']==392
    clock('stage0_basin_before')
    child([G/'search',G/'outputs/basin_en_names.in',G/'lm_en.bin',G/'outputs/basin_en_names.native',-8392960,1309001,G/'outputs/basin_en_names.warm'],'basin_reproduction',2400)
    dump('SEAL_BASIN',dict(outputs=[pin(G/'outputs/basin_en_names.native')]))
    o=parse(G/'outputs/basin_en_names.native');old=parse(OG/'outputs/basin_en_names.native');assert o==old
    mt=metrics(p,o,read(G/'answers/p29_en.json'));assert mt['correct']==1027 and mt['certificate']
    dump('BASIN',dict(status='PASS',start_correct=392,**mt,proposals=o['proposals'],exact_native_output=True));clock('stage0_restore_checkpoint')
def beam_input(p,path):
    z=[p['n'],p['a'],len(p['ciphertext']),*p['readers']]
    for ct,cr in zip(p['ciphertext'],p['crib']):z.extend([len(ct),*ct,*[-1 if x is None else x for x in cr]])
    Path(path).write_text(' '.join(map(str,z))+'\n')
def beam_parse(path):
    z=iter(Path(path).read_text().split());assert next(z)=='MF1322'and next(z)=='1'
    n,a,m,depth,complete=[int(next(z))for _ in range(5)];objective,lm=[float(next(z))for _ in range(2)]
    known,proposals,accepted=[int(next(z))for _ in range(3)];seconds=float(next(z));branches=int(next(z))
    key=dict(q=[int(next(z))for _ in range(n)],T=[[int(next(z))for _ in range(n)]for _ in range(a)])
    pt=[[int(next(z))for _ in range(int(next(z)))]for _ in range(m)];assert next(z,None)is None
    return dict(key=key,plaintext=pt,depth=depth,complete=bool(complete),objective=objective,lm=lm,known=known,proposals=proposals,accepted=accepted,seconds=seconds,branches=branches)
def beam_call(p,key,tag,width=128,cap=0,seed=1322001,temp=8):
    stem=G/'outputs'/tag;beam_input(p,str(stem)+'.in');keyfile(str(stem)+'.warm',dict(q=list(range(p['n'])),T=key['T']))
    child([G/'beam',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.out',cap,width,seed,str(stem)+'.warm',temp],tag,max(30,cap+10))
    dump('SEAL_'+tag,dict(outputs=[pin(str(stem)+'.out')]))
    return beam_parse(str(stem)+'.out')
def lm_score(text,table):
    score=0.
    for row in text:
        for t,x in enumerate(row):
            order=min(4,t+1);off=sum(27**k for k in range(1,order));ix=0
            for v in row[t-order+1:t+1]:ix=ix*27+v
            score+=table[off+ix]
    return score
def beam_checks():
    priority();clock('stage0_beam_before',True)
    child(['clang++','-O3','-std=c++17',ROOT/'scripts/mf1322_beam.cpp','-o',G/'beam'],'compile_beam',120)
    import array
    lp=array.array('d');lp.frombytes((G/'lm_en.bin').read_bytes())
    # A complete reduced oracle explicitly loops over all 5! namings and 3^6 texts.
    n=5;a=3;rs=readers(n,a);rng=random.Random(1322000);id=list(range(n));rows={}
    for j in (1,2):
        rows[j]=[list(t)for t in itertools.permutations(range(n))if defect(t)in(0,2)and all((t[r]+1)%n!=rs[j]for r in rs)]
    key=dict(q=rng.sample(range(n),n),T=[id,rng.choice(rows[1]),rng.choice(rows[2])]);pt=[[1,2,0],[2,1,0]];ct=encrypt(pt,key,n,a)
    alltexts=[[[*z[:3]],[*z[3:]]]for z in itertools.product(range(a),repeat=6)]
    # Exact ciphertext-compatible pairs, enumerating texts rather than using the beam.
    compatible=[];trials=0
    for q in itertools.permutations(range(n)):
        k=dict(q=list(q),T=key['T'])
        for text in alltexts:
            trials+=1
            if encrypt(text,k,n,a)==ct:compatible.append((lm_score(text,lp),text,k))
    checks=[]
    for mask in (0,1,2):
        cr=[[None]*3 for _ in range(2)]
        if mask:cr[0][0]=pt[0][0]
        if mask==2:cr=[r[:]for r in pt]
        p=dict(n=n,a=a,readers=rs,ciphertext=ct,crib=cr,language='en',ties=[[[b,t]]for b in range(2)for t in range(3)])
        oracle=[v for v in compatible if all(x is None or x==y for r,s in zip(cr,v[1])for x,y in zip(r,s))]
        best=max(v[0]for v in oracle);o=beam_call(p,key,'toy_'+str(mask),4096)
        assert o['complete']and abs(o['lm']-best)<1e-9 and certificate(p,o['key'],o['plaintext'])
        assert any(v[1]==o['plaintext']and abs(v[0]-best)<1e-9 for v in oracle)
        used=set()
        for row in o['plaintext']:
            d=id[:]
            for x in row:
                used.add(d[rs[x]]);d=[d[(v+1)%n]for v in key['T'][x]]
        assert any(v[1]==o['plaintext']and all(v[2]['q'][r]==o['key']['q'][r]for r in used)for v in oracle)
        checks.append(dict(mask=mask,compatible_pairs=len(oracle),score=best,beam_width=4096,status='PASS'))
    dump('TOY',dict(status='PASS',cards=5,letters=3,explicit_key_text_pairs=trials,masks=checks))
    full=[];ceilings=[]
    for la in ('en','fi'):
        p=read(G/f'inputs/{la}_25.json');ans=read(G/f'answers/p29_{la}.json');whole=dict(p,crib=ans['plaintext'])
        o=beam_call(whole,ans['key'],'whole_'+la);assert o['plaintext']==ans['plaintext']and o['key']['q']==ans['key']['q']and certificate(whole,o['key'],o['plaintext'])
        full.append(dict(language=la,correct=1027,names=29,certificate=True))
    for width in (128,1024):
        rows=[]
        for la in ('en','fi'):
            p=read(G/f'inputs/{la}_25.json');ans=read(G/f'answers/p29_{la}.json');o=beam_call(p,ans['key'],f'ceiling_{la}_{width}',width)
            rows.append(dict(language=la,width=width,depth=o['depth'],complete=o['complete'],**metrics(p,o,ans)))
        ceilings.extend(rows);dump('CEILING',dict(rows=ceilings))
        if any(r['correct']>=1007 and r['certificate']for r in rows):break
    passed=any(r['correct']>=1007 and r['certificate']for r in rows)
    dump('BEAM_CHECKS',dict(status='PASS',toy=read(R/'TOY.json'),whole_text=full,ceilings=ceilings,width=width,ceiling_gate=passed,clock_order='Increasing clock t, then body b. Every body has its own reset deck; all share an injective origin-to-glyph naming. Supplied letters are exact constraints. Missing names are completed arbitrarily only on save.',objective='64 per clash-free emitted character +20 per supplied-letter match + unchanged inherited conditional 1-4gram LM. Clashes always forbidden. A dead beam returns its deepest surviving prefix, with unvisited text=-1.'))
    clock('stage0_beam_checkpoint');print(json.dumps(read(R/'BEAM_CHECKS.json')),flush=True)
def legal_catalogue(p):
    n=p['n'];rs=p['readers'];id=list(range(n));cat=[[]for _ in range(p['a'])]
    allrows=[id[:]]
    for u,v,w in itertools.combinations(range(n),3):
        for images in ((v,w,u),(w,u,v)):
            t=id[:]
            for x,y in zip((u,v,w),images):t[x]=y
            allrows.append(t)
    for u,v,w,z in itertools.combinations(range(n),4):
        for images in ((v,u,z,w),(w,z,u,v),(z,w,v,u)):
            t=id[:]
            for x,y in zip((u,v,w,z),images):t[x]=y
            allrows.append(t)
    assert len(allrows)==78562
    for j in range(p['a']):cat[j]=[t for t in allrows if all((t[r]+1)%n!=rs[j]for r in rs)]if j else[id]
    return cat
def corrupt(p,key,k,seed,cat):
    key=json.loads(json.dumps(key));rng=random.Random(seed);letters=rng.sample(range(1,p['a']),k)
    for j in letters:
        choices=[t for t in cat[j]if t!=key['T'][j]];key['T'][j]=rng.choice(choices)[:]
    assert legal(key,p['n']);return key,letters
def calibration():
    priority();clock('stage1_calibration_before',True);assert read(R/'BEAM_CHECKS.json')['ceiling_gate']
    p=read(G/'inputs/en_75.json');a=read(G/'answers/p29_en.json');cat=legal_catalogue(p)
    start,letters=corrupt(p,a['key'],8,132275,cat)
    plan=dict(utc=utc(),source='1309 positive1, EN75%',corrupted_letters=letters,corruption_seed=132275,beam_width=128,temperatures=[8,64],calibration_seconds=60,call_seconds=300,reheat_seconds=30,cooling_ratio=.025,random_row_probability=.35,proposal='Change one of26 variable moves;35% exact uniformly selected legal endpoint;65% conjugation by one random transposition with80 retries, then endpoint fallback. Reject exact score ties to preserve untouched start moves.',objective=read(R/'BEAM_CHECKS.json')['objective'],selection='Highest completed depth, then inherited LM, then lower temperature. No25% outer search results consulted.')
    dump('CALIBRATION_PLAN',plan);rows=[]
    for temp in plan['temperatures']:
        o=beam_call(p,start,'cal_'+str(temp),128,60,132275,temp)
        rows.append(dict(temperature=temp,depth=o['depth'],objective=o['objective'],proposals=o['proposals'],**metrics(p,o,a)));dump('CALIBRATION',dict(rows=rows))
    choice=max(rows,key=lambda r:(r['depth'],r['objective'],-r['temperature']))
    dump('FREEZE',dict(utc=utc(),temperature=choice['temperature'],width=128,cap=300,plan=plan,calibration=rows,source=pin(ROOT/'scripts/mf1322_beam.cpp'),runner=pin(Path(__file__)),stage1_success='At least1007/1027 plus legal exact nine-body replay at k>=15 in at least one language, and higher correct-character count than unchanged control at k8 or15 in at least one matched cell.',stage2_success='2of4 certified at25%; dev only. Then10% one per language. No fresh cohort or owner-gate credit.'))
    clock('stage1_calibration_checkpoint');print(json.dumps(read(R/'FREEZE.json')),flush=True)
def stage0_checkpoint():
    clock('stage0_final_before');assert read(R/'BASIN.json')['status']=='PASS';assert read(R/'BEAM_CHECKS.json')['status']=='PASS'
    dump('STAGE0',dict(status='PASS',restore=read(R/'RESTORE.json'),basin=read(R/'BASIN.json'),beam=read(R/'BEAM_CHECKS.json')));clock('stage0_checkpoint')
def prepare_stage1():
    clock('stage1_prepare_before',True);assert read(R/'STAGE0.json')['status']=='PASS';f=read(R/'FREEZE.json');rows=[]
    assert pin(ROOT/'scripts/mf1322_beam.cpp')==f['source']
    for li,la in enumerate(('en','fi')):
        p=read(G/f'inputs/{la}_25.json');a=read(G/f'answers/p29_{la}.json');cat=legal_catalogue(p)
        for k in (3,8,15,26):
            seed=1322000+100*li+k;key,letters=corrupt(p,a['key'],k,seed,cat);tag=f'{la}_k{k}'
            beam_input(p,G/'inputs'/(tag+'.in'));write(G/'inputs'/(tag+'.json'),p)
            keyfile(G/'inputs'/(tag+'.warm'),dict(q=list(range(29)),T=key['T']))
            rows.append(dict(tag=tag,language=la,k=k,seed=seed,corrupted_letters=letters,start_moves=27-k,input=pin(G/'inputs'/(tag+'.json')),start=pin(G/'inputs'/(tag+'.warm'))))
            if k in (8,15):
                q=list(map(int,(OG/'outputs'/f'basin_{la}_names.warm').read_text().split()))[:29]
                key['q']=q;keyfile(G/'inputs'/(tag+'.control.warm'),key);native_input(p,G/'inputs'/(tag+'.control.in'))
                assert sum(x==y for x,y in zip(q,a['key']['q']))==(16 if la=='en' else 18)
        if la=='en':
            parent=read(G/'inputs/en_k8.json');null=json.loads(json.dumps(parent));rng=random.Random(1322999)
            for row in null['ciphertext']:rng.shuffle(row)
            write(G/'inputs/null_k8.json',null);beam_input(null,G/'inputs/null_k8.in');shutil.copyfile(G/'inputs/en_k8.warm',G/'inputs/null_k8.warm')
    dump('STAGE1_INPUTS',dict(rows=rows,null='Within-body ciphertext shuffle,seed1322999;all supplied letters and exact same k8 move start retained.',freeze=pin(R/'FREEZE.json')));clock('stage1_prepare_checkpoint')
def move_batch(*tags):
    f=read(R/'FREEZE.json');calls=[]
    for tag in tags:
        la='en'if tag.startswith('null')else tag.split('_')[0]
        calls.append(([G/'beam',G/'inputs'/(tag+'.in'),G/f'lm_{la}.bin',G/'outputs'/(tag+'.out'),f['cap'],f['width'],1322001,G/'inputs'/(tag+'.warm'),f['temperature']],tag,f['cap']+10))
    batch(calls);dump('SEAL_'+'_'.join(tags),dict(outputs=[pin(G/'outputs'/(tag+'.out'))for tag in tags]));rows=[]
    for tag in tags:
        p=read(G/'inputs'/(tag+'.json'));a=read(G/f'answers/p29_{p["language"]}.json');o=beam_parse(G/'outputs'/(tag+'.out'))
        r=dict(tag=tag,language=p['language'],depth=o['depth'],complete=o['complete'],proposals=o['proposals'],objective=o['objective'],**metrics(p,o,a));rows.append(r)
        if tag.startswith('null'):assert not r['certificate']
    dump('GRADE_'+'_'.join(tags),dict(rows=rows));clock('stage1_move_batch_checkpoint');print(json.dumps(rows),flush=True)
def control_batch(*tags):
    f=read(R/'FREEZE.json');calls=[]
    for tag in tags:
        la=tag.split('_')[0];calls.append(([G/'search',G/'inputs'/(tag+'.control.in'),G/f'lm_{la}.bin',G/'outputs'/(tag+'.control.out'),f['cap'],1309001,G/'inputs'/(tag+'.control.warm')],tag+'_control',f['cap']+10))
    batch(calls);dump('SEAL_control_'+'_'.join(tags),dict(outputs=[pin(G/'outputs'/(tag+'.control.out'))for tag in tags]));rows=[]
    for tag in tags:
        p=read(G/'inputs'/(tag+'.json'));a=read(G/f'answers/p29_{p["language"]}.json');o=parse(G/'outputs'/(tag+'.control.out'))
        rows.append(dict(tag=tag,language=p['language'],proposals=o['proposals'],**metrics(p,o,a)))
    dump('GRADE_control_'+'_'.join(tags),dict(rows=rows));clock('stage1_control_batch_checkpoint');print(json.dumps(rows),flush=True)
def stage1():
    clock('stage1_search_before',True);prepare_stage1()
    for k in (3,8,15,26):move_batch(f'en_k{k}',f'fi_k{k}')
    for k in (8,15):control_batch(f'en_k{k}',f'fi_k{k}')
    move_batch('null_k8')
    rows=[r for k in (3,8,15,26)for r in read(R/f'GRADE_en_k{k}_fi_k{k}.json')['rows']]
    controls=[r for k in (8,15)for r in read(R/f'GRADE_control_en_k{k}_fi_k{k}.json')['rows']]
    beat=any(r['correct']>c['correct']for r in rows for c in controls if r['tag']==c['tag'])
    passed=any(r['pass_rule']and int(r['tag'].split('k')[-1])>=15 for r in rows)and beat
    largest={la:max([int(r['tag'].split('k')[-1])for r in rows if r['language']==la and r['pass_rule']]or[0])for la in ('en','fi')}
    dump('STAGE1',dict(status='PASS'if passed else'FAIL',rows=rows,controls=controls,beats_control=beat,largest_k=largest,null=read(R/'GRADE_null_k8.json')['rows'],next_movesfirst_step_allowed=max(largest.values())>=8));clock('stage1_checkpoint')
def stage2():
    clock('stage2_before',True);s1=read(R/'STAGE1.json');f=read(R/'FREEZE.json')
    if s1['status']!='PASS':
        dump('STAGE2',dict(status='SKIPPED_RULE',reason='Stage1 did not certify at k>=15 and beat a matched control.',calls=0,passes=0));clock('stage2_rule_checkpoint');return
    tags=[]
    for li,la in enumerate(('en','fi')):
        p=read(G/f'inputs/{la}_25.json');cat=legal_catalogue(p);a=read(G/f'answers/p29_{la}.json')
        for si in (1,2):
            tag=f'scratch_{la}_{si}';rng=random.Random(1322300+li*10+si)
            key=dict(q=list(range(29)),T=[cat[j][rng.randrange(len(cat[j]))]for j in range(27)])
            write(G/'inputs'/(tag+'.json'),p);beam_input(p,G/'inputs'/(tag+'.in'));keyfile(G/'inputs'/(tag+'.warm'),key);tags.append(tag)
    rows=[]
    def run_tags(tt,seconds):
        calls=[]
        for tag in tt:
            p=read(G/'inputs'/(tag+'.json'));la=p['language']
            calls.append(([G/'beam',G/'inputs'/(tag+'.in'),G/f'lm_{la}.bin',G/'outputs'/(tag+'.out'),seconds,f['width'],1322001,G/'inputs'/(tag+'.warm'),f['temperature']],tag,seconds+10))
        batch(calls);dump('SEAL_'+'_'.join(tt),dict(outputs=[pin(G/'outputs'/(t+'.out'))for t in tt]));rr=[]
        for tag in tt:
            p=read(G/'inputs'/(tag+'.json'));a=read(G/f'answers/p29_{p["language"]}.json');o=beam_parse(G/'outputs'/(tag+'.out'));rr.append(dict(tag=tag,language=p['language'],depth=o['depth'],objective=o['objective'],**metrics(p,o,a)))
        return rr
    for i in (0,2):rows.extend(run_tags(tags[i:i+2],f['cap']));dump('STAGE2_PROGRESS',dict(rows=rows))
    doubles=[]
    if LIMIT-clock('stage2_double_budget')>2*f['cap']+600:
        # Selection uses the sealed score, never the planted character grade.
        selected=sorted(rows,key=lambda r:r['objective'],reverse=True)[:2];tt=[]
        for r in selected:
            old=r['tag'];tag=old+'_double';tt.append(tag)
            for suffix in ('.json','.in','.warm'):shutil.copyfile(G/'inputs'/(old+suffix),G/'inputs'/(tag+suffix))
        doubles=run_tags(tt,2*f['cap'])
    passes=sum(r['pass_rule']for r in rows);ten=[]
    if passes>=2:
        tt=[]
        for la in ('en','fi'):
            p=read(TC/'inputs'/f'{la}_10_NONE_1309001.json');cat=legal_catalogue(p);rng=random.Random(1322100+(la=='fi'));key=dict(q=list(range(29)),T=[rng.choice(cat[j])for j in range(27)])
            tag=f'ten_{la}';tt.append(tag);write(G/'inputs'/(tag+'.json'),p);beam_input(p,G/'inputs'/(tag+'.in'));keyfile(G/'inputs'/(tag+'.warm'),key)
        ten=run_tags(tt,f['cap'])
    dump('STAGE2',dict(status='PASS_DEV_ONLY'if passes>=2 else'FAIL',rows=rows,calls=4,passes=passes,doubled=doubles,ten_percent=ten,owner_gate_credit=0));clock('stage2_checkpoint')
if __name__=='__main__':globals()[sys.argv[1]](*sys.argv[2:])
