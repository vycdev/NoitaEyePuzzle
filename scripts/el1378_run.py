"""ENGLADDER1378: one-worker synthetic full-blank best-first puzzle experiment.

Commands: init, stage0, stage1, stage2, stage3; closeout: el1378_finish.py. No fresh or Eye inputs are used.
Historical packet files are transformed without changing their observations.
"""
import os, sys
sys.dont_write_bytecode = True
for name in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS',
             'VECLIB_MAXIMUM_THREADS', 'NUMEXPR_NUM_THREADS', 'BLIS_NUM_THREADS',
             'RAYON_NUM_THREADS', 'UV_THREADPOOL_SIZE'):
    os.environ[name] = '1'
import ast, collections, datetime as dt, hashlib, json, math, shutil, struct
import subprocess, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
G = ROOT / 'generated/el1378'
R = ROOT / 'results/engladder_1378_20261117'
REPLAY = os.environ.get('EL1378_REPLAY_ROOT')
if REPLAY:
    replay=Path(REPLAY).resolve()
    assert replay.is_relative_to(ROOT/'generated/el1378/replays'), 'REPLAY_MUST_STAY_TASK_LOCAL'
    G=replay/'bulk';R=replay/'receipts'
OLD = ROOT / 'generated/bs1368'
FROZEN = Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/generated/lb1370')
INPUTS = dict(en0='lm_en0', en1='S2_en1', fi0='lm_fi0', fi1='S2_fi1',
              null_en0='S2_null_en0', toy='TOY_DEFAULT')
PY = '/Users/vycdev/eyeloop/venv/bin/python'
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
if sys.platform == 'darwin':
    import ctypes
    ctypes.CDLL(None).pthread_set_qos_class_self_np(0x09, 0)

def utc(): return dt.datetime.now(dt.timezone.utc).isoformat()
def awake(): return time.clock_gettime(time.CLOCK_UPTIME_RAW)
def read(p): return json.loads(Path(p).read_text())
def write(p, x): Path(p).write_text(json.dumps(x, indent=2, sort_keys=True, allow_nan=False)+'\n')
def pin(p):
    p = Path(p); h = hashlib.sha256()
    with p.open('rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return dict(path=str(p.relative_to(ROOT)) if p.is_relative_to(ROOT) else str(p),
                bytes=p.stat().st_size, sha256=h.hexdigest())
def event(name, **x):
    with (R/(name+'.jsonl')).open('a') as f:
        f.write(json.dumps(dict(utc=utc(), **x), allow_nan=False)+'\n')
def clock(stage, launch=False):
    elapsed = awake()-read(R/'START.json')['start_awake']
    free = shutil.disk_usage(ROOT).free
    event('CLOCK', stage=stage, awake_seconds=elapsed, free_bytes=free)
    assert elapsed < 12600, 'THREE_AND_HALF_HOUR_CAP'
    if launch: assert free >= 6*1024**3, 'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage, **x):
    write(R/(stage+'.json'), dict(utc=utc(), awake_seconds=clock(stage), **x))
def timed(args, tag, cap):
    elapsed = clock('before_'+tag, True)
    assert elapsed+cap < 12600, 'CHILD_WOULD_EXCEED_AWAKE_CAP'
    start = awake(); expired = False; child = None
    with (G/'tmp'/(tag+'.log')).open('w') as log:
        try:
            child = subprocess.Popen(list(map(str, args)), cwd=ROOT, stdout=log, stderr=subprocess.STDOUT)
            event('CHILDREN', event='launch', tag=tag, pid=child.pid, cap=cap, args=list(map(str,args)))
            while child.poll() is None:
                remaining = cap-(awake()-start)
                if remaining <= 0:
                    expired = True; child.kill(); break
                try: child.wait(timeout=min(30, remaining))
                except subprocess.TimeoutExpired:
                    print(json.dumps(dict(progress=tag, seconds=round(awake()-start, 1))), flush=True)
        finally:
            if child is not None:
                if child.poll() is None: child.kill()
                child.wait()
                event('CHILDREN', event='reap', tag=tag, pid=child.pid,
                      returncode=child.returncode, seconds=awake()-start, timed_out=expired)
    clock('after_'+tag)
    if child.returncode and not expired:
        raise RuntimeError((tag, (G/'tmp'/(tag+'.log')).read_text()[-4000:]))
    return dict(seconds=awake()-start, returncode=child.returncode,
                status='CAPPED' if expired else 'REAPED', watchdog_timeout=expired)

