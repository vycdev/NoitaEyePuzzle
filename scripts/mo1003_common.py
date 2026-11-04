"""Owned step1003 puzzle IO, clocks, and exact input boundary."""
import os, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
R=ROOT/'results/middle_out_1003_20261104';G=R/'generated'
for name in ['tmp','cache','inputs','outputs','answers','books']:(G/name).mkdir(parents=True,exist_ok=True)
for name in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[name]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'),PYTHONDONTWRITEBYTECODE='1');sys.dont_write_bytecode=True
import collections, datetime, functools, hashlib, itertools, json, math, random, re, resource, subprocess, time
START=datetime.datetime.fromisoformat('2026-11-04T06:41:30+00:00')
S995=Path('/Users/vycdev/code/NoitaEyePuzzle/results/naming_1x_995_20261104')
S991=ROOT/'results/free_prior_menu_991_20261104'
S993=ROOT/'results/a30_free_naming_993_20261104'
S981=ROOT/'results/leading_free_naming_981_20261103'
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False)
def sha(p):return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);p.write_text(json.dumps(x,sort_keys=True,indent=2,allow_nan=False)+'\n')
def append(p,x):
 with Path(p).open('a')as f:f.write(canon(x)+'\n')
def elapsed():return(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()
def machine():
 return elapsed()+60+sum(json.loads(s)['overlap_seconds']for s in (R/'OVERLAP1003.jsonl').read_text().splitlines())if (R/'OVERLAP1003.jsonl').exists()else elapsed()+60
def clock(stage,**extra):
 row=dict(stage=stage,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),awake_seconds=elapsed(),machine_seconds=machine(),accounting='All elapsed time plus measured two-child overlap plus60s development/compile overlap reserve',**extra)
 append(R/'CLOCK1003.jsonl',row);print(canon(row),flush=True)
 assert elapsed()<14400 and machine()<18000,'TIME_LIMIT'
 return row
def parse(path,format='981'):
 tok=iter(Path(path).read_text().split());N,A,B=[int(next(tok))for _ in range(3)]
 if format=='981':base=int(next(tok));cap=float(next(tok));limit,enum,fault,skip=[int(next(tok))for _ in range(4)]
 else:cap=float(next(tok));limit,enum,variant,seed,profile=[int(next(tok))for _ in range(5)]
 domains=[[int(next(tok))for _ in range(int(next(tok)))]for _ in range(4)];fixed=[int(next(tok))for _ in range(N)];ct=[];crib=[]
 for _ in range(B):
  n,k=int(next(tok)),int(next(tok));ct.append([int(next(tok))for _ in range(n)]);crib.append([int(next(tok))for _ in range(k)])
 assert list(tok)==[]
 return dict(N=N,A=A,ct=ct,crib=crib,domains=domains,fixed=fixed,cap=cap,limit=limit,enum=enum)
def call(name,packet,engine,table=None,cap=None,format='981',extra=()):
 assert elapsed()+max(0,cap or packet['cap'])+120<14400,'RESERVE'
 p=packet;cap=p['cap']if cap is None else cap
 data=[p['N'],p['A'],len(p['ct'])]
 if format=='981':data += [p['A'],cap,p['limit'],p['enum'],0,-1]
 elif format=='995':data += [cap,p['limit'],p['enum'],0,0,1]
 elif format=='992':data += [cap,p['limit'],p['enum']]
 for d in p['domains']:data +=[len(d),*d]
 data+=p['fixed']
 for c,cr in zip(p['ct'],p['crib']):data +=[len(c),len(cr),*c,*cr]
 data+=list(extra)
 ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl');assert not ip.exists()and not op.exists(),name
 ip.write_text(' '.join(map(str,data))+'\n');start=time.monotonic();usage=resource.getrusage(resource.RUSAGE_CHILDREN)
 args=[str(engine)]+([]if table is None else[str(table)])
 with ip.open()as fi,op.open('w')as fo:subprocess.run(args,stdin=fi,stdout=fo,check=True,timeout=cap+30)
 wall=time.monotonic()-start;end=resource.getrusage(resource.RUSAGE_CHILDREN)
 rows=[json.loads(s)for s in op.read_text().splitlines()];summary=rows[-1]
 summary.update(name=name,cap=cap,wall_seconds=wall,cpu_seconds=end.ru_utime+end.ru_stime-usage.ru_utime-usage.ru_stime,input_sha256=sha(ip),output_sha256=sha(op),engine_sha256=sha(engine),format=format)
 append(R/'CALLS1003.jsonl',summary);print(name,summary['status'],summary.get('nodes'),flush=True)
 return rows[:-1],summary
def parallel(jobs):
 """At most two child workers; the single controller blocks without polling."""
 assert 1<=len(jobs)<=2
 active=[];batch_start=time.monotonic();before=resource.getrusage(resource.RUSAGE_CHILDREN)
 try:
  for job in jobs:
   name,p,engine,table,cap,extra=[job[k]for k in ['name','packet','engine','table','cap','extra']]
   assert elapsed()+cap+120<14400 and machine()+2*cap+120<18000
   data=[p['N'],p['A'],len(p['ct']),p['A'],cap,p['limit'],p['enum'],0,-1]
   for d in p['domains']:data +=[len(d),*d]
   data+=p['fixed']
   for c,cr in zip(p['ct'],p['crib']):data +=[len(c),len(cr),*c,*cr]
   data+=list(extra);ip=G/'inputs'/(name+'.in');op=G/'outputs'/(name+'.jsonl')
   assert not ip.exists()and not op.exists();ip.write_text(' '.join(map(str,data))+'\n')
   fi=ip.open();fo=op.open('w');started_ns=time.time_ns();process=subprocess.Popen([str(engine),str(table)],stdin=fi,stdout=fo)
   active.append(dict(job=job,process=process,fi=fi,fo=fo,ip=ip,op=op,started_ns=started_ns))
  results=[]
  for c in active:
   job=c['job'];assert c['process'].wait(timeout=max(1,job['cap']+30-(time.monotonic()-batch_start)))==0
   c['fi'].close();c['fo'].close();rows=[json.loads(s)for s in c['op'].read_text().splitlines()];s=rows[-1]
   wall=max(s['seconds'],(c['op'].stat().st_mtime_ns-c['started_ns'])/1e9)+.01
   s.update(name=job['name'],cap=job['cap'],wall_seconds=wall,input_sha256=sha(c['ip']),output_sha256=sha(c['op']),engine_sha256=sha(job['engine']),format='981',cpu_seconds=None,parallel_worker=True)
   append(R/'CALLS1003.jsonl',s);results.append((rows[:-1],s));print(job['name'],s['status'],s['nodes'],flush=True)
 finally:
  for c in active:
   if c['process'].poll()is None:c['process'].terminate();c['process'].wait(timeout=10)
   c['fi'].close();c['fo'].close()
 duration=time.monotonic()-batch_start;after=resource.getrusage(resource.RUSAGE_CHILDREN)
 append(R/'OVERLAP1003.jsonl',dict(names=[j['name']for j in jobs],wall_seconds=duration,overlap_seconds=max(0,sum(s['wall_seconds']for h,s in results)-duration),child_cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,max_numerical_workers=len(jobs)))
 return results
