"""Owned step1226 resources and stage checkpoints for the Noita puzzle."""
import os,sys
from pathlib import Path
sys.dont_write_bytecode=True
ROOT=Path(__file__).resolve().parents[1]
G=ROOT/'generated/cg1226';R=ROOT/'results/contgate_1226_20261109'
for p in [R,G,*[G/x for x in ['tmp','cache','books','inputs','answers','outputs','logs','pins']]]:p.mkdir(parents=True,exist_ok=True)
for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','RAYON_NUM_THREADS','UV_THREADPOOL_SIZE']:os.environ[k]='1'
os.environ.update(TMPDIR=str(G/'tmp'),TMP=str(G/'tmp'),TEMP=str(G/'tmp'),XDG_CACHE_HOME=str(G/'cache'),PIP_CACHE_DIR=str(G/'cache/pip'),PYTHONDONTWRITEBYTECODE='1',CLANG_MODULE_CACHE_PATH=str(G/'cache/clang'))
import collections,datetime as dt,hashlib,itertools,json,math,random,re,shutil,subprocess,time
START=dt.datetime.fromisoformat('2026-11-09T11:45:53+00:00');DEADLINE=START+dt.timedelta(hours=4)
PY='/Users/vycdev/eyeloop/venv/bin/python';L=[98,102,117,101,136,123,118,119,113];ABC='abcdefghijklmnopqrstuvwxyz '
def utc():return dt.datetime.now(dt.timezone.utc).isoformat()
def read(p):return json.loads(Path(p).read_text())
def write(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True);q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(q,p)
def dump(n,x):write(R/(n+'.json'),x)
def pin(p):
 p=Path(p);return dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=hashlib.sha256(p.read_bytes()).hexdigest())
def event(n,x):
 with (G/'logs'/('runtime_'+n+'.jsonl')).open('a') as f:f.write(json.dumps(dict(utc=utc(),**x))+'\n')
def clock(stage):
 e=(dt.datetime.now(dt.timezone.utc)-START).total_seconds();event('CLOCK1226',dict(stage=stage,awake_seconds=e,method='UTC elapsed, never-sleeping Mac'));assert e<14400,'FOUR_HOUR_CAP';return e
def disk(stage,launch=True):
 f=shutil.disk_usage(ROOT).free;event('DISK1226',dict(stage=stage,free_bytes=f));assert not launch or f>=5*1024**3,'DISK_BELOW_5_GiB';return f
def object_bytes(commit,path):return subprocess.check_output(['git','show',commit+':'+path])
def snapshot():
 streams=[]
 for p in (G/'logs').glob('runtime_*.jsonl'):
  q=R/p.name.removeprefix('runtime_');data=p.read_bytes();chunks=[];part=bytearray()
  for line in data.splitlines(keepends=True):
   if part and len(part)+len(line)>480000:chunks.append(bytes(part));part=bytearray()
   part.extend(line)
  if part or not chunks:chunks.append(bytes(part))
  destinations=[]
  for j,chunk in enumerate(chunks):
   target=q if j==0 else q.with_name(q.stem+'_PART'+str(j).zfill(3)+q.suffix);target.write_bytes(chunk);destinations.append(target)
  for old in R.glob(q.stem+'_PART*.jsonl'):
   if old not in destinations:old.unlink()
  streams.append(dict(source=pin(p),records=len(data.splitlines()),parts=[pin(x)for x in destinations],lossless=True))
 dump('EVENT_INDEX1226',dict(utc=utc(),streams=streams,rule='Lossless complete-line chunks<=480000bytes; full historical stream retained in ignoredstorage and pinned. No event dropped.'))
def checkpoint(label):
 clock('checkpoint:'+label);snapshot();paths=[str(x.relative_to(ROOT)) for x in (ROOT/'scripts').glob('cg1226_*')]+[str(R.relative_to(ROOT))]
 paths += [p for p in ['notes/CONTGATE_20261109.md','notes/pending/step1226_IDEAS_ROWS.md'] if (ROOT/p).exists()]
 if (G/'.gitignore').exists():paths.append(str((G/'.gitignore').relative_to(ROOT)))
 def save_owned(message):
  subprocess.run(['git','add','--',*paths],check=True);subprocess.run([PY,'scripts/check_artifact_budget.py'],check=True);subprocess.run(['git','diff','--cached','--check'],check=True)
  if subprocess.run(['git','diff','--cached','--quiet']).returncode:subprocess.run(['git','-c','pack.threads=1','commit','-m','CONTGATE step1226: '+message],check=True)
 save_owned(label)
 for _ in range(12):
  if subprocess.run(['git','-c','pack.threads=1','push','origin','main'],timeout=60).returncode==0:return
  save_owned('preserve owned checkpoint edits before rebase')
  pulled=subprocess.run(['git','-c','pack.threads=1','pull','--rebase','origin','main'],timeout=90)
  if pulled.returncode:
   conflicts=subprocess.check_output(['git','diff','--name-only','--diff-filter=U'],text=True).splitlines()
   owned_pending='notes/pending/step1226_IDEAS_ROWS.md'
   if conflicts==[owned_pending]:
    # Lane1 may consume/delete an earlier handoff during this run. Keep this
    # task's updated handoff; shared ledger edits remain lane1-owned.
    subprocess.run(['git','add','--',owned_pending],check=True)
    subprocess.run(['git','-c','pack.threads=1','rebase','--continue'],check=True,timeout=90,env=os.environ|{'GIT_EDITOR':'true'})
   else:pulled.check_returncode()
 raise RuntimeError('PUSH_RETRIES_EXHAUSTED')
