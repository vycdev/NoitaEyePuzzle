"""Step910, synthetic only. No Eye loader or other-lane write route."""
import os
for _n in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
    os.environ[_n]='1'
import sys, json, math, time, datetime, hashlib, random, collections, ctypes as C
import subprocess, resource, types, importlib.util, statistics, itertools
from pathlib import Path
sys.dont_write_bytecode=True
D=Path(__file__).resolve().parent; ROOT=D.parents[1]; G=D/'generated'
START=datetime.datetime.fromisoformat(os.environ.get('STEP910_START_UTC','2026-11-02T14:29:07+00:00'))
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PYTHONPYCACHEPREFIX=str(G/'cache'),PYTHONDONTWRITEBYTECODE='1')
def module(name,file):
    spec=importlib.util.spec_from_file_location(name,D/file); m=importlib.util.module_from_spec(spec)
    sys.modules[name]=m; spec.loader.exec_module(m); return m
BASE=module('counter905','counter905_910.py')
OLD=module('adapter910','adapter910.py')
C1=module('counter908','counter908_910.py')
def read(p): return json.loads(Path(p).read_text())
def write(p,x): Path(p).write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def canon(x): return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def seed(*x): return int(hashlib.sha256(canon([910,*x]).encode()).hexdigest()[:16],16)
def usage():
    a=resource.getrusage(resource.RUSAGE_SELF); b=resource.getrusage(resource.RUSAGE_CHILDREN)
    return a.ru_utime+a.ru_stime+b.ru_utime+b.ru_stime
CPU0=usage(); WALL0=time.monotonic()
def clock(stage,**kw):
    now=datetime.datetime.now(datetime.timezone.utc); elapsed=(now-START).total_seconds()
    old=read(D/'CPU.json') if (D/'CPU.json').exists() else {'cpu_seconds':0,'wall_seconds':0}
    cpu=old['cpu_seconds']+usage()-CPU0
    wall=old['wall_seconds']+time.monotonic()-WALL0
    row=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,cpu_seconds=cpu,
             conservative_machine_seconds=max(cpu,wall)+300,**kw)
    with (D/'CLOCK.jsonl').open('a') as f: f.write(canon(row)+'\n')
    write(G/'checkpoint.json',row); print(canon(row),flush=True)
    assert elapsed<12600,'awake cap'
    assert max(cpu,wall)+300<3600,'machine cap'
    return row
def finish(tag,status):
    x=read(D/'CPU.json') if (D/'CPU.json').exists() else dict(cpu_seconds=0,wall_seconds=0,runs=[])
    cpu=usage()-CPU0; wall=time.monotonic()-WALL0
    x['cpu_seconds']+=cpu; x['wall_seconds']+=wall
    x['conservative_machine_seconds']=max(x['cpu_seconds'],x['wall_seconds'])+300
    x['runs'].append(dict(command=tag,status=status,cpu_seconds=cpu,wall_seconds=wall))
    write(D/'CPU.json',x)
PINPATHS=[
 'results/key_filter_20261102/counter905.py','results/key_filter_20261102/count905.cpp',
 'results/key_filter_20261102/FILTER.md','results/marathon55_20261102/counter908.py',
 'results/marathon55_20261102/count908.cpp','results/marathon55_20261102/DERIVATION.md',
 'results/marathon55_20261102/PROPOSALS.md',
 'results/threaded_ancestry_20261102/codec878.py','results/threaded_ancestry_20261102/laws879.py',
 'results/threaded_ancestry_20261102/decoder879.py','results/threaded_ancestry_20261102/native879.cpp',
 'results/threaded_ancestry_20261102/sb878.py','results/marathon52_20261102/source_native878.cpp',
 'results/coded_input_deck_20261030/PASSAGE_POSITIONS.json',
 '/Users/vycdev/code/NoitaEyePuzzle/results/eye_map_source_20261030/generated/books.json']
