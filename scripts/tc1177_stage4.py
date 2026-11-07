"""Frozen exact legality horizons, plus one decoder call only with an R gate."""
from tc1177_common import *
from tc1177_run import call
from tc1177_menu import parent,review
from tc1177_pilot import conditioned
from tc1177_checkpoint import checkpoint

def main():
 clock('stage4_before');assert read(R/'PILOT1177.json')['status']=='PASS'
 gate=read(R/'OWNER_GATE27_1177.json');Rgate=gate['status']=='PASS'and gate.get('rung')=='R'
 freeze=dict(utc=dt.datetime.now(dt.timezone.utc).isoformat(),R_gate=Rgate,decoder_call='One600second ciphertext-only decode iff gatedatR; no crib or naming',legality='Same exact Stage2engine; full nine-body legality and binary first-death localization,120second complete query budget, no supplied letters.',seed_sets=dict(iid=list(range(1177601000,1177601008)),opening=list(range(1177601100,1177601108)),parent=list(range(1177301000,1177301008))),order='8iid,8opening,8freshparent,eyes; matched98group separately2iid2opening2parentthenEye',label='SURVIVAL_EXCESS iff all25exact first-death cells are known and Eye first-death exceeds every control by>=20cells; otherwise NO_EXCESS with unresolved comparison disclosed',packet=pin(G/'inputs/eye_once.json'),engine=pin(G/'engine.dylib'),code=[pin(ROOT/p)for p in ['scripts/tc1177_engine.cpp','scripts/tc1177_decoder.py','scripts/tc1177_pilot.py','scripts/tc1177_stage4.py']],optional98=dict(caps=300,internal_seconds=290,raised_control_cap=450,all7scheduled=True),original_source_reads=0)
 write(R/'FREEZE1177.json',freeze);checkpoint('exact Eye legality protocol freeze before cached packet access')
 ct=read(G/'inputs/eye_once.json')['ciphertext'];rows=[];sat_reviews=[]
 if Rgate:
  z=call(dict(ct=ct,seconds=590),'eye_R_decode',600,engine='decoder');write(R/'EYE_DECODE1177.json',dict(status=z['status'],output=pin(G/'outputs/eye_R_decode.json'),calls=1,rung='R'))
  if z['status']=='SAT':sat_reviews.append(review(z,'eye_R_decode'));print('SAT_REVIEW',canon(sat_reviews[-1]),flush=True)
 else:write(R/'EYE_DECODE1177.json',dict(status='NOT_GATED_AT_R',calls=0))
 jobs=[]
 for i in range(8):
  seed=1177601000+i;r=random.Random(seed);jobs.append((f'iid{i}',seed,[[r.randrange(83)for _ in range(n)]for n in L]))
 for i in range(8):jobs.append((f'opening{i}',1177601100+i,conditioned(1177601100+i)))
 nulls=[]
 for i in range(8):
  if(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<600:break
  z=parent(ct,1177301000+i);nulls.append(z['ciphertext']);jobs.append((f'parent{i}',1177301000+i,z['ciphertext']))
 jobs.append(('eyes',None,ct))
 for tag,seed,target in jobs:
  if(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<720:rows.append(dict(kind=tag,status='UNRUN_TIME_LIMIT'));continue
  z=call(dict(ct=target,seconds=118),f'legality_{tag}',120,engine='pilot_worker');row=dict(kind=tag,seed=seed,status=z['status'],first_death=z.get('first_death'),interval=z.get('first_death_interval'),trace=z.get('trace'),output=pin(G/f'outputs/legality_{tag}.json'));rows.append(row);write(R/'EYE_LEGALITY1177.json',dict(rows=rows,status='RUNNING'))
  if tag=='eyes'and z['status']=='SAT':sat_reviews.append(review(z,'legality_eyes'));print('SAT_REVIEW',canon(sat_reviews[-1]),flush=True)
 # Include the full seven-call98-cell group left UNRUN in1172.
 group=[];selected=[jobs[0],jobs[1],jobs[8],jobs[9]]+[(f'parent{i}',1177301000+i,nulls[i])for i in range(min(2,len(nulls)))]+[('eyes',None,ct)]
 for tag,seed,target in selected:
  if(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()<920:group.append(dict(kind=tag,status='UNRUN_TIME_LIMIT',reason='Full300second cap and closeout reserve do not fit'));continue
  name='group98_'+tag;z=call(dict(ct=[target[0][:98]],seconds=290),name,300,engine='decoder');primary=z['status'];raised=None
  if tag!='eyes'and z['status']=='CAPPED'and(DEADLINE-dt.datetime.now(dt.timezone.utc)).total_seconds()>1070:
   z=call(dict(ct=[target[0][:98]],seconds=440),name+'_raised',450,engine='decoder');raised=z['status']
  group.append(dict(kind=tag,seed=seed,primary_status=primary,status=z['status'],raised_status=raised,output=pin(G/f'outputs/{name+("_raised"if raised else"")}.json')))
  if tag=='eyes'and z['status']=='SAT':sat_reviews.append(review(z,name));print('SAT_REVIEW',canon(sat_reviews[-1]),flush=True)
 write(R/'UNGATED98_1177.json',dict(rows=group,requested_group=7,completed=sum(r.get('status')!='UNRUN_TIME_LIMIT'for r in group),inherited1172_group=True))
 eye=next((r for r in rows if r['kind']=='eyes'),{});controls=[r for r in rows if r['kind']!='eyes'];exact=len(controls)==24 and all(isinstance(r.get('first_death'),int)for r in rows);excess=exact and eye['first_death']>=max(r['first_death']for r in controls)+20;rank=1+sum(r.get('first_death',1028)<eye.get('first_death',0)for r in controls)if exact else None
 write(R/'EYE_LEGALITY1177.json',dict(status='SURVIVAL_EXCESS'if excess else'NO_EXCESS',exact_comparison=exact,eyes_rank_ascending_death=rank,total=25,rows=rows,limitation=None if exact else'Unknown/capped or unrun horizons prevent exact first-death ranking; NO_EXCESS means no established excess.'))
 write(R/'SAT_REVIEWS1177.json',dict(rows=sat_reviews));clock('stage4_complete',label='SURVIVAL_EXCESS'if excess else'NO_EXCESS');checkpoint('Eye exact legality horizons and98cell group')
if __name__=='__main__':main()
