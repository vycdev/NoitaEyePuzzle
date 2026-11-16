"""PREFIXDFS1332: bounded exact prefix-search pilot on synthetic card puzzles."""
import os, sys
sys.dont_write_bytecode = True
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[k] = '1'
import ast, ctypes, datetime as dt, hashlib, itertools, json, math, random, shutil, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/pd1332'; R = ROOT/'results/prefixdfs_1332_20261116'
START = dt.datetime.fromisoformat('2026-11-16T17:31:35+00:00'); LIMIT = 10800
for d in ('tmp','cache','inputs','outputs'):
    (G/d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names):
    nodes=[x for x in ast.parse(Path(path).read_text()).body if isinstance(x,(ast.FunctionDef,ast.ClassDef)) and x.name in names]
    assert {x.name for x in nodes} == set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','event','readers','inverse','defect','legal','encrypt','decrypt','certificate'})
defs(ROOT/'scripts/mf1322_run.py',{'keyfile','beam_input','beam_parse'})
defs(ROOT/'scripts/tq1283_replay.py',{'physical'})
defs(ROOT/'scripts/cr1327_common.py',{'independent'})
def pin(p):
    p=Path(p);b=p.read_bytes();return dict(path=str(p.relative_to(ROOT)),bytes=len(b),sha256=hashlib.sha256(b).hexdigest())
def clock(stage,launch=False):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free))
    assert elapsed<LIMIT,'THREE_HOUR_CAP'
    if launch:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage,**kw):
    sec=clock('checkpoint_'+stage);event('STAGES',dict(stage=stage,seconds=sec,**kw));print(json.dumps(dict(stage=stage,seconds=sec,**kw)),flush=True)
def background():
    try:os.nice(10)
    except PermissionError:pass
    qos=getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos:qos(9,0)
def call(args,tag,cap):
    elapsed=clock('launch_'+tag,True);assert LIMIT-elapsed>cap+120,'CLOSEOUT_RESERVE'
    start=time.monotonic()
    with (G/'tmp'/(tag+'.log')).open('w') as f:
        p=subprocess.Popen(list(map(str,args)),stdout=f,stderr=subprocess.STDOUT)
        event('CHILDREN',dict(event='launch',tag=tag,pid=p.pid,cap=cap))
        try:p.wait(timeout=cap)
        finally:
            if p.poll() is None:p.kill();p.wait()
            event('CHILDREN',dict(event='reap',tag=tag,pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-start))
    assert p.returncode==0,(tag,p.returncode,(G/'tmp'/(tag+'.log')).read_text()[-2000:])
    return time.monotonic()-start
def native(mode,tag,source='tiny',extra=(),cap=180):
    output=G/'outputs'/(tag+'.json')
    call([G/'prefixdfs',mode,G/'inputs'/(source+'.in'),G/'inputs'/(source+'.warm'),output,*extra],tag,cap)
    dump('SEAL_'+tag,dict(output=pin(output),utc=utc()))
    return read(output)
def setup():
    background();clock('stage0_before',True)
    dump('START',dict(start_utc=START.isoformat(),hard_limit_seconds=LIMIT,initial_free_bytes=37080000*1024,initial_disk_utc='2026-11-16T17:31:52Z',workers=1,numerical_threads=1,clock='UTC elapsed charges setup and waits on nonsleeping Mac',synthetic_only=True,no_venv_writes=True,owned=['scripts/pd1332_*','generated/pd1332/','results/prefixdfs_1332_20261116/','notes/PREFIXDFS_20261116.md','lane1 ledger/README/map'],input_allowlist=['generated/cr1327/inputs/{tiny,p43_en_75,p43_fi_75}.json','generated/cr1327/inputs/tiny.warm','generated/cr1327/answers/p43_{en,fi}_75.json','results/conflictrepair_1327_20261116/{STAGE0,STAGE1_INPUTS,CASE_*_directed}.json','named predecessor solver scripts/notes','ledger/README/map','notes/pending/*_IDEAS_ROWS.md']))
    protocol=dict(utc=utc(),order='Clock increasing, body0..8 within clock; branch each variable row when its first move must be applied. Check that emission before branching because its own move affects only later emissions. Names are a global injective origin-card/glyph map, extended incrementally.',catalogue='Unchanged1327 legal L1249 identity/3-cycle/double-swap rows; row0 identity. Deterministic catalogue order; no true-first ordering in unknown search.',detection='200 seeded random wrong legal rows per language, variable letter uniform among prefix-used letters. Absent letters recorded separately. Delay is first-conflict index minus first-use index, in processed emissions. No conflict is censored, never set to zero.',seed=dict(en=1332001,fi=1332002),windows='Exhaustive one-row fanout along the true key, through and including the emission at the next new variable letter first use. No next move applied before its emission. Recompute windows for each1327 damaged subset with undamaged rows fixed.',estimate='True-spine multiplicative fanout: previous survival products times catalogue sweep cost at each next level. Report nodes and seconds; product assumes fanouts transfer to wrong ancestors and is an estimate, not a lower bound. Unused rows are free in supplied-prefix feasibility and are collapsed to one completion in the effective estimate. Also report optimistic effective time divided by100.',stop='If effective estimated k8 time exceeds30000s in both languages, stop after Stage0. Otherwise six first-use and six random-order300s basin calls. Stage1 needs certified>=1007 at k>=8 and random order failing or>=5x slower. Only then Stage2.',stage1_seconds=300,stage2_seconds=1200,beam='Unchanged1322 beam256; no supplied names; exact legal-key nine-message replay;>=1007 correct. Residual equivalence requires exact replay and all supplied prefixes.',stage2='2EN+2FI development; at least2/4 then separately freeze fresh alias-checked2EN+2FI and shuffled-text null before generating. Owner98%+equivalence rule preserved.',sources=[pin(ROOT/'scripts'/p) for p in ('pd1332_search.cpp','pd1332_run.py','cr1327_search.cpp')])
    dump('PROTOCOL',protocol)
    pins=[]
    tiny=read(ROOT/'generated/cr1327/inputs/tiny.json');beam_input(tiny,G/'inputs/tiny.in');shutil.copyfile(ROOT/'generated/cr1327/inputs/tiny.warm',G/'inputs/tiny.warm')
    for la in ('en','fi'):
        pth=ROOT/f'generated/cr1327/inputs/p43_{la}_75.json';ap=ROOT/f'generated/cr1327/answers/p43_{la}_75.json';p=read(pth);ans=read(ap)
        pins.extend([pin(pth),pin(ap)]);beam_input(p,G/f'inputs/{la}.in');keyfile(G/f'inputs/{la}.warm',ans['key'])
    pins.extend([pin(ROOT/'generated/cr1327/inputs/tiny.json'),pin(ROOT/'generated/cr1327/inputs/tiny.warm')]);dump('INPUT_PINS',pins)
    call(['clang++','-O3','-std=c++17',ROOT/'scripts/pd1332_search.cpp','-o',G/'prefixdfs'],'compile',120)
    tiny_result=native('tiny','tiny',cap=240)
    prior=read(ROOT/'generated/cr1327/outputs/tiny.json');assert tiny_result['zero_tuples']==prior['brute_naming_SAT_tuples']==4
    true={la:native('true','true_'+la,la) for la in ('en','fi')}
    dump('CORRECTNESS',dict(status='PASS',tiny=tiny_result,prior_brute_naming=pin(ROOT/'generated/cr1327/outputs/tiny.json'),true_keys={la:{k:v for k,v in value.items() if k!='moves'} for la,value in true.items()}))
    checkpoint('stage0_correctness',zero_tuples=tiny_result['zero_tuples'],true_keys=2)