PLANROOT=Path('/Users/vycdev/code/NoitaEyePuzzle-lane2/results/k0_redteam_dose_20261102/generated/plans')
def pins():
    paths=[ROOT/p if not p.startswith('/') else Path(p) for p in PINPATHS]
    paths += [PLANROOT/f'REAL_{i}.json' for i in range(128)]
    return {str(p):dict(sha256=sha(p),bytes=p.stat().st_size) for p in paths}
def setup():
    common=types.ModuleType('common910'); common.__dict__.update(OLD.__dict__)
    common.G=G; common.D=D; common.ROOT=ROOT
    jobs=[('results/threaded_ancestry_20261102/native879.cpp','native879.dylib'),
          ('results/marathon52_20261102/source_native878.cpp','source878.dylib'),
          (str(D/'count905_910.cpp'),'count905.dylib'),(str(D/'count908_910.cpp'),'count908.dylib')]
    for src,out in jobs:
        if not (G/out).exists():
            subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(ROOT/src),'-o',str(G/out)],check=True)
    OLD.IA=OLD.relocate('IA910','results/threaded_ancestry_20261102/codec878.py',common)
    OLD.K=OLD.relocate('K910','results/threaded_ancestry_20261102/laws879.py',common)
    OLD.DEC=OLD.relocate('DEC910','results/threaded_ancestry_20261102/decoder879.py',common)
    OLD.SB=OLD.relocate('SB910','results/threaded_ancestry_20261102/sb878.py',common)
    OLD.SB.BOOKPATH=Path(PINPATHS[-1])
    OLD.SB.plan=lambda: OLD.SB.PLAN if OLD.SB.PLAN is not None else (_ for _ in ()).throw(PermissionError('saved synthetic REAL plan required'))
    OLD.SB.seed=lambda *tags:int.from_bytes(hashlib.sha256(canon([885,*tags]).encode()).digest()[:8],'little')
def packet(stage,machine,A,i):
    trial=910000000+dict(positive=0,controls=10100000,pilot=200000,main=300000)[stage]+(A-27)*1000+i
    pt,meta=OLD.source(A,'EYE',trial,i)
    key=OLD.make_key(machine,A,trial+10000*int(machine=='K_N1'))
    S,guards=OLD.encrypt(pt,key)
    assert OLD.true_survives(S,key) and C1.true_retained(S,key,['C1'])
    return dict(kind='plant',stage=stage,machine=machine,A=A,i=i,trial=trial,source=meta,key=key,pt=pt,S=S,guards=guards)
def dump(f,q): f.write(canon(q)+'\n'); f.flush()
def scan(p):
    with Path(p).open() as f:
        for line in f: yield json.loads(line)
def positive():
    clock('stage0_before'); p=pins(); write(D/'PINS.json',dict(inputs=p,Eye_reads=0,Eye_hashes=0))
    setup(); cells={}
    with (G/'positive.jsonl').open('w') as f:
        for machine,target in [('I_ARC',15.15),('K_N1',9.69)]:
            vals=[]
            for i in range(32):
                q=packet('positive',machine,27,i); b=BASE.count(q['S'],machine,27)
                r=C1.count(q['S'],machine,27,['C1'])
                n=int(r['survivors_upper']); assert n>0 and n==int(r['survivors_lower'])
                v=math.log2(int(b['baseline']))-math.log2(n); vals.append(v)
                q['baseline_C1']=r; q['bits_removed']=v; dump(f,q)
            med=statistics.median(vals); passed=abs(med-target)<=1
            cells[machine]=dict(n=32,median=med,target=target,absolute_difference=abs(med-target),passed=passed)
            assert passed,('FAILED_CONTROL',machine,cells[machine])
            clock('stage0_positive_cell_complete',machine=machine,median=med)
    write(D/'POSITIVE.json',dict(passed=True,cells=cells))
    assert (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<1200,'stage0 20 minute cap'
    clock('stage0_complete',passed=True)

if __name__=='__main__':
    command=sys.argv[1]; status='PASS'
    try:
        if command=='positive': positive()
        else:
            sys.modules['run910']=sys.modules[__name__]
            import stages910
            getattr(stages910,command)()
    except BaseException as e:
        status=type(e).__name__+': '+str(e); raise
    finally: finish(command,status)
