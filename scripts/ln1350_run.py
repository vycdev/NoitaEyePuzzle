"""LNSREPAIR1350: task-owned synthetic card-puzzle refills and checkpoints."""
import os,sys
sys.dont_write_bytecode=True
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):os.environ[name]='1'
import ast,collections,datetime as dt,hashlib,itertools,json,math,random,shutil,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/ln1350';R=ROOT/'results/lnsrepair_1350_20261117';OLD=ROOT/'generated/rg1346';PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz '
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
    source=Path(path).read_text()
    if Path(path).name=="tq1283_replay.py":source=source.replace('''np.load(G/f'lm_{packet["language"]}.npz')''', 'tables_for(packet["language"])')
    nodes=[n for n in ast.parse(source).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'parse','native_input'},globals())
import numpy as np
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'},globals())
def clock(stage,launch=False):
    elapsed=time.monotonic()-read(R/'START.json')['start_monotonic'];free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free));assert elapsed<14400
    if launch:assert free>=6*1024**3
    return elapsed

def checkpoint(label):
    clock('checkpoint_'+label)
    subprocess.run(['git','add','--','scripts/ln1350_run.py','scripts/ln1350_refill.cpp','scripts/ln1350_lns.py','results/lnsrepair_1350_20261117'],check=True)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
    subprocess.run(['git','diff','--cached','--check'],check=True)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:subprocess.run(['git','-c','pack.threads=1','commit','-m','LNSREPAIR1350: '+label],check=True)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_FAILED')

_TABLES={}
def tables_for(language):
    if language not in _TABLES:
        with np.load(G/f'lm_{language}.npz') as data:_TABLES[language]={k:data[k] for k in data.files}
    return _TABLES[language]
def lm_score(text,language='en'):
    tables=tables_for(language)
    return sum(float(tables[f'lp{min(t+1,4)}'][tuple(row[max(0,t-3):t+1])]) for row in text for t in range(len(row)))
def grade(p,ans,out):
    key=out['key'];text=out['plaintext'];assert legal(key,p['n'],p['a'])
    assert abs(lm_score(text,p.get('language','en'))-out['lm'])<1e-7
    return dict(certified=certificate(p,key,text),correct=sum(x==y for rr,ss in zip(text,ans['plaintext']) for x,y in zip(rr,ss)),names_right=sum(x==y for x,y in zip(key['q'],ans['key']['q'])),moves_right=sum(x==y for x,y in zip(key['T'],ans['key']['T'])),move_cells_right=sum(x==y for rr,ss in zip(key['T'],ans['key']['T']) for x,y in zip(rr,ss)),LM=out['lm'])
def asout(obj):
    return dict(key=dict(q=obj['q'],T=obj['T']),**{k:v for k,v in obj.items() if k not in ('q','T')})
def prefix(p):
    ids={():0};edges=[];obs=[]
    for crib,ct in zip(p['crib'],p['ciphertext']):
        w=();known=next((i for i,x in enumerate(crib) if x is None),len(crib))
        for i in range(known):
            x=crib[i];obs.append((ids[w],p['readers'][x],ct[i]))
            if i==known-1:continue
            ch=w+(x,)
            if ch not in ids:ids[ch]=len(ids);edges.append((ids[w],ids[ch],x))
            w=ch
    return len(ids),edges,obs

