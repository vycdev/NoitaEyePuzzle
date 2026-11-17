"""BANK25: frozen synthetic practice-deck workers and compact audit receipts.

Run with the repository venv Python and -B. No original worker module is imported:
only its named definitions are compiled, so its historical directories stay read-only.
"""
import os, sys
sys.dont_write_bytecode = True
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[v] = '1'
import ast, collections, datetime as dt, hashlib, json, math, random, shutil, signal, subprocess, time, resource, types
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
G = ROOT/'generated/b25_1363'
R = ROOT/'results/bank25_1363_20261117'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
START = dt.datetime.fromisoformat('2026-11-17T08:30:01+00:00')
TAGS = ['EN_a','FI_a','EN1','FI0']
for d in ('tmp','cache','inputs','outputs','banks','books'):
    (G/d).mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
    nodes=[v for v in ast.parse(Path(path).read_text()).body if isinstance(v,(ast.FunctionDef,ast.ClassDef)) and v.name in names]
    assert {v.name for v in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','readers','inverse','defect','legal','encrypt','decrypt','certificate'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'},globals())
defs(ROOT/'scripts/rp1348_run.py',{'priority'},globals())
defs(ROOT/'scripts/b2_1358_common.py',{'paths','select'},globals())
defs(ROOT/'scripts/b2_1358_run.py',{'solver_functions'},globals())
def clock(stage,solver=False,**kw):
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<14400,'FOUR_HOUR_LIMIT'
    if solver: assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def run(cmd,label,timeout=120,**kw):
    clock('launch_'+label,True); started=time.monotonic()
    p=subprocess.Popen(list(map(str,cmd)),**kw)
    event('CHILDREN',dict(event='launch',label=label,pid=p.pid,argv=list(map(str,cmd)),timeout=timeout))
    try: rc=p.wait(timeout=timeout)
    finally:
        if p.poll() is None:p.kill();p.wait()
        event('CHILDREN',dict(event='reap',label=label,pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-started))
    assert rc==0,(label,rc)
def checkpoint(label):
    dump('CHECKPOINT',dict(stage=label,utc=utc(),awake_seconds=clock('checkpoint_'+label)))
    owned=['results/bank25_1363_20261117','notes/BANK25_20261117.md','notes/pending/step1363_IDEAS_ROWS.md']
    for cmd in (['git','add','--',*owned],[PY,'scripts/check_artifact_budget.py'],['git','diff','--cached','--check']):
        run(cmd,'checkpoint_check',timeout=60)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:
        run(['git','-c','pack.threads=1','commit','-m','BANK25 1363: '+label],'commit',60)
    for _ in range(20):
        p=subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60)
        if p.returncode==0:return
        run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],'rebase',60)
    raise RuntimeError('PUSH_FAILED')
