"""TCFIRST1297: names first on synthetic card puzzles; no Eye input access.

Run stages with the lane Python, -B. Bulk and all temporary files are owned.
The frozen 1283 scorer and move search are changed only to clamp reset names.
"""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, collections, datetime as dt, hashlib, itertools, json, math, random, re, shutil, subprocess, time, unicodedata
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/tf1297'; R=ROOT/'results/tcfirst_1297_20261111'
OLD=ROOT/'results/tcladder_1283_20261110/v2'; OG=ROOT/'generated/tq1283/v2'
START=dt.datetime.fromisoformat('2026-11-11T02:41:21+00:00')
PY='/Users/vycdev/eyeloop/venv/bin/python'
ABC='abcdefghijklmnopqrstuvwxyz '
L=[98,102,117,101,136,123,118,119,113]
NODES=[(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]),(24,[(0,),(1,),(2,)])]
for d in ('tmp','cache','inputs','answers','outputs','names'):(G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
    p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
    tmp=G/'tmp'/('atomic_'+hashlib.sha256(str(p).encode()).hexdigest())
    tmp.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False,ensure_ascii=False)+'\n');os.replace(tmp,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
    p=Path(p);b=p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def event(n,x):
    with (R/(n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage,solver=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<12600,'THREE_AND_HALF_HOUR_LIMIT'
    if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def defs(path,names,ns):
    nodes=[n for n in ast.parse(Path(path).read_text()).body if isinstance(n,(ast.FunctionDef,ast.ClassDef)) and n.name in names]
    assert {n.name for n in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'normalize','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
import numpy as np
from scipy.optimize import linear_sum_assignment
defs(ROOT/'scripts/tq1283_model.py',{'source','Union','lm_score','make'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())

def child(args,tag,timeout):
    clock('launch_'+tag,solver=True);beg=time.monotonic();log=G/'tmp'/(tag+'.log')
    with log.open('w') as fd:
        c=subprocess.Popen([str(x) for x in args],stdout=fd,stderr=subprocess.STDOUT)
        event('CHILDREN',dict(event='launch',tag=tag,pid=c.pid,timeout=timeout))
        capped=False
        try:rc=c.wait(timeout=timeout)
        except subprocess.TimeoutExpired:capped=True;c.kill();rc=c.wait()
        finally:
            if c.poll() is None:c.kill();c.wait()
    row=dict(event='reap',tag=tag,pid=c.pid,returncode=rc,capped=capped,seconds=time.monotonic()-beg,reaped=True,log=pin(log))
    event('CHILDREN',row);return row

def build():
    text=(ROOT/'scripts/tq1283_search.cpp').read_text()
    changes=[
      ('mt19937_64 rng;', 'mt19937_64 rng; vector<int> fixednames;'),
      ('for(int j=0;j<a;++j)k.t.push_back(randomrow(j));return k;', 'for(int j=0;j<a;++j)k.t.push_back(randomrow(j)); if(!fixednames.empty())k.q=fixednames; return k;'),
      ('Key fitnames(Key k,const vector<vector<int>>&text){', 'Key fitnames(Key k,const vector<vector<int>>&text){\n if(!fixednames.empty())return k;'),
      ('if(mode<35){int x=ri(n),y=ri(n-1);if(y>=x)++y;swap(k.q[x],k.q[y]);}', 'if(mode<35){int x=ri(n),y=ri(n-1);if(y>=x)++y;if(fixednames.empty())swap(k.q[x],k.q[y]);}'),
      ('Key current=randomkey();ifstream warm(argv[6]);', 'ifstream nf(string(argv[6])+".names"); if(nf){fixednames.resize(n);for(int&x:fixednames)nf>>x;}\n Key current=randomkey();ifstream warm(argv[6]);'),
      ('Eval ce=evaluate(current),best=ce;', 'if(!fixednames.empty())current.q=fixednames;\n Eval ce=evaluate(current),best=ce;')]
    for before,after in changes:
        assert text.count(before)==1,before;text=text.replace(before,after)
    (G/'search.cpp').write_text(text)
    c=child(['clang++','-O3','-std=c++17',G/'search.cpp','-o',G/'search'],'compile',120)
    assert c['returncode']==0
    dump('NATIVE_PATCH',dict(base=pin(ROOT/'scripts/tq1283_search.cpp'),derived=pin(G/'search.cpp'),binary=pin(G/'search'),replacements=changes,scope='Only clamped naming: name-swap/Hungarian proposals become no-ops; fresh restarts retain names. Move proposals, score, LM, temperature and candidate selection unchanged.'))

def setup():
    clock('stage0_before',solver=True)
    dump('ENVIRONMENT',dict(start_utc=START.isoformat(),free_bytes=shutil.disk_usage(ROOT).free,workers=2,deadline_seconds=12600,synthetic_only=True,owned=['scripts/tf1297*','generated/tf1297','results/tcfirst_1297_20261111','notes/TCFIRST_20261111.md','notes/IDEAS.md','notes/pending/*_IDEAS_ROWS.md'],inputs='Exact 1283v2 protocol/source/LM metadata and their pinned public bodies; 1283 synthetic dev/null packets and answers; 1279 public S3 geometry; 1283/1266/1254 source files; no Eye packets.'))
    dump('SOURCES',read(OLD/'SOURCES.json'))
    # This existing regeneration routine operates under this task's G/R only.
    defs(ROOT/'scripts/tz1294_run.py',{'restore_check'},globals());restore_check()
    dev=[]
    for name in ('GRADE_p29_en_p29_fi','GRADE_p29_en_known50_p29_fi_known50','GRADE_p29_en_known75_p29_fi_known75'):
        receipt=read(OLD/(name+'.json'))
        for row in receipt['rows']:
            old=next(r for r in read(OLD/'SUMMARY.json')['rows'] if r['tag']==row['tag']);assert row==old
            dev.append({k:row[k] for k in ('tag','known_letters','characters_correct','names_correct','success','certified','selected_LM','oracle_LM','seconds')})
    dump('OLD_DEV_REPLAY',dict(status='PASS',rows=dev,receipt_only=True,no_reruns=True))
    trips=[]
    for j in range(3):
        p=make('roundtrip'+str(j),29,('en','fi','en')[j],129700100+j)
        ans=read(G/'answers'/('roundtrip'+str(j)+'.json'))
        assert decrypt(p['ciphertext'],ans['key'],29)==ans['plaintext']
        assert certificate(p,ans['key'],ans['plaintext'])
        trips.append(dict(case=j,characters=1027,mismatches=0))
    dump('ROUNDTRIPS',dict(status='PASS',cases=trips,characters=3081))
    build()
    dump('PROTOCOL',dict(frozen_utc=utc(),names_mode='CLAMP, no naming changes in annealer or fresh restarts',estimator='Independent-glyph backward likelihood on the ciphertext opening tree through clock47, 918 total nodes. State=physical position; emission at readers weighted by pinned LM unigram frequencies (or a delta for a supplied letter). A glyph not observed is excluded at a known reader. Transition is advance -1 with probability 1-4/p, else uniform mixing; letter0 has exact advance, unknown letter uses unigram expected identity probability. Child likelihoods multiply; common openings counted once. Per-glyph uniform reset prior; Sinkhorn scales likelihoods to a doubly stochastic surrogate posterior, Hungarian selects one-to-one reset naming. This is an approximate posterior, not a legal-key certificate.',window=48,sinkhorn_iterations=100,estimator_fractions=[0,.25,.5],primary_seeds='1297002000000 + 1000*language_index + case_index, ten per language; same plants at each known fraction',controls='C0nd: independent uniform free no-double moves with NO advance. Position shuffle: random permutation of all 918 opening-tree glyph nodes, preserving common openings; supplied letters remain aligned to the original plaintext. Repeat per fraction. Conditional reset-letter information may exceed naive permutation chance; report empirical permutation baseline and significance, do not call an informative control chance.',robustness='W8 advance followed by a uniform 8-site derangement, all no-double; report only',scaling='p83 four per language, zero known, no solve',stage1_gate='At 0 or25%: both language medians exact>=20/29 and top3>=26/29, both controls at permutation chance (upper-tail p>.01). If not, only oracle25/0 plus lowest-rung matched shuffle nulls.',stage2='Same1283dev EN/FI at50,25,10,0%;1200s inclusive per call; descend separately, stop each language first failure. True names clamped oracle25/0 in both languages. Same pinned prefix smoother/rounding warm moves with reset names overwritten by arm naming; no true moves supplied.',stage0_positive='EN dev75%, true names only; pinned1283prefix smoother warm moves;1200s inclusive; exact1027 and legal all-nine replay required.',stage2_gate='Both languages pass below511 supplied letters, or EN50 pass. Oracle results diagnose moves, do not qualify the estimated-names pipeline for fresh validation.',success='>=1007/1027 plus exact independent legal all-nine reencryption, residual differences certified equivalent by returned witness',stage3='Only estimated-names Stage2 gate: freeze,4unused alias-checked works2EN2FI plus2nulls at lowest common passing rung; seal before grading;>=3/4 and0legalnull',old_protocol=pin(OLD/'PROTOCOL.json'),LM=pin(OLD/'LM.json'),pins=[pin(ROOT/'scripts/tf1297_run.py')],no_eye=True))
    p=read(G/'inputs/p29_en.json');ans=read(G/'answers/p29_en.json')
    p['crib']=[[x if t<int(.75*len(rr)) else None for t,x in enumerate(rr)] for rr in ans['plaintext']]
    write(G/'inputs/positive75.json',dict(p,fixed_q=ans['key']['q']))
    write(G/'answers/positive75.json',ans)
    clock('stage0_setup_after')

def solve(tag,cap=1200):
    beg=time.monotonic();p=read(G/'inputs'/(tag+'.json'));stem=G/'outputs'/tag
    try:os.nice(10)
    except PermissionError:pass
    import ctypes
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos:qos(9,0)
    native_input(p,str(stem)+'.in');warm=Path(str(stem)+'.warm')
    if any(x is not None for rr in p['crib'] for x in rr):
        defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},globals())
        defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},globals())
        defs(ROOT/'scripts/tq1283_soft.py',{'prepare'},globals())
        soft=prepare(p,stem,min(120.,cap-30))
        c=child([G/'search','--round',soft,warm],tag+'_round',max(1,cap-(time.monotonic()-beg)-10))
        assert c['returncode']==0
    Path(str(warm)+'.names').write_text(' '.join(map(str,p['fixed_q']))+'\n')
    remaining=cap-(time.monotonic()-beg)-3
    c=child([G/'search',str(stem)+'.in',G/f'lm_{p["language"]}.bin',str(stem)+'.native',str(remaining),'1283',warm],tag+'_native',remaining+1)
    assert c['returncode']==0
    out=parse(str(stem)+'.native');assert out['key']['q']==p['fixed_q']
    out.update(certificate=certificate(p,out['key'],out['plaintext']),seconds=time.monotonic()-beg)
    out['status']='CERTIFIED' if out['certificate'] else 'CAPPED'
    write(G/'outputs'/(tag+'.json'),out)

def batch(tags,cap=1200):
    assert len(tags)<=2
    cs=[]
    for tag in tags:
        assert 12600-clock('batch_before_'+tag,solver=True)>cap+300
        log=G/'outputs'/(tag+'.log');fd=log.open('w');beg=time.monotonic()
        c=subprocess.Popen([PY,'-B',__file__,'solve',tag,str(cap)],stdout=fd,stderr=subprocess.STDOUT)
        event('BATCH_CHILDREN',dict(event='launch',tag=tag,pid=c.pid,cap=cap));cs.append((tag,c,fd,beg))
    rows=[]
    try:
        for tag,c,fd,beg in cs:
            try:rc=c.wait(timeout=max(1,cap+3-(time.monotonic()-beg)))
            except subprocess.TimeoutExpired:c.terminate();rc=c.wait(timeout=5)
            fd.close();assert rc==0,(tag,rc)
            event('BATCH_CHILDREN',dict(event='reap',tag=tag,pid=c.pid,returncode=rc,reaped=True))
    finally:
        for tag,c,fd,beg in cs:
            if c.poll() is None:c.terminate();c.wait(timeout=5)
            fd.close()
    sealname='SEAL_'+'_'.join(tags)
    dump(sealname,dict(sealed_utc=utc(),outputs=[pin(G/'outputs'/(tag+'.json')) for tag in tags]))
    for tag in tags:
        p=read(G/'inputs'/(tag+'.json'));ans=read(G/'answers'/(tag+'.json'));out=read(G/'outputs'/(tag+'.json'))
        good=certificate(p,out['key'],out['plaintext']);assert good==out['certificate']
        correct=sum(x==y for rr,tt in zip(ans['plaintext'],out['plaintext']) for x,y in zip(rr,tt))
        lm=lm_score(out['plaintext'],p['language']);assert abs(lm-out['lm'])<1e-7
        rows.append(dict(tag=tag,language=p['language'],known=sum(x is not None for rr in p['crib'] for x in rr),characters_correct=correct,names_correct=sum(x==y for x,y in zip(ans['key']['q'],out['key']['q'])),certificate=good,residual_equivalent=good,success=good and correct>=1007,selected_LM=lm,true_LM=lm_score(ans['plaintext'],p['language']),seconds=out['seconds'],reader_hits=out['reader_hits'],crib_hits=out['crib_hits'],proposals=out['proposals'],seal=sealname))
    dump('GRADE_'+'_'.join(tags),dict(rows=rows));return rows

def positive():
    clock('stage0_positive_before');rows=batch(['positive75'])
    passed=rows[0]['characters_correct']==1027 and rows[0]['certificate']
    dump('STAGE0',dict(status='PASS' if passed else 'FAIL',roundtrips=3,characters=3081,old_dev_replay=True,positive=rows[0]))
    clock('stage0_after',passed=passed);print(json.dumps(rows),flush=True)

if __name__=='__main__':
    if sys.argv[1]=='setup':setup()
    elif sys.argv[1]=='solve':solve(sys.argv[2],float(sys.argv[3]))
    elif sys.argv[1]=='positive':positive()
