print('771_BUDGET_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,subprocess,os,pty,tty,select,io,contextlib,json,datetime
P=pathlib.Path(__file__).resolve().parent;ROOT=P.parents[1]
original=subprocess.check_output;calls=[]
def git_tty(args,**kw):
 if not args or args[0]!='git':return original(args,**kw)
 cmd=['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*args[1:]];master,slave=pty.openpty();tty.setraw(slave);p=subprocess.Popen(cmd,stdin=slave,stdout=slave,stderr=slave,close_fds=True);os.close(slave);chunks=[]
 while True:
  ready=select.select([master],[],[],1)[0]
  if ready:
   try:b=os.read(master,65536)
   except OSError:break
   if not b:break
   chunks.append(b)
  elif p.poll()is not None:break
 os.close(master);code=p.wait();out=b''.join(chunks);calls.append(dict(command=cmd,tty=True,exit=code))
 if code:raise subprocess.CalledProcessError(code,cmd,output=out)
 return out
subprocess.check_output=git_tty
sys.path.insert(0,str(ROOT/'scripts'));import check_artifact_budget as B
capture=io.StringIO()
with contextlib.redirect_stdout(capture),contextlib.redirect_stderr(capture):code=B.main()
print(capture.getvalue(),flush=True)
(P/'ARTIFACT_BUDGET.json').write_text(json.dumps(dict(status='PASS'if code==0 else'FAIL',exit=code,utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),output=capture.getvalue(),git_commands=len(calls),all_git_tty=True,all_git_command_local_limits=True),sort_keys=True,indent=2)+'\n')
raise SystemExit(code)
