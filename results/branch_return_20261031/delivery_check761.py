print('DELIVERY_CHECK761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,os,pty,tty,errno,subprocess
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
if os.environ.get('BRANCH761_NO_CLOCK')!='1':clock('delivery_checks_before',delivery=True)
files=sorted(P.glob('*.py'))
for p in files:compile(p.read_text(),str(p),'exec')
# The shared checker is executed unchanged. Every Git call it makes is wrapped
# with the task's per-command resource options and a real raw PTY.
def task_git(*args):
 master,slave=pty.openpty();tty.setraw(slave)
 command=['git','--no-pager','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0','-c','color.ui=false',*args]
 child=subprocess.Popen(command,stdin=slave,stdout=slave,stderr=slave,cwd=ROOT);os.close(slave);parts=[]
 try:
  while True:
   try:b=os.read(master,65536)
   except OSError as e:
    if e.errno==errno.EIO:break
    raise
   if not b:break
   parts.append(b)
 finally:os.close(master)
 code=child.wait(timeout=60);out=b''.join(parts)
 if code:raise subprocess.CalledProcessError(code,command,out)
 return out
ns={'__name__':'artifact_budget_761','__file__':str(ROOT/'scripts/check_artifact_budget.py')};exec(compile((ROOT/'scripts/check_artifact_budget.py').read_text(),ns['__file__'],'exec'),ns);ns['git']=task_git
rc=ns['main']();assert rc==0
print(json.dumps(dict(status='PASS',python_scripts_compiled=len(files),artifact_budget='PASS',shared_checker_unchanged=True,git_per_command_resource_flags=True,git_real_tty=True)),flush=True)
if os.environ.get('BRANCH761_NO_CLOCK')!='1':clock('delivery_checks_checkpoint',delivery=True)
