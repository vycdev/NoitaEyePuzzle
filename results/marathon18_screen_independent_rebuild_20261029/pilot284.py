#!/usr/bin/env python3
"""Two-group production rehearsal; refuses to authorize main on any failure."""
import datetime,hashlib,json,os,sys,time,copy
from pathlib import Path
from pipeline284 import write,validate,aggregate,pack
from audit284 import check
from finalize284 import finalize

path=Path(sys.argv[1]);destination=Path(sys.argv[2]);start=time.monotonic();rows=[];trials=[]
with path.open() as f:
 for line in f:
  q=json.loads(line);t=q['trial']
  if t not in trials:
   if len(trials)==2:continue
   trials.append(t)
  rows.append(q)
assert len(rows)==10 and {q['language'] for q in rows}=={'en','fi'}
for t in trials:
 group=[q for q in rows if q['trial']==t];assert len({q['id'] for q in group})==5
 assert len({q['source_hash'] for q in group})==1 and len({q['base_key_hash'] for q in group})==1
 assert all(q['pt']==group[0]['pt'] for q in group)
 assert hashlib.sha256(json.dumps(group[0]['pt'],separators=(',',':')).encode()).hexdigest()==group[0]['source_hash']
 base=next(q for q in group if q['id']=='TB3')['key'].copy();base.pop('id');base.pop('H')
 assert hashlib.sha256(json.dumps(base,separators=(',',':')).encode()).hexdigest()==group[0]['base_key_hash']
 for q in group:
  assert all(q['key'][k]==v for k,v in base.items() if not(q['id']=='RA12' and k=='actions'))
  assert list(map(len,q['S']))==[98,102,117,101,136,123,118,119,113]
tb3=next(q for q in rows if q['id']=='TB3')
assert pack(tb3)==pack(copy.deepcopy(tb3))
print('unchanged TB3 repeated measurement PASS',flush=True)
write(rows,destination)
print('writer',round(time.monotonic()-start,3),flush=True)
measurements=validate(destination,rows)
print('validator',round(time.monotonic()-start,3),flush=True)
byid={(q['trial'],q['id']):q for q in rows}
for d in measurements:
 check(byid[(d['trial'],d['id'])],d)
 print('audit',d['id'],d['trial'],round(time.monotonic()-start,3),flush=True)
agg=finalize(rows,destination,Path(str(destination)+'.final'),True)
Path(str(destination)+'.aggregate.json').write_text(json.dumps(agg,indent=2,allow_nan=True)+'\n')
print('complete',round(time.monotonic()-start,3),flush=True)
