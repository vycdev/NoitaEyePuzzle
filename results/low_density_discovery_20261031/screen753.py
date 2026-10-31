print('CONTROLLER_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(45,repeat=True)
import signal
faulthandler.cancel_dump_traceback_later()
faulthandler.register(signal.SIGALRM,all_threads=True)
signal.setitimer(signal.ITIMER_REAL,45,45)
from run753 import *
from consumers753 import *
def rows_with_metadata(r,cell):
 p=read(f'generated/solver/packet{r["tag"]}.input.json');pp=p['params'];return dict(**r,cell=cell,N=pp['n'],A=pp['a'],m=pp['m'],lengths=pp['lengths'],L=sum(pp['lengths']))
def main():
 from completebench753 import completion
 completion()
 start=clock('stage4_before');set_stage_deadline(1800);methods=read('METHODS.json');built=[m for m in methods if m['bench']=='PASS']
 if not any(m['family']=='M1' for m in built):
  reference=dict(name='baseline',family='M1',bench='REFERENCE',reason='Pinned Glucose4.1 baseline defines all30 complete BENCH catalogues; two deterministic D1 replays pass. Fallback reference only, not a new-method bench pass.');methods.append(reference);built.append(reference);save('BASELINE_REFERENCE.json',reference);save('METHODS.json',methods)
 base=read('STAGE1_ROWS.json');chosen=[r for r in base if r['cell']=='N9A4' and r.get('complete')]
 fallback=False
 if not chosen:chosen=[r for r in base if r['cell']=='N9A3' and r.get('complete')];fallback=True
 if len(chosen)<2:
  other=[r for r in base if r['cell']==('N9A3' if fallback else 'N9A4') and r['tag'] not in [q['tag'] for q in chosen]];chosen+=other[:2-len(chosen)]
 chosen=chosen[:2];save('SCREEN_N9_SELECTION.json',dict(rows=chosen,fallback_A3=fallback,complete_baselines=sum(r.get('complete',False) for r in chosen),rule='First two complete N9/A4 in frozen order; if none complete, N9/A3. Fill unavailable completion slots with first frozen input rows, retaining their censoring.'))
 rows=[]
 for m in built:
  clock(m['name']+'_screen_before')
  for tag,cell,cap in [(749200000,'EYE',180),(749200001,'EYE',180)]+[(r['tag'],'N9',60) for r in chosen]:
   remaining=1800-(clock('screen_case_check')['awake_seconds']-start['awake_seconds'])
   if remaining<cap+3:r=dict(tag=tag,stem=f'screen_{m["name"]}_{tag}',method=m['name'],status='NOT_RUN',first_class=None,classes=None,complete=False,blocker='Stage4 time limit')
   else:
    try:r=run(tag,f'screen_{m["name"]}_{tag}',cap,'catalogue',m['name'])
    except Exception as e:
     # A production correctness failure is never repaired away.
     state=read('CONTROL_STATE.json');state['status']='FAILED_CONTROL';state['failure']=str(e);save('CONTROL_STATE.json',state);r=dict(tag=tag,method=m['name'],status='NOT_RUN',first_class=None,classes=None,complete=False,blocker='FAILED_CONTROL: '+str(e))
   rows.append(rows_with_metadata(r,cell));save('SCREEN_UNGRADED.json',rows)
  clock(m['name']+'_screen_checkpoint')
 barrier=dict(sealed=True,ended_tags=[r['tag'] for r in rows]);save('SCREEN_OUTPUT_SEAL.json',dict(**barrier,outputs=[dict(output=r.get('output'),sha256=r.get('output_sha256')) for r in rows]))
 for r in rows:
  if r.get('output'):grade(r,barrier)
 save('SCREEN_ROWS.json',rows);rank=[];pairs=[]
 for m in built:
  mr=[r for r in rows if r['method']==m['name']];gains=[]
  for b in chosen:
   q=next((r for r in mr if r['tag']==b['tag']),None)
   if q and q.get('output'):
    ratio_row=ratio(b,q);pairs.append(dict(method=m['name'],tag=b['tag'],conflicts=ratio_row,cpu=cpu_ratio(b,q)))
    if b.get('complete') and b.get('first_conflicts') is not None and q.get('first_conflicts') is not None and q['first_conflicts']>0:gains.append(b['first_conflicts']/q['first_conflicts'])
  gain=med(gains);m['gain_complete_n9']=gain;m['paired_complete_n9']=len(gains)
  legal=sum(r.get('classes') or 0 for r in mr if r['cell']=='EYE');rank.append((legal,gain if gain is not None else -1,-METHOD_ORDER.index(m['family']),-next(i for i,x in enumerate(methods) if x['name']==m['name']),m['name']))
 if rank:
  top=[x for x in rank if x[0]==max(y[0] for y in rank)]
  selected=max(top,key=lambda x:(x[1],x[2],x[3]))[-1] if all(x[1]>=0 for x in top) else max(top,key=lambda x:(x[2],x[3]))[-1]
 else:selected=None
 if rank and max(x[0] for x in rank)==0 and not any((x[1] or 0)>1 for x in rank):
  candidates=[r for r in rank if next(x for x in built if x['name']==r[-1])['family']=='M1'];selected=(max(candidates,key=lambda x:(x[1],x[2],x[3]))[-1] if all(x[1]>=0 for x in candidates) else max(candidates,key=lambda x:(x[2],x[3]))[-1]) if candidates else selected
 save('SCREEN_PAIRS.json',pairs);save('METHODS.json',methods);save('METHOD_SELECTION.json',dict(selected=selected,ranking=rank,rule='Most legal EYE classes, then paired complete N9 median conflict gain, then frozen build/backend order; unmeasured conflict comparisons tie by frozen order; no reach/gain falls back to best admitted M1.',checkpoint=clock('stage4_checkpoint')))
 state=read('CONTROL_STATE.json');state['methods']=methods
 if read('ORACLE_STATUS.json')['status']=='FAILED_CONTROL':state['status']='FAILED_CONTROL'
 save('CONTROL_STATE.json',state)

def cpu_ratio(b,q):
 x=b.get('first_class_cpu');y=q.get('first_class_cpu')
 if x is not None and y is not None:return dict(kind='exact',lo=x/y,hi=x/y)
 if x is None and y is not None:return dict(kind='lower',lo=b.get('cpu',0)/y,hi=None)
 if x is not None and y is None:return dict(kind='upper',lo=0,hi=x/max(.000001,q.get('cpu',0)))
 return dict(kind='unlocated',lo=0,hi=None)
if __name__=='__main__':main()
