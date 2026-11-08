"""Validated959parent-null builder, owned storage; only runs after freeze."""
from m104_1193_common import *
import collections,ctypes as C,itertools,copy
LENGTHS=L;OFF=[sum(L[:i])for i in range(9)];OPEN=[24,24,24,5,9,5,20,20,20]
def digest(x):return hashlib.sha256(json.dumps(x,separators=(',',':'),sort_keys=True).encode()).hexdigest()
def lcp(a,b):return next((i for i,(x,y)in enumerate(zip(a,b))if x!=y),min(len(a),len(b)))
defs(ROOT/'scripts/efrt959_nulls.py',{'pattern','equivalent','independent_blocks','masks','certificate','Hit','arr','library','native_blocks','generate'},globals())
if __name__=='__main__':
 x=read(sys.argv[1]);ct=x['ct'];hits=independent_blocks(ct);assert native_blocks(ct,'938_943')==hits
 out=[]
 for seed in range(1193300000,1193300004):
  n,c=generate(ct,seed,hits=hits);assert c['label']=='NULL_CERTIFIED';out.append(dict(ct=n,certificate=c,seed=seed))
 write(sys.argv[2],out)
