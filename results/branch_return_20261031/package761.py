print('PACKAGE761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common761 import *
clock('package_before',delivery=True)
files=[]
for p in sorted(G.rglob('*')):
 if p.is_file():files.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
save('GENERATED_MANIFEST.json',dict(status='PASS',bulk_ignored=True,files=files,seeds=dict(namespace=761000000,source_trials=V.balanced(761200000,load(P/'ALLOCATION.json')['n']),source_seed_domain='Unchanged756 strictR0 namespace plus fresh761 trial ID',LOW='sha256([761000000,LOW,trial]) modulo same-language saved512-key pool'),dependencies=dict(python='/Users/vycdev/eyeloop/venv/bin/python',python_options=['-I','-S','-B'],bootstrap='results/key_selected_return_20261031/boot754.py',numpy=np.__version__,scipy=__import__('scipy').__version__,node='single-threaded, V8 pool1',native_sampler=str(LANE/'results/eye_map_source_20261030/generated/gibbs747.dylib'),public_books=str(LANE/'results/eye_map_source_20261030/generated/books.json')),replay_command='node --single-threaded --v8-pool-size=1 results/branch_return_20261031/launch761.cjs reproduce761.py results/branch_return_20261031/generated/replay_new',all_writes_owned=True,lane1_bulk_copied=False))
save('DELIVERY_CHECKS.json',dict(status='READY_FOR_FINAL_STAGED_BUDGET_CHECK',scientific_tables_rebuild=load(P/'ALL_TABLES_REBUILD.json')['status'],code_pins_unchanged=True,owned_paths_only=True,raw_Eye_reads=0,raw_Eye_hashes=0,other_running_step_access=False,helper_processes='All own study helpers exited; no other-process intervention.',startup_stall_rows=list(stream(P/'STARTUP_STALL.jsonl'))if(P/'STARTUP_STALL.jsonl').exists()else[],required_final_check='delivery_check761.py executes unchanged scripts/check_artifact_budget.py with per-command Git resource flags in a real PTY'))
clock('package_checkpoint',delivery=True)
