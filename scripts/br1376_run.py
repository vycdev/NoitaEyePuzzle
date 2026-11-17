"""BANKREPAIR1376: frozen synthetic card-puzzle decoder, sealed then graded.

Regenerate: /Users/vycdev/eyeloop/venv/bin/python -B scripts/br1376_run.py
Only task-owned files are written. FIFO collection persists at most the top
1,000 certified witnesses, plus counts/hashes and a compressed packed-text
census. Census accuracy is examined only after the whole stage is sealed.
"""
import os, sys
sys.dont_write_bytecode = True
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[v] = '1'
import gzip, struct, itertools
import ast, collections, datetime as dt, hashlib, heapq, json, math, random, selectors, shutil, subprocess, time
from pathlib import Path
import numpy as np
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/br1376'
R = ROOT/'results/bankrepair_1376_20261117'
LB = ROOT/'generated/lb1370'
ABC = 'abcdefghijklmnopqrstuvwxyz '
START_UTC = '2026-11-17T14:34:39+00:00'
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
    for d in ('tmp','cache','inputs','outputs','banks'): (G/d).mkdir(parents=True,exist_ok=True)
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
    paths += [ROOT/'scripts/bb1373_run.py',ROOT/'scripts/lb1370_refill.cpp',ROOT/'scripts/tt1298_search.cpp',ROOT/'results/tcladder_1283_20261110/READABILITY.json',ROOT/'scripts/m74g_1014_v3.py']
    paths += [ROOT/f'generated/b2_1358/lm_{la}.{ext}' for la in ('en','fi') for ext in ('bin','npz')]
    checkpoint('PINS',status='PASS',frozen=historical,read_only=[pin(p) for p in paths],margin=f['margin'],frontier_states=20000,frontier_memory_bytes=256<<20)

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

class DiskCensus:
    def __init__(self,path):
        self.path=path; self.f=gzip.open(path,'wb',compresslevel=1); self.count=0; self.first=None
    def append(self,row):
        packed,s,rank,seconds=row
        assert len(packed)==1027
        self.f.write(struct.pack('<dQd',s,rank,seconds)+packed); self.count+=1
        if self.first is None:self.first=row
    def close(self):
        if self.f is not None:self.f.close();self.f=None
    def __len__(self):return self.count
    def __getitem__(self,i):assert i==0;return self.first
    def __iter__(self):
        self.close()
        with gzip.open(self.path,'rb') as f:
            while True:
                rec=f.read(1051)
                if not rec:break
                assert len(rec)==1051
                s,rank,seconds=struct.unpack('<dQd',rec[:24]);yield rec[24:],s,rank,seconds
    def clear(self):self.first=None

def wave(configs):
    """Two single-thread solver children; controller blocks on FIFO readiness."""
    assert 1<=len(configs)<=2
    spent=sum(read(p).get('elapsed_seconds',0) for p in R.glob('SEAL_*.json'))
    assert spent+sum(c['cap']+1 for c in configs)<=15000, 'WORKER_BUDGET'
    assert clock('wave_before')+max(c['cap'] for c in configs)+90<12600, 'CLOSEOUT_RESERVE'
    active=[]; finished=[]; sel=selectors.DefaultSelector()
    last_progress=awake()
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
            x=dict(c=c,child=child,log=log,fd=fd,fifo=fifo,op=op,ip=ip,beg=awake(),buf=b'',digest=hashlib.sha256(),stream_bytes=0,census=DiskCensus(G/'outputs'/(c['tag']+'_census.gz')),top=[],hashfd=hp.open('w'),hashpath=hp,killed=False)
            active.append(x); sel.register(fd,selectors.EVENT_READ,x)
            event('CHILDREN',event='launch',tag=c['tag'],pid=child.pid,cap=c['cap'],argv=argv,bank=pin(c['bank']) if c.get('bank') else None)
        while active:
            if awake()-last_progress>=30:
                event('PROGRESS',active=[dict(tag=z['c']['tag'],seconds=awake()-z['beg'],certificates=len(z['census'])) for z in active]); last_progress=awake()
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
                x['census'].close()
                top=sorted(x['top'],key=lambda z:(-z[0],-z[1])); tp=G/'outputs'/(c['tag']+'_top1000.jsonl')
                with tp.open('w') as f:
                    for _,__,r in top: f.write(json.dumps(r,separators=(',',':'))+'\n')
                o=read(x['op']) if x['op'].exists() else dict(status='CAPPED_NO_OUTPUT',distinct_texts=len(x['census']))
                if not x['killed']: assert o['distinct_texts']==len(x['census'])
                summ={k:v for k,v in o.items() if k not in ('best','certified_best','root_domains','solutions')}
                checkpoint('SEAL_'+c['tag'],**summ,execution_status='CAPPED' if x['killed'] or o['status']=='CAPPED' else o['status'],cap=c['cap'],input=pin(x['ip']),output=pin(x['op']) if x['op'].exists() else None,top1000=pin(tp),certificate_hashes=pin(x['hashpath']),census=pin(x['census'].path),stream_sha256=x['digest'].hexdigest(),stream_bytes=x['stream_bytes'],retained=min(1000,len(x['census'])),count=len(x['census']))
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
    passed=bool(returned and top_correct is not None and top_correct>=1007) if ans else bool(not (returned and readable))
    row=dict(tag=tag,plant=c.get('plant'),quarter=c.get('quarter',False),returned=returned,returned_correct=top_correct if returned else None,top_S_correct=top_correct,count=len(x['census']),first_certificate_seconds=x['census'][0][3] if x['census'] else None,true_first_certificate_rank=true_rank,true_first_seconds=first_true,true_S_rank=above+1 if true_rank else None,true_S=true_S,wrong_texts_at_least98=wrong98,correct_histogram=dict(hist),frontier_cap=seal.get('frontier_cap'),frontier_peak=seal.get('frontier_peak'),frontier_cap_hit=bool(seal.get('beam_pruned',0)),beam_pruned=seal.get('beam_pruned'),native_seconds=seal.get('elapsed_seconds'),status=seal['execution_status'],gap=gap,margin=margin,passed=passed,false_accept=bool(returned and ((ans and top_correct<1007) or (not ans and readable))),readable=readable if not ans else bool(returned and top_correct>=1007),A27v3=features,every_returned_residual_cipher_equivalent=bool(ans and returned and top),all_nine_independent_reencrypt=bool(ans and top),independent_top_witnesses_checked=len(top),all_outputs_sealed_before_grade=True)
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

