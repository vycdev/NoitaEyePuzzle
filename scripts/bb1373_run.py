"""BANKBEST1373: frozen synthetic card-puzzle decoder, sealed then graded.

Regenerate: python -B scripts/bb1373_run.py run
Only task-owned files are written. FIFO collection persists at most the top
1,000 certified witnesses, plus counts/hashes; packed text census is transient
memory, used only after the whole stage is sealed, then released.
"""
import os, sys
sys.dont_write_bytecode = True
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[v] = '1'
import ast, collections, datetime as dt, hashlib, heapq, json, math, random, selectors, shutil, subprocess, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/bb1373'
R = ROOT/'results/bankbest_1373_20261117'
LB = ROOT/'generated/lb1370'
ABC = 'abcdefghijklmnopqrstuvwxyz '
START_UTC = '2026-11-17T14:00:59+00:00'
TAGS = ('EN_a','FI_a','EN1','FI0')

def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def awake(): return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def read(p): return json.loads(Path(p).read_text())
def write(p,x): Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def pin(p):
    p=Path(p); h=hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda:f.read(1048576),b''): h.update(b)
    return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=h.hexdigest())
def event(name,**x):
    with (R/(name+'.jsonl')).open('a') as f: f.write(json.dumps(dict(utc=utc(),**x),allow_nan=False)+'\n')
def clock(stage,launch=False):
    elapsed=awake()-read(R/'START.json')['start_awake']; free=shutil.disk_usage(ROOT).free
    event('CLOCK',stage=stage,awake_seconds=elapsed,free_bytes=free)
    assert elapsed<12600, 'HARD_AWAKE_CAP'
    if launch: assert free>=6*1024**3, 'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(name,**x):
    write(R/(name+'.json'),dict(utc=utc(),awake_seconds=clock('checkpoint_'+name),**x))
def defs(path,names,ns=None):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals() if ns is None else ns)
defs(ROOT/'scripts/tq1283_common.py',{'readers','inverse','defect','legal','encrypt','decrypt','certificate'})
defs(ROOT/'scripts/ln1350_run.py',{'prefix'})
defs(ROOT/'scripts/lb1370_run.py',{'physical','bankread','auditbatch'})

def packet(tag,quarter=False): return ROOT/f'generated/{"b25_1363" if quarter else "b2_1358"}/inputs/{tag}.json'
def bank(tag,quarter=False): return ROOT/f'generated/{"b25_1363" if quarter else "b2_1358"}/banks/{tag}_d2_deg.bank'
def truth(tag):
    w=read(ROOT/f'generated/bf1369/outputs/ROUND_{tag}.json')['certified_best']
    return dict(key=dict(q=w['q'],T=w['T']),plaintext=w['plaintext'])

