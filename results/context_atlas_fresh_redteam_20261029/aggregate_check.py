"""Independent grouped aggregation and retained language/book strata."""
import json,math,statistics,collections
from pathlib import Path
p=Path(__file__).parent; rows=[json.loads(x) for x in (p/'generated/fresh_scores.jsonl').read_text().splitlines()];summary=json.loads((p/'SUMMARY.json').read_text());groups=collections.defaultdict(list)
for r in rows:groups[(r['model'],r['control'])].append(r)
assert sum(map(len,groups.values()))==192 and len(groups)==6
for (model,control),items in groups.items():
 key=model+('_control' if control else '');saved=summary['summary'][key]; assert len(items)==32
 for field in ('b','C6','S2','E8'):
  vals=sorted(r['scalars'][field] for r in items if r['scalars'][field] is not None);record=saved['scalars'][field];n=len(vals)
  assert record=={'n':n,'missing':32-n,'median':statistics.median(vals) if n else None,'central95':[vals[math.ceil(.025*n)-1],vals[math.ceil(.975*n)-1]] if n else None}
 for name in saved['floors']:assert saved['floors'][name]==sum(bool(r['structure']['hits'][name]) for r in items)
 assert saved['unknown_closures']==sum(r['structure']['closure_status']=='UNKNOWN' for r in items)
 assert saved['triangle_vetoes']==sum(bool(r['structure']['triangle_failures']) for r in items)
lookup={(r['trial'],r['model'],r['control']):r for r in rows};paired={}
for model in ('AC3','DC3'):
 for control in (False,True):
  items=groups[model,control];differences=[];strata=collections.defaultdict(list)
  for r in items:
   ref=lookup[r['trial'],'TB3',control]['scalars']['E8'];val=r['scalars']['E8'];v=None if val is None or ref is None else ref-val
   if v is not None:
    differences.append(v);strata['language:'+r['language']].append(v);strata['book:'+str(r['book']['id'])].append(v)
  d={'mean':statistics.mean(differences),'median':statistics.median(differences),'positive':sum(v>1e-12 for v in differences),'negative':sum(v< -1e-12 for v in differences),'ties':sum(abs(v)<=1e-12 for v in differences),'missing':32-len(differences)}
  key=model+('_control' if control else '');assert d==summary['paired_E8'][key]
  paired[key]={k:{'n':len(v),'mean':statistics.mean(v),'median':statistics.median(v),'positive':sum(x>1e-12 for x in v),'negative':sum(x< -1e-12 for x in v),'ties':sum(abs(x)<=1e-12 for x in v)} for k,v in sorted(strata.items())}
out={'status':'PASS','rows':len(rows),'summary_recomputed':True,'language_and_book_paired_E8':paired}
(p/'AGGREGATION_CHECK.json').write_text(json.dumps(out,indent=2)+'\n');print('independently aggregated all 192 rows and all paired differences')