def fullrows():
    """Independent L1249 endpoint enumeration: identity, 3-cycles, double swaps."""
    n=29; identity=list(range(n)); rows=[tuple(identity)]
    for u,v,w in itertools.combinations(range(n),3):
        r=identity[:];r[u]=v;r[v]=w;r[w]=u;rows.append(tuple(r))
        r=identity[:];r[u]=w;r[w]=v;r[v]=u;rows.append(tuple(r))
    for u,v,w,z in itertools.combinations(range(n),4):
        for pairs in (((u,v),(w,z)),((u,w),(v,z)),((u,z),(v,w))):
            r=identity[:]
            for i,j in pairs:r[i],r[j]=r[j],r[i]
            rows.append(tuple(r))
    assert len(rows)==len(set(rows))==1+2*math.comb(29,3)+3*math.comb(29,4)==78562
    assert all(defect(r) in (0,2) for r in rows)
    rs=readers(n,27);holes=set(range(n))-set(rs);out=[]
    for k in range(27):
        out.append([r for r in (rows if k else rows[:1]) if r.index((rs[k]-1)%n) in holes])
    return out

def expanded(base,letters,tag):
    banks=bankread(base)
    for k in letters:banks[k]=FULL[k]
    path=G/'banks'/(tag+'.bank');bankwrite(path,banks,29)
    return path

defs(ROOT/'scripts/lb1370_run.py',{'bankwrite'})

def freeze():
    checkpoint('PROTOCOL',status='FROZEN',synthetic_only=True,
        decoder='unchanged1370 binary, S, priority, exact refill; 20000 states/256MiB; frozen gap',
        stage0=dict(roundtrips=list(TAGS),oracle_seconds=60,toy_letter=23,toy_seconds=60),
        stage1=dict(plants=['EN_a_3/8','FI0_3/8','EN_a_25%'],cap=1200,null='EN_a_3/8 shuffled unknown suffix seed137600901; same EN_a bank'),
        stage2=dict(order=['FI_a_3/8','FI_a_3/8_null','FI_a_25%','EN1_3/8'],sweep_letters=list(range(27)),sweep_seconds=60,decode_seconds=1200,
                    selection='all letters not UNSAT; if >3 choose earliest certificate, otherwise least frontier_peak, ties letter index; no witness read',
                    null_seed=137600902,drop_order=['EN1_3/8','FI_a_25%']),
        total_worker_seconds=15000,hard_awake_seconds=12600,
        success='returned >=1007/1027; independent legal-key all-nine re-encryption certifies every residual; frozen A27v3 null unreadable',
        stage3='handoff only if EN_a3/8,FI03/8,repaired FI_a3/8 pass and both nulls clean; run nothing fresh',
        outputs='stage-wide seals before grade; max1000 retained full witnesses per call; compressed packed-text census for complete post-seal accuracy counts')

