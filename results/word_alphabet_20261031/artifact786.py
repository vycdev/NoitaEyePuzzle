print('786_ARTIFACT_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib,subprocess,runpy,json,datetime,contextlib,io
D=pathlib.Path(__file__).resolve().parent;ROOT=D.parents[1]
original=subprocess.check_output

def single_thread_git(args,*a,**kw):
 if isinstance(args,list) and args and args[0]=='git':args=['git','-c','pack.threads=1','-c','index.threads=1','-c','maintenance.auto=false','-c','gc.auto=0',*args[1:]]
 return original(args,*a,**kw)
subprocess.check_output=single_thread_git
captured=io.StringIO();code=0
try:
 with contextlib.redirect_stdout(captured):
  runpy.run_path(str(ROOT/'scripts/check_artifact_budget.py'),run_name='__main__')
except SystemExit as exc:
 code=exc.code or 0
output=captured.getvalue();print(output,end='',flush=True)
receipt=dict(passed=code==0,exit_code=code,output=output,checker='scripts/check_artifact_budget.py',git_configuration=['pack.threads=1','index.threads=1','maintenance.auto=false','gc.auto=0'],utc=datetime.datetime.now(datetime.timezone.utc).isoformat())
(D/'CHECK_ARTIFACT_BUDGET.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n')
raise SystemExit(code)