def init():
    for d in ('tmp','cache','inputs','outputs'): (G/d).mkdir(parents=True,exist_ok=True)
    R.mkdir(parents=True,exist_ok=True)
    (G/'.gitignore').write_text('*\n')
    assert not (R/'START.json').exists()
    now=dt.datetime.now(dt.timezone.utc)
    write(R/'START.json',dict(start_utc=START_UTC,recorded_utc=utc(),start_awake=awake()-(now-dt.datetime.fromisoformat(START_UTC)).total_seconds(),hard_cap_seconds=12600,workers=2))
    os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
    if sys.platform=='darwin':
        import ctypes
        ctypes.CDLL(None).pthread_set_qos_class_self_np(0x09,0)
    f=read(ROOT/'results/lmbest_1370_20261117/PILOT_FREEZE.json')
    assert f['beam_width']==20000 and f['frontier_memory_bytes']==256<<20
    # Preserve the exact stored double, rather than rounding the margin.
    assert abs(f['margin']-0.00533242768)<1e-11
    historical=[f['binary'],f['source']]
    historical+=read(ROOT/'results/lmbest_1370_20261117/S_FREEZE.json')['tables']
    for v in historical: assert pin(ROOT/v['path'])==v,v['path']
    paths=[ROOT/'results/lmbest_1370_20261117/PILOT_FREEZE.json',ROOT/'results/lmbest_1370_20261117/S_FREEZE.json',ROOT/'scripts/lb1370_run.py',ROOT/'scripts/tq1283_common.py',ROOT/'scripts/ln1350_run.py']
    paths += [packet(t) for t in TAGS]+[bank(t) for t in TAGS]
    paths += [packet(t,True) for t in ('EN_a','FI_a','FI0')]+[bank(t,True) for t in ('EN_a','FI_a','FI0')]
    paths += [ROOT/'generated/b2_1358/inputs/null.json',ROOT/'generated/b2_1358/inputs/null.in',ROOT/'generated/bf1369/banks/oracle_plus50.bank']
    paths += [ROOT/f'generated/bf1369/outputs/ROUND_{t}.json' for t in TAGS]
    paths += [ROOT/f'generated/b2_1358/lm_{la}.{ext}' for la in ('en','fi') for ext in ('bin','npz')]
    checkpoint('PINS',status='PASS',frozen=historical,read_only=[pin(p) for p in paths],margin=f['margin'],frontier_states=20000,frontier_memory_bytes=256<<20)
    checkpoint('PROTOCOL',status='FROZEN',score='unchanged1370 S; top certified distinct text; abstain if gap<=exact frozen margin',stage1=dict(plants=['EN1','FI_a'],cap=600,go='at least one certified text across both'),stage2=dict(plants=list(TAGS),null='1358 EN_a shuffled suffix, EN1 bank',cap=1200,gate='all four dev plants >=1007 correct with legal all-nine equivalence, clean null'),stage3=dict(plants=['EN_a','FI_a','FI0'],cap=1200,minimum_remaining_seconds=3000,drop_order=['FI0','FI_a'],null_seed=137300901,null_base='EN_a at25%; EN_a bank'),success='returned >=1007/1027, every residual same-ciphertext legal-key equivalence; abstain fails',retention='at most1000 full certified witnesses/run on disk; complete stream hash and per-certificate hashes/scores; packed plaintext census transient memory until post-seal grade',synthetic_only=True)

def serialize(c):
    p=read(c['packet']); n=p['n']; a=p['a']; states,edges,obs=prefix(p)
    k=c.get('key') or dict(q=[-1]*n,T=[[-1]*n for _ in range(a)])
    lines=[' '.join(map(str,[n,a,4,c['cap'],0,1350,0])),' '.join(map(str,k['q']))]+[' '.join(map(str,r)) for r in k['T']]
    lines += [f'{states} {len(edges)} {len(obs)}']+[' '.join(map(str,r)) for r in edges+obs]+['0',str(len(p['ciphertext']))]
    for ct,cr in zip(p['ciphertext'],p['crib']): lines.append(' '.join(map(str,[len(ct),*ct,*[-1 if x is None else x for x in cr]])))
    lines += [str(ROOT/f'generated/b2_1358/lm_{p["language"]}.bin'),'0',str(c['bank']) if c.get('bank') else '-',str(LB/f'S_{p["language"]}.bin'),str(c.get('width',20000))]
    path=G/'inputs'/(c['tag']+'.txt'); path.write_text('\n'.join(lines)+'\n'); return path

def config(tag,plant,cap,quarter=False):
    return dict(tag=tag,plant=plant,cap=cap,quarter=quarter,packet=packet(plant,quarter),bank=bank(plant,quarter))

