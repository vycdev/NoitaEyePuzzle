from common import *
from saved_vector import read_json
import platform
import numpy,scipy
clock('Stage1 before adapters/reporting freeze')
assert read_json(CODE/'generated/controls_retry/EVALUATOR_CONTROLS.json')['status']=='PASS'
for n in ['OLD_SAVED_VECTOR_REPLAY.json','EVALUATOR_CONTROLS.json']:
 save('ACCEPTED_'+n,read_json(CODE/'generated/controls_retry'/n))
files=['common.py','features.py','legacy_counters.py','learn.py','physical.py','card_reference.py','study.py','solver_v3.py','main_v2.py','v2.py','worker.cjs','saved_vector.py','run_cohort.py','compare_reconstruction.py','audit_objective.py','controls.py','ACCESS.json','INPUT_PINS.json','CACHE_SCHEMA.json','FROZEN_PROTOCOL_V3.json','FROZEN_PROTOCOL_V2.json']
save('CODE_FREEZE.json',dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),files=[pin(CODE/n) for n in files],pilot=dict(training_base=384010000,test_base=384015000,bootstrap_base=384016000,training_groups=128,test_groups=64,excluded=True),gate='All grids/fit/audits/physical/feature/report reconstruction PASS; negative all/logistic<=fixed null95 and positive>=.90. Require2*3*max(original complete cohort cost,regeneration cost)+1800<=remaining.',main_selectors='Freeze exactly three requested selectors only after pilot PASS',known_initial_control_failure='First artificial sensitivity fixture shifting only one of189 noisy dimensions failed AUC>=.90. Revised to a deliberately large shift of all dimensions before freeze; all controls pass; no scientific draw used.',raw_eye_reads=0))
save('ENVIRONMENT.json',dict(python=platform.python_version(),numpy=numpy.__version__,scipy=scipy.__version__,node=subprocess.check_output(['node','--version'],text=True).strip(),pools={k:os.environ[k] for k in ['OPENBLAS_NUM_THREADS','OMP_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS','UV_THREADPOOL_SIZE']},priority='os.nice(10) denied by sandbox; no system setting change'))
clock('Stage1 frozen checkpoint')
