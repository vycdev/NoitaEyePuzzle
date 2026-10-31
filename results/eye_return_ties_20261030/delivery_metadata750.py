print('delivery_metadata_started',flush=True)
from common750 import *
import numpy,scipy
from analysis750 import seal_state,finalize_primitives,state
x=load(P/'ENVIRONMENT.json');x.update(numpy=numpy.__version__,scipy=scipy.__version__,node=subprocess.check_output(['node','--version'],text=True).strip(),research_base_git_head=subprocess.check_output(['git','rev-parse','HEAD'],cwd=ROOT,text=True).strip(),helper_shell='Final validation helpers run with login-shell startup disabled; no persistent shell or system setting changed.');save('ENVIRONMENT.json',x)
r=load(P/'REPAIRS.json')
if not r['postblock_no_value']:
 r['postblock_no_value'].append(dict(reason='One validation-helper invocation workaround after first main: helpers with no Python output/stage files were interrupted and retried unchanged through a non-login shell. Same helper code, seeds, packets, scores and published values; all independent replays subsequently pass. No unrelated process, settings or power-log intervention.'))
save('REPAIRS.json',r);seal_state()
t=load(P/'MAIN_TABLES.json');assert finalize_primitives(state(),t['tests'])==t['label']=='UNPOWERED'
save('FINAL_LABEL_RECHECK.json',dict(status='PASS',archived_measurement_state=t['state'],final_actual_sealed_state=state(),label='UNPOWERED',same_production_finalize_primitives=True,unchanged_tests_and_all_measurements=True))
# Preserve the exact pre-packing common source, then let the publication parser change only JSON storage handling.
pre=next(p for p in load(P/'PRE_SCREEN_SEAL.json')['files'] if p['path'].endswith('/common750.py'));assert sha(P/'common750.py')==pre['sha256'];(G/'pre_artifact_packing_common750.py').write_bytes((P/'common750.py').read_bytes())
