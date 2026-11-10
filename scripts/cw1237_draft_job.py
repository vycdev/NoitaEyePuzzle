"""Unsubmitted, one-worker, hash-guarded44hour CRIBSWAP continuation.

Durable per-call checkpoints carry all decided calls. A complete full-cap call
must fit before launch; at44hours the entire remaining backlog stays pending.
No network, publication, global settings, or unrelated-process operations.
"""
from cw1237_common import *
import signal,importlib.metadata,platform
STOP=False
def stopping(signum,frame):
 global STOP
 STOP=True

def guard_pin(e):
 p=Path(e['path']);p=p if p.is_absolute()else ROOT/p;assert pin(p)==e,('FROZEN_DRIFT',e['path']);return p

def report(state,jobs,phase,current=None):
 return dict(utc=utc(),phase=phase,current=current,completed=len(state['rows']),planned=len(jobs),remaining=sum(j['id']not in state['rows']for j in jobs),statuses=dict(collections.Counter(r['status']for r in state['rows'].values())),rows=state['rows'],attempts=state['attempts'],workers=1,max_hours=44,caps_are_UNKNOWN=True,submitted_by_this_program=False)

def main():
 setup();assert int(os.environ.get('LONGJOB_WORKERS','1'))==1,'ONE_NUMERICAL_WORKER_ONLY';synthetic='--synthetic'in sys.argv;signal.signal(signal.SIGTERM,stopping);signal.signal(signal.SIGINT,stopping)
 if synthetic:
  f=read(G/'inputs/draft_rehearsal_plan.json');base=G/'draft_rehearsal';out=base/'state';jobs=f['calls'];synthetic_worker=True
 else:
  f=read(R/'REQUEST_DRAFT_1237.json');assert platform.python_version()==f['dependencies']['python'];assert all(importlib.metadata.version(k)==f['dependencies'][k]for k in('ortools','numpy'));assert f['status']=='UNSUBMITTED_READY_HASH_GUARDED','NOT_AN_ELIGIBLE_FROZEN_DRAFT'
  for e in f['pins']:guard_pin(e)
  for e in f['assets']:
   src=Path(e['source']);assert sha(src.read_bytes())==e['sha256']and src.stat().st_size==e['bytes'];dst=G/e['destination'];dst.parent.mkdir(parents=True,exist_ok=True)
   if dst.resolve()!=src.resolve():dst.write_bytes(src.read_bytes())
  jobs=f['calls'];base=G/'draft_jobrun';out=ROOT/'results/cribswap_job_1237/generated';synthetic_worker=False
  for e in f['targets']:guard_pin(e)
 base.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True);sf=out/'CHECKPOINT.json';state=read(sf)if sf.exists()else dict(started_utc=utc(),rows={},attempts={});end=dt.datetime.fromisoformat(state['started_utc'])+dt.timedelta(hours=min(44,f.get('max_hours',44)));child=None
 def save(phase,current=None):write(sf,state);write(out/'PROGRESS.json',report(state,jobs,phase,current))
 try:
  save('RUNNING');end_phase=None
  for j in jobs:
   tag=j['id'];cap=j['cap_seconds']
   if tag in state['rows']:continue
   if STOP:break
   if(dt.datetime.now(dt.timezone.utc)+dt.timedelta(seconds=cap+20))>=end:end_phase='TIME_LIMIT';save(end_phase,tag);break
   if not synthetic_worker and shutil.disk_usage(ROOT).free<6*1024**3:end_phase='PAUSED_DISK';save(end_phase,tag);break
   n=state['attempts'].get(tag,0);o=None
   if n:
    op=base/f'outputs/{tag}_a{n-1}.json';rp=base/f'logs/{tag}_a{n-1}.resource.json'
    if op.exists()and rp.exists()and read(rp).get('returncode')==0:o=read(op)
   if o is None:
    state['attempts'][tag]=n+1;save('RUNNING',tag);ip=base/f'inputs/{tag}_a{n}.json';op=base/f'outputs/{tag}_a{n}.json';rp=base/f'logs/{tag}_a{n}.resource.json';lp=base/f'logs/{tag}_a{n}.log';op.parent.mkdir(parents=True,exist_ok=True);lp.parent.mkdir(parents=True,exist_ok=True)
    if synthetic_worker:
     write(ip,j['spec']);cmd=[PY,'-B','scripts/cw1237_draft_standin.py',str(ip),str(op)]
    else:
     from cw1237_adapter import fullcrib
     source=guard_pin(j['source']);packet=read(source);write(ip,dict(host=f['host'],ct=packet['ct'],crib=fullcrib(j['opening'])));cmd=[PY,'-B','scripts/cw1237_transport_solver.py',str(ip),str(op),str(cap)]
    beg=time.monotonic();last=beg;log=lp.open('w');reason='EXIT';child=subprocess.Popen(cmd,stdout=log,stderr=subprocess.STDOUT,cwd=ROOT,env=os.environ.copy())
    while child.poll()is None:
     if STOP:reason='OWN_STOP';child.terminate();break
     if time.monotonic()-beg>cap+15:reason='OUTER_CAP';child.terminate();break
     if time.monotonic()-last>=30:save('RUNNING',tag);last=time.monotonic()
     time.sleep(.2 if synthetic_worker else 1)
    try:rc=child.wait(timeout=5)
    except subprocess.TimeoutExpired:child.kill();rc=child.wait()
    log.close();child=None;write(rp,dict(returncode=rc,reason=reason,seconds=time.monotonic()-beg,reaped=True))
    if STOP:break
    if rc==0 and op.exists():o=read(op)
    elif reason=='OUTER_CAP':o=dict(status='CAPPED',seconds=time.monotonic()-beg);write(op,o)
    else:raise RuntimeError(dict(id=tag,reason=reason,returncode=rc,log=pin(lp)))
   row=dict(id=tag,kind=j['kind'],status=o['status'],seconds=o.get('seconds'),cap_seconds=cap,output=pin(op),resource=pin(rp),index=j.get('index'))
   if not synthetic_worker and o['status']=='SAT':
    from cw1237_verify import verify
    row.update(verify(o,read(guard_pin(j['source']))['ct'],j['opening']));from cw1237_readability import score
    row['A27_v3']=score(o['plaintext']);row['readable_candidate']=j['kind']=='real'and bool(row['A27_v3']['accepted_v3'])
   state['rows'][tag]=row;save('RUNNING');print(json.dumps(dict(event='completed',id=tag,status=row['status'])),flush=True)
   if row.get('readable_candidate'):end_phase='STOP_READABLE_TIER2';save(end_phase,tag);break
   # Real SATs require executor text inspection even if A27 does not accept
   # Finnish. Resume is a separately directed verification step.
   if not synthetic_worker and j['kind']=='real'and o['status']=='SAT':end_phase='STOP_REAL_SAT_TEXT_REVIEW';save(end_phase,tag);break
  if STOP:save('STOPPED');return 143
  phase='FINISHED'if len(state['rows'])==len(jobs)else(end_phase or'INCOMPLETE');save(phase);write(out/'RESULT.json',report(state,jobs,phase));return 0
 except Exception as e:
  write(out/'RESULT.json',report(state,jobs,'FAILED')|dict(error=repr(e)));raise
 finally:
  if child is not None and child.poll()is None:child.kill();child.wait()
  if STOP:save('STOPPED')
if __name__=='__main__':sys.exit(main())