def serialize(cfg):
    p=read(ROOT/cfg['packet']);key=read(ROOT/cfg['state'])['key'];n=p['n'];a=p['a'];states,edges,obs=prefix(p)
    q=[-1 if r in cfg['N'] else v for r,v in enumerate(key['q'])];T=[[-1]*n if x in cfg['B'] else row for x,row in enumerate(key['T'])]
    lines=[' '.join(map(str,[n,a,4,cfg['cap']-1.5,0,cfg.get('seed',1350),0])), ' '.join(map(str,q))]
    lines.extend(' '.join(map(str,row)) for row in T)
    lines.append(f'{states} {len(edges)} {len(obs)}');lines.extend(' '.join(map(str,row)) for row in edges+obs);lines.append('0')
    lines.append(str(len(p['ciphertext'])))
    for ct,cr in zip(p['ciphertext'],p['crib']):lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in cr]])))
    lines.append(str(G/f'lm_{p.get("language","en")}.bin'));lines.append(str(int(cfg.get('keepall',False))))
    path=G/'inputs'/(cfg['tag']+'.txt');path.write_text('\n'.join(lines)+'\n');write(G/'inputs'/(cfg['tag']+'_CONFIG.json'),cfg)
    return path

def decode(flat,n,a):return dict(q=flat[a*n:],T=[[(v-1)%n for v in flat[x*n:(x+1)*n]] for x in range(a)])
def batch(configs):
    clock('batch_before');pending=list(configs);active=[];records=[]
    try:
        while pending or active:
            while pending and len(active)<2:
                cfg=pending.pop(0);clock('launch_'+cfg['tag'],True)
                op=G/'outputs'/(cfg['tag']+'.json');assert not op.exists()
                args=[str(G/'refill'),str(serialize(cfg)),str(op),'keys'];fd=(G/'tmp'/(cfg['tag']+'.log')).open('w')
                beg=time.monotonic();c=subprocess.Popen(args,stdout=fd,stderr=subprocess.STDOUT);active.append((c,cfg,fd,beg,op));event('CHILDREN',dict(event='launch',tag=cfg['tag'],pid=c.pid,cap=cfg['cap']))
            for item in active[:]:
                c,cfg,fd,beg,op=item;elapsed=time.monotonic()-beg
                if c.poll() is None and elapsed>=cfg['cap']-.5:c.kill()
                if c.poll() is None:continue
                c.wait();fd.close();active.remove(item);event('CHILDREN',dict(event='reap',tag=cfg['tag'],pid=c.pid,returncode=c.returncode,seconds=elapsed))
                assert c.returncode in (0,-9),(cfg['tag'],(G/'tmp'/(cfg['tag']+'.log')).read_text())
                data=read(op) if op.exists() else dict(status='CAPPED_NO_OUTPUT');event('SEALS',dict(tag=cfg['tag'],output=pin(op) if op.exists() else None))
                row={k:v for k,v in data.items() if k not in ('solutions','root_domains','best','certified_best')}
                row.update(tag=cfg['tag'],B=cfg['B'],N=cfg['N'],blank_rows=len(cfg['B']),blank_names=len(cfg['N']),seconds=elapsed,child_returncode=c.returncode,output=pin(op) if op.exists() else None)
                p=read(ROOT/cfg['packet'])
                for field in ('best','certified_best'):
                    if data.get(field):
                        out=asout(data[field]);assert legal(out['key'],p['n'],p['a'])
                        if p['a']==27:
                            proj=projection(p,out['key']);assert proj['text']==out['plaintext'];assert abs(proj['objective']-out['objective'])<1e-7
                            assert abs(lm_score(out['plaintext'],p.get('language','en'))-out['lm'])<1e-7
                        cert=certificate(p,out['key'],out['plaintext'])
                        if field=='certified_best':assert cert
                        row[field]=dict(certified=cert,objective=out['objective'],LM=out['lm'])
                        if cfg.get('answer'):row[field].update(grade(p,read(ROOT/cfg['answer']),out))
                write(R/(cfg['tag']+'.json'),row);records.append(row);print(json.dumps(row),flush=True)
            if active:time.sleep(.2)
    finally:
        for c,cfg,fd,beg,op in active:
            if c.poll() is None:c.kill()
            c.wait();fd.close();event('CHILDREN',dict(event='reap',tag=cfg['tag'],pid=c.pid,returncode=c.returncode,exception=True))
    return records