def packet(plant):
    """Parse only the allowlisted 1368 serialized input; no answer directory."""
    tokens = (OLD/'inputs'/(INPUTS[plant]+'.txt')).read_text().split()
    it = iter(tokens)
    def ints(k): return [int(next(it)) for _ in range(k)]
    n,a,support,cap,limit,seed,restarts = ints(7)
    q=ints(n); T=[ints(n) for _ in range(a)]
    states,edges,obs=ints(3); links=[ints(3) for _ in range(edges)]; observes=[ints(3) for _ in range(obs)]
    blocked=ints(int(next(it))); m=int(next(it)); ct=[]; cr=[]
    for _ in range(m):
        size=int(next(it)); ct.append(ints(size)); cr.append(ints(size))
    lm=next(it); keep=int(next(it)); assert next(it, None) is None
    return dict(n=n,a=a,support=support,seed=seed,restarts=restarts,q=q,T=T,
                states=states,links=links,observes=observes,blocked=blocked,
                ciphertext=ct,crib=cr,language='fi' if plant.startswith('fi') else 'en')

def serialize(plant, tag, cap, width=20000, key=None):
    p=packet(plant); n=p['n']; a=p['a']; k=key or p
    lines=[' '.join(map(str,[n,a,p['support'],cap,0,p['seed'],0])), ' '.join(map(str,k['q']))]
    lines += [' '.join(map(str,row)) for row in k['T']]
    lines += [f"{p['states']} {len(p['links'])} {len(p['observes'])}"]
    lines += [' '.join(map(str,row)) for row in p['links']+p['observes']]
    lines += [str(len(p['blocked'])), ' '.join(map(str,p['blocked'])), str(len(p['ciphertext']))]
    for ct, cr in zip(p['ciphertext'],p['crib']): lines.append(' '.join(map(str,[len(ct),*ct,*cr])))
    lines += [str(ROOT/f"generated/fb1367/lm_{p['language']}.bin"), '0', '-',
              str(FROZEN/f"S_{p['language']}.bin"), str(width)]
    path=G/'inputs'/(tag+'.txt'); path.write_text('\n'.join(lines)+'\n'); return path

def known(plant):
    raw=(OLD/'outputs'/(plant+'_KNOWN.bin')).read_bytes(); p=packet(plant); n=p['n']; a=p['a']
    size=n*(a+1)+sum(map(len,p['ciphertext'])); assert len(raw)==16+size*4
    v=list(struct.unpack('<'+'i'*size,raw[16:])); off=n*(a+1); text=[]
    for row in p['ciphertext']: text.append(v[off:off+len(row)]); off+=len(row)
    return dict(q=v[:n],T=[v[n+i*n:n+(i+1)*n] for i in range(a)],plaintext=text)

def defs(path, names):
    nodes=[n for n in ast.parse(Path(path).read_text()).body
           if isinstance(n, ast.FunctionDef) and n.name in names]
    assert {n.name for n in nodes}==names
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py', {'readers','inverse','defect','legal','encrypt','decrypt'})

def physical(text, k, n, a):
    rs=readers(n,a); pushes=[inverse([(v+1)%n for v in row]) for row in k['T']]; out=[]
    for row in text:
        loc=inverse(k['q']); body=[]
        for x in row:
            body.append(loc.index(rs[x])); loc=[pushes[x][v] for v in loc]
        out.append(body)
    return out

def verify(p, w):
    k=dict(q=w['q'],T=w['T']); text=w['plaintext']; n=p['n']; a=p['a']
    assert legal(k,n,a) and encrypt(text,k,n,a)==p['ciphertext']
    assert physical(text,k,n,a)==p['ciphertext'] and decrypt(p['ciphertext'],k,n,a)==text
    assert all(c<0 or c==x for cr,row in zip(p['crib'],text) for c,x in zip(cr,row))
    return True

def score(text, p, order):
    import numpy as np
    source=FROZEN/f"S_{p['language']}.bin" if order==5 else ROOT/f"generated/fb1367/lm_{p['language']}.bin"
    table=np.memmap(source,dtype='<f8',mode='r'); total=0.; count=0
    for row,cr in zip(text,p['crib']):
        for t,x in enumerate(row):
            if cr[t]>=0: continue
            k=min(order,t+1); index=0
            for y in row[t-k+1:t+1]: index=index*27+y
            total+=float(table[sum(27**j for j in range(1,k))+index]); count+=1
    return total/max(1,count)


