print('CONTROLLER_ENTRY_753',flush=True)
import faulthandler
faulthandler.enable();faulthandler.dump_traceback_later(45,repeat=True)
import signal
faulthandler.cancel_dump_traceback_later();faulthandler.register(signal.SIGALRM,all_threads=True);signal.setitimer(signal.ITIMER_REAL,45,45)
import hashlib,json
from run753 import *
from consumers753 import *

def prepare():
 assert (ROOT/'STAGE5.json').exists()
 old=read('TABLES.json')
 if not (ROOT/'generated/TABLES_pre_descriptor.json').exists():save('generated/TABLES_pre_descriptor.json',old)
 stage1=read('STAGE1_ROWS.json');fresh=read('FRESH_ROWS.json');state=read('CONTROL_STATE.json')
 # A completed planted catalogue must contain the independently legal plant.
 bad=[]
 for name in ['STAGE1_ROWS.json','SCREEN_ROWS.json','FRESH_ROWS.json']:
  for r in read(name):
   if r.get('complete') and not r.get('plant_in_catalogue',False):bad.append(r['tag'])
 if bad:
  state['status']='FAILED_CONTROL';state['failure']='Complete production catalogue excludes legal plants: '+str(bad);save('CONTROL_STATE.json',state)
 label=finalize(ROOT/'FRESH_ROWS.json',ROOT/'CONTROL_STATE.json');save('FINAL_LABEL.json',label)
 new=dict(stage1=table(stage1),unicity=unicity(stage1),method=label)
 assert [{k:v for k,v in r.items() if k!='partial'} for r in new['stage1']]==[{k:v for k,v in r.items() if k!='partial'} for r in old['stage1']]
 save('TABLES.json',new);save('STAGE1_TABLE.json',table(stage1));(ROOT/'TABLES.md').write_text(render(stage1,fresh,state))
 # Rebuild both resource-pair tables. Both-censored first endpoints are
 #unlocated; different cap durations are never an exact speed ratio.
 source=ROOT.parents[1]/'results/first_class_ladder_20261030';historical=json.loads((source/'EYE_ROWS.json').read_text());n9=read('SCREEN_N9_SELECTION.json')['rows'];pairs=[]
 def cpuratio(b,q):
  x=b.get('first_class_cpu');y=q.get('first_class_cpu')
  if x is not None and y is not None:return dict(kind='exact',lo=x/y,hi=x/y)
  if x is None and y is not None:return dict(kind='lower',lo=b['cpu']/y,hi=None)
  if x is not None and y is None:return dict(kind='upper',lo=0,hi=x/max(.000001,q['cpu']))
  return dict(kind='unlocated',lo=0,hi=None)
 for q in read('SCREEN_ROWS.json'):
  if not q.get('output'):continue
  if q['cell']=='EYE':
   b=next(r for r in historical if r['tag']==q['tag']);out=json.loads((source/b['output']).read_text());b={**b,'first_conflicts':out['classes'][0].get('found_conflicts') if out['classes'] else None,'conflicts':out.get('stats',{}).get('conflicts')}
  else:b=next(r for r in n9 if r['tag']==q['tag'])
  pairs.append(dict(method=q['method'],cell=q['cell'],tag=q['tag'],conflicts=ratio(b,q),cpu=cpuratio(b,q),baseline_complete=b['complete'],test_complete=q['complete']))
 save('generated/SCREEN_PAIRS_original.json',read('SCREEN_PAIRS.json'));save('SCREEN_PAIRS.json',pairs)
 save('DESCRIPTIVE_CLOSEOUT.json',dict(status='LATE_DESCRIPTIVE',table_extension='N9/A5 explicitly records one interrupted partial attempt; all20 sealed Stage1 measurements unchanged',paired_ratios='Derived from serialized first endpoints with censoring; both-censored endpoints unlocated',reference='Pinned baseline defines BENCH; REFERENCE gives no new-method PASS',timer=read('DIAGNOSTIC_TIMER.json')))

def profile():
 now=clock('N13_profile_before')
 if now['remaining_seconds']<900:save('N13_PROFILE.json',dict(status='NOT_RUN',blocker='Global delivery time limit'));return
 set_stage_deadline(min(300,now['remaining_seconds']-600))
 r=run(749300000,'N13_hoist_profile',90,'build','M3_hoist',child_script='buildprofilechild753.py');out=read(r['output']);name=r['output'].replace('.output.json','.events.jsonl');events=[json.loads(s) for s in (ROOT/name).read_text().splitlines()] if (ROOT/name).exists() else []
 save('N13_PROFILE.json',dict(run=r,cnf_recorded_layer=out.get('layers',{}).get('cnf_translation'),clauses_at_last_snapshot=out.get('clauses'),sat_variables_at_last_snapshot=out.get('sat_variables'),events=events,solver_calls=out.get('calls',0),interpretation='Same90s build-only cap. Long-clause ENTER/EXIT and periodic counters measure CNF translation; no solve or key fit. Profiling overhead is included.'))

def extra_replay():
 count=0
 for path in (ROOT/'generated/solver').glob('*.output.json'):
  out=json.loads(path.read_text())
  if not out.get('classes'):continue
  packet=read(f'generated/solver/packet{out["tag"]}.input.json')
  for v in out['classes']:
   text=split(v['plaintext'],packet['params']['lengths']);assert legal_key(v['key'],packet['params']) and physical(v['key'],text)==packet['ciphertext'];count+=1
 save('ALL_OUTPUT_REPLAY.json',dict(status='PASS',class_occurrences=count,scope='Every retained own solver output, including interrupted validation outputs'))

if __name__=='__main__':
 prepare();profile();extra_replay()
 import validate753
 validate753.main()
 print('CLOSEOUT_VALIDATION_DONE',flush=True)