def setup():
    for name in ('tmp','cache','inputs','outputs','books','answers'):(G/name).mkdir(parents=True,exist_ok=True)
    (G/'.gitignore').write_text('*\n');R.mkdir(parents=True,exist_ok=True)
    if not (R/'START.json').exists():dump('START',dict(start_utc=utc(),start_monotonic=time.monotonic(),hard_cap_seconds=14400,free_bytes=shutil.disk_usage(ROOT).free,synthetic_only=True))
    clock('timed_refill_build_before',True);expected=pin(G/'refill')['sha256'] if (G/'refill').exists() else None;beg=time.monotonic()
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/ln1350_refill.cpp'),'-o',str(G/'refill')],check=True,timeout=120)
    if expected:assert pin(G/'refill')['sha256']==expected
    dump('BUILD',dict(status='PASS',source=pin(ROOT/'scripts/ln1350_refill.cpp'),binary=pin(G/'refill'),seconds=time.monotonic()-beg,hard_timeout_seconds=120,identical_to_tested_binary=bool(expected)))

def stage0a():
    clock('stage0_before',True)
    subprocess.run(['clang++','-O3','-std=c++17',str(ROOT/'scripts/tt1298_search.cpp'),'-o',str(G/'search')],check=True,timeout=120)
    expected='a90c465737f9954d8e80fa9544ddbcf3a50cc87503edd792f35f6e9814540fba';assert pin(G/'search')['sha256']==expected
    for language in ('en','fi'):
        for ext in ('npz','bin'):shutil.copyfile(OLD/f'lm_{language}.{ext}',G/f'lm_{language}.{ext}')
    replays=[]
    for row in map(json.loads,(ROOT/'results/rung716_1346_20261117/RUNS.jsonl').read_text().splitlines()):
        if row['language']!='en' or row['kind']!='development':continue
        assert pin(ROOT/row['output']['path'])==row['output'];out=read(ROOT/row['output']['path']);p=read(OLD/f'inputs/{row["input"]}.json');ans=read(OLD/f'answers/{row["input"]}.json')
        actual=grade(p,ans,out);assert all(actual[k]==row[k] for k in actual)
        proj=projection(p,out['key']);assert proj['text']==out['plaintext'];assert abs(proj['objective']-out['objective'])<1e-7
        replays.append(dict(tag=row['tag'],**actual,wrong_rows=[x for x in range(27) if out['key']['T'][x]!=ans['key']['T'][x]],wrong_names=[r for r in range(29) if out['key']['q'][r]!=ans['key']['q'][r]],input=pin(OLD/f'inputs/{row["input"]}.json'),answer=pin(OLD/f'answers/{row["input"]}.json'),state=row['output']))
    assert len(replays)==6
    dump('REPLAY',dict(status='PASS',binary=pin(G/'search'),rows=replays,LM=[pin(G/f'lm_{l}.{ext}') for l in ('en','fi') for ext in ('npz','bin')]))
    clock('stage0_replay_after');print(json.dumps(replays),flush=True)

