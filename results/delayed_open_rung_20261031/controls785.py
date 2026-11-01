print('785_CONSUMER_CONTROLS_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys,copy
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from consumers785 import *
clock('controls_before')
def state(n=8):return dict(n=n,controls_pass=True,repairs=dict(logic=0,no_value=0,formatting=0),families={f:dict(built=True,open=True,instruments=dict(kissat404=True,sampler=False)) for f in ['R','I']})
def rows(counts,n=8):
 rr=[]
 for ci,cell in enumerate(ORDER):
  for m in METHODS:
   for z in range(n if cell in PRIMARY else 4):
    hit=z<counts.get(cell,0) and m=='kissat404';rr.append(dict(tag=785900000+ci*100+z,cell=cell,method=m,fresh=True,status='FOUND' if hit else 'CAP' if m=='kissat404' else 'DROPPED_INSTRUMENT',first_class_cpu=1+z if hit else None,cap_cpu=240,wall=1000+z,shape='OPEN',shape_origin='ciphertext',physical_verified=hit,grade={'plant_equivalent':False} if hit else None,d=CELLS[cell][2],cpu_kind='process'))
 return ordered(rr)
fixtures=[]
for family in ['R','I']:
 for label in LABELS[family]:
  for n in [8,6]:
   s=state(n);hi=6 if n==8 else 5;counts={'R3':hi,'R4':0,'I4':0};rs=rows(counts,n)
   if label=='FAILED_CONTROL':s['controls_pass']=False
   elif label=='INCOMPLETE':rs=[r for r in rs if not(r['cell']==('R4' if family=='R' else 'I4') and r['method']=='kissat404' and r['tag']%100==n-1)]
   elif label=='NOT_BUILT':s['families'][family]['built']=False
   elif label=='NO_OPEN':s['families'][family]['open']=False
   elif label=='NO_INSTRUMENT':s['families'][family]['instruments']['kissat404']=False
   elif label in ['R_OPENS','I_OPENS']:counts['R4' if family=='R' else 'I4']=hi;rs=rows(counts,n)
   elif label=='R_HARDER':counts['R3']=0;rs=rows(counts,n)
   elif label.endswith('MIDDLE'):counts['R4' if family=='R' else 'I4']=2;rs=rows(counts,n)
   name=f'generated/controls/{family}_{label}_{n}.state.json';seal(s,name);rowname=name.replace('.state','.rows');save(rowname,rs);loaded=read(rowname);res=finalize(D/name,loaded);validate(res,D/name,loaded);assert res['labels'][family]==label;md=render(res);fixtures.append(dict(family=family,label=label,n=n,row_order=objsha([(r['cell'],r['method'],r['tag']) for r in loaded]),result_sha=objsha(res),renderer_sha=hashlib.sha256(md.encode()).hexdigest(),pass_=True))
save('LABEL_REHEARSAL.json',fixtures)
s=state();name='generated/controls/fault.state.json';seal(s,name);base=rows({'R3':6,'R4':1,'I4':6,'R4D0':4});faults=[]
for fault in ['shape_truth','cap_solve','wall_CPU','rival_failure','plant_to_search','pool_R_I','report_label','pool_774','d0_as_d3','zero_rate','first_recovery','threshold_reverse']:
 rr=copy.deepcopy(base);ff=fault
 if fault=='shape_truth':rr[0]['shape_origin']='truth';ff=None
 if fault=='plant_to_search':rr[0]['plant_to_search']=True;ff=None
 if fault=='d0_as_d3':next(r for r in rr if r['cell']=='R4D0')['d']=3;ff=None
 if fault=='threshold_reverse':rr=rows({'R3':6,'R4':5,'I4':6})
 save('generated/controls/fault_rows.json',rr);rr=read('generated/controls/fault_rows.json')
 rejected=False
 try:res=finalize(D/name,rr,fault=ff);validate(res,D/name,rr)
 except AssertionError:rejected=True
 assert rejected,fault;faults.append(dict(fault=fault,real_wrong_consumer=True,rejected=True))
# Explicit instrument/repair gates, sealed ledger authentication, and join.
for bad in ['logic','no_value','formatting']:
 s=state();s['repairs'][bad]={'logic':3,'no_value':5,'formatting':4}[bad];seal(s,name);assert finalize(D/name,base)['labels']=={'R':'FAILED_CONTROL','I':'FAILED_CONTROL'}
s=state();seal(s,name);dup=base+[base[0]]
try:validate(finalize(D/name,dup),D/name,dup);raise RuntimeError('duplicate accepted')
except AssertionError:pass
save('FAULTY_CONSUMERS.json',faults);save('POWER.json',power())
repairs=[dict(phase='pre_cohort',kind='no_value',counted=False,reason='IRREG full-size adapter enumerated independent banks; interrupted owned launch and replaced with exact pinned stars-and-bars direct draw; no study searched and no values produced'),dict(phase='pre_cohort',kind='no_value',counted=False,reason='Static review corrected Var-to-int blank test in the unexecuted CNF model before controls; no emitted CNF or measured value existed')]
save('REPAIRS.json',repairs)
check=read('CONTROL_CHECKLIST.json')
for row in check:
 if row['kind']=='VERDICT':row.update(status='DONE',receipt='FAULTY_CONSUMERS.json' if row['name'] not in ['finalizer','renderer','validator','integrated_serialized_rehearsal'] else 'LABEL_REHEARSAL.json')
save('CONTROL_CHECKLIST.json',check)
s=state();s['families']={f:dict(built=True,open=True,instruments=dict(kissat404=False,sampler=False)) for f in ['R','I']};s['pre_search_controls_done']=True;s['first_study_started']=False;seal(s)
save('PRE_SEARCH_CONTROLS.json',dict(checklist_sha=sha(D/'CONTROL_CHECKLIST.json'),label_rehearsal_sha=sha(D/'LABEL_REHEARSAL.json'),faults_sha=sha(D/'FAULTY_CONSUMERS.json'),receipt=clock('controls_checkpoint')))