def summarize_estimate(raw):
    parents=1;nodes=0;seconds=0;effective_parents=1;effective_nodes=0;effective_seconds=0
    for v in raw['windows']:
        nodes+=parents*v['legal'];seconds+=parents*v['seconds'];parents*=v['survivors']
        absent=v['first_use']==766
        effective_nodes+=effective_parents*(1 if absent else v['legal'])
        effective_seconds+=effective_parents*(v['seconds']/v['legal'] if absent else v['seconds'])
        effective_parents*=1 if absent else v['survivors']
    return dict(order=raw['order'],nodes=nodes,seconds=seconds,leaves=parents,effective_nodes=effective_nodes,effective_seconds=effective_seconds,effective_leaves=effective_parents,optimistic_seconds=effective_seconds/100,heuristic_only=True)
def pilot():
    background();clock('stage0_detection_before',True);assert read(R/'CORRECTNESS.json')['status']=='PASS'
    specs=read(ROOT/'results/conflictrepair_1327_20261116/STAGE1_INPUTS.json')['rows'];rows=[]
    for li,la in enumerate(('en','fi')):
        raw=native('pilot','detection_'+la,la,[1332001+li,200],600)
        valid=sorted(v['delay'] for v in raw['samples'] if v['delay']>=0)
        def quantile(q):
            z=(len(valid)-1)*q;i=int(z);return valid[i]+(valid[min(i+1,len(valid)-1)]-valid[i])*(z-i)
        used=[x for x in raw['windows'] if x['first_use']<766]
        allcounts=sorted(x['survivors'] for x in used)
        estimates=[]
        for spec in [v for v in specs if v['language']==la]+[dict(tag=la+'_all26',k=26,corrupted_letters=list(range(1,27)))]:
            tag='estimate_'+spec['tag'];v=native('estimate',tag,la,[','.join(map(str,spec['corrupted_letters']))],600)
            estimates.append(dict(tag=spec['tag'],k=spec['k'],**summarize_estimate(v)))
        row=dict(language=la,sampled=200,detected=len(valid),censored=200-len(valid),median=quantile(.5),p90=quantile(.9),minimum=min(valid),maximum=max(valid),used_letters=len(used),unused_letters=[x['letter'] for x in raw['windows'] if x['first_use']==766],surviving_rows_used_median=(allcounts[(len(allcounts)-1)//2]+allcounts[len(allcounts)//2])/2,surviving_rows_used_min=min(allcounts),surviving_rows_used_max=max(allcounts),windows=raw['windows'],estimates=estimates)
        rows.append(row);dump('DETECTION_'+la,row);checkpoint('stage0_detection_'+la,median=row['median'],p90=row['p90'],k8_seconds=next(v for v in estimates if v['k']==8)['effective_seconds'])
    stop=all(next(v for v in row['estimates'] if v['k']==8)['effective_seconds']>30000 for row in rows)
    dump('STAGE0',dict(status='PASS',rows=rows,power_stop=stop,stage1='SKIPPED_POWER_RULE' if stop else 'ADMITTED',stage2='SKIPPED_POWER_RULE' if stop else 'PENDING_STAGE1',no_family_exclusion=True))
    checkpoint('stage0_complete',power_stop=stop)
if __name__=='__main__':
    {'setup':setup,'pilot':pilot}[sys.argv[1]]()