def wave(configs):
    """Two single-thread solver children; controller blocks on FIFO readiness."""
    assert 1<=len(configs)<=2
    active=[]; finished=[]; sel=selectors.DefaultSelector()
    def consume(x,chunk):
        x['digest'].update(chunk); x['stream_bytes']+=len(chunk); x['buf']+=chunk
        while b'\n' in x['buf']:
            line,x['buf']=x['buf'].split(b'\n',1); r=json.loads(line); w=r['witness']
            packed=bytes(v for row in w['plaintext'] for v in row)
            h=hashlib.sha256(packed).hexdigest(); s=w['S_unknown_mean']; rank=r['rank']
            x['census'].append((packed,s,rank,r['seconds']))
            x['hashfd'].write(json.dumps(dict(rank=rank,seconds=r['seconds'],S=s,text_sha256=h))+'\n')
            item=(s,-rank,r)
            if len(x['top'])<1000: heapq.heappush(x['top'],item)
            elif item[:2]>x['top'][0][:2]: heapq.heapreplace(x['top'],item)
    try:
        for c in configs:
            clock('launch_'+c['tag'],True); ip=serialize(c); op=G/'outputs'/(c['tag']+'.json')
            assert not op.exists()
            fifo=Path(str(op)+'.texts.jsonl'); os.mkfifo(fifo); fd=os.open(fifo,os.O_RDWR|os.O_NONBLOCK)
            log=(G/'tmp'/(c['tag']+'.log')).open('w'); hp=G/'outputs'/(c['tag']+'_hashes.jsonl')
            argv=list(map(str,[c.get('binary',LB/'refill'),ip,op,'keys']))
            child=subprocess.Popen(argv,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT)
            x=dict(c=c,child=child,log=log,fd=fd,fifo=fifo,op=op,ip=ip,beg=awake(),buf=b'',digest=hashlib.sha256(),stream_bytes=0,census=[],top=[],hashfd=hp.open('w'),hashpath=hp,killed=False)
            active.append(x); sel.register(fd,selectors.EVENT_READ,x)
            event('CHILDREN',event='launch',tag=c['tag'],pid=child.pid,cap=c['cap'],argv=argv,bank=pin(c['bank']) if c.get('bank') else None)
        while active:
            for key,_ in sel.select(timeout=1):
                x=key.data
                while True:
                    try: chunk=os.read(x['fd'],1048576)
                    except BlockingIOError: break
                    if not chunk: break
                    consume(x,chunk)
            for x in active[:]:
                child=x['child']; c=x['c']
                if child.poll() is None and awake()-x['beg']>c['cap']+20:
                    child.kill(); x['killed']=True
                if child.poll() is None: continue
                child.wait()
                while True:
                    try: chunk=os.read(x['fd'],1048576)
                    except BlockingIOError: break
                    if not chunk: break
                    consume(x,chunk)
                assert not x['buf'], 'INCOMPLETE_CERTIFICATE_LINE'
                sel.unregister(x['fd']); os.close(x['fd']); x['fifo'].unlink(); x['log'].close(); x['hashfd'].close()
                active.remove(x); event('CHILDREN',event='reap',tag=c['tag'],pid=child.pid,returncode=child.returncode,seconds=awake()-x['beg'],killed=x['killed'])
                assert child.returncode in (0,-9),(c['tag'],(G/'tmp'/(c['tag']+'.log')).read_text()[-2000:])
                top=sorted(x['top'],key=lambda z:(-z[0],-z[1])); tp=G/'outputs'/(c['tag']+'_top1000.jsonl')
                with tp.open('w') as f:
                    for _,__,r in top: f.write(json.dumps(r,separators=(',',':'))+'\n')
                o=read(x['op']) if x['op'].exists() else dict(status='CAPPED_NO_OUTPUT',distinct_texts=len(x['census']))
                if not x['killed']: assert o['distinct_texts']==len(x['census'])
                summ={k:v for k,v in o.items() if k not in ('best','certified_best','root_domains','solutions')}
                checkpoint('SEAL_'+c['tag'],**summ,execution_status='CAPPED' if x['killed'] or o['status']=='CAPPED' else o['status'],cap=c['cap'],input=pin(x['ip']),output=pin(x['op']) if x['op'].exists() else None,top1000=pin(tp),certificate_hashes=pin(x['hashpath']),stream_sha256=x['digest'].hexdigest(),stream_bytes=x['stream_bytes'],retained=min(1000,len(x['census'])),count=len(x['census']))
                x['sorted_top']=[r for _,__,r in top]; finished.append(x)
        return finished
    finally:
        for x in active:
            if x['child'].poll() is None: x['child'].kill()
            x['child'].wait(); x['log'].close(); x['hashfd'].close(); os.close(x['fd']); x['fifo'].unlink(missing_ok=True)
            event('CHILDREN',event='reap',tag=x['c']['tag'],pid=x['child'].pid,returncode=x['child'].returncode,terminated=True)
        sel.close()

