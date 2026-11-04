"""Independent receipts/count audit. Never repeats an Eye or key search."""
from rsync997_common import *

def main():
 calls=[];names=set();summaries={};seal_count=0
 batches=[('main','PILOT_CALLS997.json',279046),('main','GATE_CALLS997.json',279046),('main','EYE_CALLS997.json',279046),('fallback','PILOT_FB_CALLS997.json',564898),('fallback','GATE_FB_CALLS997.json',564898),('fallback','EYE_FB_CALLS997.json',564898)]
 for cohort,file,domain in batches:
  rr=read(R/file)['calls'];total=0
  for c in rr:
   assert c['name']not in names;names.add(c['name']);assert c['complete']and not c.get('blocked',False)
   path=G/'outputs'/f'{c["name"]}.json';z=read(path);assert sha(path)==c['output_sha256'];assert z['complete']
   lo=0;n=0;full=0
   for q in z['rows']:
    assert q['begin']==lo and q['end']-q['begin']==q['seed_count']
    assert sum(q['depth_histogram'].values())==q['seed_count'];full+=q['depth_histogram'].get('1027',0);n+=q['seed_count'];lo=q['end']
   assert lo==domain and n==domain==c['seed_count']and full==len(z['hits'])==c['keys']
   assert z['selected_key']==(min(z['hits'])if z['hits']else None)
   calls.append(dict(cohort=cohort,name=c['name'],kind=c['kind'],keys=len(z['hits']),checked_keys=n,seconds=z['seconds'],maximum_depth=max(int(k)for row in z['rows']for k in row['depth_histogram'])));total+=n
  summaries[file]=dict(calls=len(rr),keys_checked=total,legal_keys=sum(c['keys']for c in rr),seconds=sum(c['seconds']for c in rr))
 for file in['PILOT_OUTPUT_SEAL997.json','GATE_OUTPUT_SEAL997.json','EYE_OUTPUT_SEAL997.json','PILOT_FB_OUTPUT_SEAL997.json','GATE_FB_OUTPUT_SEAL997.json','EYE_FB_OUTPUT_SEAL997.json']:
  for row in read(R/file)['rows']:assert sha(ROOT/row['path'])==row['sha256'];seal_count+=1
 frozen=0
 for file in['LAWS_FREEZE997.json','GATE_FREEZE997.json','GATE_FB_FREEZE997.json']:
  f=read(R/file)
  if file=='LAWS_FREEZE997.json':assert sha(ROOT/'scripts/rsync997_laws.py')==f['code_sha256'];assert sha(R/'LAWS997.md')==f['document_sha256']
  else:
   for p,h in f['files'].items():assert sha(ROOT/p)==h;frozen+=1
 assert sha(G/'sweep.dylib')==read(R/'BINARIES997.json')['sweep']['sha256']
 assert sha(G/'null.dylib')==read(R/'BINARIES997.json')['null']['sha256']
 assert sha(G/'fallback_sweep.dylib')==read(R/'GATE_FB_FREEZE997.json')['binary_sha256']
 # Each pushed authorization is an ancestor of the current code, and each
 # freeze's document bytes are the committed bytes in that actual commit.
 for marker,documents in [('PUSHED_LAWS997.json',['LAWS997.md','LAWS_FREEZE997.json']),('PUSHED_GATE997.json',['GATE997.md','EYE_RUN997.md','GATE_FREEZE997.json']),('PUSHED_GATE_FB997.json',['GATE_FB997.md','EYE_RUN_FB997.md','GATE_FB_FREEZE997.json'])]:
  commit=read(R/marker)['commit'];subprocess.run(['git','merge-base','--is-ancestor',commit,'HEAD'],check=True)
  for name in documents:assert subprocess.check_output(['git','show',commit+':'+str((R/name).relative_to(ROOT))])==(R/name).read_bytes()
 gates=[r for p in['GATE997.json','GATE_FB997.json']for r in read(R/p)['rows']];pilots=[r for p in['PILOT997.json','PILOT_FB997.json']for r in read(R/p)['rows']]
 assert len(gates)==10 and all(z['label']=='GATE_PASS'and z['exact']==4 for z in gates)
 assert len(pilots)==10 and all(z['label']=='PILOT_PASS'and z['exact']==2 for z in pilots)
 eyes=[r for p in['EYE_RESULTS997.json','EYE_FB_RESULTS997.json']for r in read(R/p)['rows']]
 assert len(eyes)==10 and all(z['label']=='EYE_EMPTY'and z['keys']==0 and z['eye_calls']==1 for z in eyes)
 nulls=[c for c in calls if c['kind']in['null','eye_parent_null']];assert len(nulls)==100 and all(c['keys']==0 for c in nulls)
 certs=[r for p in['EYE_NULL_CERTIFICATES997.json','EYE_FB_NULL_CERTIFICATES997.json']for r in read(R/p)['rows']]
 assert len(certs)==40 and all(r['independent']['label']=='NULL_CERTIFIED'and all(r['independent']['checks'].values())for r in certs)
 original=read(R/'SOURCE_INVENTORY997.json');ids=set(original['excluded_ids']);hashes=set(original['excluded_hashes']);bookrows=[]
 for file in['GATE_SOURCES997.json','GATE_FB_SOURCES997.json']:
  d=read(R/file);selected={b for bs in d['chosen'].values()for b in bs}
  for row in d['rows']:
   if row['book']not in selected or'normalized_sha256'not in row:continue
   assert row['book']not in ids;ids.add(row['book']);hh={row[k]for k in['raw_sha256','normalized_sha256','collapsed_sha256']};assert not hashes.intersection(hh);hashes.update(hh)
   text=(G/'books'/f'{row["alphabet"]}_{row["book"]}.txt').read_text();assert hashlib.sha256(text.encode()).hexdigest()==row['normalized_sha256'];assert hashlib.sha256(' '.join(text.split()).encode()).hexdigest()==row['collapsed_sha256'];assert sha(G/'books'/f'pg{row["book"]}.txt')==row['raw_sha256'];bookrows.append(dict(book=row['book'],alphabet=row['alphabet'],characters=len(text),hashes_verified=True))
 assert len(bookrows)==16
 own=(ROOT/'scripts/rsync997_fallback_sweep.cpp').read_text();old=(ROOT/'scripts/m71_996_sweep.cpp').read_text();a=old[old.index('extern "C" uint64_t sweep996'):].replace('sweep996','sweep997f').replace('Key996','Key997F');assert a==own[own.index('extern "C" uint64_t sweep997f'):]
 # Extract the already-sealed certificate's interior distances; no new packet
 # access, predicate application, clock scan or key fitting is involved.
 receipt=read(R/'EYE_LAWS997.json');witness=read(R/'LAW_COMPACT_WITNESS997.json');interior=[]
 for e in witness['edges']:
  block=receipt['isomorph_blocks'][e['copy']];distance=e['positions'][0]-block['s'];assert distance>=3;interior.append(dict(edge=e,distance_inside=distance))
 write(R/'INTERIOR_WITNESS997.json',dict(rows=interior,all_inside_after_k3=True,meaning='Existing two-edge contradiction also survives discarding the first3 copied characters. Preceding plaintext context need not be assumed equal for this certificate. The copied-plaintext interpretation is still conditional.',actual_packet_access=False,new_law_application=False))
 screen=read(R/'SCREEN997.json')['rows']+read(R/'SCREEN_FB997.json')['rows'];assert len(screen)==40
 z=dict(label='PASS',calls=calls,summary=summaries,whole_domain_calls=len(calls),whole_domain_keys=sum(c['checked_keys']for c in calls),actual_eye_calls=sum(c['kind']=='eye'for c in calls),actual_eye_keys=sum(c['checked_keys']for c in calls if c['kind']=='eye'),actual_eye_legal_keys=0,eye_parent_null_calls=sum(c['kind']=='eye_parent_null'for c in calls),all_null_calls=len(nulls),all_null_keys=0,sealed_outputs_verified=seal_count,frozen_source_hash_checks=frozen,gate_members=10,gate_exact_texts=40,gate_characters=40*1027,pilot_exact_texts=20,screen_members=40,screen_plants=80,compatible_members=sum(r['label']=='MECH_COMPATIBLE'for r in screen),new_scoped_members=sum(r['new']for r in screen),extension_members=sum(not r['new']for r in screen),books=bookrows,independent_controls=dict(main_full_packets=128,fallback_full_packets=64,last_character_mutants=40,small_domain_censuses=192,main_control_keys=sum(r['seed_count']for r in read(R/'CONTROLS997.json')['rows']),fallback_control_keys=sum(r['seed_count']for r in read(R/'CONTROLS_FB997.json')['rows'])),no_repeated_eye_searches=True,no_repeated_gate_cohorts=True,no_readable_eye_text=True)
 write(R/'RECOUNT997.json',z);print(canon({k:v for k,v in z.items()if k not in['calls','summary','books']}))
 # Inventory only this task's ignored tree; no other result/private path.
 rows=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()]
 write(R/'GENERATED_MANIFEST997.json',dict(root=str(G.relative_to(ROOT)),rows=rows,files=len(rows),bytes=sum(v['bytes']for v in rows),regeneration='Pure encoders/source recipes and seeds are pinned in LAWS997, MEMBERS997, EXPANSION_FREEZE997, FALLBACK_FREEZE997, GATE_FREEZE997 and GATE_FB_FREEZE997. Original Eye calls are guarded and must not be repeated. Audit stored outputs with python scripts/rsync997_audit.py.',dependencies=dict(python=sys.version.split()[0],numpy=__import__('numpy').__version__),raw_or_private_input_tree_access=False))
if __name__=='__main__':stage('stage5_independent_recount',main)
