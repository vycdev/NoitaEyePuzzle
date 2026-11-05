"""One-worker frozen1021 execution with the step's absolute hard cutoff."""
from jq1082_common import *
def call(mode,deadline):
 remaining=(deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()
 if remaining<=0:return dict(status='UNRUN_TIME_LIMIT')
 log=G/f'stage2_{mode}.log'
 with log.open('a')as f:
  p=subprocess.Popen([PY,'-B','scripts/jq1082_launch.py',mode],stdout=f,stderr=f,env=dict(os.environ,LONGJOB_WORKERS='1'))
  while p.poll()is None:
   remaining=(deadline-dt.datetime.now(dt.timezone.utc)).total_seconds()
   if remaining<=0:
    p.terminate()
    try:p.wait(timeout=30)
    except subprocess.TimeoutExpired:p.kill();p.wait()
    return dict(status='HARD_CUTOFF_CHECKPOINTED',returncode=p.returncode,log=pin(log))
   try:p.wait(timeout=min(45,remaining))
   except subprocess.TimeoutExpired:
    progress=G/('production1021'if mode=='1021'else'controls1021/replay')/'PROGRESS.json'
    s=read(progress)if progress.exists()else{}
    clock('stage2_progress',mode=mode,done=s.get('done'),remaining=s.get('remaining'),caps=s.get('caps'))
  return dict(status='RETURNED',returncode=p.returncode,log=pin(log))
def main():
 clock('stage2_before');status('stage2_before')
 assert read(R/'PINS1082.json')['groups']['1021']['status']=='PASS'
 assert read(R/'PIN_SUPPLEMENT1082.json')['status']=='PASS'
 deadline=START+dt.timedelta(minutes=140)
 controls=call('controls',deadline)
 if controls.get('returncode')!=0 or not(R/'CONTROLS1082.json').exists():
  write(R/'STAGE2_EXECUTION1082.json',dict(status='FAILED_CONTROL',control=controls,production_calls=0));return
 result=call('1021',deadline)
 write(R/'STAGE2_EXECUTION1082.json',dict(status='CHECKPOINTED',control=controls,production=result,cutoff_utc=deadline.isoformat(),workers=1))
 if(G/'production1021/STATE.json').exists():
  subprocess.run([PY,'-B','scripts/jq1082_verify.py','menu'],check=True)
 clock('stage2_checkpoint');status('stage2_checkpoint')
if __name__=='__main__':main()
