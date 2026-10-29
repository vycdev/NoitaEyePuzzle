"""Deterministic final tables for sealed records; no input-dependent selection."""
import csv,json
from pathlib import Path
import study350 as s

def splits(rows):
 out={}
 for name in ['en','fi']+sorted({str(q['book']) for q in rows}):
  v=[q for q in rows if q['language']==name or str(q['book'])==name]
  if v:out[name]=s.signs(v)
 return out

def render(groups,dest,tag):
 dest=Path(dest);tables={};lines=[]
 for family,rows in groups.items():
  tables[family]={'cells':s.aggregate(rows),'signs':s.signs(rows),'splits':splits(rows)}
  for q in sorted(rows,key=lambda r:(r['trial'],r['arm'],r['null'])):
   v=q['measurement'];z=v['returns'];f=v['structure'];c=v['card']
   lines.append({'family':family,'trial':q['trial'],'book':q['book'],'language':q['language'],'arm':q['arm'],'control':'null' if q['null'] else 'original','E8_num':z['E8'][0] if z['E8'] else '', 'E8_den':z['E8'][1] if z['E8'] else '', 'S2':z['S2'],'floors':'/'.join(str(int(f['hits'][k])) for k in s.floors350.LIMIT),'joint':int(f['joint']),'doubles':c['doubles'],'full_suffix13':sum(n for k,n in z['full_histogram'].items() if int(k)>=13),'d24_opportunities':z['d24_opportunities'],'d24_masks':z['d24_masks'],'marginals155':json.dumps(z['marginals155'],separators=(',',':')),'card':json.dumps(c,sort_keys=True,separators=(',',':'))})
 s.dump(dest/(tag+'_summary.json'),tables)
 with (dest/(tag+'_cases.csv')).open('w',newline='') as f:
  cols=['family','trial','book','language','arm','control','E8_num','E8_den','S2','floors','joint','doubles','full_suffix13','d24_opportunities','d24_masks','marginals155','card'];w=csv.DictWriter(f,fieldnames=cols,lineterminator='\n');w.writeheader();w.writerows(lines)
 return tables
