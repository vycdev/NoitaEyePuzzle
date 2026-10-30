"""Archived max-offset field is descriptive only and never gates a carrier."""
import json,collections,datetime
from census693 import D,SRC
counts=collections.defaultdict(collections.Counter);n=0
for line in open(SRC/'rows.jsonl'):
 r=json.loads(line);n+=1
 for scope in ('all',r['language']):counts[(scope,r['id'])][str(r['max_offsets'])]+=1
assert n==45056
z={s:{a:dict(sorted(c.items(),key=lambda kv:int(kv[0]))) for (scope,a),c in counts.items() if scope==s} for s in ('all','en','fi')}
(D/'OFFSET_REPORT.json').write_text(json.dumps({'status':'REPORT_ONLY','source':'archived numeric max_offsets; no threshold applied','histograms':z,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n');print(json.dumps({'count':n,'status':'PASS'}))
