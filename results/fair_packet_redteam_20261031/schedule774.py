"""Task-owned low-activity scheduler: at most one CNF child plus one sampler child."""
from common774 import *
import subprocess
WATCH=D/'generated/watch774'
def launch(script,args,stem,outer_cap):
 clock('launch_'+stem)
 log=(D/f'generated/{stem}.launcher.log').open('w')
 proc=subprocess.Popen([str(WATCH),stem,str(outer_cap),str(D/script),*map(str,args)],stdin=subprocess.DEVNULL,stdout=log,stderr=subprocess.STDOUT)
 return (proc,log,stem)
def collect(job):
 proc,log,stem=job;log.close();wp=D/f'generated/{stem}.watch.json';watch=json.loads(wp.read_text()) if wp.exists() else {}
 op=D/f'generated/solver/{stem}.output.json';pp=D/f'generated/solver/{stem}.progress.json';path=op if op.exists() else pp
 out=json.loads(path.read_text()) if path.exists() else None
 if out is not None:
  save(f'generated/solver/{stem}.seal.json',dict(path=str(path.relative_to(D)),sha256=sha(path),watch=watch,exit=proc.returncode,sealed=True,utc=datetime.datetime.now(datetime.timezone.utc).isoformat()))
 return out,watch,proc.returncode

def run_serial(script,args,stem,outer_cap):
 job=launch(script,args,stem,outer_cap);job[0].wait();return collect(job)
