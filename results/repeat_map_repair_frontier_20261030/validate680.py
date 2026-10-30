"""Independent physical replay, 16 distinct slow blocks, eight regenerated seeds, empty tables."""
from study680 import *
from run680 import score,write_tables
from final680 import finalizer,markdown,fixture
import audit611 as A

def independent_graph(H):
 E=[]
 for h in H:
  for x,y in zip(range(h['start'],h['end']),range(h['other_start'],h['other_end'])):E.append((sum(L[:h['i']])+x,sum(L[:h['j']])+y))
 return bfs(E)

def main():
 clock('stage5_validation_before');t0=time.monotonic();rs=list(rows(G/'main/rows.jsonl'));by={(r['id'],r['trial']):r for r in rs};jobs=load(G/'main/jobs.json');slow_ids=list(dict.fromkeys(q['trial'] for q in jobs))[:16];replay_ids=slow_ids[:8];actual_arms=[a for a in ORDER if any(r['id']==a for r in rs)]
 assert len(slow_ids)==16 and collections.Counter(by['S0_K0',t]['language'] for t in slow_ids)=={'en':8,'fi':8}
 sample=[];replay=[];counts=collections.Counter();physical=collections.Counter();characters=0;Egroups=[];confirmation=[];paired_blocks=set();pair_packets=0;stages=['main']+load(D/'CONFIRMATION.json')['stages']
 for stage in stages:
  prior_trial=None;decks=None;source_hashes={}
  stage_rows=by if stage=='main' else {(r['id'],r['trial']):r for r in rows(G/stage/'rows.jsonl')}
  if stage!='main':confirmation.extend(stage_rows.values())
  for p in rows(G/stage/'packets.jsonl'):
   r=stage_rows[p['id'],p['trial']];pair_packets+=1
   if prior_trial!=p['trial']:prior_trial=p['trial'];decks=p['key']['deck'];source_hashes={}
   assert decks==p['key']['deck']
   source=p['id'].split('_',1)[0]
   sh=hashlib.sha256(json.dumps(p['pt'],separators=(',',':')).encode()).hexdigest();assert sh==p['source_hash']
   if source in source_hashes:assert source_hashes[source]==sh
   else:source_hashes[source]=sh
   if stage=='main':paired_blocks.add(p['trial'])
   key=(stage,p['id'],p['language']);other=not r['E'] and counts[key]<4
   if r['E'] or other or (stage=='main' and p['trial'] in slow_ids):
    characters+=verify(p);physical[stage+'/'+p['id']]+=1
    if r['E']:Egroups.append(dict(stage=stage,id=p['id'],trial=p['trial'],language=p['language']))
    if other:counts[key]+=1
   if stage=='main' and p['trial'] in slow_ids:sample.append(p)
   if stage=='main' and p['trial'] in replay_ids:replay.append(p)
 expected_E=sum(r['E'] for r in rs)+sum(r['E'] for r in confirmation);assert len(Egroups)==expected_E
 for stage in stages:
  for a in {q['id'] for q in load(G/stage/'jobs.json')}:
   for language in ('en','fi'):assert counts[stage,a,language]==4
 assert len(paired_blocks)==16384
 for a in actual_arms:
  aa=[r for r in rs if r['id']==a];assert len(aa)%2==0 and collections.Counter(r['language'] for r in aa)==dict(en=len(aa)//2,fi=len(aa)//2)
  for language,books in [('en',3),('fi',6)]:
   quota=collections.Counter(r['book']['id'] for r in aa if r['language']==language);assert len(quota)==books and max(quota.values())-min(quota.values())<=1
 clock('validation_physical_checkpoint');audits=[]
 for index,p in enumerate(sample):
  H=A.slow_detect(p['S']);assert H==p['H'],('slow detector',p['id'],p['trial']);saved=by[p['id'],p['trial']];slow=A.slow_floors(p['S'],H)
  for f,v in slow.items():assert saved[f]==v,('floor',p['id'],p['trial'],f,saved[f],v)
  z=independent_graph(H);assert all(z[f]==saved[f] for f in ('R','J','M')) and z['histogram']==saved['component_histogram']
  hit,opp=A.slow_lags(p['S']);assert hit==saved['lag_counts'] and opp==saved['opportunities'] and sum(hit[:32])==saved['S2'];e8=sum(hit[:8])/sum(hit[:32]) if sum(hit[:32]) else None;assert e8==saved['E8']
  for name,(a,b) in zip(T.BINS,((0,4),(4,8),(8,16),(16,32),(32,64))):assert saved['occupancy_'+name]==sum(hit[a:b])/sum(opp[a:b])
  assert sum(x==y for s in p['S'] for x,y in zip(s,s[1:]))==saved['doubles']==0
  point=all(z[f]>=v for f,v in {'R':363,'J':111,'M':252}.items());corner=slow['joint'] and 45<=sum(hit[:32])<=95 and sum(hit[:4])/sum(opp[:4])<=6/144 and sum(hit[4:8])/sum(opp[4:8])>=8/144
  assert saved['E']==(point and corner) and saved['group_corner']==corner
  audits.append(dict(id=p['id'],trial=p['trial'],language=p['language'],passages=len(H),R=z['R'],J=z['J'],M=z['M'],E=saved['E']))
  if (index+1)%9==0:clock('validation_slow_packets_'+str(index+1))
 assert len(sample)==16*len(actual_arms)
 for t in slow_ids:assert sorted(p['id'] for p in sample if p['trial']==t)==sorted(actual_arms)
 clock('validation_regeneration_before');g=G/'seed_replay';g.mkdir(exist_ok=False);save('jobs.json',[q for q in jobs if q['trial'] in replay_ids],g)
 subprocess.run(['node','--single-threaded','--v8-pool-size=1',str(D/'worker680.cjs'),str(g/'jobs.json'),str(g/'packets.jsonl'),str(START.timestamp()+CAP-RESERVE)],check=True,env=env(),timeout=clock('validation_seed_worker'))
 regenerated=list(rows(g/'packets.jsonl'));assert regenerated==replay
 for p in regenerated:assert score(p)==by[p['id'],p['trial']]
 clock('validation_regeneration_checkpoint');g=G/'empty_rebuild';g.mkdir(exist_ok=False);status='UNPOWERED' if load(D/load(D/'ALLOCATION.json')['powerfile'])['status']=='UNPOWERED' else None
 write_tables(list(rows(G/'main/rows.jsonl')),g,status,confirmation);rebuilt=[]
 for p in sorted(g.iterdir()):
  original=D/p.name
  if p.suffix=='.json':assert load(p)==load(original)
  else:assert p.read_bytes()==original.read_bytes()
  rebuilt.append(p.name)
 for c in load(D/'FINALIZER_CONTROLS.json'):
  rr=fixture(c['kind']);cc=rr if c['confirmation'] else [];assert markdown(finalizer(rr,c['status'],cc))==c['rendered']
 # Rebuild exposed histogram from saved serialized packets into empty storage.
 import anatomy680 as B
 anatomy_pin=pin(G/'anatomy680_rows.jsonl')
 ag=G/'anatomy_empty_rebuild';ag.mkdir(exist_ok=False);B.main(ag);assert load(ag/'ANATOMY.json')==load(D/'ANATOMY.json');assert pin(G/'anatomy680_rows.jsonl')==anatomy_pin
 import post680 as P
 pg=G/'post_tables_empty_rebuild';pg.mkdir(exist_ok=False);P.build(pg)
 for p in pg.iterdir():
  if p.suffix=='.json':assert load(p)==load(D/p.name)
  else:assert p.read_bytes()==(D/p.name).read_bytes()
 if confirmation:
  cg=G/'confirmation_tables_empty_rebuild';cg.mkdir(exist_ok=False);write_tables(confirmation,cg,status=status)
  for p in cg.iterdir():
   original=G/'confirmation_tables'/p.name
   if p.suffix=='.json':assert load(p)==load(original)
   else:assert p.read_bytes()==original.read_bytes()
 io_counts={}
 for stage in stages:
  io=load(G/stage/'packets.jsonl.IO.json');assert all(pathlib.Path(q).is_relative_to(D) and '/scratch/' not in q and '/data/derived/messages.json' not in q for q in io);io_counts[stage]=len(io)
 for r in load(D/'PRE_FRESH_SEAL.json')['files']:assert pin(ROOT/r['path'])==r,('changed frozen code',r['path'])
 save('VALIDATION.json',dict(status='PASS',worker_input_paths_owned=io_counts,paired_main_distinct_blocks=len(paired_blocks),paired_packets=pair_packets,all_same_source_hashes_and_core_decks=True,language_and_book_quotas=True,report_only_tables_empty_rebuild=True,independent_physical_characters=characters,physical_packets=dict(physical),physical_policy='Every E in main and every confirmation, first4 EN/4FI non-E per stage/arm, all16 slow main blocks, no double-counted packet.',all_E_groups=Egroups,required_E_groups=expected_E,slow_distinct_blocks=slow_ids,slow_balanced_blocks={'en':8,'fi':8},slow_packets=audits,slow_all_arms=actual_arms,regenerated_blocks=replay_ids,regenerated_packets=len(regenerated),regeneration_full_object_identity=True,empty_tables_rebuilt=rebuilt,exposed_anatomy_canonical_rebuild=True,all_finalizer_branches_replayed=True,frozen_code_unchanged=True,seconds=time.monotonic()-t0));clock('stage5_validation_checkpoint')
if __name__=='__main__':main()
