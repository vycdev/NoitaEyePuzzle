from analysis710 import *

def generate(stage,base,arms,n,null_n=0,reference=False):
 clock(stage+'_before');g=G/stage;g.mkdir(exist_ok=False);jobs=[]
 for i,t in enumerate(balanced(base,n)):
  for a in ['K0',*arms]:jobs.append(dict(id=a,trial=t,stage=stage,null=i<null_n))
  if reference:jobs.append(dict(id='R_6_1',trial=t,stage=stage,null=False))
 save('jobs.json',jobs,g);t0=time.monotonic();node('worker710.cjs',g/'jobs.json',g/'packets.jsonl',START.timestamp()+CAP-RESERVE-900,timeout=clock(stage+'_worker'))
 generation=time.monotonic()-t0;t0=time.monotonic();rs=[]
 with (g/'rows.jsonl').open('w') as f:
  for p in rows(g/'packets.jsonl'):
   r=score(p);rs.append(r);f.write(json.dumps(r,sort_keys=True,allow_nan=False)+'\n')
   if len(rs)%256==0:clock(stage+'_scored_'+str(len(rs)))
 scoring=time.monotonic()-t0
 save(stage.upper()+'_CHECKPOINT.json',dict(status='COMPLETE',n=n,arms=arms,null_n=null_n,reference=reference,packets=len(rs),generation_seconds=generation,scoring_seconds=scoring,component_times=load(g/'packets.jsonl.TIMING.json'),pins=[pin(g/x) for x in ('jobs.json','packets.jsonl','rows.jsonl')]))
 clock(stage+'_checkpoint');return rs

def pilot():
 clock('stage4_before');checkseal('PRE_PILOT_SEAL.json');assert load(D/'CONTROLS.json')['status']=='PASS'
 # Add only the completed orchestration code to a last pre-group seal.
 seal('PILOT_FREEZE.json');rs=generate('pilot',710100000,ARMS,256,64,True)
 kills=pilot_kills(rs);live=[a for a in ARMS if not kills[a]['kill']]
 order=sorted(live,key=lambda a:(-sum(r['group_corner'] for r in rs if r['id']==a),-sum(r['joint'] for r in rs if r['id']==a),ARMS.index(a)));chosen=order[:2]
 instrument=sum(r['group_corner'] for r in rs if r['id']=='R_6_1')>sum(r['group_corner'] for r in rs if r['id']=='K0')
 sel=dict(status='SELECTED' if chosen else 'KILLED',kills=kills,chosen=chosen,instrument_gate=instrument,instrument_counts={a:sum(r['group_corner'] for r in rs if r['id']==a) for a in ('K0','R_6_1')},n=256,null_n=64,ranking=order,pilot_excluded_from_main=True)
 save('SELECTION.json',sel);write_tables(rs,ARMS,prefix='PILOT_',status='KILLED' if not chosen else None,kills=kills,instrument=instrument)
 if not chosen:
  save('POWER_STATUS.json',dict(status='NOT_NEEDED_ALL_ARMS_KILLED',n=0,rule='Owner: fully killed menu needs no power run. No population zero or rate estimate is substituted.'))
  save('MAIN_STATUS.json',dict(status='NOT_RUN_KILLED',n=0,null_n=0,reason='All arms met frozen pilot kills; owner directs stop before power/main.'))
  v=finalizer(rs,ARMS,'KILLED',kills,instrument);save('VERDICT.json',v);(D/'VERDICT.md').write_text(markdown(v));seal('RESEARCH_SEAL.json')
 clock('stage4_checkpoint');print(json.dumps(sel,indent=2))
if __name__=='__main__':pilot()
