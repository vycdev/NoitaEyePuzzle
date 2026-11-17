"""ROWGATE1351: frozen synthetic deck-puzzle helpers; no Eye fitting."""
import os, sys
sys.dont_write_bytecode = True
for _v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE'):
    os.environ[_v] = '1'
import ast, collections, datetime as dt, hashlib, json, math, random, re, shutil, signal, subprocess, time, unicodedata
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
G = ROOT/'generated/rw1351'
R = ROOT/'results/rowgate_1351_20261117'
PY = '/Users/vycdev/eyeloop/venv/bin/python'
START = dt.datetime.fromisoformat('2026-11-17T03:01:44+00:00')
ABC = 'abcdefghijklmnopqrstuvwxyz '
L = [98,102,117,101,136,123,118,119,113]
NODES = [(2,[(0,1,2),(3,4,5,6,7,8)]),(5,[(3,),(4,6,7,8),(5,)]),(9,[(4,),(6,7,8)]),(20,[(6,),(7,),(8,)]) ,(24,[(0,),(1,),(2,)])]
TAGS = ['EN_a','EN_b','FI_a','FI_b']
for _d in ('tmp','cache','inputs','answers','outputs','books'):
    (G/_d).mkdir(parents=True,exist_ok=True)
R.mkdir(parents=True,exist_ok=True)
(G/'.gitignore').write_text('*\n')
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
    nodes=[v for v in ast.parse(Path(path).read_text()).body if isinstance(v,(ast.FunctionDef,ast.ClassDef)) and v.name in names]
    assert {v.name for v in nodes}==set(names)
    exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','normalize','readers','inverse','defect','legal','keygen','encrypt','decrypt','certificate'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'},globals())
defs(ROOT/'scripts/tq1283_model.py',{'source','Union'},globals())
defs(ROOT/'scripts/rp1348_run.py',{'priority','correct_rows'},globals())
import numpy as np
FREEZE = read(ROOT/'results/rowpool_1348_20261117/FREEZE.json')
ABC='abcdefghijklmnopqrstuvwxyz '
L=FREEZE['framing']['lengths']
def clock(stage,solver=False,**kw):
    anchor=read(R/'START.json') if (R/'START.json').exists() else None
    elapsed=time.monotonic()-anchor['start_monotonic'] if anchor else (dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    free=shutil.disk_usage(ROOT).free
    event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=free,**kw))
    assert elapsed<14400,'FOUR_HOUR_LIMIT'
    if solver:assert free>=6*1024**3,'DISK_BELOW_6_GIB'
    return elapsed
def timed(cmd,label,timeout=120,**kw):
    clock('launch_'+label,True)
    start=time.monotonic();p=subprocess.Popen(list(map(str,cmd)),**kw)
    event('CHILDREN',dict(event='launch',label=label,pid=p.pid,argv=list(map(str,cmd))))
    try:rc=p.wait(timeout=timeout)
    finally:
        if p.poll() is None:p.kill();p.wait()
        event('CHILDREN',dict(event='reap',label=label,pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-start))
    assert rc==0,(label,rc)
def checkpoint(label):
    clock('checkpoint_'+label)
    paths=[str(p.relative_to(ROOT)) for p in (ROOT/'scripts').glob('rw1351_*') if p.is_file()]+['results/rowgate_1351_20261117']
    for p in ('notes/ROWGATE_20261117.md','notes/pending/step1351_IDEAS_ROWS.md'):
        if (ROOT/p).exists():paths.append(p)
    # Stage boundaries have no live workers. Avoid writing the tracked trace
    # after staging, so a concurrent-lane push rejection can rebase cleanly.
    subprocess.run(['git','add','--',*paths],check=True,timeout=60)
    subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True,timeout=60)
    subprocess.run(['git','diff','--cached','--check'],check=True,timeout=60)
    if subprocess.run(['git','diff','--cached','--quiet']).returncode:
        subprocess.run(['git','-c','pack.threads=1','commit','-m','ROWGATE1351: '+label],check=True,timeout=60)
    for _ in range(12):
        if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
        subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
    raise RuntimeError('PUSH_FAILED')
