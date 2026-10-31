print('776_PREP_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common776 import *
clock('stage2_prepare_start')
child(['node','--single-threaded','--v8-pool-size=1',str(P/'keys776.cjs'),'books','-',str(G/'books.json')],'books')
for j,m in enumerate(PRIMARY+REPORT):
 clock('control_keys_before',machine=m);job=G/(m+'_control_jobs.json');save(job.name,dict(n=40,base=776010000+j*100000,machine=m),G)
 child(['node','--single-threaded','--v8-pool-size=1',str(P/'keys776.cjs'),'keys',str(job),str(G/(m+'_control_keys.jsonl'))],'control_keys_'+m)
save('PREP_CHECKPOINT.json',dict(clock=clock('stage2_prepare_checkpoint'),status='DONE'))
