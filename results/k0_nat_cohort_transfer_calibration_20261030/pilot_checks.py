import copy,json
from pathlib import Path
import calibrate as c
p=c.P/'generated';a=p/'pilot';b=p/'pilot_rebuild'
for f in ('jobs.json','raw.jsonl','scores.jsonl','summary.json'):assert (a/f).read_bytes()==(b/f).read_bytes(),f
q=c.readrows(a/'raw.jsonl')[0];expected=c.score(q)
for typ in ('S','key','count','floor','status','cohort','source'):
 x=copy.deepcopy(q)
 if typ=='S':x['S'][0][0]=(x['S'][0][0]+1)%83
 if typ=='key':x['key']['deck'][0],x['key']['deck'][1]=x['key']['deck'][1],x['key']['deck'][0];x['key_hash']=c.js_hash(x['key'])
 if typ=='source':x['pt'][0][0]=(x['pt'][0][0]+1)%len(x['key']['read']);x['source_hash']=c.js_hash(x['pt'])
 if typ=='cohort':x['cohort']+=1
 try:
  got=c.score(x)
  if typ=='count':got['S2']+=1
  if typ=='floor':got['hits']['passages']=not got['hits']['passages']
  if typ=='status':got['graph']['closure_status']='UNKNOWN'
  assert got==expected
 except (AssertionError,ValueError,IndexError,KeyError):pass
 else:raise AssertionError(typ)
print('pilot rebuild byte identical and 7 semantic mutations rejected')
