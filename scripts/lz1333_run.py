"""LAZYROWS1333: synthetic puzzle entry decisions, bounded native children."""
import os, sys
sys.dont_write_bytecode = True
for _k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS',
           'VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS',
           'RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_k] = '1'
import ast, ctypes, datetime as dt, hashlib, json, math, shutil, subprocess, time
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/lz1333'; R = ROOT/'results/lazyrows_1333_20261116'
START = dt.datetime.fromisoformat('2026-11-16T17:48:00+00:00'); LIMIT = 12600
for _d in ('tmp','cache','inputs','outputs'):
    (G/_d).mkdir(parents=True, exist_ok=True)
R.mkdir(parents=True, exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'), TMP=str(G/'tmp'), TEMP=str(G/'tmp'),
                  XDG_CACHE_HOME=str(G/'cache'), CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),
                  PYTHONDONTWRITEBYTECODE='1')
def defs(path, names):
    nodes = [v for v in ast.parse(Path(path).read_text()).body
             if isinstance(v,(ast.FunctionDef,ast.ClassDef)) and v.name in names]
    assert {v.name for v in nodes} == set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),globals())
defs(ROOT/'scripts/tq1283_common.py', {'utc','read','write','dump','event','readers',
     'inverse','defect','legal','encrypt','decrypt','certificate'})
defs(ROOT/'scripts/mf1322_run.py', {'keyfile','beam_input','beam_parse'})
defs(ROOT/'scripts/tq1283_replay.py', {'physical'})
defs(ROOT/'scripts/cr1327_common.py', {'independent'})
def pin(path):
    p = Path(path); b = p.read_bytes()
    return dict(path=str(p.relative_to(ROOT)), bytes=len(b), sha256=hashlib.sha256(b).hexdigest())
def clock(stage, launch=False):
    elapsed = (dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    free = shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,charged_awake_seconds=elapsed,free_bytes=free))
    assert elapsed < LIMIT, '3.5_HOUR_CAP'
    if launch: assert free >= 6*1024**3, 'DISK_BELOW_6_GIB'
    return elapsed
def checkpoint(stage, **kw):
    elapsed = clock('checkpoint_'+stage)
    event('STAGES',dict(stage=stage,seconds=elapsed,**kw))
    print(json.dumps(dict(stage=stage,seconds=elapsed,**kw)),flush=True)
def background():
    try: os.nice(10)
    except PermissionError: pass
    qos = getattr(ctypes.CDLL(None),'pthread_set_qos_class_self_np',None)
    if qos: qos(9,0)
def batch(jobs):
    """At most two single-thread workers; the controller sleeps while waiting."""
    assert 1 <= len(jobs) <= 2
    active = []
    try:
        for args,tag,cap in jobs:
            elapsed = clock('launch_'+tag,True)
            assert LIMIT-elapsed > cap+180, 'CLOSEOUT_RESERVE'
            log = (G/'tmp'/(tag+'.log')).open('w'); begin = time.monotonic()
            child = subprocess.Popen(list(map(str,args)),stdout=log,stderr=subprocess.STDOUT)
            active.append((child,log,begin,tag,cap))
            event('CHILDREN',dict(event='launch',tag=tag,pid=child.pid,cap=cap))
        for child,log,begin,tag,cap in active:
            child.wait(timeout=max(1,cap-(time.monotonic()-begin)))
            assert child.returncode == 0,(tag,child.returncode)
    finally:
        for child,log,begin,tag,cap in active:
            if child.poll() is None: child.kill(); child.wait()
            log.close()
            event('CHILDREN',dict(event='reap',tag=tag,pid=child.pid,
                                 returncode=child.returncode,seconds=time.monotonic()-begin))
def seal(tag):
    p = G/'outputs'/(tag+'.json'); dump('SEAL_'+tag,dict(output=pin(p),utc=utc()))
    return read(p)
def search_job(tag, la, blank, cap=300, random_order=False, eager=False, warm=None):
    binary = G/('eager' if eager else 'lazy')
    source = G/'inputs'/(la+'.in')
    warm = warm or G/'inputs'/(la+'.warm')
    output = G/'outputs'/(tag+'.json')
    seed = 1333001 + int(la=='fi')
    return ([binary,'search',source,warm,output,','.join(map(str,blank)),cap,seed,
             int(random_order)], tag, cap+15)