_TABLES={}
def score(text,p):
    la=p['language']
    if la not in _TABLES: _TABLES[la]=[np.load(LB/f'S_{la}_{i}.npy',mmap_mode='r') for i in range(1,6)]
    total=0.; count=0
    for row,cr in zip(text,p['crib']):
        ix=0
        for t,x in enumerate(row):
            ix=(ix%(27**4))*27+x
            if cr[t] is None: total+=float(_TABLES[la][min(t,4)][ix]); count+=1
    return total/count

def grade(x):
    c=x['c']; tag=c['tag']; p=read(c['packet']); seal=read(R/('SEAL_'+tag+'.json'))
    if seal['output']: assert pin(x['op'])==seal['output']
    assert pin(ROOT/seal['top1000']['path'])==seal['top1000']
    top=x['sorted_top']; margin=read(R/'PINS.json')['margin']; gap=top[0]['witness']['S_unknown_mean']-top[1]['witness']['S_unknown_mean'] if len(top)>1 else None
    returned=bool(top) and (len(top)==1 or gap>margin)
    # Freeze decoder selection before looking at the dev answer in this grade.
    checkpoint('DECISION_'+tag,returned=returned,gap=gap,margin=margin,top_hash=hashlib.sha256(bytes(v for row in top[0]['witness']['plaintext'] for v in row)).hexdigest() if top else None)
    allowed=[set(b) for b in bankread(c['bank'])] if c.get('bank') else None
    for i in range(0,len(top),128): auditbatch([r['witness'] for r in top[i:i+128]],p,allowed)
    for r in top:
        assert abs(score(r['witness']['plaintext'],p)-r['witness']['S_unknown_mean'])<1e-9
    ans=truth(c['plant']) if c.get('plant') else None
    hist=collections.Counter(); true_rank=None; first_true=None; true_S=None; above=0; wrong98=0; top_correct=None
    if ans:
        flat=bytes(v for row in ans['plaintext'] for v in row); true_S=score(ans['plaintext'],p)
        for packed,s,rank,seconds in x['census']:
            correct=sum(a==b for a,b in zip(packed,flat)); hist[correct]+=1
            if packed==flat: true_rank=rank; first_true=seconds
            else:
                above+=s>true_S+1e-10
                wrong98+=correct>=1007
        if top:
            w=top[0]['witness']; top_correct=sum(a==b for a,b in zip(bytes(v for row in w['plaintext'] for v in row),flat))
            for key,text in ((ans['key'],ans['plaintext']),(dict(q=w['q'],T=w['T']),w['plaintext'])):
                assert certificate(p,key,text) and physical(text,key,p['n'])==p['ciphertext']
    readable=False; features=None
    if c.get('plant') is None and top: features=readability(top[0]['witness']['plaintext']); readable=features['accepted_v3']
    passed=bool(returned and top_correct is not None and top_correct>=1007) if ans else bool((not top or not returned) and not (returned and readable))
    row=dict(tag=tag,plant=c.get('plant'),quarter=c.get('quarter',False),returned=returned,returned_correct=top_correct if returned else None,top_S_correct=top_correct,count=len(x['census']),first_certificate_seconds=x['census'][0][3] if x['census'] else None,true_first_certificate_rank=true_rank,true_first_seconds=first_true,true_S_rank=above+1 if true_rank else None,true_S=true_S,wrong_texts_at_least98=wrong98,correct_histogram=dict(hist),frontier_cap=seal.get('frontier_cap'),frontier_peak=seal.get('frontier_peak'),frontier_cap_hit=bool(seal.get('beam_pruned',0)),beam_pruned=seal.get('beam_pruned'),native_seconds=seal.get('elapsed_seconds'),status=seal['execution_status'],gap=gap,margin=margin,passed=passed,false_accept=bool(returned and ((ans and top_correct<1007) or (not ans and readable))),readable=readable if not ans else bool(returned and top_correct>=1007),A27v3=features,every_returned_residual_cipher_equivalent=bool(ans and returned),all_nine_independent_reencrypt=bool(ans and top),independent_top_witnesses_checked=len(top),all_outputs_sealed_before_grade=True)
    checkpoint('GRADE_'+tag,**row); x['census'].clear(); x['top'].clear(); x['sorted_top'].clear()
    print(json.dumps(row),flush=True); return row

