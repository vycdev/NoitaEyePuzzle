"""Resumable one-worker frozen Noita opening-crib puzzle job; no network/Git."""
from cj1220_common import *
from cj1220_runtime import Native,fullcrib
from cj1220_model import config,check,legal,result_key
from cj1220_prefilter import prefilter
import signal

STOP=False
def stopping(signum,frame):
 global STOP
 STOP=True

def atomic(p,x):
 p=Path(p);p.parent.mkdir(parents=True,exist_ok=True)
 q=p.with_suffix(p.suffix+'.tmp');q.write_text(json.dumps(x,indent=2,sort_keys=True,allow_nan=False)+'\n');os.replace(q,p)

def report(rows,jobs,phase,started,current=None):
 pairs={}
 for row in rows.values():
  if row['kind']in('real','decoy'):pairs.setdefault(row['index'],{})[row['kind']]=row['status']
 complete=0;rs=ds=0;labels=[]
 while complete in pairs and len(pairs[complete])==2 and all(v in('SAT','UNSAT')for v in pairs[complete].values()):
  rs+=pairs[complete]['real']=='SAT';ds+=pairs[complete]['decoy']=='SAT';complete+=1
  labels.append(dict(prefix=complete,real_SAT=rs,decoy_SAT=ds,MENU_EXCESS=rs>=ds+4))
 return dict(phase=phase,utc=dt.datetime.now(dt.timezone.utc).isoformat(),started_utc=started,completed=len(rows),planned=len(jobs),remaining=len(jobs)-len(rows),statuses=dict(collections.Counter(r['status']for r in rows.values())),current=current,free_bytes=shutil.disk_usage(ROOT).free,candidate_ids=[k for k,r in rows.items()if r.get('candidate')],best_results=[dict(id=k,exact_reencryption=r.get('exact_reencryption'),A27_v3=r.get('readability'))for k,r in rows.items()if r.get('candidate')],complete_equal_prefix=complete,prefix_real_SAT=rs,prefix_decoy_SAT=ds,MENU_EXCESS='MENU_EXCESS'if rs>=ds+4 else'NO_MENU_EXCESS'if complete else'UNRESOLVED',prefix_labels=labels,caps_are_UNKNOWN=True,workers=1)