def run(cmd,label,cap,closeout=1500):
 clock(label);disk('before:'+label);assert (DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>cap+closeout,'FULL_CAP_CANNOT_FIT'
 tick=time.monotonic();last=tick;reason='EXIT';lp=G/'logs'/(label+'.log')
 with lp.open('w') as f:
  child=subprocess.Popen(cmd,cwd=ROOT,env=os.environ.copy(),stdout=f,stderr=subprocess.STDOUT);event('CHILDREN1226',dict(action='launch',pid=child.pid,label=label,cmd=cmd,cap=cap))
  try:
   while child.poll() is None:
    time.sleep(1);now=time.monotonic()
    if now-last>=30:
     free=disk('running:'+label,False);last=now
     if free<3*1024**3:reason='DISK_BELOW_3_GiB';child.terminate();break
    if now-tick>cap:reason='CAPPED';child.terminate();break
   try:code=child.wait(timeout=5)
   except subprocess.TimeoutExpired:child.kill();code=child.wait()
  finally:
   if child.poll() is None:child.terminate();child.wait(timeout=5)
 event('CHILDREN1226',dict(action='reaped',pid=child.pid,label=label,code=code,seconds=time.monotonic()-tick,reason=reason))
 return dict(code=code,seconds=time.monotonic()-tick,reason=reason,log=pin(lp))
def wave(entries,label,solver='cg1226_solver.py',not_after=None):
 """Two timed foreground-owned single-thread children; all outputs sealed."""
 clock(label);pending=list(entries);active={};outs={};last=time.monotonic()
 try:
  while pending or active:
   while pending and len(active)<2:
    tag,spec,cap=pending.pop(0);now=dt.datetime.now(dt.timezone.utc)
    if (DEADLINE-now).total_seconds()<cap+1500 or (not_after and (not_after-now).total_seconds()<cap+8):
     o=dict(status='UNRUN_TIME_LIMIT',seconds=0);write(G/'outputs'/(tag+'.json'),o);outs[tag]=o;continue
    disk('before:'+tag);ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not op.exists(),tag;write(ip,spec)
    log=(G/'logs'/(tag+'.log')).open('w');cmd=[PY,'scripts/'+solver,str(ip),str(op),str(cap)];p=subprocess.Popen(cmd,cwd=ROOT,env=os.environ.copy(),stdout=log,stderr=subprocess.STDOUT)
    active[p.pid]=(tag,p,log,time.monotonic(),cap,ip,op,cmd);event('CHILDREN1226',dict(action='launch',pid=p.pid,label=tag,cmd=cmd,cap=cap))
   for pid,(tag,p,log,tick,cap,ip,op,cmd) in list(active.items()):
    reason='EXIT';elapsed=time.monotonic()-tick
    if p.poll() is None and elapsed>cap+8:p.terminate();reason='CAPPED'
    if p.poll() is not None:
     code=p.wait();log.close();event('CHILDREN1226',dict(action='reaped',pid=pid,label=tag,code=code,seconds=elapsed,reason=reason))
     if code==0 and op.exists():o=read(op)
     else:o=dict(status='CAPPED' if reason=='CAPPED' else 'CHILD_ERROR',seconds=elapsed,code=code,reason=reason);write(op,o)
     outs[tag]=o;dump('SEAL_'+tag,dict(utc=utc(),input=pin(ip),output=pin(op),cap=cap,elapsed=elapsed,sealed_before_grading=True));del active[pid]
   if time.monotonic()-last>=30:
    free=disk('heartbeat:'+label,False);last=time.monotonic();write(G/'progress.json',dict(utc=utc(),wave=label,active=[dict(tag=x[0],seconds=time.monotonic()-x[3])for x in active.values()],pending=len(pending)))
    print(label,[(x[0],round(time.monotonic()-x[3]))for x in active.values()],flush=True)
    if free<3*1024**3:
     for tag,p,log,tick,cap,ip,op,cmd in active.values():p.terminate()
   if active or pending:time.sleep(1)
 finally:
  for tag,p,log,tick,cap,ip,op,cmd in active.values():
   if p.poll() is None:p.terminate()
   try:p.wait(timeout=5)
   except subprocess.TimeoutExpired:p.kill();p.wait()
   log.close();event('CHILDREN1226',dict(action='reaped',pid=p.pid,label=tag,code=p.returncode,seconds=time.monotonic()-tick,reason='FINALLY_OWN_CHILD_CLEANUP'))
 return outs
if __name__=='__main__':checkpoint(sys.argv[1])