def solver_functions():
    from scipy.optimize import linear_sum_assignment
    ns=dict(globals());ns.update(linear_sum_assignment=linear_sum_assignment)
    # Observe the pinned helper/native processes without changing their calls.
    import types
    real=subprocess
    class ObservedProcess:
        def __init__(self,*args,**kw):
            self.p=real.Popen(*args,**kw);self.start=time.monotonic();self.done=False
            event('HELPERS',dict(event='launch',pid=self.p.pid,argv=list(map(str,args[0]))))
        def __getattr__(self,name):return getattr(self.p,name)
        def wait(self,*args,**kw):
            rc=self.p.wait(*args,**kw)
            if not self.done:
                event('HELPERS',dict(event='reap',pid=self.p.pid,returncode=rc,seconds=time.monotonic()-self.start));self.done=True
            return rc
    def observed_run(*args,**kw):
        start=time.monotonic();event('HELPERS',dict(event='run_start',argv=list(map(str,args[0])),timeout=kw.get('timeout')))
        try:return real.run(*args,**kw)
        finally:event('HELPERS',dict(event='run_reaped',argv=list(map(str,args[0])),seconds=time.monotonic()-start))
    ns['subprocess']=types.SimpleNamespace(Popen=ObservedProcess,run=observed_run)
    defs(ROOT/'scripts/rx1254_soft.py',{'sinkhorn','evidence','initialise'},ns)
    defs(ROOT/'scripts/nh1266_soft.py',{'hard','anchors','model_banks','bootstrap','joint_step','joint_relax'},ns)
    defs(ROOT/'scripts/tt1298_child.py',{'prepare','solve'},ns)
    return ns['solve']
# Exact frozen candidate selection, recombination, naming and warm polish.
defs(ROOT/'scripts/rp1348_pipeline.py',{'select','recombine_child'},globals())
def stage0():
    priority()
    assert not (R/'START.json').exists(),'DO_NOT_RESTART_CLOCK'
    elapsed=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()
    dump('START',dict(start_utc=START.isoformat(),recorded_utc=utc(),start_monotonic=time.monotonic()-elapsed,hard_awake_seconds=14400,initial_free_bytes=100800000*1024,workers=2,numerical_threads=1))
    clock('stage0_before',True)
    pins=[]
    for field,name in (('binary','search'),('recombination_binary','recombine')):
        src=ROOT/FREEZE[field]['path'];expected=FREEZE[field]
        assert pin(src)==expected,(field,pin(src))
        shutil.copy2(src,G/name);assert pin(G/name)['sha256']==expected['sha256']
        pins.append(dict(expected=expected,local=pin(G/name)))
    deps=read(ROOT/'results/tctime_1298_20261111/PROTOCOL.json')['pins']
    for row in deps:assert pin(ROOT/row['path'])==row
    for lang in ('en','fi'):
        for ext in ('bin','npz'):
            src=ROOT/f'generated/rp1348/lm_{lang}.{ext}';shutil.copyfile(src,G/src.name)
    seals=list(map(json.loads,(ROOT/'results/rowpool_1348_20261117/SEALS2.jsonl').read_text().splitlines()))
    receipt=next(v['output'] for v in seals if v['tag']=='recombine_en0_r38')
    assert pin(ROOT/receipt['path'])==receipt
    p=read(ROOT/'generated/rp1348/inputs/en0_r38.json');a=read(ROOT/'generated/rp1348/answers/en0_r38.json');o=read(ROOT/receipt['path'])
    assert certificate(p,o['key'],o['plaintext']) and o['plaintext']==a['plaintext']
    assert physical(o['plaintext'],o['key'],29)==p['ciphertext']
    dump('STAGE0',dict(status='PASS',frozen_binaries=pins,dependencies=deps,freeze=pin(ROOT/'results/rowpool_1348_20261117/FREEZE.json'),EN0_replay=dict(output=receipt,correct=1027,messages=9,exact_reencryption=True,independent_physical=True),fresh_roundtrips='PENDING_GENERATION'))
    dump('INPUT_SCOPE',dict(synthetic_only=True,owned=['scripts/rw1351_*.py','generated/rw1351/','results/rowgate_1351_20261117/','notes/ROWGATE_20261117.md','notes/pending/step1351_IDEAS_ROWS.md'],allowlist='Frozen1348 binaries/sources/LM and EN0 synthetic replay; named source metadata for excluded steps; source-only lane1 lnsrepair1350 directory; public Gutenberg works; this task synthetic packets. No private fixture, Eye ciphertext, tctime_1298_resume or long-job clone.',blindness='Solver receives packet/pool only; answers separate and all hashed before first call. Procedural separation, no OS isolation claim.'))
    clock('stage0_after');checkpoint('Stage 0 frozen hashes and EN0 certificate replay')
if __name__=='__main__':globals()[sys.argv[1]]()