def shuffled(plant,seed,tag):
    p=read(packet(plant));rng=random.Random(seed)
    for ct,cr in zip(p['ciphertext'],p['crib']):
        k=next((i for i,v in enumerate(cr) if v is None),len(cr));suffix=ct[k:];rng.shuffle(suffix);ct[k:]=suffix
    path=G/'inputs'/(tag+'.json');write(path,p);return path

def sealstage(name,xs):
    checkpoint(name+'_SEALED',runs=[dict(tag=x['c']['tag'],seal=pin(R/('SEAL_'+x['c']['tag']+'.json'))) for x in xs])

def stage0():
    clock('stage0_before');xs=[];checks=[]
    for tag in TAGS:
        p=read(packet(tag));a=truth(tag);k=a['key'];t=a['plaintext']
        assert legal(k,29,27) and certificate(p,k,t) and physical(t,k,29)==p['ciphertext']
        assert all(tuple(r) in FULL[j] for j,r in enumerate(k['T']))
        xs+=wave([dict(tag='ROUND_'+tag,plant=tag,cap=10,packet=packet(tag),key=k)])
        checks.append(dict(plant=tag,messages=9,characters=1027,rows_legal=True))
    c=dict(tag='ORACLE_REPLAY',plant='EN1',cap=60,packet=packet('EN1'),bank=ROOT/'generated/bf1369/banks/oracle_plus50.bank')
    xs+=wave([c]);sealstage('STAGE0_CONTROLS',xs);grades=[grade(x) for x in xs]
    replay=grades[-1];oracle_ok=replay['true_first_certificate_rank']==1
    assert all(v['returned_correct']==1027 for v in grades[:4])
    oracle=bankread(c['bank']);k=23;true=tuple(truth('EN1')['key']['T'][k]);assert true in oracle[k]
    oracle[k]=[r for r in oracle[k] if r!=true];deleted=G/'banks/toy_deleted.bank';bankwrite(deleted,oracle,29)
    relaxed=expanded(deleted,[k],'toy_relaxed')
    tx=wave([dict(tag='TOY_DELETED',plant='EN1',cap=60,packet=packet('EN1'),bank=deleted),dict(tag='TOY_RELAXED',plant='EN1',cap=60,packet=packet('EN1'),bank=relaxed)])
    sealstage('STAGE0_TOY',tx);tg=[grade(x) for x in tx]
    toy_ok=tg[0]['true_first_certificate_rank'] is None and tg[1]['returned_correct']==1027
    checkpoint('STAGE0',status='PASS' if oracle_ok and toy_ok else 'DIAGNOSTIC_FAIL',roundtrips=checks,replay=replay,toy=tg,toy_letter=k,toy_pass=toy_ok,oracle_first_truth=oracle_ok,
        unrestricted_L1249_rows=78562,legal_reader_filtered_per_letter=list(map(len,FULL)),dev_rows_in_full_legal_set=True,stage1_runs_regardless=True)

def stage1():
    clock('stage1_before');configs=[config('MAIN_EN_a','EN_a',1200),config('MAIN_FI0','FI0',1200),config('Q25_EN_a','EN_a',1200,True)]
    null=shuffled('EN_a',137600901,'MAIN_NULL');configs.append(dict(tag='MAIN_NULL',plant=None,cap=1200,packet=null,bank=bank('EN_a')))
    xs=[]
    for i in range(0,4,2):xs+=wave(configs[i:i+2])
    sealstage('STAGE1',xs);rows=[grade(x) for x in xs];checkpoint('STAGE1',status='COMPLETE',rows=rows)

