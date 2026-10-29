"""Replay frozen seeds into a new ignored directory; never overwrite original receipts."""
import common as C
import re,shutil
def main():
 name=C.sys.argv[1] if len(C.sys.argv)>1 else 'replay124'
 assert re.fullmatch(r'[A-Za-z0-9_-]+',name), 'use a simple unused directory name'
 original=C.OUT;target=C.GEN/name;target.mkdir(exist_ok=False)
 for n in ['protocol.json','protocol.sha256']:shutil.copyfile(original/n,target/n)
 expected={n:C.read(n) for n in ['PILOT.json','SCREEN.json','CONFIRM.json']}
 C.OUT=target;C.GEN=target/'generated';C.GEN.mkdir();C.START=C.dt.datetime.now(C.dt.timezone.utc)
 def worker(jobs,stage):
  elapsed=C.clock('reproduction '+stage+' before worker');remain=C.CAP-elapsed-600;assert remain>0
  src=C.GEN/(stage+'_jobs.json');dst=C.GEN/(stage+'_packets.jsonl');src.write_text(C.json.dumps(jobs)+'\n');e=C.os.environ.copy()
  for envvar,folder in [('TMPDIR','tmp'),('XDG_CACHE_HOME','cache'),('PYTHONPYCACHEPREFIX','pycache')]:
   f=C.GEN/folder;f.mkdir(exist_ok=True);e[envvar]=str(f)
  e.update(NOITA_DATA_ROOT=str(C.L1),PYTHONDONTWRITEBYTECODE='1')
  with (C.GEN/(stage+'.log')).open('x') as f:C.subprocess.run(['nice','-n','10','node','--single-threaded','--v8-pool-size=1',str(original/'worker.cjs'),str(src),str(dst),str(C.time.time()+remain)],cwd=C.ROOT,env=e,stdout=f,stderr=f,timeout=remain,check=True)
  C.clock('reproduction '+stage+' worker checkpoint');return C.rows(dst)
 C.node=worker
 import run as R
 R.pilot()
 if C.read('PILOT.json')['status']=='PASS':R.screen();R.confirm()
 R.validate()
 for n,v in expected.items():assert C.read(n)==v,n+' differs from original'
 C.save('REPLAY_CHECK.json',dict(status='PASS',identical=list(expected),scope='Same seeds, not new cases or gate credit.'))
 print(str(target),flush=True)
if __name__=='__main__':main()