def init():
    for folder in ('tmp','cache','inputs','outputs'):(G/folder).mkdir(parents=True,exist_ok=True)
    R.mkdir(parents=True,exist_ok=True)
    (G/'.gitignore').write_text('*\n')
    assert not (R/'START.json').exists()
    start_utc=utc() if REPLAY else '2026-11-17T16:07:33+00:00'
    elapsed=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(start_utc)).total_seconds()
    write(R/'START.json',dict(start_utc=start_utc,start_awake=awake()-elapsed,cap_seconds=12600,workers=1,replay=bool(REPLAY)))
    if REPLAY:
        choice=read(ROOT/'results/engladder_1378_20261117/STAGE3_CHOICE.json')
        write(R/'STAGE3_CHOICE.json',{k:v for k,v in choice.items() if k not in ('utc','awake_seconds')})
    clock('stage0_before',True)
    prior=read(ROOT/'results/blankbest_1374_20261117/PINS.json')
    pins=[]
    for row in prior['pins']+prior['S_tables']:
        actual=pin(ROOT/row['path']);assert actual==row;pins.append(actual)
    freeze=read(ROOT/'results/blankbest_1374_20261117/FREEZE.json')
    for name in ('source','binary'):
        actual=pin(ROOT/freeze[name]['path']);assert actual==freeze[name];pins.append(actual)
    assert freeze['margin']==0.00533242767891994
    checkpoint('PINS',status='PASS',pins=pins,margin=freeze['margin'])
    timed(['clang++','-O3','-std=c++17','-Wno-deprecated-declarations','-I',ROOT/'scripts',ROOT/'scripts/el1378_refill.cpp','-o',G/'refill'],'build',120)
    checkpoint('FREEZE',source=pin(ROOT/'scripts/el1378_refill.cpp'),binary=pin(G/'refill'),margin=freeze['margin'],stage3_not_yet_selected=True,
               selection='top certified S; abstain at gap<=margin; singleton returns',frontier_width=20000,frontier_bytes=256<<20)

_original_serialize=serialize

def serialize(plant,tag,cap,width=20000,key=None,tracker=False,limit=0,experiment='unchanged',first=False):
    path=_original_serialize(plant,tag,cap,width,key)
    s=path.read_text()
    if first:
        lines=s.splitlines();v=lines[0].split();v[4]='1';lines[0]=' '.join(v);s='\n'.join(lines)+'\n'
    track='-'
    if tracker:
        k=known(plant);track=G/'inputs'/(tag+'_logtruth.txt');track.write_text(' '.join(map(str,k['q']+sum(k['T'],[])))+'\n')
    path.write_text(s+f'{track} {limit} {experiment}\n');return path

def records(tag):
    p=G/'outputs'/(tag+'.json.texts.jsonl')
    return [json.loads(line) for line in p.read_text().splitlines()] if p.exists() else []

def charged():
    return sum(read(p)['elapsed_seconds'] for p in R.glob('SEAL_*.json'))

def run(plant,tag,cap,executable=None,**options):
    clock('solver_before_'+tag,True);assert charged()+cap<=7000,'SOLVER_BUDGET'
    path=serialize(plant,tag,cap,**options);out=G/'outputs'/(tag+'.json')
    assert not out.exists(),'DO_NOT_RERUN_SEALED_CALL'
    child=timed([executable or G/'refill',path,out],tag,cap+15)
    assert out.exists(),('NO_NATIVE_OUTPUT',tag)
    d=read(out)
    if child['watchdog_timeout']:d['status']='CAPPED'
    files=[pin(path)]+[pin(p) for p in sorted((G/'outputs').glob(tag+'.json*')) if p.is_file()]
    metadata={k:v for k,v in options.items() if k!='key'}
    if 'key' in options:
        metadata['supplied_names']=sum(x>=0 for x in options['key']['q'])
        metadata['supplied_row_cells']=sum(x>=0 for row in options['key']['T'] for x in row)
    checkpoint('SEAL_'+tag,plant=plant,tag=tag,cap=cap,options=metadata,child=child,files=files,**d)
    print(json.dumps(dict(tag=tag,status=d['status'],certificates=d['distinct_texts'],nodes=d['nodes'],first=d['first_certificate_seconds'],seconds=d['elapsed_seconds'],charged=charged())),flush=True)
    return d

