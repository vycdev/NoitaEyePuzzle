print('FULL_LABELS761',flush=True)
import faulthandler;faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from tables761 import *
clock('full_labels_before')
# Whole measurement rows enter the actual fitter, heldout density, placement,
# finalizer, renderer and validation adapter. All fixture rows use the same arm order.
def fixture(weak=False,low=False):
 rows=[]
 for t in range(160):
  h='full-label-fixture'+str(t)
  for a in ARMS+['FRAME_PRODUCT_c32']:
   v=[8,6,2,2,4]if a in('K0','K0_LOW','IRREG_R6_3')else[1,3,6,8,4]
   if weak or t%5==0:v=[4,4,5,5,4]
   if t%3==0:v[3]+=1
   if low:v=[max(0,x//3)for x in v]
   if a=='FRAME_PRODUCT_c32':v=[12,12,12,12,10]
   if a=='K0_BRANCH':v=[0,1,1,3,4]
   x=sum(v[:4]);r=dict(trial=761006000+t,arm=a,V=v,Z=v[4],X=x,tie_X=1,unequal_X=x-1,raw_V=v,raw_X=x,raw_Z=v[4],tie_V=[0,0,0,1,0],language='en'if t%2==0 else'fi',source_hash=h,fold=int(objsha(['split761',h]),16)%2,E=6.2,E_Z=11,collision=.012);rows.append(r)
 return [r for r in rows if r['arm']!='FRAME_PRODUCT_c32'],[r for r in rows if r['arm']=='FRAME_PRODUCT_c32']
base=G/'full_label_controls';base.mkdir(exist_ok=True);proof=[]
for wanted in LABELS:
 rs,fr=fixture(weak=wanted=='STATISTIC_WEAK',low=wanted=='CROSS_ABOVE_ALL');save('rows.json',rs,base);save('frame.json',fr,base);rs=load(base/'rows.json');fr=load(base/'frame.json');summary,ins,models,power=stage3_tables(rs,fr)
 vector=[8,6,2,2,4]if wanted=='CROSS_K0'else[1,3,6,8,4]if wanted=='CROSS_CONTEXT'else[4,4,5,5,4]
 eye=dict(X=sum(vector[:4]),Z=vector[4],cross=vector);pp=eye_placement(rs,models,eye)
 s=load(P/'CONTROL_LEDGER.json');s.update(controls_pass=wanted!='FAILED_CONTROL',complete=wanted!='INCOMPLETE',instrument_pass=ins['pass']and wanted!='INSTRUMENT_WEAK',power_pass=power['pass_']);save('CONTROL_LEDGER.json',s,base);seal_ledger(base=base);save('placement.json',pp,base)
 z=finalizer(rs,load(base/'placement.json'),base);assert z['label']==wanted,(wanted,z['label'],pp['log2_LR'],power)
 assert render(z).startswith(wanted+'\n');proof.append(dict(expected=wanted,actual=z['label'],instrument=ins,power=power,LR_bits=pp['log2_LR'],above_all=pp['above_all'],measurement_rows_sha256=sha(base/'rows.json')))
save('FULL_LABEL_PIPELINE_REHEARSAL.json',dict(status='PASS',row_order=ARMS,whole_pipeline=True,labels=proof,all_labels_reachable=True))
x=load(P/'CONTROL_CHECKLIST.json')
for n in('production_finalizer','label_branches','renderer','validation_adapter','LDA_training_fit','heldout_density_reducer','instrument_gate','power_gate'):x['items'][n]['receipt']='FULL_LABEL_PIPELINE_REHEARSAL.json'
save('CONTROL_CHECKLIST.json',x);s=load(P/'CONTROL_LEDGER.json');s['items']=x['items'];save('CONTROL_LEDGER.json',s);seal_ledger()
ready=load(P/'CONTROL_READY_SEAL.json');ready.update(full_label_rehearsal_sha256=sha(P/'FULL_LABEL_PIPELINE_REHEARSAL.json'),checklist_sha256=sha(P/'CONTROL_CHECKLIST.json'));save('CONTROL_READY_SEAL.json',ready);clock('full_labels_checkpoint')
