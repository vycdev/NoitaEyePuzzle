import json,sys,time,collections
from pathlib import Path
import runner345 as R,report345 as P
R.clock('historical recount start');t=time.monotonic();q=Path('/Users/vycdev/code/NoitaEyePuzzle-lane3/results/marathon21_source_law_13run_20261029/generated/screen_packets.jsonl');auth=json.loads((R.P/'HISTORICAL_AUTH.json').read_text());assert auth['matches_both_seal_and_manifest'];rows=[json.loads(s) for s in q.read_text().splitlines()];ids=list(dict.fromkeys(r['trial'] for r in rows));assert len(ids)==16 and len(rows)==384
# The authenticated stream is copied only into the owned ignored directory.
p=R.G/'historical_packets.jsonl';p.write_bytes(q.read_bytes());r=R.process(p,ids,'historical');P.render('historical');old=json.loads((R.ROOT/'results/marathon21_source_law_13run_20261029/SCREEN.json').read_text())['cells'];diff=[]
def eq(a,b,path):
 if isinstance(a,(float,int)) and not isinstance(a,bool) and isinstance(b,(float,int)) and not isinstance(b,bool):return abs(a-b)<=1e-9*max(1,abs(a),abs(b))
 if isinstance(a,dict) and isinstance(b,dict):return all(k in b and eq(v,b[k],path+'/'+str(k)) for k,v in a.items())
 if isinstance(a,list) and isinstance(b,list):return len(a)==len(b) and all(eq(x,y,path) for x,y in zip(a,b))
 return a==b
for arm,o in old.items():
 n=r['cells'][arm]
 for k,v in o.items():
  if k not in n or not eq(v,n[k],k):diff.append({'arm':arm,'field':k,'old':v,'new':n.get(k)})
out={'records':len(rows),'groups':len(ids),'physical_characters':r['physical_chars'],'compared_arms':len(old),'differences':diff,'floor_max_offsets':{a:c['six_floors']['max_offsets'] for a,c in r['cells'].items()},'elapsed_seconds':time.monotonic()-t};R.dump(R.P/'HISTORICAL_COMPARISON.json',out);R.clock('historical recount checkpoint')
