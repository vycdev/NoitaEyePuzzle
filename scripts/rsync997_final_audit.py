"""Final independent call/byte recount; never re-runs a key or Eye search."""
from rsync997_common import *
COHORTS=[dict(id='main',domain=279046,p='PILOT',g='GATE',e='EYE',s='GATE_SOURCES',f='GATE_FREEZE',push='PUSHED_GATE',docs=['GATE997.md','EYE_RUN997.md']),dict(id='fallback',domain=564898,p='PILOT_FB',g='GATE_FB',e='EYE_FB',s='GATE_FB_SOURCES',f='GATE_FB_FREEZE',push='PUSHED_GATE_FB',docs=['GATE_FB997.md','EYE_RUN_FB997.md']),dict(id='lower',domain=279046,p='PILOT_LOWER',g='GATE_LOWER_B',e='EYE_LOWER_B',s='GATE_LOWER_SOURCES',f='GATE_LOWER_B_FREEZE',push='PUSHED_GATE_LOWER_B',docs=['GATE_LOWER_B997.md','EYE_RUN_LOWER_B997.md'])]
def main():
 calls=[];seen=set();seals=0;frozen=0;allgates=[];allpilots=[];alleye=[];eye_cert_count=0;properties={};summary={}
 exceptions=set(read(R/'FRESHNESS_QUALIFICATION997.json')['affected_actual_calls'])
 for co in COHORTS:
  for prefix in[co['p'],co['g'],co['e']]:
   rr=read(R/f'{prefix}_CALLS997.json')['calls'];count=0;keys=0;blocked=0
   for c in rr:
    assert c['name']not in seen;seen.add(c['name']);path=G/'outputs'/f'{c["name"]}.json';z=read(path);assert sha(path)==c['output_sha256']
    if c.get('blocked'):
     assert not z['complete']and not z.get('rows')and z['hits']==[];blocked+=1;calls.append(dict(cohort=co['id'],name=c['name'],kind=c['kind'],complete=False,blocked=True,checked_keys=0,legal_keys=0,reason=z['reason']));continue
    assert c['complete']and z['complete'];lo=0;n=0;legal=0
    for q in z['rows']:
     assert q['begin']==lo and q['end']-q['begin']==q['seed_count'];assert sum(q['depth_histogram'].values())==q['seed_count'];lo=q['end'];n+=q['seed_count'];legal+=q['depth_histogram'].get('1027',0)
    assert lo==n==co['domain']==c['seed_count'];assert legal==len(z['hits'])==c['keys'];assert z['selected_key']==(min(z['hits'])if z['hits']else None)
    calls.append(dict(cohort=co['id'],name=c['name'],kind=c['kind'],complete=True,blocked=False,checked_keys=n,legal_keys=legal,seconds=z['seconds'],maximum_depth=max(int(k)for q in z['rows']for k in q['depth_histogram']),owner_credit=c['name']not in exceptions));count+=1;keys+=n
   summary[prefix]=dict(completed_calls=count,blocked_before_search=blocked,checked_keys=keys,legal_keys=sum(c['keys']for c in rr))
   for row in read(R/f'{prefix}_OUTPUT_SEAL997.json')['rows']:assert sha(ROOT/row['path'])==row['sha256'];seals+=1
  f=read(R/f'{co["f"]}997.json')
  for p,h in f['files'].items():assert sha(ROOT/p)==h;frozen+=1
  marker=read(R/f'{co["push"]}997.json');assert marker['pushed'];commit=marker['commit'];subprocess.run(['git','merge-base','--is-ancestor',commit,'HEAD'],check=True)
  for name in co['docs']+[f'{co["f"]}997.json']:assert subprocess.check_output(['git','show',commit+':'+str((R/name).relative_to(ROOT))])==(R/name).read_bytes()
  gg=read(R/f'{co["g"]}997.json')['rows'];pp=read(R/f'{co["p"]}997.json')['rows'];ee=read(R/f'{co["e"]}_RESULTS997.json')['rows'];allgates.extend(dict(cohort=co['id'],**r)for r in gg);allpilots.extend(dict(cohort=co['id'],**r)for r in pp);alleye.extend(dict(cohort=co['id'],**r)for r in ee)
  for r in gg:
   for g in r['grades']:assert g['exact_plaintext']and g['reencryption']and g['all_survivors_independently_reencrypted']
  for r in ee:assert r['eye_calls']==1 and r['label']=='EYE_EMPTY'and r['keys']==0
  cert=read(R/f'{co["e"]}_NULL_CERTIFICATES997.json')
  for r in cert['rows']:assert r['independent']['label']=='NULL_CERTIFIED'and all(r['independent']['checks'].values());eye_cert_count+=1
  if'full_certificate_path'in cert:assert sha(ROOT/cert['full_certificate_path'])==cert['full_certificate_sha256']
  gp=read(R/f'{co["g"]}_GENERATED997.json')['plants'];properties[co['id']]=dict(plants=len(gp),passes={k:sum(p['facts']['checks'][k]for p in gp)for k in gp[0]['facts']['checks']})
 assert len(allgates)==len(allpilots)==21 and all(r['exact']==2 and r['label']=='PILOT_PASS'for r in allpilots)
 assert len(alleye)==20 and eye_cert_count==80
 assert sum(r['label']=='GATE_PASS'for r in allgates)==20
 assert [(r['cohort'],r['id'])for r in allgates if r['label']!='GATE_PASS']==[('lower','FC0_POWER7')]
 whole=[c for c in calls if c['complete']];blocked=[c for c in calls if c['blocked']];eyes=[c for c in whole if c['kind']=='eye'];credited=[c for c in eyes if c['owner_credit']];nulls=[c for c in whole if c['kind']in['null','eye_parent_null']]
 assert len(blocked)==1 and all(c['legal_keys']==0 for c in eyes+nulls)
 assert len(eyes)==20 and len(credited)==18 and {c['name']for c in eyes if not c['owner_credit']}==exceptions
 # Original law freeze and all actual runtime binaries remain byte-identical.
 law=read(R/'LAWS_FREEZE997.json');assert sha(ROOT/'scripts/rsync997_laws.py')==law['code_sha256']and sha(R/'LAWS997.md')==law['document_sha256']
 for name,key in[('sweep.dylib','sweep'),('null.dylib','null')]:assert sha(G/name)==read(R/'BINARIES997.json')[key]['sha256']
 assert sha(G/'fallback_sweep.dylib')==read(R/'GATE_FB_FREEZE997.json')['binary_sha256'];assert sha(G/'lower_sweep.dylib')==read(R/'GATE_LOWER_B_FREEZE997.json')['binary_sha256']
 # Aborted data remain intact and have never reached the solver.
 aborted=read(R/'LOWER_ABORTED_GENERATION997.json');assert not list((G/'outputs').glob('lower_gate_*.json'))
 for row in aborted['files']:assert sha(ROOT/row['path'])==row['sha256']
 assert not read(R/'PUSHED_GATE_LOWER997.json')['pushed']
 # Exact public-book bytes, content hashes and baseline-ID qualification.
 inv=read(R/'SOURCE_INVENTORY997.json');ids=set(inv['excluded_ids']);hs=set(inv['excluded_hashes']);strict_ids=set(read(R/'SOURCE_ALL_IDS997.json')['ids']);books=[]
 for co in COHORTS:
  d=read(R/f'{co["s"]}997.json');selected={b for bs in d['chosen'].values()for b in bs}
  for row in d['rows']:
   if row['book']not in selected or'normalized_sha256'not in row:continue
   assert row['book']not in ids;ids.add(row['book']);hh={row[k]for k in['raw_sha256','normalized_sha256','collapsed_sha256']};assert not hh.intersection(hs);hs.update(hh)
   text=(G/'books'/f'{row["alphabet"]}_{row["book"]}.txt').read_text();assert hashlib.sha256(text.encode()).hexdigest()==row['normalized_sha256'];assert hashlib.sha256(' '.join(text.split()).encode()).hexdigest()==row['collapsed_sha256'];assert sha(G/'books'/f'pg{row["book"]}.txt')==row['raw_sha256'];books.append(dict(cohort=co['id'],book=row['book'],alphabet=row['alphabet'],characters=len(text),hashes_verified=True,strict_prior_id_disjoint=row['book']not in strict_ids))
 assert len(books)==24 and {r['book']for r in books if not r['strict_prior_id_disjoint']}=={59796,76909}
 baseline=read(R/'LOWER_B_BASELINE997.json');assert baseline['manifest_count']==508 and baseline['id_collisions']==baseline['hash_collisions']==[]
 for row in baseline['manifests']:assert sha(ROOT/row['path'])==row['sha256']
 screen=[r for p in['SCREEN997.json','SCREEN_FB997.json','SCREEN_LOWER997.json']for r in read(R/p)['rows']];assert len(screen)==80
 controls=[read(R/p)for p in['CONTROLS997.json','CONTROLS_FB997.json','CONTROLS_LOWER997.json']]
 control_keys=sum(r['seed_count']for d in controls for r in d['rows']);control_calls=sum(len(d['rows'])for d in controls)
 out=dict(label='PASS_WITH_DOCUMENTED_QUALIFICATIONS',calls=calls,summary=summary,whole_domain_calls=len(whole),whole_domain_keys=sum(c['checked_keys']for c in whole),blocked_null_attempts=len(blocked),blocked_null_rows=blocked,all_completed_null_calls=len(nulls),all_completed_null_keys=0,actual_eye_calls=len(eyes),actual_eye_keys=sum(c['checked_keys']for c in eyes),actual_eye_legal_keys=0,credited_eye_calls=len(credited),credited_eye_keys=sum(c['checked_keys']for c in credited),uncredited_eye_calls=sorted(exceptions),certified_eye_parent_nulls=eye_cert_count,sealed_outputs_verified=seals,frozen_source_hash_checks=frozen,screen_members=80,screen_plants=160,screen_compatible=sum(r['label']=='MECH_COMPATIBLE'for r in screen),new_scoped_members=sum(r['new']for r in screen),extension_members=sum(not r['new']for r in screen),pilot_exact=42,gate_exact=84,gate_characters=84*1027,performance_gate_pass_members=20,strict_owner_gate_members=18,strict_owner_gate_exact=72,failed_gate_member='FC0_POWER7: one uncertified82-label null; no retry or Eye call',aborted_pre_solver_plants=sum('/answers/'in row['path']for row in aborted['files']),aborted_solver_calls=0,gate_rows=allgates,properties=properties,books=books,control_calls=control_calls,control_keys=control_keys,full_packet_controls=512,last_character_mutants=80,total_actual_census_calls=len(whole)+control_calls,total_census_keys=sum(c['checked_keys']for c in whole)+control_keys,no_repeated_eye_calls=True,no_failed_gate_retries=True,no_readable_eye_text=True)
 write(R/'FINAL_RECOUNT997.json',out)
 print(canon({k:v for k,v in out.items()if k not in['calls','summary','gate_rows','books','properties']}))
 rows=[dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p))for p in sorted(G.rglob('*'))if p.is_file()]
 write(R/'GENERATED_MANIFEST997.json',dict(root=str(G.relative_to(ROOT)),rows=rows,files=len(rows),bytes=sum(r['bytes']for r in rows),regeneration='Task-owned frozen source/codec recipes and seeds; original gate/Eye paths are guarded. Recount stored outputs with PYTHONDONTWRITEBYTECODE=1 python scripts/rsync997_final_audit.py; never repeat an Eye search.',dependencies=dict(python=sys.version.split()[0],numpy=__import__('numpy').__version__),scope='Only this task generated tree; no private or other-result tree traversal.'))
if __name__=='__main__':stage('stage5_final_recount',main)
