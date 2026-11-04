"""Input-only serial whole-key census interface and independent replay."""
from geo998_common import *
import geo998_models as M
import geo998_physical as V
FAMILIES=['A4','A1','K1','G1','CL']
MODEL={'A4':'M61_A4','A1':'M61_A1','K1':'M62_K1','G1':'M63_G1'}
def words(prior,A=27):
 if prior=='CL':return list(itertools.product(range(A),repeat=4))
 if prior=='G1':return [(0,0,0,0)]
 return [(u,v,0,0)for u in range(15 if prior=='A1'else A)for v in range(A)]
def orders():return read(R/'GEO_ORDERS998.json')['orders']
def solve(name,prior,ct,oset=None,wset=None,A=27,cap=1200):
 op=G/'outputs'/f'{name}.jsonl';ip=G/'inputs'/f'{name}.in';assert not op.exists(),('NO_REPEAT_CALL',name)
 oset=orders()if oset is None else oset;wset=words(prior,A)if wset is None else wset
 data=[FAMILIES.index(prior),A,len(ct),len(oset),len(wset),cap]
 for o in oset:data.extend([o['id'],*o['q']])
 for w in wset:data.extend(w)
 for row in ct:data.extend([len(row),*row])
 ip.write_text(' '.join(map(str,data))+'\n')
 before=resource.getrusage(resource.RUSAGE_CHILDREN);t=time.monotonic()
 with ip.open()as src,op.open('w')as dst:subprocess.run([str(G/'engine')],stdin=src,stdout=dst,check=True,timeout=cap+30)
 sec=time.monotonic()-t;after=resource.getrusage(resource.RUSAGE_CHILDREN)
 rows=[json.loads(s)for s in op.read_text().splitlines()];s=rows[-1];assert s['type']=='summary';w=rows[:-1]
 assert s['hits']==len(w)and sum(s['depth_histogram'].values())==s['keys']
 s.update(name=name,prior=prior,alphabet=A,wall_seconds=sec,cpu_seconds=after.ru_utime+after.ru_stime-before.ru_utime-before.ru_stime,input_sha256=sha(ip),output_sha256=sha(op))
 append(R/'CALLS998.jsonl',s);return w,s

def cl_pull(a,v,A=27):
 readers=[3*b if A==27 else 83*b//A for b in range(A)];T=list(range(83))
 for group in [readers,[p for p in range(83)if p not in readers]]:
  n=len(group);route=sorted(range(n),key=lambda r:((r+a+3*v)%5,(r+2*v+a//3)%n))
  for j,r in enumerate(route):T[group[r]]=group[route[(j+1+a%3)%n]]
 return [T[(p+1)%83]for p in range(83)]
@functools.lru_cache(None)
def pull(prior,w,a,A=27):
 if prior=='CL':return cl_pull(a,w[a%4],A)
 assert A==27
 return M.pull(MODEL[prior],tuple(w),a)
def encode(prior,w,q,pt,A=27):
 if prior!='CL'and A==27:return M.encode(MODEL[prior],w,q,pt)
 out=[];rs=[3*b if A==27 else 83*b//A for b in range(A)]
 for row in pt:
  deck=[q.index(p)for p in range(83)];body=[]
  for a in row:body.append(deck[rs[a]]);deck=[deck[p]for p in pull(prior,tuple(w),a,A)]
  out.append(body)
 return out

def physical(prior,w,q,pt,A=27):
 if prior!='CL'and A==27:return V.encrypt(MODEL[prior],w,q,pt)
 assert prior=='CL'
 # Independent physical positions, separate984 move equations; no pull imports.
 readers=set(3*a if A==27 else 83*a//A for a in range(A));moves={}
 for a in set(flatten(pt)):
  v=w[a%4];look={}
  for group in [sorted(readers),sorted(set(range(83))-readers)]:
   size=len(group);route=sorted(range(size),key=lambda r:((r+a+3*v)%5,(r+2*v+a//3)%size))
   for r,current in enumerate(route):look[group[current]]=group[route[(r+1+a%3)%size]]
  dst=[None]*83
  for p in range(83):dst[look[(p+1)%83]]=p
  moves[a]=dst
 out=[]
 for row in pt:
  positions=q[:];body=[]
  for a in row:
   site=3*a if A==27 else 83*a//A;body.append(positions.index(site));positions=[moves[a][p]for p in positions]
  out.append(body)
 return out

def decode(prior,w,q,ct,A=27,return_depth=False):
 rs=[3*a if A==27 else 83*a//A for a in range(A)];readers={p:a for a,p in enumerate(rs)};out=[];depth=0
 for row in ct:
  pos=q[:];body=[]
  for y in row:
   a=readers.get(pos[y])
   if a is None:return (None,depth)if return_depth else None
   body.append(a);depth+=1;P=pull(prior,tuple(w),a,A);inv=[None]*83
   for dest,src in enumerate(P):inv[src]=dest
   pos=[inv[p]for p in pos]
  out.append(body)
 return (out,depth)if return_depth else out

def replay_witness(prior,w,ct,A=27):
 q=orders()[w['order']]['q'];text=w['text']
 assert physical(prior,w['w'],q,text,A)==ct
 return sum(map(len,text))