def grade(plant,tag):
    seal=read(R/('SEAL_'+tag+'.json'))
    for f in seal['files']:assert pin(ROOT/f['path'])==f
    p=packet(plant);tops=[]
    for r in records(tag):
        w=r['witness'];verify(p,w);S=score(w['plaintext'],p,5);old=score(w['plaintext'],p,4)
        assert abs(S-w['S_unknown_mean'])<1e-10
        tops.append(dict(S=S,old4=old,record=r))
    assert all(x['S']>=y['S'] for x,y in zip(tops,tops[1:]))
    gap=tops[0]['S']-tops[1]['S'] if len(tops)>1 else None
    returned=bool(tops) and (len(tops)==1 or gap>read(R/'FREEZE.json')['margin'])
    null=plant.startswith('null');truth=None if null else known(plant)['plaintext']
    truthhash=hashlib.sha256(bytes(sum(truth,[]))).hexdigest() if truth else None
    meta=G/'outputs'/(tag+'.json.certificates.jsonl');metadata=[json.loads(s) for s in meta.read_text().splitlines()] if meta.exists() else []
    true=next((r for r in metadata if r['text_sha256']==truthhash),None)
    oldaccept=sum(r['old4']>=-2.46 for r in metadata)
    correct=lambda text:sum(x==y for a,b in zip(text,truth) for x,y in zip(a,b)) if truth else None
    bestcorrect=correct(tops[0]['record']['witness']['plaintext']) if tops else None
    oldfalse=sum(t['old4']>=-2.46 and truth is not None and correct(t['record']['witness']['plaintext'])<1007 for t in tops)
    row=dict(plant=plant,tag=tag,status=seal['status'],certified_texts=len(metadata),retained_texts=len(tops),first_certificate_seconds=seal['first_certificate_seconds'],
       seconds=seal['elapsed_seconds'],maximum_depth=seal['maximum_depth'],expanded=seal['expanded'],frontier_peak=seal['frontier_peak'],pruned=seal['beam_pruned'],
       outcome='returned' if returned else 'abstain' if tops else 'none',returned=returned,returned_correct=bestcorrect if returned else None,top_correct=bestcorrect,gap=gap,
       true_S_rank=1+sum(r['S']>true['S']+1e-10 for r in metadata) if true else None,true_seen=bool(true),
       pass_98_equivalent=bool(returned and truth is not None and bestcorrect>=1007),residuals_equivalent=bool(returned and truth is not None),
       all_retained_independently_reencrypt=True,rule1360_accepted=oldaccept,rule1360_verdict='accept' if oldaccept==1 else 'abstain' if oldaccept else 'none',
       rule1360_false_accepts_retained=oldfalse,S_false_accept=bool(returned and (null or bestcorrect<1007)),
       null_no_certificate_or_abstains=(not metadata or not returned) if null else None,
       null_A27v3_output_clean=(not returned or tops[0]['old4'] < -2.46) if null else None,
       null_clean=bool((not metadata or not returned) and (not returned or tops[0]['old4'] < -2.46)) if null else None,
       null_readable=bool(null and returned and tops[0]['old4']>=-2.46),sealed_before_grade=True)
    checkpoint('GRADE_'+tag,**row);print(json.dumps(row),flush=True);return row

