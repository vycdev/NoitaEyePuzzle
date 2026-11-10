"""Post-ladder diagnostic timing of frozen1245; no regrading or solver change."""
from tw1249_campaign import *
def child(ip,op):
 sys.path.insert(0,str(G/'frozen'))
 from tc1245_sat import MatrixWords
 p=read(ip);w=MatrixWords(p,op);times=collections.defaultdict(float);calls=collections.Counter()
 def wrap(obj,name,label=None):
  old=getattr(obj,name);key=label or name
  def measured(*args,**kwargs):
   tick=time.monotonic()
   try:return old(*args,**kwargs)
   finally:times[key]+=time.monotonic()-tick;calls[key]+=1
  setattr(obj,name,measured)
 for name in ('setup','candidate','gate_refine','scalar_conflicts','product'):wrap(w,name)
 wrap(w.s,'solve_limited','SAT_solve');tick=time.monotonic();out=w.run();total=time.monotonic()-tick
 dumpout=dict(utc=utc(),status=out['status'],seconds=total,seconds_by_phase=dict(times),calls=dict(calls),unattributed_seconds=total-sum(times.values()),scope='30second post-ladder instrumentation of the unchanged frozen algorithm, with the original failed pilot input; phase timers do not nest. Diagnostic only, no regrade or fresh recovery credit.')
 write(str(op)+'.timing.json',dumpout)
def main():
 clock('post_ladder_profile');assert not read(G/'active_children.json');rows=[]
 for i in range(2):
  original=G/'inputs'/('old_k16_pilot_plant'+str(i)+'.json');p=dict(read(original),cap=30);tag='profile16_'+str(i);ip=G/'inputs'/(tag+'.json');op=G/'outputs'/(tag+'.json');assert not ip.exists();write(ip,p);log=op.with_suffix('.log');tick=time.monotonic();env=os.environ.copy();env.update(TC1245_CASE_STARTED_MONO=str(tick),TC1245_ROOT=str(ROOT))
  with log.open('w') as fd:
   ch=subprocess.Popen([PY,'-B',__file__,'child',str(ip),str(op)],stdout=fd,stderr=subprocess.STDOUT,env=env);event('CHILDREN1249',dict(event='launch',tag=tag,pid=ch.pid,cap=30));killed=False
   try:rc=ch.wait(timeout=30)
   except subprocess.TimeoutExpired:
    ch.terminate();rc=ch.wait(timeout=5);killed=True
   event('CHILDREN1249',dict(event='reap',tag=tag,pid=ch.pid,returncode=rc,killed=killed,wall=time.monotonic()-tick))
  assert rc==0 and Path(str(op)+'.timing.json').exists(),(rc,log.read_text()[-3000:]);r=read(str(op)+'.timing.json');rows.append(r|dict(original_input=pin(original),probe_input=pin(ip),probe_output=pin(op)));print(tag,json.dumps(r['seconds_by_phase']),flush=True)
 dump('TIMING_PROFILE1249',dict(utc=utc(),rows=rows,no_regrading=True,after_new_solver_freeze=True));checkpoint('Post-ladder frozen1245 timing diagnosis')
if __name__=='__main__':
 if len(sys.argv)>1 and sys.argv[1]=='child':child(sys.argv[2],sys.argv[3])
 else:main()