def specs():
    return read(ROOT/'results/conflictrepair_1327_20261116/STAGE1_INPUTS.json')['rows']
def used(la):
    p = read(ROOT/f'generated/cr1327/inputs/p43_{la}_75.json')
    return sorted({x for row in p['crib'] for x in row if x is not None and x})
def setup():
    background(); clock('stage0_before',True)
    dump('START',dict(start_utc=START.isoformat(),initial_free_bytes=148400000*1024,
         initial_disk_utc='2026-11-16T17:48:00Z',hard_limit_seconds=LIMIT,workers=2,
         numerical_threads=1,clock='UTC elapsed, including setup and waits, on nonsleeping Mac',
         synthetic_only=True,no_venv_writes=True,
         owned=['scripts/lz1333_*','generated/lz1333/','results/lazyrows_1333_20261116/',
                'notes/LAZYROWS_20261116.md','lane1 ledger/README/map'],
         input_allowlist=['generated/pd1332/inputs/{tiny,en,fi}.{in,warm}',
             'generated/cr1327/inputs/{p43_en_75,p43_fi_75,tiny,en_k3,en_k8,en_k14,fi_k3,fi_k8,fi_k14}.json',
             'generated/cr1327/inputs/{en_k3,en_k8,en_k14,fi_k3,fi_k8,fi_k14}.warm',
             'generated/cr1327/answers/p43_{en,fi}_75.json',
             'generated/cr1327/lm_{en,fi}.bin','scripts/{cr1327,pd1332,mf1322,tq1283}_*',
             'named predecessor notes/receipts','ledger/README/map','notes/pending/*_IDEAS_ROWS.md']))
    pins = []
    for source in ('tiny','en','fi'):
        for ext in ('in','warm'):
            p = ROOT/f'generated/pd1332/inputs/{source}.{ext}'
            shutil.copyfile(p,G/'inputs'/p.name); pins.append(pin(p))
    for s in specs():
        p = ROOT/f'generated/cr1327/inputs/{s["tag"]}.warm'; pins.append(pin(p))
    dump('INPUT_PINS',pins)
    dump('PROTOCOL',dict(utc=utc(),model='L1249,43 cards,A27,readers supplied,names unknown,row0 identity',
         event_order='Unchanged1332 increasing clock then body0..8; supplied prefixes only,766 emissions.',
         trace='For a read at clock t, trace its reader backward through t prior moves; each step pulls (T[position]+1)%n. Only branch when an entry on this dependency path is undecided.',
         extension='Exact structural completion to identity,3-cycle or two disjoint swaps; injectivity and reader no-double legality checked after every entry choice. Unqueried entries completed only at a prefix-feasible leaf.',
         naming='Global bijection extended by resolved origins; never supplied or guessed.',
         branch_order='Prefer origins already named with observed glyph when remaining trace is resolved; then unchanged entry, then increasing source. Random-order arm shuffles all feasible values.',
         stage0='10000 partials at7,1000 at43 versus full catalogue; seven-card4/17161 oracle; both fully specified true keys pass766. Ladder300s each:1327 damaged subsets3,8,14 blanked,then all prefix-used rows blank.',
         seeds={'validation':'1333000+n','search_en':1333001,'search_fi':1333002},
         node_definition='nodes counts extendable entry children actually visited; value_trials includes completion-rejected and known-name-rejected values; calls also include observations.',
         projection='Heuristic exponential growth N8/N3 per added prefix-used blank row; project300s-capped k8 time to all used rows at constant cost/node. Capped N8 is observed work, not a complete tree. Record nominal and effective unknown counts.',
         stop='Both k8 unsolved and both all-used projections>120000s:stop after ladder. Otherwise basin.',
         stage1='Same1327 damaged starts; undamaged fixed,damaged blank;300s search/arm,then unchanged1322 beam256 on first prefix-feasible key. Lazy,eager1332,random-lazy. Need certified>=1007 at k>=8 with eager failing.',
         certification='Legal key; all nine ciphertexts re-encrypt exactly; independent physical replay; supplied prefixes match;>=1007/1027; residual plaintext differences are witnessed ciphertext-equivalent by recovered legal key.',
         stage2='Only after basin success:2EN+2FI development,1200s/case,up to1000 prefix-feasible keys; then only if>=2/4 certify freeze fresh alias-checked2EN+2FI+shuffled-text null before generation. Fresh3/4 plus null unreadable/capped. No Eye fit.',
         sources=[pin(ROOT/'scripts'/x) for x in ('lz1333_search.cpp','lz1333_run.py','cr1327_search.cpp','pd1332_search.cpp','mf1322_beam.cpp')]))
    batch([(['clang++','-O3','-std=c++17',ROOT/'scripts/lz1333_search.cpp','-o',G/'lazy'],'compile_lazy',120)])
    jobs=[]
    for source,count in [('tiny',10000),('en',1000)]:
        tag='extend_'+source
        jobs.append(([G/'lazy','extend',G/f'inputs/{source}.in',G/f'inputs/{source}.warm',G/f'outputs/{tag}.json',count],tag,300))
    batch(jobs)
    extension={s:seal('extend_'+s) for s in ('tiny','en')}
    checkpoint('stage0_extendability',results=extension)
    batch([([G/'lazy','tiny',G/'inputs/tiny.in',G/'inputs/tiny.warm',G/'outputs/tiny.json'],'tiny',240)])
    tiny=seal('tiny'); assert tiny['feasible_tuples']==4 and tiny['total_tuples']==17161
    jobs=[search_job('true_'+la,la,[],cap=30) for la in ('en','fi')]
    batch(jobs); true=[]
    for la in ('en','fi'):
        v=seal('true_'+la); ans=read(ROOT/f'generated/cr1327/answers/p43_{la}_75.json')
        p=read(ROOT/f'generated/cr1327/inputs/p43_{la}_75.json')
        assert v['moves']==ans['key']['T'] and v['emissions']==766
        assert independent(p,ans['key'])['conflicts']==0
        assert certificate(p,ans['key'],ans['plaintext'])
        assert physical(ans['plaintext'],ans['key'],43)==p['ciphertext']
        true.append(dict(language=la,emissions=766,exact_moves=True,physical_characters=1027))
    dump('CORRECTNESS',dict(status='PASS',extension=extension,tiny=tiny,true_keys=true))
    checkpoint('stage0_correctness',feasible_tuples=4,true_keys=2)
