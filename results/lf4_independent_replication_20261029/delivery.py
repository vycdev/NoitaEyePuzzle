"""Compact non-binding receipt from sealed, already validated records."""
import csv,json,statistics
from pathlib import Path
import postseal_validate as adapter
from postseal_validate import pipeline
from study import sha
from floors import LIMIT
O=Path(__file__).resolve().parent;G=O/'generated'
seal=json.loads((O/'CLOSED_SEAL.json').read_text());assert sha(G/'main_closed.jsonl')['sha256']==seal['closed']['sha256']
rows=[pipeline.json.loads(s) for s in (G/'main_closed.jsonl').read_text().splitlines()]
assert all(pipeline.digest(x['row'])==x['sha256'] for x in rows)
header=['trial','language','arm','control','six_floors','joint','b','C6','S2','E8_numerator','E8_denominator','F_early','F_late','log_rate_slope','R_early_over_R_flat','Lmax','N4','N8','RF','run13_count','template_hits','eligible_pairs','null_accepted','null_free','null_changed']
with (O/'CASES.csv').open('w',newline='') as f:
 w=csv.writer(f,lineterminator="\n");w.writerow(header)
 for x in rows:
  q=x['row'];m=q['metrics'];r=m['returns'];s=m['structure'];sc=m['scalars'];e=r['E8'] or [None,None];i=q.get('null_info',{})
  w.writerow([q['trial'],q['language'],q['arm'],q['control'],''.join('1' if s['hits'][k] else '0' for k in LIMIT),s['joint'],sc['b'],sc['C6'],r['S2'],*e,*r['marginals155'],r['Lmax'],r['N4'],r['N8'],r['RF'],r['run13'],r['templates'],r['eligibility'],i.get('accepted'),i.get('free_positions'),i.get('changed_positions')])
ns=[x['row']['null_info'] for x in rows if x['row']['control']]
result={k:{'min':min(z[k] for z in ns),'median':statistics.median(z[k] for z in ns),'max':max(z[k] for z in ns)} for k in ['accepted','free_positions','changed_positions']};result['count']=len(ns);result['proposal_count_each']=2048
(O/'NULL_SUMMARY.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result,indent=2))
