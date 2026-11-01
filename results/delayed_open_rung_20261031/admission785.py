print('785_CNF_ADMISSION_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cnf_model785 import *
clock('admission_before');rows=[]
for r in read('PILOT_ROWS.json'):
 if r['method']!='sampler' or not r.get('output'):continue
 out=read(r['output']);assert sha(D/r['output'])==r['output_sha'];pk=packet(r['tag'])
 for hit in out['classes']:
  E=Encoding(pk,fixed_key=hit['key'],fixed_text=split(hit['raw_plaintext'],pk['params']['lengths']));C=compiler('kissat404')(E.model);C.sync();sat=C.solver.solve();assert sat;C.solver.delete();rows.append(dict(tag=r['tag'],class_id=hit['class_id'],SAT=sat));save('CNF_ADMISSION.json',dict(label='CNF_ADMITS',rows=rows))
clock('admission_checkpoint')