def readability(text):
    old=read(ROOT/'results/tcladder_1283_20261110/READABILITY.json')
    assert pin(ROOT/old['rule_source']['path'])==old['rule_source']
    counts=collections.Counter(); pairs=collections.Counter()
    for v in old['training']:
        src=ROOT/'generated/b2_1358/books'/Path(v['path']).name
        assert pin(src)['sha256']==v['sha256']
        words=src.read_text().split(); counts.update(words); pairs.update(zip(words,words[1:]))
    table=ROOT/'generated/b2_1358/lm27.npy'; assert pin(table)['sha256']==old['table']['sha256']
    # Constants are the frozen A27v3 calibrated rule, independently checked by
    # the scalar implementation in the same historical source.
    model=dict(counts=counts,pairs=pairs,total=sum(counts.values()),V=len(counts),lp=np.load(table),base=dict(ngram_floor=-2007.5453470565105,word_ceiling=2076.646370214399),rule=dict(alpha=1,llr_floor=-2.5039815487179156,repeat_ceiling=0.07380952380952381,ascending_ceiling=0.6561797752808989))
    ns=dict(np=np,math=math,ABC=ABC,model=lambda:model)
    defs(ROOT/'scripts/m74g_1014_v3.py',{'features','independent_features'},ns)
    a=ns['features'](text); b=ns['independent_features'](text)
    assert all(abs(a[k]-b[k])<1e-7 for k in a)
    return a

def stage0():
    clock('stage0_before'); rounds=[]
    for tag in TAGS:
        p=read(packet(tag)); a=truth(tag); k=a['key']; t=a['plaintext']
        assert legal(k,29,27) and certificate(p,k,t) and physical(t,k,29)==p['ciphertext']
        c=dict(tag='ROUND_'+tag,plant=tag,cap=10,packet=packet(tag),key=k)
        x=wave([c])[0]; r=grade(x); assert r['returned_correct']==1027
        rounds.append(dict(plant=tag,messages=9,characters=1027))
    c=dict(tag='ORACLE_REPLAY',plant='EN1',cap=60,packet=packet('EN1'),bank=ROOT/'generated/bf1369/banks/oracle_plus50.bank')
    x=wave([c])[0]; r=grade(x)
    if r['true_first_certificate_rank']!=1:
        checkpoint('STAGE0',status='FAIL',reason='Oracle first certificate did not reproduce truth',replay=r); return False
    coverage=[]
    for quarter,tags in ((False,TAGS),(True,('EN_a','FI_a','FI0'))):
        for tag in tags:
            p=read(packet(tag,quarter)); a=truth(tag); banks=bankread(bank(tag,quarter)); exact=[]; equivalent=[]
            for letter,rows in enumerate(banks):
                exact.append(tuple(a['key']['T'][letter]) in rows)
                if exact[-1]: equivalent.append(True); continue
                covered=False
                for row in rows:
                    key=dict(q=a['key']['q'],T=a['key']['T'][:]); key['T'][letter]=list(row)
                    if encrypt(a['plaintext'],key,p['n'])==p['ciphertext']: covered=True; break
                equivalent.append(covered)
            used=sorted(set(v for row in a['plaintext'] for v in row))
            coverage.append(dict(plant=tag,quarter=quarter,rows_per_letter=list(map(len,banks)),true_row_present=exact,equivalent_row_present=equivalent,used_letters=used,used_covered=sum(equivalent[i] for i in used),used_total=len(used),missing_used=[i for i in used if not equivalent[i]]))
    # Input-only independent replay of the original null shuffle.
    p=read(packet('EN_a')); null=read(ROOT/'generated/b2_1358/inputs/null.json'); rng=random.Random(135800901)
    for ct,cr in zip(p['ciphertext'],p['crib']):
        k=next((i for i,v in enumerate(cr) if v is None),len(cr)); suffix=ct[k:]; rng.shuffle(suffix); ct[k:]=suffix
    assert p['ciphertext']==null['ciphertext'] and p['crib']==null['crib']
    checkpoint('STAGE0',status='PASS',roundtrips=rounds,replay=r,coverage=coverage,null_seed_replay=True)
    return True

