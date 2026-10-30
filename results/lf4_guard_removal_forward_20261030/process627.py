import json,sys,time
from inverse627 import run
from reducers627 import score

def validate(p):
 k=p['key'];guard=p['arm']=='guard'
 if len(p['pt'])!=9 or len(p['S'])!=9:raise ValueError('missing body')
 for pt,ct in zip(p['pt'],p['S']):
  if run(k,pt,guard)[0]!=ct or run(k,ct,guard,decode=True)[0]!=pt:raise ValueError('physical mismatch')
 return True
if __name__=='__main__':
 start=time.monotonic(); count=0
 with open(sys.argv[2],'x') as f:
  for line in open(sys.argv[1]):
   p=json.loads(line);validate(p);r=score(p);f.write(json.dumps(r,sort_keys=True)+'\n');count+=1
 print(json.dumps({'packets':count,'elapsed_seconds':time.monotonic()-start,'physical':'PASS'}))
