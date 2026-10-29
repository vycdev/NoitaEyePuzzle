import json,math
from pathlib import Path
P=Path(__file__).resolve().parent;G=P/'generated'
s=[json.loads(x) for x in (G/'main_scores.jsonl').open()];z=json.loads((P/'SUMMARY.json').read_text());bad=[];checks=0
for arm in ['TB3','FA16','RA12']:
 for lang in ['all','en','fi']:
  rows=[x for x in s if x['id']==arm and (lang=='all' or x['language']==lang)]
  for k in ['S2','E8','early','late','slope','ratio']:
   vals=sorted(float('inf') if x[k]=='+inf' else x[k] for x in rows if x[k] is not None);n=len(vals);got=z['cells'][arm][lang][k]
   if not n:continue
   med=(vals[(n-1)//2]+vals[n//2])/2;lo=vals[math.ceil(.025*n)-1];hi=vals[math.ceil(.975*n)-1]
   exp=[med,lo,hi];act=[got['median'],*got['central95']];act=[float('inf') if x=='+inf' else x for x in act]
   if any(not math.isclose(a,b,abs_tol=1e-9,rel_tol=1e-10) for a,b in zip(exp,act)):bad.append(f'{arm}/{lang}/{k}')
   checks+=1
assert not bad,bad
(P/'QUANTILE_AUDIT.json').write_text(json.dumps({'status':'PASS','checks':checks,'mismatches':bad,'method':'independent sorted values, medians and nearest-rank endpoints'},indent=2)+'\n')