def stage0():
    clock('stage0_correctness')
    toytruth=json.loads((ROOT/'generated/bfb1374/outputs/TOY.json.texts.jsonl').read_text().splitlines()[0])['witness']
    d=run('toy','TOY',30,width=0);assert d['status']=='ALL' and records('TOY')[0]['witness']['plaintext']==toytruth['plaintext'] and d['distinct_texts']==1
    d=run('toy','TOY_ALL_ROWS',30,width=0,key=toytruth);assert d['distinct_texts']==1
    rows_only=dict(q=packet('toy')['q'],T=toytruth['T'])
    d=run('toy','TOY_ROWS_ONLY',30,width=0,key=rows_only);assert d['distinct_texts']==1
    wrong=dict(q=toytruth['q'],T=[r[:] for r in toytruth['T']]);wrong['T'][1]=list(range(7));assert wrong['T'][1]!=toytruth['T'][1] and legal(wrong,7,3)
    d=run('toy','TOY_WRONG_ROW',30,width=0,key=wrong);assert d['status']=='UNSAT'
    checks=[]
    for plant in ('en0','en1','fi0','fi1'):
        k=known(plant);verify(packet(plant),k);d=run(plant,'ROUND_'+plant,15,key=k)
        assert d['distinct_texts']==1 and records('ROUND_'+plant)[0]['witness']['plaintext']==k['plaintext'];verify(packet(plant),records('ROUND_'+plant)[0]['witness']);checks.append(plant)
    for on in (False,True):
        tag='REPLAY_ON' if on else 'REPLAY_OFF';d=run('fi0',tag,60,tracker=on,first=True)
        assert d['distinct_texts']==1 and records(tag)[0]['witness']['plaintext']==known('fi0')['plaintext'],('REPLAY_EXACT_FAILED',tag)
    off=read(G/'outputs/REPLAY_OFF.json.observation.json');on=read(G/'outputs/REPLAY_ON.json.observation.json')
    assert off['sequence_sha256']==on['sequence_sha256'] and off['expanded']==on['expanded'],('TRACKER_CHANGED_SEARCH',off,on)
    checkpoint('STAGE0',status='PASS',toy_sets_equal=True,wrong_legal_row_unsat=True,known_roundtrips=checks,logging_replay=dict(off=off,on=on),replay_cap=60,replay_stop='first certificate in both arms')

def diagnose(plant,tag):
    rows=[json.loads(s) for s in (G/'outputs'/(tag+'.json.expansions.jsonl')).read_text().splitlines()]
    perdepth=[]
    for dep in sorted({r['depth'] for r in rows}):
        rs=[r for r in rows if r['depth']==dep];ranks=[r['truth_rank'] for r in rs if r['truth_rank']>=0]
        perdepth.append(dict(depth=dep,expansions=len(rs),letters=dict(collections.Counter(r['letter'] for r in rs)),legal_children=dict(collections.Counter(r['children'] for r in rs)),
                    frontier_min=min(r['frontier'] for r in rs),frontier_max=max(r['frontier'] for r in rs),truth_rank_best=min(ranks) if ranks else None,truth_rank_worst=max(ranks) if ranks else None))
    true=[r for r in rows if r['truth']];last=rows[-1] if rows else None
    letters=read(G/'outputs'/(tag+'.json.letters.json'));w=known(plant);p=packet(plant)
    counts=collections.Counter(x for row,cr in zip(w['plaintext'],p['crib']) for x,c in zip(row,cr) if c<0)
    for r in letters:r['unknown_count']=counts[r['letter']]
    checkpoint('DIAG_'+plant,per_depth=perdepth,letters=letters,true_expansions=true,last=last,
        maximum_true_depth=max((r['depth'] for r in true),default=-1),truth_pruned=read(G/'outputs'/(tag+'.json.observation.json'))['truth_pruned_depth'])

def stage1():
    assert read(R/'STAGE0.json')['status']=='PASS';clock('stage1_before')
    for plant in ('en0','fi0'):
        run(plant,'DIAG_'+plant,300,tracker=True);diagnose(plant,'DIAG_'+plant);grade(plant,'DIAG_'+plant)
    checkpoint('STAGE1',status='COMPLETE',charged_seconds=charged())

def oraclekey(plant,kind):
    p=packet(plant);k=known(plant);q=p['q'][:];T=[r[:] for r in p['T']]
    counts=collections.Counter(x for row,cr in zip(k['plaintext'],p['crib']) for x,c in zip(row,cr) if c<0)
    # Frozen oracle selection counts all 27 letters; ties use alphabet index.
    order=sorted(range(p['a']),key=lambda x:(-counts[x],x))
    chosen=[]
    if kind=='names':q=k['q'][:]
    elif kind.startswith('top'):chosen=order[:int(kind[3:])]
    elif kind=='least7':chosen=sorted(range(p['a']),key=lambda x:(counts[x],x))[:7]
    for x in chosen:T[x]=k['T'][x][:]
    return dict(q=q,T=T),chosen

