"""Two sequentially scheduled single-worker puzzle solvers, sealed then graded."""
from tp1305_common import *
import signal

def jobs_for(stage):
 rows=read(R/'STAGE0.json')['rows'];jobs=[]
 if stage=='STAGE1':
  # Pair oracle/control cases early; all six arms remain predeclared.
  for arm in ('oracle','blind','random_oracle','random_blind','corrupt','A'):
   for r in rows:jobs.append(dict(tag=r['tag']+'_'+arm,case=r['tag'],arm=arm,stage=stage,cap=CAP))
 elif stage=='STAGE2_RERUN':
  ext=read(R/'STAGE2.json')['rows']
  for mode in ('oracle','blind'):
   for r in ext:
    arm='expanded_'+mode
    if r[mode]['pins']==next(z for z in read(R/'STAGE0.json')['rows'] if z['tag']==r['tag'])[mode+'_pins']:
     original=read(R/('GRADE_'+r['tag']+'_'+mode+'.json'));original.update(tag=r['tag']+'_'+arm,arm=arm,stage=stage,replayed_identical_pinset=True,source_grade=r['tag']+'_'+mode)
     write(R/('GRADE_'+original['tag']+'.json'),original)
    jobs.append(dict(tag=r['tag']+'_'+arm,case=r['tag'],arm=arm,stage=stage,cap=CAP))
 return jobs

def grade(job):
 p=read(G/'inputs'/(job['tag']+'.json'));op=G/'outputs'/(job['tag']+'.json');out=read(op) if op.exists() else {};ans=read(G/'answers'/(job['case']+'.json'))
 key=None
 if job['arm']=='A':key=out.get('key')
 elif out.get('keys'):k=out['keys'][0];key=dict(q=inverse(k['q']),T=k['T'])
 cert=False;names=None;moves=None
 if key:
  cert=certificate(p,key,p['crib']);names=sum(x==y for x,y in zip(key['q'],ans['key']['q']));moves=sum(x==y for x,y in zip(key['T'],ans['key']['T']))
  assert legal(key,p['n']);assert all(key['q'][v]==int(y) for y,v in p['partial_names'].items())
 row=dict(**job,n=p['n'],pins=len(p['partial_names']),status=out.get('status','OUTER_CAPPED'),reason=out.get('reason'),certificate=cert,pass_all_nine=cert,names_correct=names,moves_exact=moves,selected_key=key,seconds=out.get('total_seconds',out.get('seconds')),progress=out.get('progress'),output=pin(op) if op.exists() else None)
 # Full returned legal key is the equivalence witness; exact original names
 # are diagnostic, not an original-key requirement.
 write(R/('GRADE_'+job['tag']+'.json'),row);return row

def run(stage):
 background();clock(stage+'_before');jobs=jobs_for(stage);dump(stage+'_JOBS',dict(utc=utc(),jobs=jobs));done=[]
 for off in range(0,len(jobs),2):
  group=jobs[off:off+2];active=[]
  for job in group:
   tag=job['tag'];op=G/'outputs'/(tag+'.json')
   if (R/('GRADE_'+tag+'.json')).exists():done.append(read(R/('GRADE_'+tag+'.json')));continue
   assert LIMIT-clock('launch_'+tag,solver=True)>job['cap']+180,'CLOSEOUT_RESERVE'
   script='tp1305_baseline.py' if job['arm']=='A' else 'tp1305_exact.py';ip=G/'inputs'/(tag+'.json');tick=time.monotonic();fd=(G/'outputs'/(tag+'.log')).open('w');env=os.environ.copy();env['TQ1283_STARTED_MONO']=str(tick)
   ch=subprocess.Popen([PY,'-B',str(ROOT/'scripts'/script),str(ip),str(op),str(job['cap']-1)],stdout=fd,stderr=subprocess.STDOUT,env=env,start_new_session=True)
   event('CHILDREN',dict(event='launch',tag=tag,pid=ch.pid,cap=job['cap']));active.append((job,ch,fd,tick))
  for job,ch,fd,tick in active:
   capped=False
   try:ch.wait(timeout=max(.01,job['cap']-(time.monotonic()-tick)))
   except subprocess.TimeoutExpired:capped=True;os.killpg(ch.pid,signal.SIGKILL);ch.wait()
   finally:
    if ch.poll() is None:os.killpg(ch.pid,signal.SIGKILL);ch.wait()
    fd.close()
   event('CHILDREN',dict(event='reap',tag=job['tag'],pid=ch.pid,returncode=ch.returncode,capped=capped,reaped=True,seconds=time.monotonic()-tick))
   op=G/'outputs'/(job['tag']+'.json');dump('SEAL_'+job['tag'],dict(utc=utc(),output=pin(op) if op.exists() else None,returncode=ch.returncode,capped=capped))
   if ch.returncode and not capped:raise RuntimeError((job['tag'],(G/'outputs'/(job['tag']+'.log')).read_text()[-5000:]))
   row=grade(job);done.append(row);print(job['tag'],row['status'],'PASS' if row['certificate'] else 'FAIL',row['seconds'],flush=True)
  dump(stage+'_PROGRESS',dict(utc=utc(),rows=done,completed=len(done),total=len(jobs)))
 dump(stage,dict(utc=utc(),rows=done,passes=sum(r['certificate'] for r in done),cases=len(done)));checkpoint(stage)
if __name__=='__main__':run(sys.argv[1] if len(sys.argv)>1 else 'STAGE1')
