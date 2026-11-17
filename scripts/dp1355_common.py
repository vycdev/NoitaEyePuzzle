"""Task-owned synthetic practice-deck experiments; no Eye input access."""
import os,sys
sys.dont_write_bytecode=True
for v in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS'):os.environ[v]='1'
import ast,collections,datetime as dt,hashlib,json,math,random,shutil,signal,subprocess,time
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1];G=ROOT/'generated/dp1355';R=ROOT/'results/divpool_1355_20261117'
PY='/Users/vycdev/eyeloop/venv/bin/python';START='2026-11-17T05:03:14+00:00'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
def defs(path,names,ns):
 nodes=[v for v in ast.parse(Path(path).read_text()).body if isinstance(v,(ast.FunctionDef,ast.ClassDef)) and v.name in names]
 assert {v.name for v in nodes}==set(names);exec(compile(ast.Module(body=nodes,type_ignores=[]),str(path),'exec'),ns)
defs(ROOT/'scripts/tq1283_common.py',{'utc','read','write','dump','pin','event','readers','inverse','defect','legal','encrypt','decrypt','certificate'},globals())
defs(ROOT/'scripts/tq1283_child.py',{'native_input','parse'},globals())
defs(ROOT/'scripts/tq1283_replay.py',{'physical','projection'},globals())
defs(ROOT/'scripts/rp1348_run.py',{'priority','correct_rows'},globals())
import numpy as np
TAGS=['EN_a','FI_a','EN1','FI0'];ALL=TAGS+['EN0','FI1']
def paths(tag):
 if tag in ('EN_a','FI_a'):
  base=ROOT/'generated/rw1351';return base/f'inputs/{tag}.json',base/f'answers/{tag}.json',[base/f'outputs/{tag}_pool{j}.json' for j in range(6)]
 old={'EN0':'en0_r38','EN1':'en1_r38','FI0':'fi0_r38','FI1':'fi1_r38'}[tag];base=ROOT/'generated/rp1348'
 return base/f'inputs/{old}.json',base/f'answers/{old}.json',[base/'saved'/f'{old}_s{j}.json' for j in range(3)]+[base/'outputs'/f'{old}_extra{j}.json' for j in range(3)]
def clock(stage,**kw):
 elapsed=(dt.datetime.now(dt.timezone.utc)-dt.datetime.fromisoformat(START)).total_seconds();event('CLOCK',dict(stage=stage,awake_seconds=elapsed,free_bytes=shutil.disk_usage(ROOT).free));assert elapsed<14400;return elapsed

def run(cmd,label,timeout=120,**kw):
 clock(label+'_before');start=time.monotonic();p=subprocess.Popen(list(map(str,cmd)),**kw);event('CHILDREN',dict(event='launch',label=label,pid=p.pid,argv=list(map(str,cmd))))
 try:rc=p.wait(timeout=timeout)
 finally:
  if p.poll() is None:p.kill();p.wait()
  event('CHILDREN',dict(event='reap',label=label,pid=p.pid,returncode=p.returncode,seconds=time.monotonic()-start))
 assert rc==0,(label,rc)

def checkpoint(label):
 clock('checkpoint_'+label);dump('CHECKPOINT',dict(stage=label,utc=utc(),elapsed=clock(label+'_checkpoint')))
 owned=['scripts/dp1355_common.py','scripts/dp1355_stages.py','scripts/dp1355_diagnostic.cpp','scripts/dp1355_search.cpp','scripts/dp1355_run.py','scripts/dp1355_finish.py','scripts/dp1355_test.cpp','scripts/dp1355_exact.cpp','scripts/dp1355_verify.py','results/divpool_1355_20261117','notes/DIVPOOL_20261117.md','notes/pending/step1355_IDEAS_ROWS.md']
 owned=[p for p in owned if (ROOT/p).exists()]
 subprocess.run(['git','add','--',*owned],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True)
 subprocess.run(['git','diff','--cached','--check'],check=True)
 if subprocess.run(['git','diff','--cached','--quiet']).returncode:subprocess.run(['git','-c','pack.threads=1','commit','-m','DIVPOOL1355: '+label],check=True)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],check=True,timeout=60)
 raise RuntimeError('PUSH_FAILED')

def grade(tag,path):
 ip,ap,_=paths(tag);p=read(ip);a=read(ap);o=read(path);assert legal(o['key'],29)
 c=certificate(p,o['key'],o['plaintext']);cnt=sum(x==y for r,s in zip(a['plaintext'],o['plaintext']) for x,y in zip(r,s))
 physical_ok=bool(c and physical(o['plaintext'],o['key'],29)==p['ciphertext'] and decrypt(p['ciphertext'],o['key'],29)==o['plaintext'])
 equiv=bool(physical_ok and encrypt(a['plaintext'],a['key'],29)==p['ciphertext'])
 return dict(correct=cnt,certified=bool(c and physical_ok and equiv and cnt>=1007),exact_reencryption=physical_ok,equivalence_certified=equiv,residual=1027-cnt,objective=o['objective'],output=pin(path))

def select(p,ps):
 return max(ps,key=lambda path:(certificate(p,read(path)['key'],read(path)['plaintext']),read(path)['objective'],str(path)))
