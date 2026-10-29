"""Record own inherited priority; only lower this controller if allowed."""
import os,sys,json,datetime,runpy
from pathlib import Path
O=Path(__file__).resolve().parent
target=sys.argv[1];args=sys.argv[2:]
assert target in ['null_v3.py','main_v3.py','rehearsal_v3.py','controls_seal_v3.py','finalizer_v3.py']
record=dict(utc=datetime.datetime.now(datetime.timezone.utc).isoformat(),target=target,args=args,workers=1)
try:
 record['priority_before']=os.getpriority(os.PRIO_PROCESS,0)
 if record['priority_before']<10:record['nice_result']=os.nice(10-record['priority_before'])
 record['priority_after']=os.getpriority(os.PRIO_PROCESS,0)
except OSError as e:record['priority_error']=str(e)
name='PRIORITY_'+Path(target).stem+('_'+args[0] if args else '')+'.json'
with (O/name).open('x') as f:json.dump(record,f,indent=2);f.write('\n')
print(json.dumps(record),flush=True)
os.environ.update(PYTHONDONTWRITEBYTECODE='1',TMPDIR=str(O/'generated/tmp'),XDG_CACHE_HOME=str(O/'generated/cache'))
sys.dont_write_bytecode=True;sys.path.insert(0,str(O));sys.argv=[str(O/target),*args]
runpy.run_path(str(O/target),run_name='__main__')
