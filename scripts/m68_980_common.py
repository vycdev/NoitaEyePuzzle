"""Task-owned, serial puzzle research helpers. No Eye access on import."""
import os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
OUT=ROOT/'results/marathon68_980_20261103'; GEN=OUT/'generated'
for p in [OUT,GEN,GEN/'tmp',GEN/'cache',GEN/'calls']:
 p.mkdir(parents=True,exist_ok=True)
for n in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:
 os.environ[n]='1'
os.environ.update(TMPDIR=str(GEN/'tmp'),XDG_CACHE_HOME=str(GEN/'cache'),CLANG_MODULE_CACHE_PATH=str(GEN/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
sys.dont_write_bytecode=True
import json, hashlib, time, datetime, subprocess, random, resource, math, statistics, ctypes as C
START=datetime.datetime.fromisoformat('2026-11-03T17:51:23+00:00').timestamp()
OLD=Path('/Users/vycdev/code/NoitaEyePuzzle/results/free_naming_crib_972_20261103')
DATA=OLD/'generated'
RULES=['T1','H2','H3','B3','L1','B2']; OPEN=[24,24,24,5,9,5,20,20,20]
LENGTHS=[98,102,117,101,136,123,118,119,113]
SHAPES={'S2':[2*n for n in OPEN], 'S15':[(3*n+1)//2 for n in OPEN],
 'SE':[48,48,48,5,9,5,20,20,20], 'SEW':[48,48,48,5,9,5,40,40,40], 'S37':[37]*9}
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def load(p):return json.loads(Path(p).read_text())
def save(p,x):Path(p).write_text(json.dumps(x,indent=2,sort_keys=True,ensure_ascii=False)+'\n')
def log(p,x):
 with Path(p).open('a')as f:f.write(json.dumps(x,sort_keys=True,ensure_ascii=False)+'\n')
def used():return sum(json.loads(s)['wall_seconds']for s in (OUT/'MACHINE.jsonl').read_text().splitlines())if (OUT/'MACHINE.jsonl').exists()else 0.
def charge(name,t,cpu=None):log(OUT/'MACHINE.jsonl',{'name':name,'wall_seconds':t,'cpu_seconds':cpu,'summed_wall_seconds':used()+t})
def boundary(stage):
 now=time.time();status=subprocess.run(['/Users/vycdev/eyeloop/longjob_runner.sh','status'],capture_output=True,text=True,check=True).stdout.strip()
 row={'stage':stage,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'awake_seconds':now-START,'machine_seconds':used(),'longjob_status':status}
 log(OUT/'CLOCK.jsonl',row);print(json.dumps(row),flush=True)
 assert now-START<12600,'3.5 hour measured-awake limit'
 return row
def guard(cap):
 assert time.time()-START<10200,'No new census after 2:50'
 assert used()+cap+120<10800,'180 summed machine-minute cap with120s reserve'
 assert time.time()-START+cap+120<12600,'3.5 hour awake cap with120s reserve'
def alphabet(A):return 'abcdefghijklmnopqrstuvwxyz'+('äöå'if A==30 else '')+' '
def domains(A,R):return [list(range(n))for n in ([A]*6 if R in ['T1','B2']else[12]*6 if R=='H2'else[3]*3+[4]*3 if R=='H3'else[13]*6 if R=='B3'else[16]*6)]
def call(name,ct,crib,A,R,cap,dom=None,fixed=None):
 guard(cap);dom=dom or domains(A,R);fixed=fixed or [-1]*83
 args=[83,A,RULES.index(R),len(ct),cap,10000000,0,0]
 for d in dom:args += [len(d)]+d
 args+=fixed
 for b,c in zip(ct,crib):args +=[len(b),len(c)]+b+c
 inp=GEN/'calls'/(name+'.in');out=GEN/'calls'/(name+'.jsonl')
 assert not inp.exists()and not out.exists(),('No rerun',name)
 inp.write_text(' '.join(map(str,args))+'\n');t=time.monotonic();c0=resource.getrusage(resource.RUSAGE_CHILDREN)
 with inp.open()as fi,out.open('w')as fo:
  p=subprocess.run([str(GEN/'engine')],stdin=fi,stdout=fo,stderr=subprocess.PIPE,text=True,timeout=cap+30)
 dt=time.monotonic()-t;c1=resource.getrusage(resource.RUSAGE_CHILDREN);charge(name,dt,c1.ru_utime+c1.ru_stime-c0.ru_utime-c0.ru_stime)
 assert p.returncode==0,(name,p.stderr)
 rows=[json.loads(s)for s in out.read_text().splitlines()];summary=rows[-1];assert summary.get('summary')
 summary.update(name=name,A=A,rule=R,cap=cap,input_sha256=sha(inp),output_sha256=sha(out),wall_seconds=dt)
 log(OUT/'CALLS.jsonl',summary)
 print(name,summary['status'],summary['hits'],round(dt,4),flush=True)
 return summary,rows[:-1]
def plant(name,answers=False):return load(DATA/('answers'if answers else'inputs')/(name+'.json'))
def prefixes(text,shape):return [b[:n]for b,n in zip(text,SHAPES[shape])]
