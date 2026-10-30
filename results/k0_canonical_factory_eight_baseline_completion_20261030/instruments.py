"""Disjoint comparator, selector and reporter instruments."""
import copy,hashlib,json
from pathlib import Path
import comparator as C, selector as T, pipeline as P, factory as F, measurement as M
D=Path(__file__).resolve().parent/'generated/instruments'
def run():
 P.clock('additional disjoint instruments')
 D.mkdir(exist_ok=False)
 for a,b,expected in [('{"x":[0,-0,0e3,1.0]}','{"x":[0.0,0,0,1e0]}',True),('1','1.0000000000000002',False),('9007199254740993','9007199254740992',False),('true','1',False),('false','0',False),('{"a":1,"b":"ä"}','{"b":"ä","a":1.0}',True),('[1,2]','[2,1]',False),('{"a":1}','{}',False)]:
  rep=[];z=C.compare(C.parse(a),C.parse(b),reps=rep);assert (z is None)==expected
 for s in ('{"a":1,"a":2}','NaN','Infinity','-Infinity'):
  try:C.parse(s)
  except ValueError:pass
  else:raise AssertionError(s)
 ids=list(range(430000000,430000008)); rows=[{'id':'NAT','trial':i,'language':'en' if n<4 else 'fi','x':n} for n,i in enumerate(ids)]
 def select(records):
  path=D/'test.jsonl';path.write_text(''.join(json.dumps(r,separators=(',',':'))+'\n' for r in records));return T.select(path,ids,P.digest(path))
 assert [x[1]['trial'] for x in select(rows)]==ids
 assert sorted(x[1]['language'] for x in select(rows))==['en']*4+['fi']*4
 for altered in (rows[1:],rows+[rows[0]]):
  try:select(altered)
  except ValueError:pass
  else:raise AssertionError('identity fault')
 qs=P.rows(D.parent/'development/route_a/packets.jsonl');ss=P.rows(D.parent/'development/route_a/scores.jsonl')
 # Actual supplied-state change propagates through the score and report renderer.
 q=copy.deepcopy(qs[0]); baseline=M.score(q); candidate=None
 for i in range(1,9):
  for t in range(25,min(len(q['S'][0]),len(q['S'][i]))):
   if q['S'][0][t]!=q['S'][i][t]:
    x=copy.deepcopy(q);x['S'][i][t]=x['S'][0][t]; changed=M.score(x)
    if changed['S2']!=baseline['S2']:
     candidate=(x,changed);break
  if candidate:break
 assert candidate
 before=P.scientific_report('MATCH',[q],[baseline],dict(rows=[]));after=P.scientific_report('MATCH',[candidate[0]],[candidate[1]],dict(rows=[]));assert before!=after
 P.save(D/'receipt.json',dict(status='PASS',comparator_fixtures=12,selector_eight_and_4en_4fi=True,missing_duplicate_rejected=True,actual_state_report_changed=True,before_S2=baseline['S2'],after_S2=candidate[1]['S2']))
 P.clock('additional disjoint instruments checkpoint')
if __name__=='__main__':run()
