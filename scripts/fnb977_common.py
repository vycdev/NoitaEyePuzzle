"""Step 977 owned paths, read-only predecessors, serial puzzle research."""
import os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/fn_beam_977_20261103'; G=R/'generated'
for p in [R,G,*[G/n for n in ['tmp','cache','books','models','outputs','controls']]]:p.mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True
import json, hashlib, datetime, time, subprocess, random, itertools, math, re, ctypes as C
START=datetime.datetime.fromisoformat('2026-11-03T15:55:24+00:00')
OLD=ROOT/'results/free_naming_crib_972_20261103'; OG=OLD/'generated'
RULES=['T1','H2','H3','B3','L1','B2']; ALPH={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
L=[98,102,117,101,136,123,118,119,113]; OPEN=[24,24,24,5,9,5,20,20,20]
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False)
def digest(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def machine():return sum(json.loads(s)['seconds']for s in (R/'MACHINE.jsonl').read_text().splitlines())if(R/'MACHINE.jsonl').exists()else 0
def charge(name,seconds):
 with(R/'MACHINE.jsonl').open('a')as f:f.write(canon(dict(stage=name,seconds=seconds))+'\n')
 assert machine()<=12000,'200 summed machine minutes'
def checkpoint(stage,**kw):
 now=datetime.datetime.now(datetime.timezone.utc);elapsed=(now-START).total_seconds()
 slot=subprocess.check_output(['bash',str(Path.home()/'eyeloop/longjob_runner.sh'),'status'],text=True).strip()
 x=dict(stage=stage,utc=now.isoformat(),awake_seconds=elapsed,machine_seconds=machine(),slot=slot,**kw)
 with(R/'CLOCK.jsonl').open('a')as f:f.write(canon(x)+'\n')
 print(canon(x),flush=True);assert elapsed<14400,'4-hour awake cap';return x
def search_check():
 assert (datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<11700,'3:15 new-search cutoff'
def fold():
 rows=[]
 for p in sorted((ROOT/'notes/pending').glob('*_IDEAS_ROWS.md')):
  text=p.read_text();rows.append(dict(path=str(p.relative_to(ROOT)),sha256=sha(p),text=text))
  with(ROOT/'notes/IDEAS.md').open('a')as f:f.write('\n\n'+text.rstrip()+'\n')
  p.unlink()
 return rows
def ints(x):return(C.c_int*len(x))(*x)
def split(flat,lengths):
 out=[];at=0
 for n in lengths:out.append(flat[at:at+n]);at+=n
 return out
