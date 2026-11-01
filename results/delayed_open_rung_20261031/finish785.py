print('785_FINISH_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from common785 import *
import platform,pysat
clock('delivery_before');files=[];excluded=[]
for p in sorted((D/'generated').rglob('*')):
 if p.is_file():
  if p.name.startswith(('finish','artifact','manifest')):excluded.append(str(p.relative_to(D)));continue
  files.append(dict(path=str(p.relative_to(D)),bytes=p.stat().st_size,sha256=sha(p)))
save('GENERATED_MANIFEST.json',dict(files=files,total_bytes=sum(r['bytes'] for r in files),excluded_delivery_runtime=excluded,scope='All completed own scientific bulk; historical bulk never copied. Live delivery/manifest/artifact launcher logs and receipts are excluded, including later receipts with those prefixes.'))
save('ENVIRONMENT.json',dict(python=sys.version,executable=sys.executable,machine=platform.machine(),system=platform.system(),python_sat=pysat.__version__,thread_environment={key:os.environ.get(key) for key in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS']},node_flags=['--single-threaded','--v8-pool-size=1']))
check=read('CONTROL_CHECKLIST.json')
for r in check:
 if r['name']=='census_reducer':r['receipt']='CENSUS_SUMMARY.json'
 if r['name']=='projection_score':r['receipt']='PROJECTION_SCORE.json'
check.append(dict(name='worker_cap_and_helper_shutdown',kind='VERDICT',status='FAILED_CONTROL',receipt='OPERATIONAL_FAILURE.json',qualification='Interrupt lifecycle coverage was missing from the original pre-search checklist; retained child and denied cleanup invalidate the run.'))
save('DELIVERY_CHECKLIST.json',dict(checks=check,shared_files_untouched=True,own_output_paths=['results/delayed_open_rung_20261031/','notes/DELAYED_OPEN_RUNG_20261031.md','notes/pending/step785_IDEAS_ROWS.md'],helpers='Dispatched study workers exited and were joined before evaluation. Initial orphan PID35365 remains an external shutdown blocker after EPERM; see OPERATIONAL_FAILURE. No claim of complete helper shutdown.',checkpoint=clock('delivery_checkpoint')))
