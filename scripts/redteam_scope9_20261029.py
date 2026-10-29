import json
from redteam_detector_20261029 import OUT,ROOT,save,checkpoint
from redteam_run_counter_20261029 import run
rows=[];checkpoint('written_length9_dense_start')
for name in ['pure_rotation_D2','cycle83_anchor_site_D2']:
 x=json.loads((OUT/'generated'/('packets_'+name+'.jsonl')).read_text().splitlines()[0]);r=run(x['S'],x['H'],max_length=9)
 row=dict(cell=name,trial=0,written_scope_max9=r);rows.append(row);save('DENSE_SCOPE9.json',rows);print(json.dumps(row),flush=True);checkpoint(name+'_length9_done')