def variant():
    clock('variant_before')
    src=(ROOT/'scripts/lb1370_refill.cpp').read_text()
    assert src.count('size_t(256ull<<20)')==1
    dest=ROOT/'scripts/bb1373_large.cpp'; dest.write_text(src.replace('size_t(256ull<<20)','size_t(1024ull<<20)'))
    out=G/'refill_large'; clock('compile_variant',True)
    cp=subprocess.run(['clang++','-O3','-std=c++17',str(dest),'-o',str(out)],capture_output=True,text=True,timeout=120)
    assert cp.returncode==0,cp.stderr
    c=config('VARIANT_EN1','EN1',600); c.update(binary=out,width=100000)
    checkpoint('VARIANT_FREEZE',source=pin(dest),binary=pin(out),frontier_states=100000,frontier_memory_bytes=1<<30,only_change='frontier state and memory ceilings; S, priority, branch rules and margin unchanged')
    rows=wave([c]); checkpoint('VARIANT_SEALED',status='SEALED'); r=grade(rows[0])
    checkpoint('VARIANT',status='STOP',row=r,reason='Mandatory one larger-frontier diagnostic after empty pilot; no later stages authorized')

def run():
    init()
    if not stage0(): return
    clock('stage1_before'); xs=wave([config('PILOT_EN1','EN1',600),config('PILOT_FI_a','FI_a',600)])
    checkpoint('STAGE1_SEALED',status='SEALED',tags=[x['c']['tag'] for x in xs]); rows=[grade(x) for x in xs]
    go=any(r['count'] for r in rows); checkpoint('STAGE1',status='GO' if go else 'STOP',rows=rows)
    if not go:
        variant(); checkpoint('STAGE2',status='NOT_RUN',reason='Neither pilot certified a text'); checkpoint('STAGE3',status='NOT_RUN',reason='Stage1 gate failed'); return
    clock('stage2_before'); cs=[config('MAIN_'+t,t,1200) for t in TAGS]
    cs.append(dict(tag='MAIN_NULL',plant=None,cap=1200,packet=ROOT/'generated/b2_1358/inputs/null.json',bank=bank('EN1')))
    xs=[]
    for i in range(0,len(cs),2):
        xs.extend(wave(cs[i:i+2])); checkpoint('STAGE2_WAVE'+str(i//2),status='SEALED')
    checkpoint('STAGE2_SEALED',status='SEALED'); rows=[grade(x) for x in xs]
    go=all(r['passed'] for r in rows); checkpoint('STAGE2',status='PASS' if go else 'FAIL',rows=rows)
    # Stage2 defines a pass rule, but no GO gate for Stage3. Its only launch
    # condition is the explicit50-minute remaining-time condition.
    remaining=12600-clock('stage3_before')
    if remaining<3000:
        checkpoint('STAGE3',status='NOT_RUN',reason='Less than50minutes remain',remaining=remaining)
    else:
        p=read(packet('EN_a',True)); null=json.loads(json.dumps(p)); rng=random.Random(137300901)
        for ct,cr in zip(null['ciphertext'],null['crib']):
            k=next((i for i,v in enumerate(cr) if v is None),len(cr)); suffix=ct[k:]; rng.shuffle(suffix); ct[k:]=suffix
        npth=G/'inputs/null25.json'; write(npth,null)
        cs=[config('Q25_'+t,t,1200,True) for t in ('EN_a','FI_a','FI0')]
        cs.append(dict(tag='Q25_NULL',plant=None,cap=1200,quarter=True,packet=npth,bank=bank('EN_a',True)))
        checkpoint('STAGE3_FREEZE',null=pin(npth),seed=137300901,calls=[c['tag'] for c in cs])
        xs=[]
        for i in range(0,4,2): xs.extend(wave(cs[i:i+2])); checkpoint('STAGE3_WAVE'+str(i//2),status='SEALED')
        checkpoint('STAGE3_SEALED',status='SEALED'); rows=[grade(x) for x in xs]
        checkpoint('STAGE3',status='PASS' if all(r['passed'] for r in rows) else 'FAIL',rows=rows,FI0_failure_class='coverage: three missing used rows')
    if go: handoff()
    else: checkpoint('STAGE4',status='NOT_RUN',reason='Not every dev plant passed at one rung with a clean null')

def handoff():
    # Only reached after every 3/8 dev plant and its null pass.
    f=read(ROOT/'results/lmbest_1370_20261117/PILOT_FREEZE.json')
    prior=ROOT/'results/bank2_1358_20261117'
    checkpoint('FRESH_HANDOFF',status='FROZEN_FUTURE_JOB_ONLY',model='29 cards L1249; names unknown, readers supplied;385/1027 supplied',binary=f['binary'],S=pin(ROOT/'results/lmbest_1370_20261117/S_FREEZE.json'),margin=f['margin'],frontier_states=20000,frontier_memory_bytes=256<<20,decoder_seconds=1200,bank_building_pool_seconds=5400,bank_building_caps=[1200,1200,1200,600,600,600],total_nominal_worker_seconds_per_case=6600,bank_protocol=pin(prior/'BANK_FREEZE.json'),pool_protocol=pin(prior/'RUN_FREEZE.json'),bank_source_pins=read(prior/'RUN_FREEZE.json')['source_pins'],score_training_exclusions=read(ROOT/'results/lmbest_1370_20261117/S_FREEZE.json')['training'],cases=[dict(tag=f'bb1373_fresh{i}_{la}',language=la,text_seed=137310000+i,key_seed=137320000+i,pool_seeds=[137340000+100*i+j for j in range(6)]) for i,la in enumerate(('en','en','fi','fi'))],null=dict(matched_to='bb1373_fresh0_en',suffix_seed=137330000,bank='matched plant EN bank',seconds=1200),source_rule='Select2EN+2FI unused alias-checked whole works, distinct IDs/numeric aliases/title aliases and raw/normalized hashes against1351/1358/1370 lineages and each other. Never1362 cases. Freeze before generating any plant.',execution='Run bank building from restarts with frozen1358 protocol then1370 decoder; max2 single-thread children; seal all outputs and decoder decisions before grading; >=3/4 returned>=1007 with proven legal-key ciphertext equivalence; clean matched null. No fresh run here.',fresh_generated_or_run_here=False)

if __name__=='__main__':
    try: globals()[sys.argv[1]]()
    except BaseException as e:
        if R.exists(): event('ERRORS',type=type(e).__name__,message=str(e))
        raise
