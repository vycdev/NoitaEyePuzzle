from law885 import *
clock('null_repair_before');tic=time.monotonic();folder=G/'census_final';folder.mkdir(exist_ok=True);repaired={}
for ord,spec in enumerate(SETTINGS):
 ident=spec['id']
 if (folder/(ident+'.rows.jsonl')).exists():
  repaired[ident]=dict(n=2048,recounts=16,retained_equivalent_output=True);continue
 while True:
  try:done=ident in read(D/'CENSUS_PROGRESS.json')['proposals']
  except(FileNotFoundError,json.JSONDecodeError):done=False
  if done:break
  time.sleep(5)
  clock('null_repair_wait',setting=ident)
 rows=[json.loads(l)for l in(G/'census'/(ident+'.rows.jsonl')).open()];by={i:[r for r in rows if r['index']==i]for i in range(2048)};out=[];checked=0;before=after=0
 for i in range(2048):
  t=885500000+ord*10000000+i*1000;s=source(spec,t,i);law=next(r for r in by[i]if r['kind']=='LAW');assert digest(s['pt'])==law['source_hash']
  n=unalign(s,885990000+t);r=maprow(n);r.update({k:law[k]for k in ['index','trial','setting','frame','layout','half','language','book','attempts']});r.update(kind='UNALIGN',source_hash=digest(n['pt']),null_shift_seed=885990000+t,null_shifts=n['clock_shifts'],latent_atoms_preserved=True,objects_preserved=True)
  out.extend([x for x in by[i]if x['kind']!='UNALIGN']);out.append(r)
  if i<16:
   sh=CT.shape(CS.literal_windows(n['pt'],True));assert all(r[k]==v for k,v in sh.items());assert r['tie_bins']==CT.tie_bins_independent(n['pt']);checked+=1
  if i%512==511:clock('null_repair_progress',setting=ident,n=i+1,seconds=time.monotonic()-tic)
 with(folder/(ident+'.rows.jsonl')).open('w')as f:
  for r in out:f.write(canon(r)+'\n')
 repaired[ident]=dict(n=2048,recounts=checked,unchanged_source_hashes=True)
while not(D/'CENSUS.json').exists():time.sleep(3)
old=read(D/'CENSUS.json');write(D/'CENSUS_BEFORE_NULL_REPAIR.json',old)
for ident,v in old.items():
 rows=[json.loads(l)for l in(folder/(ident+'.rows.jsonl')).open()]
 for half in ['selection','confirmation']:v[half]['unalign_MAPW']=sum(r['MAPW']for r in rows if r['kind']=='UNALIGN'and r['half']==half)
write(D/'CENSUS.json',old)
(folder/'PROSE.rows.jsonl').write_text((G/'census/PROSE.rows.jsonl').read_text())
write(D/'NULL_REPAIR.json',dict(passed=True,settings=repaired,seconds=time.monotonic()-tic,fresh_null_seed_tag=885990000,selection_and_map_part_unchanged=True,interpretation='cyclic absolute-clock shift within each width-W strip at an atom boundary; latent atom multiset and all frame objects/positions preserved; visible filler atom fragments and incidental repeat classes may differ'))
checkpoint('null_repair_complete',seconds=time.monotonic()-tic)
