"""Rebuild every delivered main table from sealed rows in a new owned directory."""
import json,csv,sys
from pathlib import Path
import postseal_validate
from postseal_validate import pipeline
from study import enrich,sha,clock
from floors import LIMIT
O=Path(__file__).resolve().parent;G=O/'generated'
def main():
 clock('clean_rebuild_start',reserve=1200);tag=sys.argv[1] if len(sys.argv)>1 else 'tables_rebuilt'
 if not tag.replace('_','').isalnum():raise ValueError('invalid tag')
 dest=G/tag;dest.mkdir(exist_ok=False)
 seal=json.loads((O/'CLOSED_SEAL.json').read_text());p=G/'main_closed.jsonl';assert sha(p)['sha256']==seal['closed']['sha256']
 ids=json.loads((O/'STUDY_SEAL.json').read_text())['main_ids'];expected=[(t,a,c) for t in ids for a in ('LF4','K0','TB3') for c in (False,True)]
 rows=pipeline.validate(p,expected);result=enrich({'cells':pipeline.summarize(rows),'signs':pipeline.signs(rows)},rows)
 norm=json.loads(json.dumps(result,allow_nan=False));assert norm==json.loads((O/'MAIN.json').read_text());(dest/'MAIN.json').write_text(json.dumps(norm,indent=2,allow_nan=False)+'\n')
 header=['trial','language','arm','control','six_floors','joint','b','C6','S2','E8_numerator','E8_denominator','F_early','F_late','log_rate_slope','R_early_over_R_flat','Lmax','N4','N8','RF','run13_count','template_hits','eligible_pairs','null_accepted','null_free','null_changed']
 with (dest/'CASES.csv').open('w',newline='') as f:
  w=csv.writer(f,lineterminator="\n");w.writerow(header)
  for q in rows:
   m=q['metrics'];r=m['returns'];s=m['structure'];sc=m['scalars'];e=r['E8'] or [None,None];i=q.get('null_info',{})
   w.writerow([q['trial'],q['language'],q['arm'],q['control'],''.join('1' if s['hits'][k] else '0' for k in LIMIT),s['joint'],sc['b'],sc['C6'],r['S2'],*e,*r['marginals155'],r['Lmax'],r['N4'],r['N8'],r['RF'],r['run13'],r['templates'],r['eligibility'],i.get('accepted'),i.get('free_positions'),i.get('changed_positions')])
 assert sha(dest/'CASES.csv')['sha256']==sha(O/'CASES.csv')['sha256'];assert sha(dest/'MAIN.json')['sha256']==sha(O/'MAIN.json')['sha256']
 print('MAIN.json and CASES.csv identical from sealed records',flush=True);clock('clean_rebuild_complete')
if __name__=='__main__':main()