def repair(label,plant,quarter=False,null=False):
    """Input-only decision: this function does not access a dev witness."""
    clock('stage2_'+label+'_before')
    pp=shuffled('FI_a',137600902,label) if null else packet(plant,quarter)
    bb=bank(plant,quarter);xs=[]
    base=dict(tag=label+'_ROOT',plant=None if null else plant,cap=60,packet=pp,bank=bb,quarter=quarter)
    xs+=wave([base]);root=read(R/('SEAL_'+base['tag']+'.json'))
    sweep=[]
    for pair in range(0,27,2):
        configs=[]
        for k in range(pair,min(pair+2,27)):
            tag=f'{label}_K{k:02}';bp=expanded(bb,[k],tag)
            configs.append(dict(tag=tag,plant=None if null else plant,cap=60,packet=pp,bank=bp,quarter=quarter,letter=k))
        got=wave(configs);xs+=got
        for x in got:
            s=read(R/('SEAL_'+x['c']['tag']+'.json'))
            sweep.append(dict(letter=x['c']['letter'],status=s['execution_status'],count=s['count'],first_certificate_seconds=s.get('first_certificate_seconds') if s['count'] else None,
                              frontier_peak=s.get('frontier_peak'),nodes=s.get('nodes'),native_seconds=s.get('elapsed_seconds')))
    candidates=[r for r in sweep if r['status']!='UNSAT']
    def priority(r):return (0,r['first_certificate_seconds'],r['letter']) if r['count'] else (1,r['frontier_peak'] if r['frontier_peak'] is not None else 10**20,r['letter'])
    chosen=sorted(r['letter'] for r in (sorted(candidates,key=priority)[:3] if len(candidates)>3 else candidates))
    rb=expanded(bb,chosen,label+'_REPAIRED')
    checkpoint('REPAIR_SELECTION_'+label,root_status=root['execution_status'],root_consistent=root.get('root_consistent'),sweep=sweep,repair_set=chosen,
        candidate_count=len(candidates),selection_witness_access=False,repaired_bank=pin(rb),input=pin(pp))
    xs+=wave([dict(tag=label+'_REPAIRED',plant=None if null else plant,cap=1200,packet=pp,bank=rb,quarter=quarter)])
    sealstage('STAGE2_'+label,xs)
    # Selection and repaired output are irrevocably sealed before answer access.
    grades=[grade(x) for x in xs]
    missing=None
    if not null:
        ans=truth(plant);banks=bankread(bb);missing=[j for j,r in enumerate(ans['key']['T']) if tuple(r) not in banks[j]]
    checkpoint('REPAIR_GRADE_'+label,repair_set=chosen,true_missing_letters=missing,contains_all_missing=None if null else all(j in chosen for j in missing),
        repaired_grade=grades[-1],all_outputs_sealed_before_grade=True)
    checkpoint('STAGE2_'+label,status='COMPLETE',root_status=root['execution_status'],repair_set=chosen,true_missing_letters=missing,
        repaired_grade=grades[-1],calls=len(xs))

def stage2():
    clock('stage2_before')
    for label,plant,quarter,null in [('FI_a38','FI_a',False,False),('FI_a38_NULL','FI_a',False,True),('FI_a25','FI_a',True,False),('EN138','EN1',False,False)]:
        # Reserve worst-case remaining mandatory null calls before optional work.
        spent=sum(read(p).get('elapsed_seconds',0) for p in R.glob('SEAL_*.json'))
        if label in ('FI_a25','EN138') and (spent+2880>15000 or clock('optional_'+label)+2160>12400):
            checkpoint('STAGE2_'+label,status='NOT_RUN',blocker='Remaining hard awake or15000 worker-second cap; prescribed drop order')
            continue
        repair(label,plant,quarter,null)
    checkpoint('STAGE2',status='COMPLETE',order=['FI_a38','FI_a38_NULL','FI_a25','EN138'])

def stage3():
    clock('stage3_before')
    required=['GRADE_MAIN_EN_a.json','GRADE_MAIN_FI0.json','GRADE_FI_a38_REPAIRED.json','GRADE_MAIN_NULL.json','GRADE_FI_a38_NULL_REPAIRED.json']
    go=all(read(R/p)['passed'] for p in required)
    if go:
        checkpoint('FRESH_HANDOFF',status='FROZEN_FOR_LANE3_ONLY',run_fresh_here=False,cards=29,law='L1249',known_fraction='3/8',fresh_cases='four new2EN2FI; never1362',
            source_exclusions=pin(ROOT/'results/lmbest_1370_20261117/S_FREEZE.json'),decoder=read(R/'PINS.json'),protocol=pin(R/'PROTOCOL.json'),
            bank_build='frozen1358 two-step input-only bank construction; readers supplied; names unknown',repair='only root UNSAT:27single-letter full legal row relaxations60s; chosen asPROTOCOL; decode1200s',
            gate='at least3/4>=1007 with all-nine physical equivalence, clean matched nulls; seal all outputs before grade')
    checkpoint('STAGE3',status='HANDOFF_WRITTEN' if go else 'NOT_TRIGGERED',reason=None if go else 'Required complete-bank plants/repaired FI_a/clean nulls do not all pass',fresh_runs=0)

def run():
    global FULL
    init();freeze();clock('enumeration_before');FULL=fullrows()
    checkpoint('ENUMERATION',unrestricted_rows=78562,reader_legal_row_counts=list(map(len,FULL)),letter14_rows=len(FULL[14]),letter23_rows=len(FULL[23]))
    stage0();stage1();stage2();stage3()
    checkpoint('RESEARCH_COMPLETE',status='COMPLETE')

if __name__=='__main__':run()
