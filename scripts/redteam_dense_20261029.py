import json,time
from redteam_detector_20261029 import OUT,ROOT,save,checkpoint
from redteam_run_counter_20261029 import run
checkpoint('dense_start')
rows=[]
for name in ['pure_rotation_D2','cycle83_anchor_site_D2']:
 p=OUT/'generated'/('packets_'+name+'.jsonl')
 x=json.loads(p.read_text().splitlines()[0]);r=run(x['S'],x['H']);rows.append(dict(cell=name,trial=0,cap_seconds=600,cap_nodes=2000000000,result=r));save('DENSE.json',rows);print(json.dumps(rows[-1]),flush=True);checkpoint(name+'_dense_done')
