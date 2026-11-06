"""Sealed fresh synthetic power pilot, all retained members and both orders."""
from mc1109_nulls import *

def seal():
 clock('stage2_seal_before');pushed(R/'MULTICARD1109.json');assert read(R/'CONTROLS1109.json')['status']=='PASS';build_detector();members=read(R/'MEMBERS1109.json');rows=[]
 for fi,fam in enumerate(FAMILIES):
  mm=[m for m in members if m['family']==fam];parents=[];rng=random.Random(1109200000+100*fi)
  for case in range(2):
   m=mm[rng.randrange(len(mm))];seed=1109200001+100*fi+case;x=synthetic(m,seed);parents.append(x)
   inp=G/f'pilot/{fam}_plant{case}.json';ans=G/f'pilot/{fam}_plant{case}_answer.json';write(inp,dict(ciphertext=x['ciphertext']));write(ans,x)
   rows.append(dict(family=fam,tag='plant'+str(case),kind='plant',seed=seed,input=pin(inp),answer_seal=pin(ans),parent_case=case,true_key=m['key']))
  for case in range(4):
   parent=parents[case%2]['ciphertext'];seed=1109200010+100*fi+case;null,cert=make_null(None,parent,seed,truth=None)
   inp=G/f'pilot/{fam}_null{case}.json';cp=G/f'pilot/{fam}_null{case}_certificate.json';write(inp,dict(ciphertext=null));write(cp,cert)
   rows.append(dict(family=fam,tag='null'+str(case),kind='null',seed=seed,input=pin(inp),certificate=pin(cp),parent_case=case%2,changes=cert['changes']))
 write(R/'PILOT_INPUT_SEAL1109.json',dict(status='SEALED_BEFORE_ANY_PILOT_CHECKER_CALL',rows=rows,plants=16,nulls=32,raw_Eye_reads=0,cached_Eye_reads=0,solver=pin(R/'MULTICARD1109.json'),generator=pin(ROOT/'scripts/mc1109_models.py'),null_law=pin(ROOT/'scripts/mc1109_nulls.py'),detector=pin(G/'independent.dylib'),power_rule=read(R/'MODEL_FREEZE1109.json')['power_rule']))
 clock('stage2_inputs_sealed',plants=16,nulls=32);checkpoint('stage2 seal fresh16plants32strictnulls before checker calls')

def run():
 clock('stage2_power_before');pushed(R/'PILOT_INPUT_SEAL1109.json');f=read(R/'MULTICARD1109.json')
 for q in f['implementation']+[f['native']]:assert pin(q['path'])==q,('FROZEN_IMPLEMENTATION_CHANGED',q)
 members=read(R/'MEMBERS1109.json');seal=read(R/'PILOT_INPUT_SEAL1109.json');rows=[];summary=[];profiles=[]
 for fam in FAMILIES:
  clock('stage2_family_before',family=fam);tick=time.monotonic();mm=[m for m in members if m['family']==fam];packets=[r for r in seal['rows']if r['family']==fam]
  for m in mm:
   assert(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds()<6300,'STAGE2_TIME_LIMIT'
   q=Multi(m);info=q.info();profiles.append(dict(family=fam,key=m['key'],build_seconds=q.build_seconds,relations=info))
   for inp in packets:
    assert pin(inp['input']['path'])==inp['input'];packet=read(ROOT/inp['input']['path'])['ciphertext']
    for k in [2,3]:rows.append(dict(family=fam,key=m['key'],tag=inp['tag'],kind=inp['kind'],k=k,verdict=q.check(packet,k)))
   q.close();print(json.dumps(dict(family=fam,key=m['key'],completed_calls=len(rows))),flush=True)
   write(G/'pilot_progress.json',dict(rows=rows,completed_profiles=len(profiles)))
  rr=[r for r in rows if r['family']==fam];orders=[]
  for k in [2,3]:
   nulls=[dict(tag='null'+str(i),dead=sum(r['verdict']['status']=='EMPTY'for r in rr if r['k']==k and r['tag']=='null'+str(i)),open=sum(r['verdict']['status']=='OPEN'for r in rr if r['k']==k and r['tag']=='null'+str(i)))for i in range(4)]
   plants=[]
   for i in range(2):
    inp=next(p for p in packets if p['tag']=='plant'+str(i));truth=next(r for r in rr if r['k']==k and r['tag']==inp['tag']and r['key']==inp['true_key']);plants.append(dict(tag=inp['tag'],true_key=inp['true_key'],true_member_status=truth['verdict']['status'],family_open=sum(r['verdict']['status']=='OPEN'for r in rr if r['k']==k and r['tag']==inp['tag'])))
   kills=sum(n['dead']==len(mm)for n in nulls);ok=all(p['true_member_status']=='OPEN'for p in plants);assert ok,('CONTROL_FAIL_FRESH_TRUE_MEMBER',fam,k,plants)
   orders.append(dict(k=k,null_kills=kills,null_total=4,member_null_deaths=sum(n['dead']for n in nulls),member_null_calls=4*len(mm),nulls=nulls,plants=plants,plant_survival=2 if ok else 0,POWERED=kills>=3 and ok,checker_seconds=sum(r['verdict']['seconds']for r in rr if r['k']==k)))
  summary.append(dict(family=fam,members=len(mm),orders=orders,total_seconds=time.monotonic()-tick));write(G/'pilot_rows.json',dict(rows=rows));write(G/'relation_profiles.json',dict(rows=profiles));write(R/'POWER1109.json',dict(status='IN_PROGRESS',rows=summary,detail=pin(G/'pilot_rows.json')));clock('stage2_family_complete',family=fam,orders=orders)
 powered=[s['family']for s in summary if next(x for x in s['orders']if x['k']==3)['POWERED']]
 write(R/'POWER1109.json',dict(status='POWERED'if powered else'POWER_WALL',rows=summary,powered_families=powered,calls=len(rows),deaths=sum(r['verdict']['status']=='EMPTY'for r in rows),opens=sum(r['verdict']['status']=='OPEN'for r in rows),detail=pin(G/'pilot_rows.json'),profiles=pin(G/'relation_profiles.json'),raw_Eye_reads=0,cached_Eye_reads=0,qualification='Family union: null dies only if every retained member dies. OPEN necessary relaxation; no readable text is generated.'))
 if not powered:
  write(R/'EYE_GATE_DISPOSITION1109.json',dict(status='POWER_WALL',Stage3='Skipped by explicit no-powered-family branch; zero raw or cached Eye reads, zero Eye calls',Stage4='No true-member decoder price, recovery gate or Eye decode authorized by this pilot',Eye_census=None,Eye_deaths=None,readable_outputs=0,gate_credit=0,REQUEST_DRAFT_1109_READY=False))
 clock('stage2_complete',powered=powered,calls=len(rows));checkpoint('stage2 complete frozen wholebody multicard synthetic power pilot')
if __name__=='__main__':
 if '--seal' in sys.argv:seal()
 else:run()
