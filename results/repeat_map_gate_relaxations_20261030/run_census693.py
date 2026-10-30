import json,time,datetime,pathlib,sys,os
from census693 import SRC,D,compact,check
G=D/'generated';start=time.monotonic();jobs=json.load(open(SRC/'jobs.json'));out=G/'census_rows.jsonl';assert not out.exists();count=0
with open(SRC/'packets.jsonl') as ps,open(SRC/'rows.jsonl') as rs,out.open('x') as dst, (G/'census_clock.jsonl').open('x') as clock:
 for q,pl,rl in zip(jobs,ps,rs,strict=True):
  p=json.loads(pl);r=json.loads(rl)
  assert all(p[k]==q[k] and r[k]==q[k] for k in ('id','trial','stage'))
  c=compact(p,r);dst.write(json.dumps(c,separators=(',',':'))+'\n');count+=1
  if count%1024==0:
   dst.flush();now=datetime.datetime.now(datetime.timezone.utc);clock.write(json.dumps({'count':count,'utc':now.isoformat(),'seconds':time.monotonic()-start})+'\n');clock.flush()
   if now>=datetime.datetime.fromisoformat(os.environ.get('NOITA_693_DEADLINE','2026-10-30T14:39:58+00:00')):raise TimeoutError('delivery reserve reached')
assert count==45056
# Scientific values have all been written and closed before archived event comparisons.
errors=[]
with out.open() as own,open(SRC/'rows.jsonl') as source:
 for n,(cl,rl) in enumerate(zip(own,source,strict=True),1):
  c=json.loads(cl);r=json.loads(rl)
  try:check(c,r)
  except AssertionError:errors.append({'line':n,'trial':c['trial'],'id':c['id']})
result={'count':count,'comparison_errors':errors,'own_rows_written_before_comparison':True,'seconds':time.monotonic()-start,'utc':datetime.datetime.now(datetime.timezone.utc).isoformat(),'status':'PASS' if not errors else 'DISCREPANCY'}
(D/'CENSUS_CHECKPOINT.json').write_text(json.dumps(result,indent=2)+'\n');print(json.dumps(result))
if errors:sys.exit(1)
