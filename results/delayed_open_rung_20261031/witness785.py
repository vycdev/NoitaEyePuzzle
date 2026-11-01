print('785_WITNESS_CONTROL_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from cnf_model785 import *
clock('stage3_witness_before');rows=[]
for r in read('COHORT.json'):
 if r['role']!='pilot':continue
 pk=packet(r['tag']);ans=read(f"generated/evaluator/{r['tag']}.json");E=Encoding(pk,fixed_key=ans['key'],fixed_text=ans['plaintext']);C=compiler('kissat404')(E.model);C.sync();assert C.solver.solve();model=set(x for x in C.solver.get_model() if x>0);v=lambda x:C.value(model,x);key=E.witness(v);text=split([v(x) for x in E.flat],pk['params']['lengths']);assert legal(key,pk['params']) and encode(key,text)==pk['ciphertext'] and positions(key,text)==pk['ciphertext'];rows.append(dict(tag=r['tag'],cell=r['cell'],plant_SAT=True,variables=C.next,clauses=C.clauses,cpu=time.process_time()));C.solver.delete();save('PLANTED_WITNESS_SAT.json',rows);print('785_WITNESS_PASS',r['tag'],time.process_time(),flush=True)
clock('stage3_witness_checkpoint')
