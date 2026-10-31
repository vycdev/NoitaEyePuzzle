print('774_LADDER_ENTRY',flush=True)
import faulthandler;faulthandler.enable()
import sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parent))
from schedule774 import *
from consumers774 import *
clock('stage3_before');stage_start=time.time();state=ledger_load(D/'CONTROL_LEDGER.json');cohort=read('COHORT.json');fresh=sorted([r for r in cohort if r['fresh']],key=lambda r:(CELLS.index(r['cell']),r['tag']));refs=[749200001,*range(753500000,753500006)];deadline=read('START.json')['epoch']+12000
assert len(fresh)==32
jobs={'cnf':[],'sampler':[]};rows=[];census=[];active={}
for i,r in enumerate(fresh):
 for method,lane in [('kissat404','cnf'),('sampler','sampler')]:
  j=dict(tag=r['tag'],cell=r['cell'],method=method,fresh=True,cap_cpu=240,seed=774200000+i,kind='first')
  if state['instruments'][method]:jobs[lane].append(j)
  else:rows.append({**j,'status':'NOT_RUN','first_class_cpu':None,'blocker':'INSTRUMENT_WEAK for this method'})
if state['instruments']['sampler']:
 for i,tag in enumerate(refs):jobs['sampler'].append(dict(tag=tag,cell='REFERENCE',method='sampler',fresh=False,cap_cpu=240,seed=774210000+i,kind='first'))
 for i,r in enumerate(fresh):jobs['sampler'].append(dict(tag=r['tag'],cell=r['cell'],method='sampler',fresh=True,cap_cpu=None,seed=774220000+i,kind='census'))
if state['instruments']['kissat404']:
 for r in fresh:
  if r['cell']=='OPEN_A4':jobs['cnf'].append(dict(tag=r['tag'],cell=r['cell'],method='cadical195',fresh=True,cap_cpu=240,seed=None,kind='first'))
forecast=dict(primary_max_cpu=32*240*2,reference_max_cpu=7*240,cadical_optional_max_cpu=8*240,census_draws=320000,census_estimate_cpu=320000/420,doubled_cpu_by_component=dict(primary=32*240*4,references=7*240*2,cadical=8*240*2,census=2*320000/420),parallel_lanes=2,conservative_doubled_primary_wall=32*240*2,available_until_validation=deadline-time.time(),worst_case_doubled_fit=(32*240*2)<deadline-time.time(),policy='Mandatory frozen first-class jobs proceed; only global reserve cuts unstarted end jobs. Unused stage minutes transferred to Stage3.',powers=read('PILOT_STATUS.json')['powers'])
save('STAGE3_FORECAST.json',forecast);print('774_CONTROLLER_READY',flush=True)
while any(jobs.values()) or active:
 for lane in ['cnf','sampler']:
  if lane in active or not jobs[lane]:continue
  j=jobs[lane].pop(0);stem=f"{j['kind']}_{j['method']}_{j['tag']}";j['stem']=stem
  needed=245 if j['kind']=='first' else 180
  if time.time()+needed>deadline:
   r={**j,'status':'NOT_RUN','first_class_cpu':None,'blocker':'Global validation/delivery reserve; full frozen cap cannot fit'}
   (rows if j['kind']=='first' else census).append(r);save('LADDER_UNGRADED.json',rows);save('CENSUS_UNGRADED.json',census);continue
  if lane=='cnf':job=launch('cnf774.py',[j['tag'],j['method'],240,stem],stem,min(1200,deadline-time.time()))
  else:job=launch('worker774.py',[j['tag'],j['kind'],10000 if j['kind']=='census' else 240,j['seed'],stem],stem,min(1200,deadline-time.time()))
  active[lane]=(j,job)
 if not active:continue
 for lane,(j,job) in list(active.items()):
  if job[0].poll() is None:continue
  out,watch,exitcode=collect(job);del active[lane]
  if watch.get('stalled') or exitcode==3:status='NOT_RUN'
  elif out is None:status='FAULT'
  elif out.get('classes') and j['kind']=='first':status='REACHED'
  elif j['kind']=='census' and out['evaluations']==10000:status='COMPLETE'
  else:status='CAP'
  hits=out.get('classes',[]) if out else [];r={**j,'status':status,'first_class_cpu':hits[0]['found_cpu'] if hits and j['kind']=='first' else None,'cpu':watch.get('cpu'),'own_cpu':out.get('cpu') if out else None,'evaluations':out.get('evaluations') if out else None,'raw_draws':out.get('raw_draws') if out else None,'crossing_rejections':out.get('crossing_rejections') if out else None,'full_depth':out.get('full_depth') if out else None,'source_positive':out.get('source_positive') if out else None,'unique_classes':out.get('unique_classes') if out else None,'conflicts':out.get('stats',{}).get('conflicts') if out else None,'output':f'generated/solver/{j["stem"]}.output.json' if (D/f'generated/solver/{j["stem"]}.output.json').exists() else f'generated/solver/{j["stem"]}.progress.json','output_sha':sha(D/f'generated/solver/{j["stem"]}.output.json') if (D/f'generated/solver/{j["stem"]}.output.json').exists() else sha(D/f'generated/solver/{j["stem"]}.progress.json') if out else None,'watch':watch,'exit':exitcode}
  (rows if j['kind']=='first' else census).append(r);save('LADDER_UNGRADED.json',rows);save('CENSUS_UNGRADED.json',census)
  print('774_DONE',j['kind'],j['method'],j['cell'],j['tag'],status,r['first_class_cpu'],r['unique_classes'],flush=True)
 if active:
  # Kernel sleep, not busy-wait; only this scheduler's children are polled.
  time.sleep(.5)
save('STAGE3_STATUS.json',dict(seconds=time.time()-stage_start,checkpoint=clock('stage3_checkpoint'),first_rows=len(rows),census_rows=len(census),all_outputs_sealed=True))
