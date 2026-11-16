"""DATATEMPER 1336: synthetic practice puzzles; two timed native children.

Run: python -B scripts/dt1336_run.py stage0 | tune | pilot | dev | finish.
The solver never opens answers. Evaluation follows output sealing.
"""
import os, sys
sys.dont_write_bytecode=True
for name in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):
    os.environ[name]='1'
import ast, collections, ctypes, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
import numpy as np
from scipy.optimize import linear_sum_assignment
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/dt1336';R=ROOT/'results/datatemper_1336_20261116'
OG=ROOT/'generated/tc1309';OR=ROOT/'results/tcchron2_1309_20261111';OLD=ROOT/'results/tcladder_1283_20261110/v2'
START=dt.datetime.fromisoformat('2026-11-16T18:58:50+00:00');LIMIT=10800;PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz ';L=[98,102,117,101,136,123,118,119,113]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
for d in ('tmp','cache','inputs','answers','outputs'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n')
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);z=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(z),sha256=hashlib.sha256(z).hexdigest())
def event(n,x):
    with (R/(n+'.jsonl')).open('a')as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,launch=False,**kw):
    origin=R/'CLOCK_ORIGIN.json'
    if not origin.exists():write(origin,dict(monotonic=time.monotonic(),initial_charge=(dt.datetime.now(dt.timezone.utc)-START).total_seconds(),utc=utc(),policy='Conservatively charge all UTC time before this anchor, then monotonic elapsed; user states Mac never sleeps.'))
    anchor=read(origin);elapsed=anchor['initial_charge']+time.monotonic()-anchor['monotonic'];free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free,**kw));assert elapsed<LIMIT,'THREE_HOUR_LIMIT'
    if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def defs(path,names,ns=None):
    nodes=[x for x in ast.parse(Path(path).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef))and x.name in names]
    assert {x.name for x in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals()if ns is None else ns)
defs(ROOT/'scripts/tq1283_common.py',{'normalize','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'})
base_certificate=certificate
defs(ROOT/'scripts/tq1283_child.py',{'parse'})
defs(ROOT/'scripts/ti1301_run.py',{'violations','propagated','native_input'})
defs(ROOT/'scripts/tq1283_model.py',{'source','Union'})
defs(ROOT/'scripts/tc1309_run.py',{'setup_soft','soft_api'})
def certificate(p,key,text):return base_certificate(p,key,text)and not violations(text,p['ties'])
def keyfile(path,key):Path(path).write_text(' '.join(map(str,key['q']+sum(key['T'],[])))+'\n')
def priority():
    try:os.nice(10)
    except PermissionError:pass
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos:qos(9,0)
def active():
    live={}
    for line in (R/'CHILDREN.jsonl').read_text().splitlines()if(R/'CHILDREN.jsonl').exists()else[]:
        x=json.loads(line)
        if x['event']=='launch':live[x['pid']]=x
        elif x['event']=='reap':live.pop(x['pid'],None)
    return live
