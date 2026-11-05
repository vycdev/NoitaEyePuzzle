"""Serial synthetic Noita opening replay; all writes belong to step 1043."""
import os, sys
sys.dont_write_bytecode = True
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/grow_replay_1043_20261105'; G=R/'generated'
P40=ROOT/'results/grow_prior_1040_20261105'
L1=ROOT.with_name('NoitaEyePuzzle'); OLD=L1/'results/grow2_1029_20261104'
P25=L1/'results/marathon76_1025_20261104'
H13=ROOT/'results/language_naming_1013_20261104'
PY='/Users/vycdev/eyeloop/venv/bin/python'
for d in ['','tmp','cache','inputs','outputs','verification']:(G/d).mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1')
import json, hashlib, datetime as dt, time, subprocess, random, math, re, ast
START=dt.datetime.fromisoformat('2026-11-05T01:12:55+00:00')
ABC={27:'abcdefghijklmnopqrstuvwxyz ',30:'abcdefghijklmnopqrstuvwxyzäöå '}
def read(p):return json.loads(Path(p).read_text())
def write(p,z):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(z,indent=2,sort_keys=True,ensure_ascii=False,allow_nan=False)+'\n')
def sha(p):
 h=hashlib.sha256()
 with Path(p).open('rb')as f:
  for block in iter(lambda:f.read(1048576),b''):h.update(block)
 return h.hexdigest()
def pin(p):
 p=Path(p);return dict(path=str(p),bytes=p.stat().st_size,sha256=sha(p))
def check(z):
 assert sha(z['path'])==z['sha256'],z['path'];return z
def clock(stage,**kw):
 now=dt.datetime.now(dt.timezone.utc);s=(now-START).total_seconds()
 row=dict(stage=stage,utc=now.isoformat(),elapsed_seconds=s,charged_machine_minutes=(s+60)/60,**kw)
 with(R/'CLOCK1043.jsonl').open('a')as f:f.write(json.dumps(row)+'\n')
 print(json.dumps(row),flush=True);assert s+60<170*60,'170 minute total including closeout';return row
def events(ct,depth=32):
 ev=[];lengths=[[0]*len(ct)]
 for p in range(depth):
  groups={}
  for j,row in enumerate(ct):groups.setdefault(tuple(row[:p+1]),[]).append(j)
  for bodies in groups.values():
   ev.append(dict(position=p,bodies=bodies));ll=lengths[-1][:]
   for j in bodies:ll[j]+=1
   lengths.append(ll)
 return ev,lengths
def encode(d,cap=240,depth=32,kind=0):
 z=[83,d['a'],len(d['ct']),cap,8192,depth,kind]
 for ct,cr in zip(d['ct'],d.get('cr',[[]for _ in d['ct']])):z += [len(ct),len(cr),*ct,*cr]
 return ' '.join(map(str,z))+'\n'
def oldpacket(case,variant):return P25/f'generated/inputs/pilot_{case}_{variant}.json'
def priorpath(a):return next(z['model']['path']for z in read(P40/'PRIORS1040.json')['models']if z['A']==a)
def run(name,packet,arm,cap=240,flags=(),binary=None,raw=None,model_override=None):
 clock('before_call',name=name,arm=arm,cap=cap)
 inp=G/f'inputs/{name}.in';out=G/f'outputs/{name}.jsonl';assert not out.exists(),name
 d=read(packet);inp.write_text(raw if raw is not None else encode(d,cap))
 exe=Path(binary or read(P40/'ENGINE1040.json')['binary']['path'])
 extra=list(flags)
 if arm=='P_WORD':extra+=['--prior',priorpath(d['a']),'--word']
 model=Path(model_override or H13/f'generated/models/A{d["a"]}_order5.bin')
 command=[str(exe),str(model),*extra];began=time.monotonic()
 with inp.open()as f,out.open('w')as o:p=subprocess.run(command,stdin=f,stdout=o,stderr=subprocess.PIPE,timeout=cap+60,env=os.environ)
 assert p.returncode==0,(name,p.returncode,p.stderr.decode())
 with out.open()as f:
  last=None
  for line in f:last=line
 summary=json.loads(last);assert summary['type']=='summary'
 rec=dict(name=name,arm=arm,packet=pin(packet),input=pin(inp),output=pin(out),binary=pin(exe),model=pin(model),flags=extra,cap_seconds=cap,wall_seconds=time.monotonic()-began,summary=summary)
 rec['extension_tests_per_second']=summary.get('extension_tests',0)/summary['seconds']
 with(G/'CALLS1043.jsonl').open('a')as f:f.write(json.dumps(rec)+'\n')
 write(G/f'SEAL_{name}.json',rec);return rec
