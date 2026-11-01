print('787_BUDGET_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common787 import *
import runpy,contextlib,io,subprocess,tty,errno
buf=io.StringIO();sys.argv=[str(ROOT/'scripts/check_artifact_budget.py')]
# The required checker invokes Git internally; wrap those read-only calls with
# exactly the same per-command low-thread/no-maintenance flags as every shell Git.
original=subprocess.check_output
def limited(cmd,*args,**kw):
 if not cmd or cmd[0]!='git':return original(cmd,*args,**kw)
 cmd=['git','--no-pager','-c','color.ui=false','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*cmd[1:]]
 master,slave=os.openpty();tty.setraw(slave);child=subprocess.Popen(cmd,stdin=slave,stdout=slave,stderr=slave,close_fds=True);os.close(slave);chunks=[]
 try:
  while True:
   try:b=os.read(master,65536)
   except OSError as e:
    if e.errno==errno.EIO:break
    raise
   if not b:break
   chunks.append(b)
 finally:os.close(master)
 rc=child.wait();out=b''.join(chunks)
 if rc:raise subprocess.CalledProcessError(rc,cmd,output=out)
 return out
subprocess.check_output=limited
try:
 with contextlib.redirect_stdout(buf):
  try:runpy.run_path(sys.argv[0],run_name='__main__')
  except SystemExit as e:assert e.code in [0,None],e.code
finally:subprocess.check_output=original
write(D/'DELIVERY_BUDGET_CHECK.json',dict(ok=True,output=buf.getvalue()));print(buf.getvalue(),flush=True);checkpoint('delivery_budget_complete')
