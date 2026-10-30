"""Post-run read-only cross-check and bulk inventory; no historical payload reads."""
import json,hashlib
from pathlib import Path
import factory as F,pipeline as P
D=Path(__file__).resolve().parent;G=D/'generated'
P.clock('closeout reconstruction and manifest')
qs=P.rows(G/'pilot/packets.jsonl')+P.rows(G/'remaining/packets.jsonl');ss=P.rows(G/'pilot/scores.jsonl')+P.rows(G/'remaining/scores.jsonl')
qq=P.rows(G/'rebuild/packets.jsonl');tt=P.rows(G/'rebuild/scores.jsonl')
assert F.canonical(qs)==F.canonical(qq) and F.canonical(ss)==F.canonical(tt)
a=json.loads((D/'PILOT_COMPARISON.json').read_text());b=json.loads((D/'REMAINING_COMPARISON.json').read_text());r=json.loads((D/'REBUILD_COMPARISON.json').read_text());summary=json.loads((D/'SUMMARY_COMPARISON.json').read_text())
assert a['rows']+b['rows']==r['rows'] and summary['summary']==P.summary(tt)
assert P.scientific_report('MATCH',qs,ss,dict(rows=a['rows']+b['rows']))==(G/'rebuild/report.md').read_text()
assert all(x['status']=='MATCH' for x in (a,b,r,summary))
P.save(D/'CLOSEOUT.json',dict(status='MATCH',packets_scores_and_metadata=True,comparison_rows=True,numerical_summary=True,scientific_prose=True,selected_carriers_reexported=True,semantic_differences=0,representation_differences=len(a['representation_differences'])+len(b['representation_differences']),rebuild_representation_differences=len(r['representation_differences'])))
P.clock('closeout reconstruction checkpoint')
P.save(D/'GENERATED_MANIFEST.json',dict(files=P.inventory(G)))
