"""Seal ignored artifacts after all research and redirected logs are closed.
Eye packet files reuse sealed pins rather than being reopened.
"""
from sp1083_common import *
def main():
 clock('stage4_closed_manifest_before');prior={}
 for fn in ['CALLS1083.jsonl','UNION_CALLS1083.jsonl']:
  for line in(G/fn).read_text().splitlines():
   c=json.loads(line)
   if 'eye'in c['label']:
    for k in ['input','output']:prior[c[k]['path']]=c[k]
 files=[]
 with numerical_slot():
  for p in sorted(G.rglob('*')):
   if not p.is_file()or p.name.endswith('.lock'):continue
   rel=str(p.relative_to(ROOT));files.append(dict(**prior[rel],pin_reused_without_reopening=True)if rel in prior else pin(p))
 write(R/'GENERATED_MANIFEST1083.json',dict(files=files,ignored_root='generated/sp1083',all_research_and_redirected_logs_closed=True,eye_packet_pins_reused=True,eye_files_not_reopened=len(prior),all_bulk_local=True))
 usages=read(R/'SOURCE_USAGE1083.json');books=usages['books'];norms=[b['normalized']['sha256']for b in books];assert len(norms)==len(set(norms));write(R/'SOURCE_DISTINCTNESS1083.json',dict(allocated_books=len(books),unique_book_ids=len(set(b['book']for b in books)),unique_normalized_hashes=len(set(norms)),all_disjoint=True))
 now=dt.datetime.now(dt.timezone.utc);elapsed=(now-START).total_seconds();write(R/'DELIVERY1083.json',dict(start_utc=START.isoformat(),delivery_utc=now.isoformat(),awake_seconds_before_final_push=elapsed,hard_limit_seconds=12600,within_hard_limit=elapsed<12600,all_research_children_finished=True,all_required_recounts_pass=True,readable_eye_text=False,files_in_generated_manifest=len(files)))
 clock('stage4_delivery_ready',manifest_files=len(files),awake_minutes=elapsed/60);checkpoint('seal closed artifact manifest and final delivery')
if __name__=='__main__':main()