def main():
 assert 1<=int(os.environ.get('LONGJOB_WORKERS','1'))<=2
 synthetic='--synthetic'in sys.argv
 signal.signal(signal.SIGTERM,stopping);signal.signal(signal.SIGINT,stopping)
 if synthetic:
  f=read(R/'JOB_DRAFT1220.json');base=G/'testjob';out=base/'state'
  specs=read(G/'inputs/pilot_specs.json');jobs=[]
  for i in (0,4,1,8,9,12):
   s=specs[i];jobs.append(dict(id=f'test_{i}',kind='synthetic',index=i,ct=s['ct'],letters=s['entry']['letters']))
 else:
  assert ROOT.name.startswith('NoitaEyePuzzle-longjob-cribmenu_job_1220'), 'Eye branch is restricted to the accepted long-job copy'
  f=read(R/'FREEZE_JOB1220.json');proof=read(R/'FREEZE_PUSH1220.json')
  assert proof['freeze']==pin(R/'FREEZE_JOB1220.json') and proof['pushed_before_Eye_bytes']
  for e in f['pins']:
   assert pin(e['path'])==e,('FROZEN_DRIFT',e['path'])
  assert read(R/'PILOT1220.json')['status']=='POWERED'
  base=G/'jobrun';out=ROOT/'results/cribmenu_job_1220/generated'
  base.mkdir(parents=True,exist_ok=True);out.mkdir(parents=True,exist_ok=True)
  while shutil.disk_usage(ROOT).free<5*1024**3 and not STOP:
   atomic(out/'PROGRESS.json',dict(phase='PAUSED_DISK_BEFORE_INPUT',utc=dt.datetime.now(dt.timezone.utc).isoformat(),free_bytes=shutil.disk_usage(ROOT).free));time.sleep(30)
  if STOP:return 143
  # Only this branch, in the accepted frozen worker, can open the Eye packet.
  cache=base/'eye_packet.json'
  if not cache.exists():
   raw=(ROOT/f['packet_path']).read_bytes();assert hashlib.sha256(raw).hexdigest()==SHA
   tmp=cache.with_suffix('.tmp');tmp.write_bytes(raw);os.replace(tmp,cache)
   atomic(out/'EYE_IMPORT.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),sha256=SHA,freeze=proof['freeze'],freeze_commit=proof['commit'],one_logical_import=True))
  assert pin(cache)['sha256']==SHA
  packet=read(cache);ct=packet.get('ct',packet.get('ciphertext'));assert list(map(len,ct))==L
  parentpath=base/'parents.json'
  if not parentpath.exists():
   from cj1220_nulls import parents
   assert shutil.disk_usage(ROOT).free>=5*1024**3
   atomic(parentpath,parents(ct,f['parent_seeds']))
  ps=read(parentpath);assert len(ps)==8
  bank=read(ROOT/f['ranked_real']['path']);decoy=read(ROOT/f['ranked_decoy']['path'])
  jobs=[]
  for i in range(f['menu_size']):
   # Each real is immediately followed by its paired decoy. Parent controls
   # follow the pair and use the same entry and full solver cap.
   jobs.extend([dict(id=f'real_{i}',kind='real',index=i,ct=ct,letters=bank[i]['letters']),dict(id=f'decoy_{i}',kind='decoy',index=i,ct=ct,letters=decoy[i]['letters'])])
   if i<64:
    jobs.extend(dict(id=f'parent_{p}_{i}',kind='parent',parent=p,index=i,ct=row['ct'],letters=bank[i]['letters'])for p,row in enumerate(ps))
 cfg=config(6);out.mkdir(parents=True,exist_ok=True)
 statefile=out/'CHECKPOINT.json';state=read(statefile)if statefile.exists()else dict(started_utc=dt.datetime.now(dt.timezone.utc).isoformat(),rows={},attempts={})
 rows=state['rows'];started=state['started_utc'];end=dt.datetime.fromisoformat(started)+dt.timedelta(hours=40)
 active=None;lastdisk=0;lastsave=0
 def save(phase,current=None):
  atomic(statefile,state);atomic(out/'PROGRESS.json',report(rows,jobs,phase,started,current))
 def preflight(tag,cap):
  assert shutil.disk_usage(ROOT).free>=5*1024**3,'DISK_BELOW_5_GIB'
  assert dt.datetime.now(dt.timezone.utc)<end,'JOB_40_HOUR_BUDGET'
  atomic(out/'LAST_PREFLIGHT.json',dict(tag=tag,utc=dt.datetime.now(dt.timezone.utc).isoformat(),free_bytes=shutil.disk_usage(ROOT).free,cap_seconds=cap))
 save('RUNNING')
 try:
  while len(rows)<len(jobs):
   j=next(j for j in jobs if j['id']not in rows)
   if STOP:break
   if (end-dt.datetime.now(dt.timezone.utc)).total_seconds()<f['cap_seconds']+10:break
   while shutil.disk_usage(ROOT).free<5*1024**3 and not STOP:
    save('PAUSED_DISK',j['id']);time.sleep(30)
   if STOP:break
   preflight(j['id'],f['cap_seconds']+5)
   t=time.monotonic();pf=prefilter(j['ct'],[[ABC.index(c)for c in s]for s in j['letters']]);pftime=time.monotonic()-t
   row={k:v for k,v in j.items()if k not in('ct','letters')};row.update(prefilter=pf,prefilter_seconds=pftime)
   if pf['status']=='UNSAT':row.update(status='UNSAT',source='sound_prefilter',wall_seconds=pftime)
   else:
    n=state['attempts'].get(j['id'],0)
    previous=base/f'outputs/{j["id"]}_a{n-1}.json';receipt=base/f'logs/{j["id"]}_a{n-1}.resource.json'
    o=None
    if n and previous.exists()and receipt.exists():
     rr=read(receipt)
     if rr['reason']=='EXIT'and rr['returncode']==0:
      o=read(previous)|dict(output=pin(previous),resource=pin(receipt),wall_seconds=rr['seconds'])
    if o is None:
     state['attempts'][j['id']]=n+1;save('RUNNING',j['id'])
     active=Native(dict(config=cfg,ct=j['ct'],crib=fullcrib(j['letters'])),f['cap_seconds'],f'{j["id"]}_a{n}',folder=base,preflight=preflight)
     lastdisk=time.monotonic();lastsave=time.monotonic()
     while not active.poll():
      if STOP:break
      now=time.monotonic()
      if now-lastsave>=60:save('RUNNING',j['id']);lastsave=now
      if now-lastdisk>=600:
       if shutil.disk_usage(ROOT).free<5*1024**3:active.stop();active=None;break
       lastdisk=now
      time.sleep(.5)
     if STOP:
      active.stop();active=None;break
     if active is None:
      save('PAUSED_DISK',j['id']);continue
     o=active.output;active=None
    if o.get('external_reason')in('MEMORY','THREAD_LIMIT','MONITOR_FAULT','CHILD_ERROR'):raise RuntimeError(o)
    check(o,cfg,j['ct']);row.update(status=o['status'],source='frozen_native',wall_seconds=o['wall_seconds'],solver_seconds=o.get('seconds'),output=o.get('output'),resource=o.get('resource'))
    if o['status']=='SAT':
     from cj1220_readability import score
     assert legal(cfg,result_key(o),o['sigma'])
     row.update(exact_reencryption=True,readability=score(o['plaintext']))
     row['candidate']=j['kind']=='real'and row['readability']['accepted_v3']
   rows[j['id']]=row;save('RUNNING');print(json.dumps(dict(event='completed',id=j['id'],status=row['status'],wall_seconds=row['wall_seconds'])),flush=True)
 except Exception as exc:
  atomic(out/'RESULT.json',report(rows,jobs,'FAILED',started)|dict(error=repr(exc)))
  raise
 finally:
  if active is not None:active.stop()
  save('STOPPED'if STOP else'RUNNING')
 if STOP:return 143
 final=report(rows,jobs,'FINISHED'if len(rows)==len(jobs)else'TIME_LIMIT',started)
 atomic(out/'RESULT.json',final);save(final['phase']);return 0

if __name__=='__main__':sys.exit(main())
