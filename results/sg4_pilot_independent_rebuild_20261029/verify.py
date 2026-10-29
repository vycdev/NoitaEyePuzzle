import json,math,sys
from oracle import check
from rebuild import score

def near(a,b):
 if a is None or b is None:return a is b
 if isinstance(a,(float,int)) and isinstance(b,(float,int)):return math.isclose(a,b,rel_tol=1e-10,abs_tol=1e-10)
 if isinstance(a,dict) and isinstance(b,dict):return a.keys()==b.keys() and all(near(a[k],b[k]) for k in a)
 if isinstance(a,(list,tuple)) and isinstance(b,(list,tuple)):return len(a)==len(b) and all(near(x,y) for x,y in zip(a,b))
 return a==b

def validate(p,r,full=False):
 assert (p['id'],p['trial'])==(r['id'],r['trial']) and r['physical_ok']
 o=check(p['S'],r['detected'])
 for k,v in o.items():assert near(v,r[k]),('oracle',k)
 if full:
  q=score(p)
  for k in q:
   if k=='closure_nodes':continue
   assert near(q[k],r[k]),('scientific',k)
 return True
if __name__=='__main__':
 packets=[json.loads(x) for x in open(sys.argv[1])];rows=[json.loads(x) for x in open(sys.argv[2])];packets=packets[:len(rows)];assert len(packets)==len(rows)
 for i,(p,r) in enumerate(zip(packets,rows)):validate(p,r,'--full' in sys.argv);print(i+1,flush=True)