def stage2():
    clock('stage2_before');tags=[];choices={}
    for plant,kind in [('en0','names'),('en0','top3'),('en0','top7'),('en0','top13'),('en0','least7'),('en1','names'),('en1','top7')]:
        if plant=='en1' and charged()+300+3600>7000:continue
        tag='LADDER_'+plant+'_'+kind;k,selected=oraclekey(plant,kind);choices[tag]=selected
        run(plant,tag,300,key=k,tracker=True);tags.append((plant,tag))
    checkpoint('STAGE2_SEALED',tags=tags,chosen_letters=choices,diagnostic_only=True)
    grades=[grade(p,t) for p,t in tags]
    checkpoint('STAGE2',status='COMPLETE',rows=grades,oracle_credit=False,charged_seconds=charged())

def exact_toy_followup():
    if (R/'TOY_PLANTED_CORRECTION.json').exists():
        assert read(R/'TOY_PLANTED_CORRECTION.json')['status']=='PASS'
        for tag in ('TOY_PLANTED_ROWS','TOY_PLANTED_WRONG_ROW'):
            for f in read(R/('SEAL_'+tag+'.json'))['files']:assert pin(ROOT/f['path'])==f
        return
    import itertools,random
    p=packet('toy');n,a=p['n'],p['a'];rs=readers(n,a)
    rows=[[list(t) for t in itertools.permutations(range(n)) if defect(t) in (0,2) and all((t[r]+1)%n!=rs[x] for r in rs)] for x in (1,2)]
    rng=random.Random(135000);k=dict(q=list(range(n)),T=[list(range(n)),rng.choice(rows[0]),rng.choice(rows[1])]);rng.shuffle(k['q'])
    text=[[1,2,1,0,2,1],[2,1,0,1,2,0]]
    assert encrypt(text,k,n,a)==p['ciphertext'] and legal(k,n,a)
    assert all(v<0 or v==w for v,w in zip(p['q'],k['q']))
    # Reproduce the recorded tiny construction without accessing bm1365 data.
    supplied=dict(q=p['q'],T=k['T'])
    d=run('toy','TOY_PLANTED_ROWS',30,width=0,key=supplied)
    assert d['distinct_texts']==1 and records('TOY_PLANTED_ROWS')[0]['witness']['plaintext']==text
    wrong=dict(q=k['q'],T=[r[:] for r in k['T']]);wrong['T'][1]=list(range(n))
    assert wrong['T'][1]!=k['T'][1] and legal(wrong,n,a)
    d=run('toy','TOY_PLANTED_WRONG_ROW',30,width=0,key=wrong);assert d['status']=='UNSAT'
    checkpoint('TOY_PLANTED_CORRECTION',status='PASS',seed=135000,source=pin(ROOT/'scripts/bm1365_run.py'),
        correction='Initial supplied-row toy used an equivalent certified witness. This follow-up regenerates the exact planted toy key from its recorded construction; no bm1365 generated data accessed.',
        exact_ciphertext_replay=True,true_rows_with_original_names_certify=True,one_wrong_legal_row_unsat=True)