def pilot():
    background(); clock('stage0_pilot_before',True)
    assert read(R/'CORRECTNESS.json')['status']=='PASS'
    rows=[]
    for k in (3,8,14,'all'):
        jobs=[]; meta=[]
        for la in ('en','fi'):
            blank=used(la) if k=='all' else next(s['corrupted_letters'] for s in specs() if s['language']==la and s['k']==k)
            tag=f'pilot_{la}_{k}'
            jobs.append(search_job(tag,la,blank));meta.append((tag,la,blank))
        batch(jobs)
        for tag,la,blank in meta:
            v=seal(tag)
            if v['solutions']:
                p=read(ROOT/f'generated/cr1327/inputs/p43_{la}_75.json')
                assert independent(p,dict(q=list(range(43)),T=v['moves']))['conflicts']==0
            row=dict(tag=tag,language=la,k=k,blank=blank,effective_unknown=len(set(blank)&set(used(la))),
                     **{key:val for key,val in v.items() if key!='moves'})
            rows.append(row); dump('PILOT_'+la+'_'+str(k),row)
        checkpoint('stage0_pilot_'+str(k),rows=rows[-2:])
    growth=[]
    for la in ('en','fi'):
        small=next(v for v in rows if v['language']==la and v['k']==3)
        eight=next(v for v in rows if v['language']==la and v['k']==8)
        delta=eight['effective_unknown']-small['effective_unknown']; assert delta>0
        ratio=max(1,eight['nodes'])/max(1,small['nodes'])
        per_row=ratio**(1/delta)
        projected=eight['seconds']*per_row**(len(used(la))-eight['effective_unknown'])
        growth.append(dict(language=la,node_ratio_8_over_3=ratio,added_used_rows=delta,
                           per_added_used_row=per_row,projected_all_seconds=projected,
                           heuristic=True,capped8=bool(eight['capped'])))
    stop=all(not v['solutions'] for v in rows if v['k']==8) and all(v['projected_all_seconds']>120000 for v in growth)
    dump('STAGE0',dict(status='PASS',rows=rows,growth=growth,power_stop=stop,
                       stage1='SKIPPED_POWER_RULE' if stop else 'ADMITTED'))
    checkpoint('stage0_complete',power_stop=stop,growth=growth)
if __name__=='__main__':
    {'setup':setup,'pilot':pilot}[sys.argv[1]]()
