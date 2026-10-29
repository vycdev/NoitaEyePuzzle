"""Lower only this controller's priority if permitted, then execute in-process."""
import os,sys,json,datetime,runpy
from pathlib import Path
O=Path(__file__).resolve().parent
target=sys.argv[1];args=sys.argv[2:]
assert target in ['stage2_v2.py','main_v2.py','seal_final_v2.py','finalizer_v2.py','report_v2.py']
record=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),target=target,args=args,workers=1)
try:record['nice_result']=os.nice(10)
except OSError as e:record['nice_error']=str(e)
try:record['inherited_or_result_priority']=os.getpriority(os.PRIO_PROCESS,0)
except (OSError,AttributeError):pass
name='PRIORITY_'+Path(target).stem+('_'+args[0] if args else '')+'.json'
with (O/name).open('x') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps(record),flush=True)
os.environ.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(O/'generated/tmp'),XDG_CACHE_HOME=str(O/'generated/cache'))
sys.dont_write_bytecode=True;sys.path.insert(0,str(O));sys.argv=[str(O/target),*args]
runpy.run_path(str(O/target),run_name='__main__')
