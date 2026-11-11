"""Conditional path-equation stage; no true flags enter the blind child."""
from tp1305_common import *
import signal

def run():
 background();clock('stage2_before');s1=read(R/'STAGE1.json');needed=[r['case'] for r in s1['rows'] if r['arm']=='oracle' and not r['certificate']]
 rows=[];jobs=[(tag,mode) for mode in ('oracle','blind') for tag in needed]
 dump('STAGE2_FREEZE',dict(utc=utc(),needed=needed,cap=300,code=pin(ROOT/'scripts/tp1305_paths.py'),oracle='Exactly1 true physical crossing, candidate full legal L1249 tables; infer names only after alternative-value UNSAT proof.',blind='No key/dirty flags. Only deduplicated supplied-text reset prefixes containing<=1non-T0 action. Same exact legal CP model; empty blind base replaces the noisy Stage0 heuristic, so no uncertain clock pins enter.',rerun='Only enlarged pin sets require new solver calls. Identical sets replay previous Stage1 exact result, no redundant search.'))
 for i in range(0,len(jobs),2):
  children=[]
  for tag,mode in jobs[i:i+2]:
   assert LIMIT-clock('launch_paths_'+tag+'_'+mode,solver=True)>480,'CLOSEOUT_RESERVE';tick=time.monotonic();fd=(G/'outputs'/(tag+'_paths_'+mode+'.log')).open('w');ch=subprocess.Popen([PY,'-B',str(ROOT/'scripts/tp1305_paths.py'),tag,mode,'299'],stdout=fd,stderr=subprocess.STDOUT,start_new_session=True);event('CHILDREN',dict(event='launch',tag=tag+'_paths_'+mode,pid=ch.pid,cap=300));children.append((tag,mode,ch,fd,tick))
  for tag,mode,ch,fd,tick in children:
   capped=False
   try:ch.wait(timeout=max(.01,300-(time.monotonic()-tick)))
   except subprocess.TimeoutExpired:capped=True;os.killpg(ch.pid,signal.SIGKILL);ch.wait()
   finally:
    if ch.poll() is None:os.killpg(ch.pid,signal.SIGKILL);ch.wait()
    fd.close()
   event('CHILDREN',dict(event='reap',tag=tag+'_paths_'+mode,pid=ch.pid,returncode=ch.returncode,capped=capped,reaped=True,seconds=time.monotonic()-tick));op=G/'outputs'/(tag+'_paths_'+mode+'.json')
   if ch.returncode and not capped:raise RuntimeError((tag,mode,(G/'outputs'/(tag+'_paths_'+mode+'.log')).read_text()[-5000:]))
   assert op.exists(),('NO_PATH_CHECKPOINT',tag,mode)
   out=read(op)
   if capped:out.update(status='OUTER_CAPPED',seconds=time.monotonic()-tick)
   truth=inverse(read(G/'answers'/(tag+'.json'))['key']['q']);extra_wrong=sum(truth[int(y)]!=v for y,v in out['extra_pins'].items());assert not extra_wrong,'PATH_PIN_BUG'
   out.update(output=pin(op),extra_wrong=extra_wrong,capped=capped);write(R/('PATHS_'+tag+'_'+mode+'.json'),out)
 for tag in needed:
  p=read(G/'inputs'/(tag+'.json'));arms={}
  for mode in ('oracle','blind'):
   r=read(R/('PATHS_'+tag+'_'+mode+'.json'));arms[mode]={k:r[k] for k in ('status','base_pins','extra_pins','pins','extra_wrong','seconds','output')};write(G/'inputs'/(tag+'_expanded_'+mode+'.json'),dict(p,partial_names=r['pins']))
  rows.append(dict(tag=tag,**arms))
 dump('STAGE2',dict(utc=utc(),rows=rows,needed=needed));checkpoint('STAGE2')
if __name__=='__main__':run()
