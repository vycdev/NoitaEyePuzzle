"""Independent physical, detector/floor/graph and seed/table replay validation."""
from study661 import *
from run661 import score,write_tables
from final661 import finalizer,markdown,fixture
import audit611 as A

def independent_graph(H):
 E=[]
 for h in H:
  for x,y in zip(range(h['start'],h['end']),range(h['other_start'],h['other_end'])):E.append((sum(L[:h['i']])+x,sum(L[:h['j']])+y))
 return bfs(E)
def main():
 clock('stage5_validation_before');t0=time.monotonic();rs=list(rows(G/'main/rows.jsonl'));by={(r['id'],r['trial']):r for r in rs};jobs=load(G/'main/jobs.json');order=load(D/'PROTOCOL_661.json')['row_order'];slow_ids=list(dict.fromkeys(q['trial'] for q in jobs))[:16];replay_ids=slow_ids[:8]
 assert collections.Counter(by['K0',t]['language'] for t in slow_ids)=={'en':8,'fi':8}
 sample=[];replay=[];counts=collections.Counter();physical=collections.Counter();characters=0;Egroups=[]
 for p in rows(G/'main/packets.jsonl'):
  r=by[p['id'],p['trial']];key=(p['id'],p['language']);sample_other=not r['E'] and counts[key]<4
  if r['E'] or sample_other or p['trial'] in slow_ids:
   characters+=verify(p);physical[p['id']]+=1
   if r['E']:Egroups.append(dict(id=p['id'],trial=p['trial'],language=p['language']))
   if sample_other:counts[key]+=1
  if p['trial'] in slow_ids:sample.append(p)
  if p['trial'] in replay_ids:replay.append(p)
 assert len(Egroups)==sum(r['E'] for r in rs)
 for a in set(r['id'] for r in rs):
  for language in ('en','fi'):assert counts[a,language]==4
 clock('validation_physical_checkpoint');audits=[]
 for index,p in enumerate(sample):
  H=A.slow_detect(p['S']);assert H==p['H'],('slow detector',p['id'],p['trial']);saved=by[p['id'],p['trial']];slow=A.slow_floors(p['S'],H)
  for f,v in slow.items():assert saved[f]==v,('floor',p['id'],p['trial'],f,saved[f],v)
  z=independent_graph(H);assert all(z[f]==saved[f] for f in ('R','J','M')) and z['histogram']==saved['component_histogram']
  hit,opp=A.slow_lags(p['S']);assert hit==saved['lag_counts'] and opp==saved['opportunities'] and sum(hit[:32])==saved['S2']
  e8=sum(hit[:8])/sum(hit[:32]) if sum(hit[:32]) else None;assert e8==saved['E8']
  for name,(a,b) in zip(T.BINS,((0,4),(4,8),(8,16),(16,32),(32,64))):assert saved['occupancy_'+name]==sum(hit[a:b])/sum(opp[a:b])
  assert sum(x==y for s in p['S'] for x,y in zip(s,s[1:]))==saved['doubles']==0
  target=load(D/'TARGET_RECOUNT.json')['point'];point=all(z[f]>=target[f] for f in target);corner=slow['joint'] and 45<=sum(hit[:32])<=95 and sum(hit[:4])/sum(opp[:4])<=6/144 and sum(hit[4:8])/sum(opp[4:8])>=8/144
  assert saved['E']==(point and corner) and saved['group_corner']==corner
  audits.append(dict(id=p['id'],trial=p['trial'],language=p['language'],passages=len(H),R=z['R'],J=z['J'],M=z['M'],E=saved['E']))
  if (index+1)%5==0:clock('validation_slow_packets_'+str(index+1))
 actual_arms=sorted({r['id'] for r in rs});assert len(sample)==16*len(actual_arms)
 for t in slow_ids:assert sorted(p['id'] for p in sample if p['trial']==t)==actual_arms
 # True regeneration from the original jobs, not reusing source objects/packets.
 clock('validation_regeneration_before');g=G/'seed_replay';g.mkdir(exist_ok=False);save('jobs.json',[q for q in jobs if q['trial'] in replay_ids],g)
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker661.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(START.timestamp()+CAP-RESERVE)],check=True,env=env(),timeout=clock('validation_seed_worker'))
 regenerated=list(rows(g/'packets.jsonl'));assert regenerated==replay
 for p in regenerated:assert score(p)==by[p['id'],p['trial']]
 clock('validation_regeneration_checkpoint')
 # Empty canonical full table/finalizer rebuild from saved serialized main rows.
 g=G/'empty_rebuild';g.mkdir(exist_ok=False);power_file='POWER_HALVED.json' if load(D/'ALLOCATION.json')['counts']['K0']==8192 else 'POWER.json';status='UNPOWERED' if load(D/power_file)['status']=='UNPOWERED' else None
 write_tables(list(rows(G/'main/rows.jsonl')),g,status);rebuilt=[]
 for p in sorted(g.iterdir()):
  original=D/p.name
  if p.suffix=='.json':assert load(p)==load(original)
  else:assert p.read_bytes()==original.read_bytes()
  rebuilt.append(p.name)
 for case in load(D/'FINALIZER_CONTROLS.json'):
  v=finalizer(json.loads(json.dumps(fixture(case['ke'],case['re'],case['repair']),sort_keys=True)),case['status']);assert markdown(v)==case['rendered']
 # Independently rerun all exposed anatomy tables into an initially empty directory.
 import anatomy661 as B
 ag=G/'anatomy_empty_rebuild';ag.mkdir(exist_ok=False);B.G=ag;B.save=lambda name,x:save(name,x,ag);B.clock=lambda s:clock('validation_anatomy_'+s);B.main()
 old=load(D/'ANATOMY.json');new=load(ag/'ANATOMY.json');old.pop('seconds');new.pop('seconds');assert old==new
 assert (G/'anatomy_rows.jsonl').read_bytes()==(ag/'anatomy_rows.jsonl').read_bytes()
 # Final code/model commitment did not change after the first timing group.
 for r in load(D/'PRE_FRESH_SEAL.json')['files']:assert pin(ROOT/r['path'])==r,('changed frozen code',r['path'])
 save('VALIDATION.json',dict(status='PASS',independent_physical_characters=characters,independent_physical_packets=dict(physical),physical_policy='Every E group, first4 EN/4FI non-E per arm, and all16 slow blocks; no group doublecounted.',all_E_groups=Egroups,required_E_groups=sum(r['E'] for r in rs),slow_distinct_blocks=slow_ids,slow_balanced_blocks={'en':8,'fi':8},slow_packets=audits,slow_all_arms=actual_arms,regenerated_blocks=replay_ids,regenerated_packets=len(regenerated),regeneration_full_object_identity=True,empty_tables_rebuilt=rebuilt,exposed_anatomy_empty_rebuild=True,canonical_json_and_markdown_match=True,all_finalizer_branches_replayed=True,frozen_code_unchanged=True,seconds=time.monotonic()-t0));clock('stage5_validation_checkpoint')
if __name__=='__main__':main()
