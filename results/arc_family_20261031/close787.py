print('787_CLOSE_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
from common787 import *
def run():
 checkpoint('validation_close_before')
 for slot in [0,1]:
  p=G/'jobs'/f'023_validate_report_{slot}.done.json'if read(D/'MAIN_ALLOCATION.json')['reportn']else G/'jobs'/f'022_report_{slot}.done.json'
  while not p.exists():
   assert elapsed()<12600,'delivery reserve';heartbeat();time.sleep(1)
  assert read(p)['ok'],read(p)
 for slot in [0,1]:assert read(G/'jobs'/f'021_validate_main_{slot}.done.json')['ok']
 import importlib,tables787
 importlib.reload(tables787)
 from tail_fast787 import exact_tail,proof
 proof();tables787.exact_tail=exact_tail
 if read(D/'MAIN_ALLOCATION.json')['reportn']:tables787.build('report')
 from scope787 import run as scope
 scope()
 from decision787 import state,seal
 ledger=state();ledger['formatting_repairs']=1;seal(ledger)
 from empty787 import run as empty
 empty()
 from freeze_audit787 import run as audit
 audit()
 from delivery787 import run as report
 report()
 import numpy,scipy,platform
 write(D/'RUNTIME.json',dict(python=sys.version,numpy=numpy.__version__,scipy=scipy.__version__,machine=platform.machine(),numerical_workers=2,thread_environment={k:os.getenv(k)for k in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','MKL_NUM_THREADS','NUMEXPR_NUM_THREADS','BLIS_NUM_THREADS','UV_THREADPOOL_SIZE']},launcher='Absolute owner Python -I -S -B through unchanged boot754 and own765-derived watch787; non-login pipes',node='--single-threaded --v8-pool-size=1; alarms disabled before exec'))
 checkpoint('science_complete')
 # Full own generated outputs are streamed into a hash/size manifest. Foreign
 # linked libraries are named by link destination, not copied into this task.
 files=[];links=[]
 immutable_dirs={'rehearsal','pilot','main','report','legality','tables','validation','replay','empty_rebuild','power','superseded','fixtures'}
 for p in sorted(G.rglob('*')):
  if p.is_symlink():links.append(dict(path=str(p.relative_to(ROOT)),target=str(p.resolve())));continue
  if not p.is_file()or p.relative_to(G).parts[0]not in immutable_dirs:continue
  files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=filehash(p)))
 write(D/'GENERATED_MANIFEST.json',dict(utc=utc(),files=files,read_only_library_links=links,generated_bytes=sum(f['bytes']for f in files),source='No784/780 bulk copied; all earlier rows/packets streamed read-only.',scope='Immutable scientific output directories; live worker heartbeats/state/logs/job queues excluded.'))
 clocks=[json.loads(l)for l in(D/'CLOCK.jsonl').open()];write(D/'STAGE_BUDGET_AUDIT.json',dict(start=START,last_utc=utc(),elapsed_awake_s=elapsed(),hard_cap_s=14400,delivery_reserve_s=1500,checkpoints=clocks,source_of_awake='UTC elapsed on owner-described never-sleeping Mac; no power/event logs consulted',stage_cut_short_cells=[],optional_cut='Stage1(e) saved dose attribution cut first',main_frozen_quotas_completed=True))
 write(D/'VALIDATION.json',dict(passed=True,main={str(slot):read(D/f'MAIN_VALIDATION_PART{slot}.json')for slot in [0,1]},report={str(slot):read(D/f'REPORT_VALIDATION_PART{slot}.json')for slot in [0,1]}if read(D/'MAIN_ALLOCATION.json')['reportn']else 'NOT_RUN',empty=read(D/'EMPTY_REBUILD.json'),preservation=read(D/'PRESERVATION_AUDIT.json')))
 checkpoint('delivery_ready')
if __name__=='__main__':run()
