"""Independent bit-vector CNF transport wiring, MiniSat22 single thread."""
from common742 import *
from pysat.formula import IDPool
from pysat.card import CardEnc,EncType
from pysat.solvers import Solver

def compile_model(q,deadline=float('inf')):
 t=time.monotonic();N=q.get('N',83);A=q.get('A',41);acts=actions(q);pool=IDPool();clauses=[];width=(N-1).bit_length()
 # Independently reconstruct opening tree, siblings and short pairs.
 edges={};parents=[];paths=[];siblings={}
 for body in q['S']:
  p=-1;path=[]
  for face in body:
   if (p,face) not in edges:
    n=len(parents);edges[p,face]=n;parents.append(p);siblings.setdefault(p,[]).append(n)
   p=edges[p,face];path.append(p)
  paths.append(path)
 m,rr=reduced(q,deadline)
 assert paths==m['paths']
 if rr['unsat']:return [[]],{'reducer':rr,'variables':0,'clauses':1,'compile_seconds':time.monotonic()-t}
 def var(x):return pool.id(x)
 def onehot(ls):
  clauses.append(ls)
  if len(ls)>1:clauses.extend(CardEnc.atmost(ls,1,vpool=pool,encoding=EncType.seqcounter).clauses)
 def eq(x,y,condition=None):
  for a,b in zip(x,y):
   pre=[] if condition is None else [-condition]
   clauses.append(pre+[-a,b]);clauses.append(pre+[a,-b])
 bits=[var(('selector',a)) for a in range(A)]
 for a in range(min(3,A)):clauses.append([-bits[a]])
 if 'pins' in q:
  for a,b in enumerate(q['pins']['bits']):clauses.append([bits[a] if b else -bits[a]])
 U=[];token_group={}
 for a in range(A):
  for b in ((0,) if a<3 else (0,1)):
   u=tuple(acts[a][b])
   if u not in U:U.append(u)
   token_group[2*a+b]=U.index(u)
 letters=[];groups=[];states=[];emit=[]
 root=[[var(('root',x,b)) for b in range(width)] for x in range(N)]
 for x in range(N):
  for b,v in enumerate(root[x]):clauses.append([v if (x>>b)&1 else -v])
 for n in range(len(parents)):
  if n%32==0 and time.monotonic()>deadline:raise TimeoutError('CNF compile cap')
  ls=[var(('a',n,a)) for a in range(A)];onehot(ls);letters.append(ls)
  gs=[var(('g',n,g)) for g in range(len(U))];onehot(gs);groups.append(gs)
  for a,v in enumerate(ls):
   for b in ((0,) if a<3 else (0,1)):
    k=2*a+b;sel=bits[a] if b else -bits[a]
    clauses.append([-v,-sel,gs[token_group[k]]])
    if k not in m['dom'][n]:clauses.append([-v,-sel])
  state=[[var(('P',n,x,b)) for b in range(width)] for x in range(N)];states.append(state)
  z=[var(('emit',n,b)) for b in range(width)];emit.append(z)
  prev=root if parents[n]<0 else states[parents[n]];preds={}
  def membership(gids):
   gids=tuple(gids)
   if len(gids)==len(U):return None
   if len(gids)==1:return gs[gids[0]]
   if gids not in preds:
    v=var(('membership',n,gids));preds[gids]=v
    clauses.append([-v]+[gs[g] for g in gids])
    for g in gids:clauses.append([-gs[g],v])
   return preds[gids]
  for x in range(N):
   by={}
   for g,u in enumerate(U):by.setdefault(u[x],[]).append(g)
   for y,gids in by.items():eq(state[x],prev[y],membership(gids))
  for a,v in enumerate(ls):eq(z,prev[2*a],v)
 for sib in siblings.values():
  for i,n in enumerate(sib):
   for other in sib[i+1:]:
    for a in range(A):clauses.append([-letters[n][a],-letters[other][a]])
 pairs={}
 for body,path in zip(q['S'],paths):
  for i in range(len(body)):
   for j in range(i+1,min(len(body),i+q.get('gap',12)+1)):pairs[path[i],path[j]]=body[i]==body[j]
 for (i,j),equal in sorted(pairs.items()):
  if equal:eq(emit[i],emit[j])
  else:
   diffs=[]
   for b,(x,y) in enumerate(zip(emit[i],emit[j])):
    d=var(('xor',i,j,b));diffs.append(d)
    clauses.extend([[-d,x,y],[-d,-x,-y],[d,-x,y],[d,x,-y]])
   clauses.append(diffs)
 digest=hashlib.sha256()
 for c in clauses:digest.update((' '.join(map(str,c))+' 0\n').encode())
 return clauses,{'reducer':rr,'variables':pool.top,'clauses':len(clauses),'tree_nodes':len(parents),'pairs':len(pairs),'action_groups':len(U),'compile_seconds':time.monotonic()-t,'model_sha256':digest.hexdigest()}
def solve(q,cap):
 t=time.monotonic();cs,z=compile_model(q,t+cap)
 with Solver(name='m22',bootstrap_with=cs) as s:
  r=None;calls=0
  while time.monotonic()<t+cap:
   s.conf_budget(1000);r=s.solve_limited();calls+=1
   if r is not None:break
 z.update(status='UNSAT' if r is False else 'SAT' if r is True else 'UNKNOWN',seconds=time.monotonic()-t,solver_seconds=max(0,time.monotonic()-t-z['compile_seconds']),calls=calls,assignment_returned=False,encoder='CNF compiled MiniSat22')
 return z
if __name__=='__main__':
 try:z=solve(read(sys.argv[1]),float(sys.argv[3]))
 except TimeoutError as e:z={'status':'UNKNOWN','reason':str(e),'assignment_returned':False}
 save(sys.argv[2],z)
