"""Kill/resume only the owned R2 pilot coordinator; compare bytes and mtimes."""
from b2_repair941_common import *
def run():
 t=time.monotonic();stage('4_RESUME_START')
 base=G/'pilot';assert not base.exists(),'Preserve any prior exposed pilot; never overwrite it'
 cmd=['/Users/vycdev/eyeloop/venv/bin/python','-B','scripts/b2_repair941_longjob.py','--mode','pilot','--output',str(base.relative_to(ROOT)),'--resume']
 env=os.environ.copy();env['LONGJOB_WORKERS']='1'
 log=(G/'resume_first.log').open('w');p=subprocess.Popen(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT)
 terminated=False
 try:
  while p.poll() is None:
   assert time.monotonic()-t<500,'PILOT_NO_CHECKPOINT'
   if list((base/'chunks').glob('*/*.json')):
    p.terminate();terminated=True;break
   time.sleep(.5)
  p.wait(timeout=180)
 finally:
  if p.poll() is None:p.terminate();p.wait(timeout=180)
  log.close()
 assert terminated and p.returncode==0,('FIRST_RUN',p.returncode)
 before={str(x.relative_to(base)):dict(sha256=sha(x),mtime_ns=x.stat().st_mtime_ns) for x in (base/'chunks').glob('*/*.json')};assert before
 log=(G/'resume_second.log').open('w')
 try:subprocess.run(cmd,cwd=ROOT,env=env,stdout=log,stderr=subprocess.STDOUT,check=True,timeout=500)
 finally:log.close()
 after={n:dict(sha256=sha(base/n),mtime_ns=(base/n).stat().st_mtime_ns) for n in before};assert before==after,'FINISHED_CHUNK_REPEATED'
 result=read(base/'RESULT.json');assert result['label']=='PILOT_PASS',result
 out=R/'PILOT_INDEPENDENT_COLLECTION.json'
 subprocess.run(['/Users/vycdev/eyeloop/venv/bin/python','-B','scripts/b2_repair941_collect.py','--job-root',str(ROOT),'--base',str(base.relative_to(ROOT)),'--output',str(out.relative_to(ROOT))],cwd=ROOT,env=env,check=True,timeout=60)
 cert=read(out);assert cert['label']=='PILOT_PASS' and cert['agreement']
 write(R/'RESUME_TEST.json',dict(label='PASS',own_coordinator_sigterm=True,workers=1,reused_chunks=len(before),before=before,after=after,byte_identical=True,mtime_identical=True,result_sha256=sha(base/'RESULT.json'),independent_certificate_sha256=sha(out),plant_passes=result['plant_passes'],plant_count=result['plant_count'],null_count=result['null_count'],null_accepted=result['null_accepted'],gate_generated=False,seconds=time.monotonic()-t))
 # Charge twice wall time: coordinator's generation may overlap one draining
 # numerical child. This deliberately overcounts read-only waits and collection.
 charge('4_kill_resume_pilot_independent_collect',2*(time.monotonic()-t));stage('4_CHECKPOINT',resume='PASS',gate_generated=False)
if __name__=='__main__':
 try:run()
 except BaseException as err:write(R/'RESUME_ERROR.json',dict(error=repr(err),utc=now()));raise
