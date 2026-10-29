#!/usr/bin/env python3
import itertools,json,time
from pathlib import Path
import encoder, independent
n=4; reads=[0,2]; words=[[0,1],[1,0]]
p={'n':n,'reads':reads,'shuffle':[1,2,3,0],'words':words}
acts=[independent.legal_actions(n,reads,i) for i in range(2)]
assert all(acts[i]==encoder.actions(n,reads,i) for i in range(2))
start=time.monotonic(); count=0
for deck in itertools.permutations(range(n)):
 for actions in itertools.product(*acts):
  key={'deck':list(deck),'actions':list(actions)}
  p['cipher']=independent.scatter(p,key,False)
  out=encoder.solve(p,5,key,10)
  assert out['status']=='SAT' and out['key']==key
  independent.scatter(p,out['key']); count+=1
assert count==600
Path(__file__).with_name('KEY_PROJECTION.json').write_text(json.dumps({'legal_keys':count,'supplied_key_sat':'600/600','scatter':'PASS','seconds':time.monotonic()-start},indent=2)+'\n')
