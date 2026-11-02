"""Step941 owned runtime, strict clocks, and read-only long-job observation."""
import os, sys, json, hashlib, datetime, time, shutil, subprocess, importlib, math
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/b2_engine_repair_20261102'; G=R/'generated'; MIRROR=G/'runtime'
OLD=ROOT/'results/b2_engine_redteam_20261102'; OG=OLD/'generated'
JOB=Path('/Users/vycdev/code/NoitaEyePuzzle-longjob-small_key_gate')
D918=Path('results/small_key_longjob2_20261102'); D917=Path('results/small_key_longjob_20261102')
START=datetime.datetime.fromisoformat('2026-11-02T21:04:47+00:00')
L=[98,102,117,101,136,123,118,119,113]
for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE'): os.environ[k]='1'
for p in (G/'tmp',G/'cache'):p.mkdir(parents=True,exist_ok=True)
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True
def now():return datetime.datetime.now(datetime.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n');q.replace(p)
def charge(stage,seconds):
 p=R/'MACHINE.jsonl';total=sum(json.loads(x)['seconds'] for x in p.read_text().splitlines()) if p.exists() else 0
 assert total+seconds<=4500,(stage,total,seconds)
 with p.open('a') as f:f.write(canon(dict(stage=stage,seconds=seconds,total_seconds=total+seconds))+'\n')
def stage(name,**kw):
 elapsed=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds();assert elapsed<12600,'3.5h cap'
 p=JOB/'results/small_key_gate/generated/PROGRESS.json';pr=read(p)
 x=dict(stage=name,utc=now(),awake_seconds=elapsed,gate_state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip(),result_exists=(p.parent/'RESULT.json').exists(),completed_cases=pr['completed_cases'],current_case=pr.get('current_case'),completed_chunks=pr.get('completed_chunks'),total_chunks=pr.get('total_chunks'),progress_utc=pr['utc'],**kw)
 with (R/'CLOCK.jsonl').open('a') as f:f.write(canon(x)+'\n')
 write(R/'GATE_STATUS.json',x);print(canon(x),flush=True)
 from b2_repair941_slot import service
 service()
 return x
def provision():
 freeze=read(ROOT/D918/'GATE_FREEZE.json')
 for n,h in freeze['files'].items():
  assert sha(ROOT/n)==h,n
  dst=MIRROR/n;dst.parent.mkdir(parents=True,exist_ok=True)
  if not dst.exists():shutil.copyfile(ROOT/n,dst)
  assert sha(dst)==h
 a=MIRROR/D917/'generated';b=MIRROR/D918/'generated'
 for p in (a,b,a/'tmp',a/'cache',b/'tmp',b/'cache'):p.mkdir(parents=True,exist_ok=True)
 if not (a/'OPENINGS.json').exists():shutil.copyfile(a/'pins/904/OPENINGS.json',a/'OPENINGS.json')
 for src,dst in ((a/'pins/904/source759_904.cpp',a/'source759.dylib'),(MIRROR/D918/'search918.cpp',b/'search918.dylib')):
  if not dst.exists():subprocess.run(['clang++','-O3','-std=c++17','-dynamiclib',str(src),'-o',str(dst)],check=True)
 sys.path.insert(0,str(MIRROR/D918));sys.path.insert(0,str(MIRROR/D917))
 return importlib.import_module('engine918')
def arr(e,x,dtype=None):return e.np.ascontiguousarray(x,dtype=e.np.int32 if dtype is None else dtype)
def ptr(x):return None if x is None else x.ctypes.data
def packet(flat):return [list(flat[sum(L[:b]):sum(L[:b+1])]) for b in range(9)]
