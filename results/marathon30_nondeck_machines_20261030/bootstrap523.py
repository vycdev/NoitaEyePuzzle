"""Read-only pins and verbatim copies of the step511 production pipeline."""
from common523 import *
import shutil
def main():
    clock('stage1_before')
    src=ROOT/'results/prime_degree_group_registers_20261030'
    names=['source.cjs','core.cjs','k0.cjs','tc109.cjs','encoders.cjs','detector.cjs','block_null.cjs','counters.py','physical.py','PIPELINE_INPUT_CLOSURE.json']
    receipts=[]
    for name in names:
        shutil.copyfile(src/name,D/name)
        receipts.append(dict(source=pin(src/name),copy=pin(D/name)))
    historical=['notes/PRIME_DEGREE_GROUP_REGISTERS_20261030.md','notes/MARATHON29_RISING_ONSET_20261030.md','notes/MARATHON28_GAME_DEV_CIPHERS_20261030.md','notes/RISING_HAZARD_THEORY_20261030.md','notes/SINGLE_REGISTER_COMMUTATION_20261030.md','notes/IDEAS.md','data/research-map.json','results/prime_degree_group_registers_20261030/INPUTS.json','results/rising_hazard_theory_20261030/NATURAL_K.json','results/marathon29_rising_onset_20261030/predict504.py']
    closure=json.loads((src/'PIPELINE_INPUT_CLOSURE.json').read_text())['files']
    for z in closure:assert pin(ROOT/z['path'])==z,z['path']
    save('INPUTS.json',dict(owned_paths=[str(D.relative_to(ROOT)),'notes/MARATHON30_NONDECK_MACHINES_20261030.md','notes/pending/step523_IDEAS_ROWS.md'],copied=receipts,reference_pins=[pin(ROOT/p) for p in historical],dependencies=closure,scope='Synthetic only; no Eye body, hash, private fixture, historical answer, game or process inspection. Exact closure only.'))
    save('START.json',dict(start_utc=START.isoformat(),awake_cap_seconds=CAP,research_cap_seconds=RESEARCH_CAP,delivery_reserve_seconds=1200,namespace=523000000,python=PY,worker_threads=1,awake_measure='UTC elapsed charged conservatively as awake on owner-described never-sleeping Mac'))
    try:os.nice(10);priority='own process nice+10'
    except OSError as e:priority=str(e)
    save('PRIORITY.json',dict(result=priority,thread_environment={k:os.environ[k] for k in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','VECLIB_MAXIMUM_THREADS','UV_THREADPOOL_SIZE')}))
    clock('stage1_inputs_checkpoint')
if __name__=='__main__':main()
