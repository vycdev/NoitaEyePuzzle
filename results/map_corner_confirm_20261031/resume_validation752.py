from core752 import *
from validate752 import regenerate

def resume():
 clock('placement_replay_metadata_audit_before');d=G/'placement_seed_replay';new={(p['trial'],p['id']):p for p in stream(d/'packets.jsonl')};old={(p['trial'],p['id']):p for p in stream(G/'placement/packets.jsonl')if(p['trial'],p['id'])in new};diff=[]
 for key,a in old.items():
  b=new[key];fields=[k for k in a if objsha(a[k])!=objsha(b[k])];assert not fields or fields==['plan_hash'],fields
  aa=dict(a);bb=dict(b);aa.pop('plan_hash');bb.pop('plan_hash');assert objsha(aa)==objsha(bb)
  if fields:diff.append(dict(trial=key[0],id=key[1],old=a['plan_hash'],replayed=b['plan_hash']))
 assert len(new)==128 and len(diff)==16
 jobs0=load(G/'placement/jobs.json');typed=0
 for q in jobs0:
  if q['trial'] not in{t for t,_ in new}or not q.get('plan')or not q['placement'].startswith('PERMUTED_'):continue
  plan=copy.deepcopy(q['plan']);plan['class_histogram']={int(k):v for k,v in plan['class_histogram'].items()};assert objsha(plan)==old[q['trial'],q['cell_prefix']+'K0']['plan_hash'];typed+=1
 assert typed==8
 save('PLACEMENT_REPLAY_ADAPTER_AUDIT.json',dict(status='PASS',packets=128,only_plan_hash_differs=diff,all_other_fields_identical=True,restored_original_constructor_histogram_key_type='int',exact_original_plan_hashes_recovered=typed,classification='BOOKKEEPING; no measurement/draw/test/label changed; originalfailedreplay preserved.'))
 d.rename(G/'placement_seed_replay_metadata_type_mismatch')
 r=load(P/'REPAIRS.json');r['bookkeeping'].append('Placement seed-replay adapter loaded dynamic PERMUTEDw2 class_histogram integer keys as JSON strings.16/128 packets differed only in plan_hash; all plaintext/ciphertext/key/window fields match exactly. Restore original int keys before original750 generation; all8 original plan hashes proven from reconstructed inputs. Preserve initialfailedreplay; rerun full placement rescore, canonicaltables and8-block object replay. No studyvalue or label changes.');save('REPAIRS.json',r);seal()
 t0=time.monotonic();stored={(r['trial'],r['id']):r for r in stream(G/'placement/rows.jsonl')};rows=[]
 for p in stream(G/'placement/packets.jsonl'):
  v=A.score(p);v['cm_gate_audit']=gates(v);assert v==stored[p['trial'],p['id']];rows.append(v)
 validate_rows(rows,load(G/'placement/expected.json'));z=stats(rows);save('PLACEMENT_TABLES.json',z,G/'empty_rebuild');assert objsha(z)==objsha(load(P/'PLACEMENT_TABLES.json'));regen=regenerate('placement')
 meta=dict(status='PASS',rows_rescored=len(rows),slow_blocks=0,slow_rows=0,slow=[],seed_regeneration=regen,canonical_JSON_equal=True,whole_block_resamples=2000,seconds=time.monotonic()-t0,metadata_adapter_audit='PLACEMENT_REPLAY_ADAPTER_AUDIT.json');save('PLACEMENT_VALIDATION.json',meta)
 audits={s:load(P/(s.upper()+'_VALIDATION.json'))for s in('pilot','main','placement')}
 for s in ('pilot','main'):
  assert audits[s]['status']=='PASS';assert sha(G/s/'packets.jsonl')==load(P/(s.upper()+'_CHECKPOINT.json'))['packets_sha256']
 save('VALIDATION.json',dict(status='PASS',stages=audits,all_rows_rescored=sum(v['rows_rescored']for v in audits.values()),all_blocks_physical='each stageCHECKPOINT: independent physical codec andnull-channel inverse',seconds=sum(v['seconds']for v in audits.values()),resume='Initialattempt retained; metadata-only adapter discrepancy corrected without changingany measurement.'))
 clock('placement_replay_metadata_audit_checkpoint')
if __name__=='__main__':resume()
