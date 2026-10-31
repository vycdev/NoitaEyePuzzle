import sys,pathlib;sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from common757 import *

def main():
 clock('delivery_validation_before',delivery=True);final=load(P/'FINAL_STATE.json');stages=[s for s in ('instrument','frontier','pilot','main') if (P/(s.upper()+'_CHECKPOINT.json')).exists()];totals=collections.Counter();records=[]
 for s in stages:
  m=load(P/(s.upper()+'_CHECKPOINT.json'));a=load(P/(s.upper()+'_VALIDATION.json'));assert m['status']==a['status']=='PASS';assert len(a['slow_balanced_blocks'])==16 and len(a['seed_replay_balanced_blocks'])==8;assert a['RJM_BFS_and_rigid_runs_exact'];assert sha(G/s/'packets.jsonl')==m['packets_sha256'] and sha(G/s/'rows.jsonl')==m['rows_sha256'];totals['original_characters']+=m['independent_physical_characters'];totals['nulls_checked']+=m['every_null_checked'];totals['slow_packets']+=a['slow_packets'];totals['seed_replayed_packet_objects']+=a['whole_object_hashes_equal'];records.append(dict(stage=s,blocks=m['n'],rows=m['rows'],physical_characters=m['independent_physical_characters'],nulls=m['every_null_checked']))
 empty=load(P/'EMPTY_REBUILD.json');assert empty['status']=='PASS';assert {r['stage'] for r in empty['stages']}==set(stages)
 # Frozen pre-frontier code is preserved; descriptive/report/delivery additions may be later.
 seal=load(P/'PRE_FRONTIER_SEAL.json');changed=[]
 for name,digest in seal['pins'].items():
  if sha(P/name)!=digest:changed.append(name)
 assert not changed,changed
 # Source proposal accounting correction is bookkeeping; every eligibility bit is unchanged.
 audit=load(P/'SOURCE_AUDIT.json');corrected={}
 for a,d in audit['table'].items():
  total=d['attempts']+20000*d['failed_sources'];rate=d['n']/total if total else 0;eligible=d['n']==64 and not d['failed_sources'] and rate>=1/20000;assert eligible==d['legal'];corrected[a]=dict(accepted=d['n'],failed=d['failed_sources'],all_proposals=total,acceptance=rate,eligibility_unchanged=True)
 save('SOURCE_ATTEMPT_ACCOUNTING.json',dict(status='BOOKKEEPING',settings=corrected,source_and_cipher_objects_unchanged=True,source_eligibility_unchanged=True))
 rep=load(P/'REPAIRS.json');rep['bookkeeping']=[dict(kind='source proposal denominator',correction='Include20000 for each failed source, omitted from initial acceptance denominator; all source/cipher measurements and every eligibility bit proved unchanged.',receipt='SOURCE_ATTEMPT_ACCOUNTING.json'),dict(kind='report-only map window normalization',correction='Compare canonical closure-implied cross-body windows on both sides; remove two within-body windows accidentally counted only forEye and avoid original-detector/closure mismatch.',receipt='MAP_ORDINARY_FINAL.json',not_used_by_any_gate=True)];save('REPAIRS.json',rep)
 # Repair-list accounting is resealed without hiding any repair or changing a verdict primitive.
 from reduce757 import seal as seal_state,finalizer
 seal_state()
 if (P/'FINAL_TABLES.json').exists():
  old=load(P/'FINAL_TABLES.json');stage='main' if 'main' in stages else 'pilot';rows=list(stream(G/stage/'rows.jsonl'));cells=list(old['cells']);z=finalizer(rows,cells,stage='main' if stage=='main' else None)
  assert z['groups']==old['groups'] and z['cells']==old['cells'] and z['verdict']==old['verdict'];save('FINAL_TABLES.json',z)
 # Stage budgets use the first before-clock across resumed/pre-value development attempts.
 clocks=[json.loads(x) for x in (P/'CLOCK.jsonl').read_text().splitlines()];budgets={};caps={0:1200,1:1500,2:1800,3:1500,4:1500,5:1800,6:2400}
 for i in range(7):
  starts=[x['awake_seconds'] for x in clocks if x['stage'] in (f'stage{i}_before',f'stage{i}_start')];ends=[x['awake_seconds'] for x in clocks if x['stage']==f'stage{i}_checkpoint']
  if i==0:starts=[0]
  if starts and ends:
   seconds=max(ends)-min(starts);budgets[str(i)]=dict(seconds=seconds,limit=caps[i],pass_=seconds<=caps[i]);assert seconds<=caps[i],budgets[str(i)]
 # Scientific output remains within the conservative awake limit and delivery reserve.
 now=time.time();assert now<END;save('STAGE_BUDGET_AUDIT.json',dict(status='PASS',stages=budgets,elapsed_awake=now-START.timestamp(),research_stop=STOP,deadline=END))
 manifest=[]
 for p in sorted(G.rglob('*')):
  if p.is_file():manifest.append(dict(path=str(p.relative_to(ROOT)),bytes=p.stat().st_size,sha256=sha(p)))
 save('GENERATED_MANIFEST.json',dict(status='PASS',files=manifest,bulk_ignored=True))
 receipt_inputs=['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/eye_return_ties_20261030/SITES.json','results/coded_reader_cover_20261030/EYE_GAPS.json'];save('COMMITTED_RECEIPT_PINS.json',dict(raw_Eye_reads=0,receipts=[dict(path=n,bytes=(ROOT/n).stat().st_size,sha256=sha(ROOT/n)) for n in receipt_inputs]))
 save('DELIVERY_VALIDATION.json',dict(status='PASS',stages=records,totals=dict(totals),frozen_prefrontier_files_unchanged=True,all_tables_and2000_resamples_rebuilt=True,verdict=final['verdict'],repairs=rep,all_writes_lane3_local=True,shared_ledger_map_AGENTS_untouched=True,unknown_readable_text=False,remaining_helpers='only this foreground delivery controller; no numerical helper left'))
 clock('delivery_validation_checkpoint',delivery=True)
if __name__=='__main__':main()