def tiny():
    clock('tiny_before',True);n,a=7,3;rs=readers(n,a);rows=[]
    for x in (1,2):
        rows.append([list(p) for p in itertools.permutations(range(n)) if defect(p) in (0,2) and all((p[r]+1)%n!=rs[x] for r in rs)])
    rng=random.Random(135000);key=dict(q=list(range(n)),T=[list(range(n)),rng.choice(rows[0]),rng.choice(rows[1])]);rng.shuffle(key['q'])
    text=[[1,2,1,0,2,1],[2,1,0,1,2,0]];p=dict(n=n,a=a,readers=rs,language='en',crib=[r[:3]+[None]*3 for r in text],ciphertext=encrypt(text,key,n,a))
    pp=G/'inputs/tiny.json';sp=G/'inputs/tiny_state.json';write(pp,p);write(sp,dict(key=key))
    cfg=dict(tag='TINY',packet=str(pp.relative_to(ROOT)),state=str(sp.relative_to(ROOT)),B=[1,2],N=[0,1,2],cap=120,keepall=True)
    gotrow=batch([cfg])[0];data=read(G/'outputs/TINY.json');assert data['status']=='ALL'
    got={tuple(f) for f in data['solutions']};wanted=set();trials=0
    for names in itertools.permutations([key['q'][r] for r in cfg['N']]):
        q=key['q'][:]
        for r,v in zip(cfg['N'],names):q[r]=v
        for t1,t2 in itertools.product(*rows):
            trials+=1;k=dict(q=q,T=[list(range(n)),t1,t2])
            if all(encrypt([r[:3]],k,n,a)[0]==ct[:3] for r,ct in zip(text,p['ciphertext'])):wanted.add(tuple((v+1)%n for row in k['T'] for v in row)+tuple(q))
    assert got==wanted,(len(got),len(wanted))
    dump('TINY',dict(status='PASS',n=n,a=a,blank_rows=cfg['B'],blank_names=cfg['N'],legal_row_counts=list(map(len,rows)),all_candidates=trials,all_prefix_completions=len(got),exact_sets_equal=True,solver=gotrow))
    clock('tiny_after')

def witness():
    clock('witness_before');cfgs=[]
    for language in ('en','fi'):
        for i in range(2):
            p=OLD/f'inputs/{language}{i}_r716.json';ans=OLD/f'answers/{language}{i}_r716.json';key=read(ans)['key'];sp=G/f'inputs/witness_{language}{i}.json';write(sp,dict(key=key))
            B=sorted(random.Random(135010+i+10*(language=='fi')).sample(range(1,27),3))
            cfgs.append(dict(tag=f'WITNESS_{language}{i}',packet=str(p.relative_to(ROOT)),state=str(sp.relative_to(ROOT)),answer=str(ans.relative_to(ROOT)),B=B,N=[],cap=120))
    rows=batch(cfgs);assert all(r.get('certified_best',{}).get('correct')==1027 for r in rows)
    for cfg in cfgs:
        key=read(ROOT/cfg['answer'])['key'];data=read(G/'outputs'/(cfg['tag']+'.json'))
        flat=[(v+1)%29 for row in key['T'] for v in row]+key['q']
        assert len(data['root_domains'])==len(flat)
        assert all(mask&(1<<v) for mask,v in zip(data['root_domains'],flat))

    dump('STAGE0',dict(status='PASS',replay=pin(R/'REPLAY.json'),tiny=pin(R/'TINY.json'),witnesses=rows,source=pin(ROOT/'scripts/ln1350_refill.cpp'),binary=pin(G/'refill'),awake_seconds=clock('stage0_after')))
    checkpoint('Stage 0 correctness PASS')

def oracle():
    clock('stage1_before');assert read(R/'STAGE0.json')['status']=='PASS';cfgs=[]
    for plus in (False,True):
        for i,row in enumerate(read(R/'REPLAY.json')['rows']):
            B=row['wrong_rows'][:]
            if plus:B=sorted(B+random.Random(135100+i).sample([x for x in range(1,27) if x not in B],3))
            cfgs.append(dict(tag='ORACLE_'+row['tag']+('_PLUS3' if plus else ''),packet=row['input']['path'],state=row['state']['path'],answer=row['answer']['path'],B=B,N=row['wrong_names'],cap=300))
    rows=batch(cfgs);base=[r for r in rows if not r['tag'].endswith('PLUS3')];k=sum(r.get('certified_best',{}).get('certified',False) for r in base)
    dump('STAGE1',dict(status='GO' if k>=3 else 'STOP',oracle_certified=k,runs=6,plus3_certified=sum(r.get('certified_best',{}).get('certified',False) for r in rows if r['tag'].endswith('PLUS3')),rows=rows,diagnosis_only=True,awake_seconds=clock('stage1_after')))
    checkpoint('Stage 1 oracle '+('GO' if k>=3 else 'STOP'))

if __name__=='__main__':globals()[sys.argv[1]]()