def canonical(o):return json.dumps(o,sort_keys=True,separators=(',',':')).encode()
def stage0():
    priority();start=clock('stage0_before',True)
    assert not (R/'START.json').exists(),'NO_CLOCK_RESTART'
    dump('START',dict(start_utc=START.isoformat(),initial_free_bytes=shutil.disk_usage(ROOT).free,hard_awake_seconds=14400,workers=2,threads=1,scope='Only four named development plants; no Eye or sealed fresh input/answer access',owned=['generated/b25_1363','results/bank25_1363_20261117','notes/BANK25_20261117.md','notes/pending/step1363_IDEAS_ROWS.md']))
    checked=[]
    for fn,key in [('results/rowpool_1348_20261117/STAGE0.json','checked_pins'),('results/rowpool_1348_20261117/STAGE2_PROTOCOL.json','source_pins'),('results/bank2_1358_20261117/STAGE0.json','checked_source_pins'),('results/bank2_1358_20261117/RUN_FREEZE.json','source_pins')]:
        for v in read(ROOT/fn)[key]:
            assert pin(ROOT/v['path'])==v,('PIN_FAIL',v['path']);checked.append(v)
    f=read(ROOT/'results/bank2_1358_20261117/RUN_FREEZE.json');bins=[]
    for field,name in [('search_binary','search'),('recombine_binary','recombine'),('banks_binary','banks_tool')]:
        v=f[field];assert pin(ROOT/v['path'])==v;bins.append(v)
        shutil.copyfile(ROOT/v['path'],G/name);(G/name).chmod(0o755)
    old=read(ROOT/'results/rowpool_1348_20261117/FREEZE.json')
    for field,name in [('binary','search'),('recombination_binary','recombine')]:
        for base in ('generated/rp1348','generated/rw1351'):
            v=pin(ROOT/base/name);assert v['sha256']==old[field]['sha256'];bins.append(v)
    for lang in ('en','fi'):
        for ext in ('bin','npz'):
            src=ROOT/f'generated/b2_1358/lm_{lang}.{ext}'
            ref=next(v for v in read(ROOT/'results/rowpool_1348_20261117/STAGE0.json')['lm'] if Path(v['path']).name==src.name)
            assert pin(src)['sha256']==ref['sha256'];shutil.copyfile(src,G/src.name);checked.append(pin(src))
    shutil.copyfile(ROOT/'generated/b2_1358/names',G/'names');(G/'names').chmod(0o755)
    rt=[];inputs=[];seedmap={}
    for tag in TAGS:
        ip,ap,ps=paths(tag);oldp=read(ip);p=read(ip);a=read(ap)
        prefixes=[len(ct)//4 for ct in p['ciphertext']]
        for row,k in zip(p['crib'],prefixes):
            assert all(x is not None for x in row[:k])
            row[k:]=[None]*(len(row)-k)
        assert {k:v for k,v in p.items() if k!='crib'}=={k:v for k,v in oldp.items() if k!='crib'}
        assert sum(prefixes)==253
        write(G/f'inputs/{tag}.json',p);native_input(p,G/f'inputs/{tag}.in')
        assert legal(a['key'],29) and certificate(p,a['key'],a['plaintext'])
        assert physical(a['plaintext'],a['key'],29)==p['ciphertext'] and decrypt(p['ciphertext'],a['key'],29)==a['plaintext']
        rt.append(dict(tag=tag,messages=9,characters=1027,status='PASS',answer=pin(ap)))
        inputs.append(dict(tag=tag,old=pin(ip),new=pin(G/f'inputs/{tag}.json'),native=pin(G/f'inputs/{tag}.in'),prefixes=prefixes,known=253,only_changed_field='crib',ciphertext_unchanged=True))
        seedmap[tag]=[read(x)['seed'] for x in ps]
    seal=read(ROOT/'results/bank2_1358_20261117/SEALED_EN_a_two.json')
    for v in [seal['output'],*seal['components'],seal['receipt'],seal['bank']]:assert pin(ROOT/v['path'])==v
    o=read(ROOT/seal['output']['path']);p=read(paths('EN_a')[0])
    assert certificate(p,o['key'],o['plaintext']) and physical(o['plaintext'],o['key'],29)==p['ciphertext']
    # Replay the saved certificate, not a new timed stochastic search.
    native_input(p,G/'inputs/EN_a_replay38.in')
    rows=G/'outputs/replay_EN_a.rows';rows.write_text(' '.join(map(str,sum(o['key']['T'],[])))+'\n')
    run([G/'names',G/'inputs/EN_a_replay38.in',G/'lm_en.bin',rows,G/'outputs/replay_EN_a.native'],'EN_a_saved_certificate',120)
    replay=parse(G/'outputs/replay_EN_a.native');fields=('key','plaintext','objective','lm','reader_hits','crib_hits')
    assert canonical({k:replay[k] for k in fields})==canonical({k:o[k] for k in fields}),'REPLAY_MISMATCH'
    assert certificate(p,replay['key'],replay['plaintext'])
    dump('STAGE0',dict(status='PASS',source_pins=checked,binaries=bins,local_binaries=[pin(G/x) for x in ('search','recombine','banks_tool','names')],roundtrips=rt,inputs=inputs,pool_seeds=seedmap,rounding='floor(length/4) independently for each message, matching prior 25% rung',known_total=253,replay=dict(saved=seal['output'],canonical_payload_sha256=hashlib.sha256(canonical({k:replay[k] for k in fields})).hexdigest(),fields=list(fields),exact=True),stage0_seconds=clock('stage0_after')-start))
    assert clock('stage0_cap')<1200
    report('Stage 0 PASS; pilot pending')
    checkpoint('Stage 0 pins, 25 percent round trips and exact certificate replay')
def pool_child():
    priority();tag=sys.argv[2];j=int(sys.argv[3]);cap=[1200]*3+[600]*3
    seed=read(R/'STAGE0.json')['pool_seeds'][tag][j]
    op=G/f'outputs/{tag}_pool{j}.json';assert not op.exists()
    os.environ['TT1298_STARTED_MONO']=str(time.monotonic())
    solver_functions()(G/f'inputs/{tag}.json',op,cap[j],seed)
    event('POOL_SEALS',dict(tag=tag,restart=j,cap=cap[j],seed=seed,output=pin(op)))
def jobs(specs,label,ceiling):
    queue=specs[:];live=[];clock(label+'_before',True)
    try:
        while queue or live:
            while queue and len(live)<2:
                s=queue.pop(0);elapsed=clock(label+'_launch',True,tag=s['tag'])
                assert elapsed+s['cap']+30<ceiling,'STAGE_TIME_CEILING'
                fd=(G/f'outputs/{s["tag"]}.worker.log').open('w');started=time.monotonic()
                cmd=[PY,'-B',str(Path(__file__).resolve()),*s['args']]
                p=subprocess.Popen(cmd,stdout=fd,stderr=fd,start_new_session=True)
                event('WORKERS',dict(event='launch',label=label,tag=s['tag'],pid=p.pid,argv=cmd,cap=s['cap']))
                live.append(dict(p=p,s=s,fd=fd,start=started))
            for x in live[:]:
                p=x['p'];s=x['s']
                if time.monotonic()-x['start']>s['cap']+20 and p.poll() is None:os.killpg(p.pid,signal.SIGTERM)
                if p.poll() is None:continue
                p.wait();x['fd'].close();live.remove(x)
                event('WORKERS',dict(event='reap',label=label,tag=s['tag'],pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-x['start']))
                assert p.returncode==0,(s,p.returncode)
            if live:time.sleep(2)
    finally:
        for x in live:
            if x['p'].poll() is None:os.killpg(x['p'].pid,signal.SIGTERM)
        for x in live:
            try:x['p'].wait(timeout=10)
            except subprocess.TimeoutExpired:os.killpg(x['p'].pid,signal.SIGKILL);x['p'].wait()
            event('WORKERS',dict(event='reap',label=label,tag=x['s']['tag'],pid=x['p'].pid,returncode=x['p'].returncode,terminated=True));x['fd'].close()
    clock(label+'_after')
def stage1_pool():
    priority();assert read(R/'STAGE0.json')['status']=='PASS'
    start=clock('stage1_before',True)
    specs=[dict(tag=f'{tag}_pool{j}',args=['pool_child',tag,str(j)],cap=c) for j,c in enumerate([1200]*3+[600]*3) for tag in ('EN_a','FI0')]
    dump('STAGE1_FREEZE',dict(frozen_utc=utc(),stage1_start_awake=start,ceiling_awake_seconds=start+6000,jobs=specs,workers=2,threads=1,pool_seconds_per_plant=5400,seeds='Reuse the same six per-plant seeds as each 3/8 counterpart, in restart order',go='Two-step frozen bank covers >=24/26 and exceeds hypergeometric same-size expected equivalent coverage by >=4 rows on at least one pilot',answer_use='Diagnostics/grading only; no answer data in search, bank generation or selection',one='1348 pooled rows plus every legal one-transposition conjugate',two='1358 two legal conjugation steps plus frozen small-bank fallback',three='Three conjugation steps; count and grade only, never recombine'))
    jobs(specs,'stage1_pools',start+5700)
    dump('POOL_COMPLETE',dict(utc=utc(),outputs=[pin(G/f'outputs/{tag}_pool{j}.json') for tag in ('EN_a','FI0') for j in range(6)]))
def report(status):
    text=f'''# BANK25 — step 1363, lane 2

**{status}.** Synthetic practice decks only; no Eye input read, hashed or fitted.

|Cards|Law|Names / readers|Known|Scope|Budget per case|
|---|---|---|---|---|---|
|29|L1249|unknown / supplied|253/1,027 (25%)|development|5,400 worker-s pool; 780 worker-s per recombination arm if GO|

Prefixes use floor(message length / 4): 24,25,29,25,34,30,29,29,28. Only the crib field changes from the four frozen development inputs; ciphertext, texts and keys are unchanged. Pins, round trips and saved-certificate replay are recorded in STAGE0.json. Search receives no planted answers.

Start 2026-11-17T08:30:01Z; four-hour measured awake ceiling, at most two single-thread numerical workers, every solver/helper timed and reaped, disk checked before every launch with a 6 GiB floor. New files are confined to the four task-owned destinations. Historical frozen inputs and shared lane-1 ledgers stay untouched.

NEXT: Finish the frozen 25% pilot and apply its coverage GO rule.
'''
    (ROOT/'notes/BANK25_20261117.md').write_text(text)
    (ROOT/'notes/pending/step1363_IDEAS_ROWS.md').write_text(f'''|Hypothesis|Falsifier|Test|Result|Evidence|
|---|---|---|---|---|
|Two-step pooled row banks reach 25% known on the 29-card L1249 practice puzzle|Neither pilot has >=24/26 equivalent rows and >=4-row lift over random|Frozen six-restart pool and 1358 banks|{status}|results/bank25_1363_20261117/|

The 25% development check uses 253 supplied characters and unchanged synthetic texts and keys. The frozen pilot and matched recombination are pending; no fresh or Eye run has occurred.
''')
if __name__=='__main__':
    try:globals()[sys.argv[1]]()
    except Exception as e:
        event('FAILURES',dict(stage=sys.argv[1],type=type(e).__name__,message=str(e)));raise
