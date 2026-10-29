#!/usr/bin/env python3
import copy,json,sys
from physical284 import run,verify
from lag284 import stats,test
from prep284 import check

def main(path):
 rows=[];seen=set()
 with open(path) as f:
  for line in f:
   q=json.loads(line)
   if q['id'] in seen:continue
   seen.add(q['id']); rows.append(q)
   if len(seen)==5:break
 for q in rows:
  k=q['key']; p=q['pt'][0]; c,g=run(k,p); assert c==q['S'][0]
  rename=lambda x:(x+13)%83
  kr=copy.deepcopy(k);kr['deck']=[rename(x) for x in k['deck']]
  z,g2=run(kr,p);assert z==list(map(rename,c)) and g==g2
  assert run(kr,z,True)[0]==p
 assert any(run(q['key'],q['pt'][0])[1] for q in rows if q['id']!='TB3')
 k=copy.deepcopy(rows[0]['key']); actions=k['actions']
 noncommuting=any([actions[a][actions[b][i]] for i in range(83)]!=[actions[b][actions[a][i]] for i in range(83)] for a in range(len(actions)) for b in range(a))
 assert noncommuting
 test();check();print('PASS relabelling five arms, guard activation, noncommuting actions, exhaustive lag and bijection fixtures')
if __name__=='__main__':main(sys.argv[1])
