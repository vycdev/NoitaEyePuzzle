print('780_BUNDLE_ENTRY',flush=True)
import faulthandler
faulthandler.enable()
import sys,pathlib
sys.path.insert(0,str(pathlib.Path(__file__).resolve().parent))
from runtime780 import *
def streaming_sha(p):
 h=hashlib.sha256()
 with p.open('rb')as f:
  for b in iter(lambda:f.read(4*1024*1024),b''):h.update(b)
 return h.hexdigest()
def main():
 clock('delivery_bundle_before',delivery=True);assert read(D/'VALIDATION.json')['passed'];assert read(D/'ALL_VERDICT_REBUILD.json')['passed'];events=list(rows(D/'CLOCK.jsonl'));stages={}
 for name,start,end,nominal in [('stage0','stage0_before','stage0_checkpoint',900),('stage1','stage1_before','stage1_checkpoint',1500),('stage2','stage2_before','stage2_checkpoint',1200),('stage3','stage3_before','stage3_checkpoint',900),('stage4_with_report','stage4_before','report_checkpoint',6600),('validation','validation_before','final_audit_complete',1200)]:
  a=[x for x in events if x['stage']==start];b=[x for x in events if x['stage']==end];stages[name]=dict(start_utc=a[0]['utc'],end_utc=b[-1]['utc'],charged_seconds=b[-1]['awake_seconds']-a[0]['awake_seconds'],nominal_seconds=nominal)if a and b else dict(status='NOT_RUN')
 budget=dict(start_utc=START.isoformat(),deadline_utc=(START+datetime.timedelta(hours=4)).isoformat(),stages=stages,elapsed_at_bundle=(datetime.datetime.now(datetime.timezone.utc)-START).total_seconds(),delivery_reserve_seconds=1500,awake_equals_UTC_elapsed_by_owner_never_sleeping_Mac=True,failed_key_launch_included_in_stage4=True,no_cell_cut_short=True,shrink=read(D/'MAIN_ALLOCATION.json')['shrink']);assert budget['elapsed_at_bundle']<14400;save('BUDGET_AUDIT.json',budget)
 files=[];total=0
 for p in sorted(G.rglob('*')):
  if not p.is_file():continue
  rel=p.relative_to(G)
  if any(x in ['tmp','cache']for x in rel.parts)or p.name.endswith('.log')or p.name=='STATE_FOR_CONTINUATION.md':continue
  n=p.stat().st_size;total+=n;files.append(dict(path=str(p.relative_to(ROOT)),bytes=n,sha256=streaming_sha(p),read_only_dependency_symlink=str(p.resolve())if p.is_symlink()else None))
 save('GENERATED_MANIFEST.json',dict(total_bytes=total,files=files,scope='Scientific bulk, serialized fixtures, canonical rebuilds, preserved interrupted key objects and finalized native receipts. Mutable launcher logs/tmp/cache/working-state notes excluded. Every historical777bulk stream remains read-only and is not copied.',hash_method='streaming SHA256,4MiB chunks',reproduction='REPRODUCE.md',python=sys.version,numpy=np.__version__))
 receipt_names=['results/repeat_map_20261029/EYE_REPEAT_MAP.json','results/coded_input_deck_20261030/PASSAGE_POSITIONS.json','results/eye_return_ties_20261030/SITES.json','results/coded_reader_cover_20261030/EYE_GAPS.json','results/gap_parity_signature_20261030/EYE_PLACEMENTS_710.json'];save('AUTHORIZED_RECEIPT_PINS.json',dict(raw_Eye_read=False,files={p:sha(ROOT/p)for p in receipt_names}))
 checkpoint('delivery_bundle',passed=True,manifest_files=len(files),bulk_bytes=total)
if __name__=='__main__':main()