def batch(jobs,cap=1800):
    assert len(jobs)<=2 and not active();cs=[];receipts=[]
    try:
        for tag,args in jobs:
            clock('launch_'+tag,True);fd=(G/'tmp'/(tag+'.log')).open('w');beg=time.monotonic()
            c=subprocess.Popen(list(map(str,args)),stdout=fd,stderr=subprocess.STDOUT)
            event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,args=list(map(str,args)),cap=cap));cs.append((tag,c,fd,beg))
        for tag,c,fd,beg in cs:
            capped=False
            try:rc=c.wait(timeout=max(1,min(cap-(time.monotonic()-beg),LIMIT-clock('child_deadline')-180)))
            except subprocess.TimeoutExpired:capped=True;c.kill();rc=c.wait()
            fd.close();row=dict(event='reap',tag=tag,pid=c.pid,returncode=rc,reaped=True,capped=capped,seconds=time.monotonic()-beg)
            event('CHILDREN',row);receipts.append(row)
    finally:
        for tag,c,fd,beg in cs:
            if c.poll()is None:c.kill();c.wait();event('CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=c.returncode,reaped=True,capped=True,seconds=time.monotonic()-beg))
            fd.close()
    for r in receipts:
        assert r['returncode']==0 or r['capped'],(r,(G/'tmp'/(r['tag']+'.log')).read_text()[-3000:])
    clock('batch_checkpoint',tags=[x[0]for x in jobs]);return receipts
def child(args,tag,cap=120):
    row=batch([(tag,args)],cap)[0];assert not row['capped'];return row
def initial(p,wp,stem):
    native_input(p,str(stem)+'.in');child([G/'base',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.initial',0,p.get('seed',1309001),wp],Path(stem).name+'_initial',30)
    return parse(str(stem)+'.initial')
def warm(p,stem,ps,cs):
    setup_soft();from tc1309_soft import prepare
    paths=prepare(propagated(p),stem,ps,cs,p['seed'],soft_api(np.load(G/f'lm_{p["language"]}.npz')))
    candidates=[]
    for label,soft in paths:
        wp=str(stem)+'.'+label+'.warm';child([G/'base','--round',soft,wp],Path(stem).name+'_'+label+'_round',30)
        out=initial(p,wp,str(stem)+'.'+label);candidates.append((out['objective'],label,wp,out))
    _,label,wp,out=max(candidates,key=lambda x:x[0]);keyfile(str(stem)+'.warm',out['key']);write(str(stem)+'.warm.json',dict(selected=label,**out));return out
def stage0():
    priority();clock('stage0_before',True)
    dump('START',dict(utc=START.isoformat(),hard_awake_seconds=LIMIT,workers=2,free_bytes_initial=120800000*1024,head=subprocess.check_output(['git','rev-parse','HEAD'],text=True).strip(),owned=['scripts/dt1336*','generated/dt1336','results/datatemper_1336_20261116','notes/DATATEMPER_20261116.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md','research map outputs'],allowlist='Exact1309/1316/1320 synthetic inputs, code, saved calls;1283 public source pins, public geometry-only source generator; pending ledger rows and map. No Eye ciphertext/private fixture. Initial filename-only discovery included results filenames; no non-allowlisted contents opened.'))
    assert pin(OG/'search.cpp')==read(OR/'WORK.json')['native']
    assert (G/'base.cpp').read_bytes()==(OG/'search.cpp').read_bytes()
    for lang in ('en','fi'):
        for ext in ('bin','npz'):shutil.copyfile(OG/f'lm_{lang}.{ext}',G/f'lm_{lang}.{ext}')
    # Saved calibration call: reproduce smoothing, legal rounding, warm count,
    # then all 100,000 fixed-work proposals and the final native file bitwise.
    p=read(OG/'inputs/cal1.json');stem=G/'outputs/replay';o=warm(p,stem,20,10)
    old=read(OG/'outputs/cal1.warm.json');assert o['key']==old['key']and o['plaintext']==old['plaintext']and o['objective']==old['objective']
    for label in ('prefix','chronological'):assert Path(str(stem)+'.'+label+'.warm').read_bytes()==(OG/'outputs'/('cal1.'+label+'.warm')).read_bytes()
    batch([('replay_native',[G/'base',OG/'outputs/cal1.in',G/'lm_en.bin',str(stem)+'.native',-100000,1309001,str(stem)+'.warm']),('tiny',[G/'exchange','--tiny'])],240)
    assert Path(str(stem)+'.native').read_bytes()==(OG/'outputs/cal1.native').read_bytes()
    tiny=read(G/'tmp/tiny.log');assert tiny['pass'];dump('TINY',tiny)
    dump('REPLAY',dict(status='PASS',warm_count=sum(x==y for rr,tt in zip(o['plaintext'],read(OG/'answers/p29_en.json')['plaintext'])for x,y in zip(rr,tt)),warm_key_bitwise=True,final_file_bitwise=True,proposals=100000,native=pin(str(stem)+'.native')))
    restored=[];roundtrips=[];checks=[]
    for lang in ('en','fi'):
        p=read(OG/f'inputs/{lang}_25_NONE_1309001.json');ans=read(OG/f'answers/p29_{lang}.json')
        assert p['readers']==readers(29);stem=G/'outputs'/('roundtrip_'+lang);keyfile(str(stem)+'.warm',ans['key']);o=initial(p,str(stem)+'.warm',stem)
        assert o['plaintext']==ans['plaintext']and certificate(p,o['key'],o['plaintext'])
        child([G/'exchange','--check',str(stem)+'.in',G/f'lm_{lang}.bin',str(stem)+'.warm',str(stem)+'.checks.json'],'score_check_'+lang,60)
        check=read(str(stem)+'.checks.json');assert check['full_equal_keys']==21 and check['unused_rows_unchanged']>0;checks.append(dict(language=lang,**check))
        roundtrips.append(dict(language=lang,characters=1027,legal=True,exact_reencryption=True))
        for seed in (1309001,1309002):
            tag=f'{lang}25_{seed}';p=read(OG/f'inputs/{lang}_25_NONE_{seed}.json');write(G/'inputs'/(tag+'.json'),p);native_input(p,G/'inputs'/(tag+'.in'))
            old=read(OG/f'outputs/{lang}_25_NONE_{seed}.warm.json');keyfile(G/'inputs'/(tag+'.warm'),old['key']);write(G/'answers'/(tag+'.json'),ans)
            restored.extend([pin(OG/f'inputs/{lang}_25_NONE_{seed}.json'),pin(OG/f'outputs/{lang}_25_NONE_{seed}.warm.json')])
    # Regenerate 1283's EN50 from its public book/seed pins and compare bytes.
    prot=read(OLD/'PROTOCOL.json');s=next(s for s in prot['stage1']if s['language']=='en');books=read(OLD/'SOURCES.json')['books'];book=[b for b in books if b['language']=='en'and b['role']=='plant'][s['book_index']%2]
    assert pin(ROOT/book['body']['path'])==book['body'];pt,draws=source((ROOT/book['body']['path']).read_text(),s['seed']);key,tries=keygen(s['seed']+10**13,29)
    p=dict(n=29,a=27,readers=readers(29),ciphertext=encrypt(pt,key,29),crib=[[x if t<int(.5*len(rr))else None for t,x in enumerate(rr)]for rr in pt],language='en')
    raw=G/'inputs/en50_original.json';write(raw,p);expected=next(json.loads(x)['input']for x in(OLD/'INPUTS.jsonl').read_text().splitlines()if json.loads(x)['tag']=='p29_en_known50')
    assert {k:v for k,v in pin(raw).items()if k!='path'}=={k:v for k,v in expected.items()if k!='path'}
    ans=dict(key=key,plaintext=pt,seed=s['seed'],law='L1249',book=book['id'],draw_offsets=draws,rejection_attempts=tries)
    for seed in (1309001,1309002):
        tag=f'en50_{seed}';p.update(ties=[[[b,t]]for b,row in enumerate(pt)for t in range(len(row))],seed=seed)
        write(G/'inputs'/(tag+'.json'),p);write(G/'answers'/(tag+'.json'),ans);native_input(p,G/'inputs'/(tag+'.in'))
        warm(p,G/'inputs'/tag,333,158)
    dump('STAGE0',dict(status='PASS',score_checks=checks,roundtrips=roundtrips,replay=read(R/'REPLAY.json'),tiny=pin(R/'TINY.json'),restored=restored,positive_rebuilt=pin(raw),expected_positive_sha256=expected['sha256'],reader_bank=p['readers'],reader_correction='The supplied prompt shorthand 3j mod29 differs from the pinned1283/1309 bank floor(29j/27). Preserve the actual pinned bank for reproducibility.'))
    clock('stage0_checkpoint');print('STAGE0 PASS',flush=True)
def ladder(path,spec):Path(path).write_text(''.join(f'{T} {temp}\n'for T,temp in spec))
def runargs(tag,arm,work,seed=None):
    ip=G/'inputs'/tag;op=G/'outputs'/(tag+'_'+arm);lang=read(str(ip)+'.json')['language'];seed=seed or read(str(ip)+'.json')['seed']
    if arm=='C':return [G/'base',str(ip)+'.in',G/f'lm_{lang}.bin',op,-work,seed,str(ip)+'.warm']
    return [G/'exchange','--run',str(ip)+'.in',G/f'lm_{lang}.bin',str(ip)+'.warm',op,work,seed,G/(arm+'.ladder')]
def tune():
    assert read(R/'STAGE0.json')['status']=='PASS';clock('tuning_before')
    child(['clang++','-O3','-std=c++17',ROOT/'scripts/dt1336_exchange.cpp','-o',G/'exchange'],'compile_final_exchange',120)
    child([G/'exchange','--tiny'],'tiny_final',240)
    assert read(G/'tmp/tiny_final.log')==read(R/'TINY.json')
    # Only EN50 is touched here. Swap rates, never answer accuracy, tune A.
    specs=[];base=8.
    for attempt in range(3):
        spec=[(T,base)for T in (6,10,16,25,40,64,136)]+[(136,base*x)for x in (.5,.25,.125,.0625,.025)]
        ladder(G/'A.ladder',spec);jobs=[]
        for seed in (1309001,1309002):jobs.append((f'tune{attempt}_{seed}',runargs(f'en50_{seed}','A',120000,1336000+attempt)))
        receipts=batch(jobs,120);stats=[read(G/'outputs'/f'en50_{seed}_A.stats')for seed in(1309001,1309002)]
        rates=[sum(x['levels'][j]['swap_accepts']for x in stats)/max(1,sum(x['levels'][j]['swap_tries']for x in stats))for j in range(len(spec)-1)]
        specs.append(dict(attempt=attempt,base_temperature=base,ladder=spec,rates=rates,seconds=[r['seconds']for r in receipts]))
        if .2<=float(np.median(rates))<=.5:break
        base*=2 if np.median(rates)<.2 else .5
    # Freeze best median-rate proximity; bottlenecks remain reported explicitly.
    chosen=min(specs,key=lambda x:abs(float(np.median(x['rates']))-.35));spec=chosen['ladder'];ladder(G/'A.ladder',spec)
    lo=min(x[1]for x in spec);hi=max(x[1]for x in spec);ladder(G/'B.ladder',[(136,lo*(hi/lo)**(j/(len(spec)-1)))for j in range(len(spec))])
    # Calibrate with two simultaneous full-length workers before any EN/FI25 run.
    receipts=batch([('calB',runargs('en50_1309001','B',120000)),('calC',runargs('en50_1309002','C',120000))],180)
    sec=max(x['seconds']for x in receipts)/120000
    # A 1000s paired calibration target leaves correctness/closeout room inside3h.
    work=min(8392960,max(120000,int(1000/sec)//(len(spec)*64)*(len(spec)*64)))
    dump('FREEZE',dict(utc=utc(),proposals_per_call=work,target_seconds_per_call=1000,original1309_proposals=8392960,calibration=receipts,tuning=specs,selected=chosen,A=pin(G/'A.ladder'),B=pin(G/'B.ladder'),code=pin(ROOT/'scripts/dt1336_exchange.cpp'),controller=pin(Path(__file__)),base=pin(G/'base.cpp'),binary=pin(G/'exchange'),inputs=[pin(p)for p in sorted((G/'inputs').glob('*.json'))],warm_keys=[pin(p)for p in sorted((G/'inputs').glob('*.warm'))],seeds=[1309001,1309002],arms=['A','B','C'],ties='NONE/singletons',workers=2,positive_rule='A>=1/2 EN50 desired; if all arms0/2 continue diagnosis only',go_rule='A certifies>=one25% dev seed OR pooled25 median correct gain>=150 AND pooled median true-score-gap closure>=30% against EACH B and C',certification='legal key, all9 exact independent re-encryption,>=1007/1027 correct, residual ciphertext-equivalence via witness',sampler_correction='A/B retain35%name swaps15%row replacement50%conjugation. Replacement Hastings ratio uses exact two-transposition multiplicities; conjugation tries once with illegal self-loop. Irreversible fitnames and restart steps belong to C only.',work_definition='One local proposal is one1309 proposal unit; exchange cross-evaluations and archive evaluations separately charged by elapsed time. Cached warm keys shared identically across arms; positive warm keys rebuilt with333/158 sweeps.',budget_note='1000s calibration target instead of1200 because18calls/2workers at1200 would alone consume the entire3h cap. Exact shared work frozen before25% calls.'))
    clock('tuning_checkpoint');print('FREEZE',work,flush=True)
def metrics(p,o,a):
    correct=sum(x==y for rr,tt in zip(o['plaintext'],a['plaintext'])for x,y in zip(rr,tt));cert=certificate(p,o['key'],o['plaintext'])
    return dict(correct=correct,names_correct=sum(x==y for x,y in zip(o['key']['q'],a['key']['q'])),moves_correct=sum(x==y for x,y in zip(o['key']['T'],a['key']['T'])),objective=o['objective'],reader_hits=o['reader_hits'],certificate=cert,success=cert and correct>=1007,legal=legal(o['key'],29),exact_reencryption=encrypt(o['plaintext'],o['key'],29)==p['ciphertext'])
def grade(tag,arm,receipt):
    ip=G/'inputs'/tag;op=G/'outputs'/(tag+'_'+arm);p=read(str(ip)+'.json');a=read(G/'answers'/(tag+'.json'))
    # Native outputs are sealed before answers enter grading. Re-run true score
    # as a separate zero-work native call only after the two workers are reaped.
    out=parse(op);truefile=G/'answers'/(tag+'.warm');keyfile(truefile,a['key']);trueout=G/'outputs'/(tag+'.true')
    if not trueout.exists():child([G/'exchange','--eval',str(ip)+'.in',G/f'lm_{p["language"]}.bin',truefile,trueout],tag+'_true_eval',30)
    true=parse(trueout);assert true['plaintext']==a['plaintext'];mt=metrics(p,out,a)
    row=dict(tag=tag,arm=arm,language=p['language'],known=sum(x is not None for r in p['crib']for x in r),seed=p['seed'],proposals=out['proposals'],true_score=true['objective'],score_gap=true['objective']-out['objective'],seconds=receipt['seconds'],status='CAPPED'if receipt['capped']or not mt['success']else'CERTIFIED',**mt)
    row['curve']=[]
    for cp in sorted(G.glob('outputs/'+tag+'_'+arm+'.cp*'),key=lambda x:int(x.name.split('.cp')[-1])):
        co=parse(cp);row['curve'].append(dict(proposals=co['proposals'],**metrics(p,co,a),score_gap=true['objective']-co['objective']))
    if arm!='C':
        row['exchange']=read(str(op)+'.stats');row['levels']=[]
        for j,lev in enumerate(row['exchange']['levels']):
            lo=parse(str(op)+'.level'+str(j));row['levels'].append(dict(level=j,**lev,**metrics(p,lo,a)))
    else:row['first_certificate_proposal']=out['selected_at_native_seconds']if mt['certificate']else None
    return row
def calls(plant,arm):
    f=read(R/'FREEZE.json');tags=[f'{plant}_{seed}'for seed in f['seeds']];clock('before_'+plant+'_'+arm)
    assert pin(ROOT/'scripts/dt1336_exchange.cpp')==f['code']and pin(G/'exchange')==f['binary']
    # Keep tuning checkpoints out of counted pilot curves, retaining the files.
    archive=G/'tuning';archive.mkdir(exist_ok=True)
    for tag in tags:
        for path in sorted((G/'outputs').glob(tag+'_'+arm+'*')):path.rename(archive/path.name)
    receipts=batch([(tag+'_'+arm,runargs(tag,arm,f['proposals_per_call']))for tag in tags],1600)
    outputs=[]
    for tag in tags:
        op=G/'outputs'/(tag+'_'+arm)
        if op.exists():outputs.append(pin(op))
    dump('SEAL_'+plant+'_'+arm,dict(utc=utc(),outputs=outputs,receipts=receipts,code=pin(ROOT/'scripts/dt1336_exchange.cpp')))
    rows=[grade(tag,arm,rr)for tag,rr in zip(tags,receipts)if(G/'outputs'/(tag+'_'+arm)).exists()]
    dump('GRADE_'+plant+'_'+arm,dict(rows=rows));clock('checkpoint_'+plant+'_'+arm);print(json.dumps(rows),flush=True);return rows
def pilot():
    rows=[]
    for arm in ('A','B','C'):rows+=calls('en50',arm)
    passes={arm:sum(r['success']for r in rows if r['arm']==arm)for arm in('A','B','C')}
    dump('POSITIVE',dict(rows=rows,passes=passes,continue_dev=any(passes.values()),A_expected_pass=passes['A']>=1))
    clock('positive_checkpoint')
def dev():
    assert read(R/'POSITIVE.json')['continue_dev'],'POSITIVE_ALL_ARMS_FAILED_DIAGNOSIS_ONLY'
    rows=[]
    for plant in ('en25','fi25'):
        for arm in ('A','B','C'):rows+=calls(plant,arm)
    by={arm:[r for r in rows if r['arm']==arm]for arm in('A','B','C')};med={arm:float(np.median([r['correct']for r in rr]))for arm,rr in by.items()};gap={arm:float(np.median([r['score_gap']for r in rr]))for arm,rr in by.items()}
    gain={arm:med['A']-med[arm]for arm in('B','C')};closure={arm:(gap[arm]-gap['A'])/gap[arm]for arm in('B','C')}
    go=any(r['success']for r in by['A'])or(all(x>=150 for x in gain.values())and all(x>=.3 for x in closure.values()))
    dump('STAGE1',dict(rows=rows,median_correct=med,median_gap=gap,gain=gain,gap_closure=closure,GO=go,decision='GO'if go else'STOP'))
    clock('stage1_checkpoint');print('GO'if go else'STOP',flush=True)
if __name__=='__main__':
    priority();globals()[sys.argv[1]]()