def stage3():
    clock('stage3_before');assert read(R/'STAGE2.json')['status']=='COMPLETE'
    exact_toy_followup()
    choice={k:v for k,v in read(R/'STAGE3_CHOICE.json').items() if k not in ('utc','awake_seconds')}
    mode=choice['mode'];assert mode in ('frequent','names')
    source=(ROOT/'scripts/el1378_refill.cpp').read_text()
    prior='''    if(experiment=="frequent"&&p<a){weight=knownfreq[p];
     if(bv<0||weight>score||(weight==score&&cnt<sz)){sz=cnt;score=weight;bv=v;}}
    else if(experiment!="frequent"&&(cnt<sz||(cnt==sz&&weight>score))){sz=cnt;score=weight;bv=v;}'''
    assert prior in source
    source=source.replace(prior,'    if(cnt<sz||(cnt==sz&&weight>score)){sz=cnt;score=weight;bv=v;}')
    if mode=='frequent':
        phase='''
  // One input-only change: supplied-text frequency estimates unknown frequency.
  // MRV within the most frequent observed letter; then original name/trace logic.
  if(experiment=="frequent"){
   int pick=-1,weight=-1,small=100;
   for(int p=1;p<a;++p){if(!freq[p])continue;for(int r=0;r<n;++r){int v=ix(p,r),cnt=pc(d[v]);if(cnt<2)continue;
    if(knownfreq[p]>weight||(knownfreq[p]==weight&&cnt<small)){pick=v;weight=knownfreq[p];small=cnt;}}}
   if(pick>=0)return pick;
  }
'''
    else:
        phase='''
  // One input-only change: name MRV first; S ranks all resulting frontier states.
  if(experiment=="names"){
   int pick=-1,small=100;for(int r=0;r<n;++r){int v=ix(a,r),cnt=pc(d[v]);if(cnt>1&&cnt<small){pick=v;small=cnt;}}
   if(pick>=0)return pick;
  }
'''
    source=source.replace(' int prefix_choice(){',' int prefix_choice(){'+phase,1)
    path=ROOT/'scripts/el1378_decode.cpp';path.write_text(source)
    executable=G/'decode'
    timed(['clang++','-O3','-std=c++17','-Wno-deprecated-declarations','-I',ROOT/'scripts',path,'-o',executable],'build_decode',120)
    note=f'''# ENGLADDER pre-run decision — step1378

Diagnosis C: the English truth partial is stalled at depth32, ranks2–50, while all7,207 logged branches score zero unknown characters. Finnish reaches useful language evidence and returns exact truth. No Eye or fresh inputs are involved.

ONE input-only change: {choice['description']} {choice['reason']}

Freeze: 900 s each on en0, en1, null_en0 and fi0, one worker, same 20,000 requested/256 MiB frontier, exact L1249 propagation, S tables, legal certificates and top-S selection; abstain at gap≤0.00533242767891994. No oracle components or logging truth file are supplied. Seal all outputs before grading. Pass plants at≥1,007/1,027 with every residual proven equivalent by legal all-nine re-encryption; null must produce no certificate or abstain; any returned text must fail frozen A27v3. No fresh run; handoff only if both English plants, fi0 and null pass.
'''
    if not REPLAY:(ROOT/'notes/ENGLADDER_20261117.md').write_text(note)
    (R/'PRE_RUN_NOTE.md').write_text(note)
    checkpoint('STAGE3_FREEZE',**choice,source=pin(path),binary=pin(executable),note=pin(R/'PRE_RUN_NOTE.md'),
        caps={p:900 for p in ('en0','en1','null_en0','fi0')},frontier_width=20000,frontier_bytes=256<<20,tracker=False,oracle_input=False,
        margin=read(R/'FREEZE.json')['margin'],charged_before=charged(),success='>=1007/1027 and all-nine legal equivalence; clean null',fresh_run=False)
    tags=[]
    for plant in ('en0','en1','null_en0','fi0'):
        if plant=='fi0' and charged()+900>7000:
            checkpoint('DROPPED_FI0',reason='7000 worker-second cap');continue
        tag='DECODE_'+plant;run(plant,tag,900,experiment=mode,executable=executable);tags.append((plant,tag))
    checkpoint('STAGE3_SEALED',tags=tags,selection='same frozen S and margin; all outputs sealed before grading')
    grades=[grade(p,t) for p,t in tags];by={r['plant']:r for r in grades}
    passed=all(by.get(p,{}).get('pass_98_equivalent') for p in ('en0','en1','fi0')) and by['null_en0']['null_clean']
    if passed:
        checkpoint('FRESH_HANDOFF',status='FROZEN_NOT_RUN',pipeline=read(R/'STAGE3_FREEZE.json'),plants='2 EN +2 FI new 7/16 plants from unused alias-checked works; fresh legal keys',
            exclude='all1360/1362 fresh inputs; all1368/1370 development/training works and aliases',matched_null='same frozen suffix-shuffle null with known positions preserved',
            cost_per_case_worker_seconds=900,max_workers=1,seal='all outputs before evaluator answers',success='>=1007/1027 with proven all-nine equivalence, 3/4 fresh plants and clean null')
    next_task='Run the frozen lane3 fresh handoff when its one-worker slot is available.' if passed else 'Test complete legal-row branching on en1, preserving the frozen S/margin and en0, fi0 and null controls.'
    checkpoint('STAGE3',status='DEV_PASS_HANDOFF_ONLY' if passed else 'DEV_FAIL',rows=grades,next_task=next_task,fresh_run=False,charged_seconds=charged())

if __name__=='__main__':
    {'init':init,'stage0':stage0,'stage1':stage1,'stage2':stage2,'stage3':stage3}[sys.argv[1]]()
