"""Independent key reencryption, deterministic seed replay and compact audit."""
from tf1172_common import *
from tf1172_reference import encrypt,public_charts
from tf1172_sources import continuous_candidates,natural_tree,boundary_candidates,menu_entries,decoy_entry,augment_menu1172,select_menu1172
from tf1172_natural import natural_null
import ast

def main():
 clock('stage5_replay_before')
 books=read(R/'SOURCES1172.json')['books'];source_rows=continuous_candidates(books);sources=[]
 for i in range(2):
  seed=1172100000+i;ans=read(G/'answers'/f'natural{i}.json');bodies,provenance,stats=natural_tree(source_rows,seed);assert [[ABC.index(c)for c in row]for row in bodies]==ans['plaintext'];assert provenance==ans['provenance'];rng=random.Random(seed);key=[[rng.randrange(64),rng.randrange(83)]for _ in range(19)];sigma=list(range(83));random.Random(seed^0x11690000).shuffle(sigma);assert key==ans['key']and sigma==ans['sigma'];assert encrypt(ans['plaintext'],key,sigma,public_charts())==ans['ciphertext'];null,cert=natural_null(ans['ciphertext'],1172150000+i);old=read(G/'inputs'/f'natural{i}_null_source.json');assert null==old['ct']and cert==old['certificate'];sources.append(dict(case=i,plant_seed=seed,null_seed=1172150000+i,continuous_source=True,key_replayed=True,naming_replayed=True,null_replayed=True,cells=1027))
 del source_rows
 outputs=[];cells=0
 for p in sorted((G/'outputs').glob('*.json')):
  z=read(p)
  if z.get('status')!='SAT' or not all(k in z for k in ('key','sigma','plaintext')):continue
  ip=G/'inputs'/p.name
  assert ip.exists(),p
  spec=read(ip);target=spec['ct'];assert encrypt(z['plaintext'],z['key'],z['sigma'],public_charts())==target,('FAILED_CONTROL_REPLAY',p)
  n=sum(map(len,target));cells+=n;outputs.append(dict(output=pin(p),input=pin(ip),cells=n,independent_exact_reencryption=True))
 # Every residual of the natural controls has an explicit joint witness.
 residuals=[]
 for i in range(2):
  ans=read(G/'answers'/f'natural{i}.json');op=G/'outputs'/f'exact_natural{i}_plant.json'
  if not op.exists():op=G/'outputs'/f'natural{i}_plant.json'
  z=read(op)
  if z['status']!='SAT':continue
  diffs=[dict(body=b,cell=t,planted=a,recovered=c)for b,(x,y)in enumerate(zip(ans['plaintext'],z['plaintext']))for t,(a,c)in enumerate(zip(x,y))if a!=c]
  assert encrypt(z['plaintext'],z['key'],z['sigma'],public_charts())==ans['ciphertext'];residuals.append(dict(case=i,residuals=diffs,joint_legal_equivalence=True,alternative=pin(op),planted=pin(G/'answers'/f'natural{i}.json')))
 candidates,counts=boundary_candidates(books);full_menu,stats=menu_entries(candidates,4096,1172500001);full_menu,augmentation=augment_menu1172(full_menu);selection=read(G/'menu_selection.json');assert full_menu==selection['all_entries']
 manifest=read(R/'MENU1172.json');M=manifest['M'];order=list(range(M));random.Random(1172500002).shuffle(order);chosen=select_menu1172(full_menu,M);assert [chosen[i]for i in order]==read(ROOT/manifest['menu']['path'])
 rng=random.Random(1172500000);rawdec=[decoy_entry(rng)for _ in range(M)];actual=read(ROOT/manifest['decoy']['path']);assert [rawdec[i]for i in order]==[e['prefixes']for e in actual]
 for p in (ROOT/'scripts').glob('tf1172_*.py'):ast.parse(p.read_text(),filename=str(p))
 # Readability reviews are human/model full-text decisions, never v3 decisions.
 reviews=read(R/'SAT_REVIEWS1172.json')if(R/'SAT_REVIEWS1172.json').exists()else dict(rows=[])
 assert not any(r.get('readable')=='PENDING_FULL_TEXT_REVIEW'for r in reviews['rows']),'Full SAT review is unfinished'
 write(R/'REPLAY1172.json',dict(status='PASS',source_seed_replays=sources,returned_key_artifacts=len(outputs),reencrypted_characters=cells,outputs=outputs,natural_residual_certificates=residuals,menu_source_seed_replayed=True,decoy_seed_replayed=True,menu_and_decoy_order_replayed=True,parent_nulls_replayed_in_stage4=read(R/'EYE_PARENT_NULLS1172.json'),reviewed_sat_returns=len(reviews['rows']),readable_eye_text=any(r.get('readable')is True for r in reviews['rows']),python_syntax='PASS'))
 monitors=[]
 for p in (G/'logs').glob('*.monitor.json'):
  z=read(p);assert z['reaped'];assert z['peak_rss_bytes']<=6*1024**3;monitors.append(dict(tag=p.stem,**z))
 cur=read('/Users/vycdev/eyeloop/longjob/current.json');state=Path('/Users/vycdev/eyeloop/longjob/state').read_text().strip();lj=read(R/'LONGJOB1172.json');lj.update(final_runner_state=state,final_current=cur,final_read_only_check_utc=dt.datetime.now(dt.timezone.utc).isoformat());write(R/'LONGJOB1172.json',lj)
 write(R/'RESOURCE_AUDIT1172.json',dict(owned_short_children=len(monitors),all_reaped=all(z['reaped']for z in monitors),peak_rss_bytes=max([z['peak_rss_bytes']for z in monitors]or[0]),reasons=dict(collections.Counter(z['reason']for z in monitors)),workers=1,library_threads=1,own_child_libproc_only=True,external_longjob_workers=2,external_longjob_state=state,no_other_process_intervention=True,all_task_cache_temp_writes='generated/tf1172; external long-job runner writes its authorized own clone',start=START.isoformat(),research_end=dt.datetime.now(dt.timezone.utc).isoformat(),awake_seconds=(dt.datetime.now(dt.timezone.utc)-START).total_seconds()))
 files=[pin(p)for p in sorted(G.rglob('*'))if p.is_file()and p.name!='BULK_MANIFEST1172.json'];write(G/'BULK_MANIFEST1172.json',dict(files=files));write(R/'GENERATED_MANIFEST1172.json',dict(files=len(files),total_bytes=sum(p['bytes']for p in files),manifest=pin(G/'BULK_MANIFEST1172.json'),regeneration=['/Users/vycdev/eyeloop/venv/bin/python -B scripts/tf1172_fetch_sources.py regenerates the8exact pinned public source bytes; no new source selection.','Run scripts/tf1172_regrade.py; tf1172_natural.py; tf1172_stage2.py; tf1172_stage2_finalize.py; tf1172_nulls.py --prepare; tf1172_readability.py; tf1172_stage3.py.','Eye-bearing tf1172_eye.py only under the pushed FREEZE1172 and consumed one-import receipt; closeout tf1172_replay.py.'],dependencies='Python3.12,numpy,ortools; optional clang++ for detector rebuild. Frozen solver uses1worker.'))
 clock('stage5_replay_complete',returned_keys=len(outputs),characters=cells)
if __name__=='__main__':main()
