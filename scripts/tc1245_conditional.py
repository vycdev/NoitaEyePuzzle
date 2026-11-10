"""Complete conditional ladder/R gate/actual route, guarded before raw fitting."""
from tc1245_campaign import *
from tc1245_report import update
def fits(cases,partial=False):
 clock('conditional_admission');need=630 if partial else math.ceil(cases/2)*600+60;left=(DEADLINE-dt.timedelta(minutes=25)-dt.datetime.now(dt.timezone.utc)).total_seconds();return left>=need,dict(required_seconds=need,full_panel_maximum_seconds=math.ceil(cases/2)*600+60,remaining_research_seconds=left)
def continue_from(parent):
 g=read(R/('GRADE_'+parent+'1245.json'));assert g['POWERED'] and not g['pilot'];inputs=read(R/('INPUTS_'+parent+'1245.json'));kind=inputs['cases'][0]['skeleton'];seed=inputs['cases'][0]['seed'];engine=inputs.get('engine','matrix');opts=read(R/('FREEZE_'+parent+'1245.json'))['options'];previous=parent;eligible=None
 for i,rung in enumerate(('T','L100','L49','OT12')):
  ok,budget=fits(6,partial=True)
  if not ok:dump('CONDITIONAL_TIME_STOP1245',dict(utc=utc(),next_rung=rung,**budget));break
  name=parent+'_'+rung;snapshot(name,opts,'Unchanged powered solver; next information rung '+rung+'. Matched nulls first; only full600s cases admitted; remaining cases explicitly UNRUN at the research cutoff.',base=previous);checkpoint('Stage3 freeze '+name);prepare(name,kind,rung,False,seed+100+10*i,engine);ip=R/('INPUTS_'+name+'1245.json');data=read(ip);data['cases']=sorted(data['cases'],key=lambda c:(c['type']!='null',c['tag']));write(ip,data);run(name);gg=grade(name);update(name);checkpoint('Stage3 sealed '+name,True)
  if not gg['POWERED']:break
  previous=name
  if rung in ('L49','OT12'):eligible=name
 if eligible:return gate_R(eligible)
 return None
def gate_R(parent):
 g=read(R/('GRADE_'+parent+'1245.json'));assert g['POWERED'] and g.get('rung') in ('L49','OT12','R');ok,budget=fits(8,partial=True)
 if not ok:dump('GATE_NOT_RUN_TIME1245',dict(utc=utc(),parent=parent,**budget));return None
 source=read(R/('INPUTS_'+parent+'1245.json'));kind=source['cases'][0]['skeleton'];engine=source.get('engine','matrix');opts=read(R/('FREEZE_'+parent+'1245.json'))['options'];slot=len(list(R.glob('GATE_PLAN_*1245.json')));name='gate_R_'+parent;seed=1245004000000+1000*slot
 snapshot(name,opts,'Held-back4+4 gate uses R, the exact information framing of the permitted actual R route.',base=parent);dump('GATE_PLAN_'+name+'1245',dict(utc=utc(),parent=parent,rung='R',seed_base=seed,kind=kind,engine=engine,source_role='gate',plants=4,nulls=4,actual_route='R, no supplied letters or naming; BANK menu not selected.',success='>=3/4 owner, every returned key legal/exact replay, all four matched nulls without a legal readable key; conservatively any null key fails.'));checkpoint('Stage4 freeze '+name);prepare(name,kind,'R',False,seed,engine,role='gate',gate=True);run(name);gg=grade(name);update(name);checkpoint('Stage4 sealed '+name,True)
 if gg['POWERED']:return actual_R(name)
 return gg
def actual_R(gate):
 gg=read(R/('GRADE_'+gate+'1245.json'));assert gg['POWERED'] and gg.get('gate') and gg['rung']=='R';assert not (R/'ACTUAL_INPUTS1245.json').exists(),'ONLY_ONE_FROZEN_ACTUAL_RUN';ok,budget=fits(18)
 if not ok:dump('ACTUAL_NOT_RUN_TIME1245',dict(utc=utc(),gate=gate,**budget));return None
 src=read(R/('INPUTS_'+gate+'1245.json'));kind=src['cases'][0]['skeleton'];engine=src.get('engine','matrix');opts=read(R/('FREEZE_'+gate+'1245.json'))['options'];name='actual_R';snapshot(name,opts,'One actual R panel, Eye/eight exact parents and nine paired decoys; all returned keys listed regardless of A27.',base=gate)
 dump('ACTUAL_PLAN1245',dict(utc=utc(),gate=gate,route='R',kind=kind,engine=engine,calls=18,cap_seconds=600,decoy_seed=1245003000000,no_fresh_Eye_claim='All9public bodies and source repeats were exposed earlier; this is an authorized fitted run, not a new holdout. No plaintext outcome has been inspected.',selection='Unchanged first complete legal key. Every returned key replayed and listed in full, including A27 failures. Bounded calls do not enumerate all equivalent keys.'));checkpoint('Stage4 freeze actual R panel')
 pins=read(ROOT/'results/cleanroom_1242_20261110/PINS1242.json');es,ws,release=skeleton(kind);cases=[]
 for i,meta in enumerate(pins['raw']):
  path=ROOT/meta['local'];pp=pin(path);assert pp['sha256']==meta['sha256'] and pp['bytes']==meta['bytes'];raw=read(path);ct=raw['ct'] if 'ct' in raw else raw['ciphertext'];p=dict(ciphertext=ct,copies=[[a[0],a[1],b[0],b[1],1] for a,b in es],cap=600,engine=engine,**opts)
  for typ,packet in [('actual' if meta['label']=='Eye' else 'parent',p),('decoy',matched_null(p,1245003000000+i,kind)[0])]:
   tag='actual_R_'+meta['label']+'_'+typ;ip=G/'inputs'/(tag+'.json');write(ip,packet);cases.append(dict(tag=tag,type=typ,rung='R',skeleton=kind,input=pin(ip)))
 freeze=read(R/'FREEZE_actual_R1245.json');data=dict(utc=utc(),name=name,pilot=False,actual=True,engine=engine,cases=cases,solver=freeze['code'],options=opts);dump('ACTUAL_INPUTS1245',data);dump('INPUTS_actual_R1245',data);run(name);allkeys=[]
 for case in cases:
  p=read(ROOT/case['input']['path']);out=read(G/'outputs'/(case['tag']+'.json'));keys=[]
  for key in out['keys']:verify(p,key);keys.append(dict(key,letters=[''.join(ABC[v] for v in row) for row in key['plaintext']]))
  dump('ACTUAL_KEYS_'+case['tag']+'1245',dict(tag=case['tag'],status=out['status'],all_returned_legal_keys=keys,A27_filter_applied=False));allkeys.append(dict(tag=case['tag'],status=out['status'],keys=len(keys)))
 dump('ACTUAL_RESULT1245',dict(utc=utc(),rows=allkeys));checkpoint('Stage4 actual R sealed complete');return allkeys
