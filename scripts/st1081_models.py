"""Explicit finite puzzle transducers; no PRNG action or deleted-label chart."""
from st1081_common import *
MODELS=['CYL7','MATRIX9','NOMOQR','LENSGRAY','STARFIVE','MATRIXCARRY','NOMOXOR','LENSRAY','TERNARY','ROWSHEAR','LENSREV','RINGSTEP']
KEPT=['CYL7','MATRIX9']
def hvalue(m,s,n=83,A=27):
 if m=='CYL7':z=s//7
 elif m=='MATRIX9':z=3*(s%9)+(s//9)%3
 elif m=='NOMOQR':z=s*s+3*s
 elif m=='LENSGRAY':z=s^(s>>1)
 elif m=='STARFIVE':z=s*s*s+5*s+1
 elif m=='MATRIXCARRY':z=s//3+2*(s%3)
 elif m=='NOMOXOR':z=s^(s<<1)
 elif m=='LENSRAY':z=math.isqrt(83*s)
 elif m=='TERNARY':
  z=0;t=s
  while t:z+=t%3;t//=3
 elif m=='ROWSHEAR':z=s%9+2*(s//9)
 elif m=='LENSREV':
  z=0;t=s
  for _ in range(5):z=3*z+t%3;t//=3
 elif m=='RINGSTEP':z=0
 else:raise ValueError(m)
 return 1+z%A

def table(m,n=83,A=27):
 if not isinstance(m,str):return m
 units=[u for u in range(1,n)if math.gcd(u,n)==1]
 return [[(s+(a+1)*pow(units[(hvalue(m,s,n,A)-1)%len(units)],-1,n))%n for a in range(A)]for s in range(n)]
def encode(m,q,pt,sigma=None,n=83,A=27,fault=0):
 T=table(m,n,A);sigma=list(range(n))if sigma is None else sigma;out=[];s=q
 for bi,row in enumerate(pt):
  if fault!=2 or bi==0:s=q
  cy=[]
  for a in row:
   if fault==1:cy.append(sigma[s]);s=T[s][a]
   else:s=T[s][a];cy.append(sigma[s])
  if fault==3 and cy:cy[-1]=(cy[-1]+1)%n
  out.append(cy)
 return out

def structural_proof(m):
 T=table(m);inverse=[{y:a for a,y in enumerate(row)}for row in T]
 assert all(len(set(r))==27 and s not in r for s,r in enumerate(T))
 assert all((s+1)%83 in T[s]for s in range(83))
 def fork(s):
  target=(s+5)%83;bad=[(s+i)%83 for i in range(1,5)]
  def visit(state,j,path):
   if j==4:return path+[target]if target in inverse[state]else None
   for y in T[state]:
    if y==bad[j]:continue
    r=visit(y,j+1,path+[y])
    if r:return r
  return visit(s,0,[])
 base=list(range(1,50));other=base.copy();p=fork(24);assert p;other[24:29]=p;p2=fork(32);assert p2;other[32:37]=p2
 mask=''.join('='if a==b else'!'for a,b in zip(base,other));assert mask=='='*24+'!'*4+'='*4+'!'*4+'='*13
 def letters(path):return [inverse[x][y]for x,y in zip([0]+path,path)]
 for path in [base,other]:assert encode(m,0,[letters(path)])[0]==path
 # The +1 circuit is a uniform 83-state return, repeatable at offset83.
 cyc=[(s+1)%83 for s in range(166)];assert encode(m,0,[letters(cyc)])[0]==cyc
 indeg=[sum(y in r for r in T)for y in range(83)];colors=indeg
 for _ in range(20):
  sig=[(colors[s],tuple(sorted(colors[y]for y in T[s])),tuple(sorted(colors[x]for x in range(83)if s in T[x])))for s in range(83)];d={v:i for i,v in enumerate(sorted(set(sig)))};new=[d[v]for v in sig]
  if len(set(new))==len(set(colors)):colors=new;break
  colors=new
 return dict(no_doubles_proved=True,injective_source_rows=True,hamilton_return=list(range(83)),mask49=mask,fork_witness_source=[letters(base),letters(other)],mask_source_joined_not_prose=True,nonzero_offset_isomorph_witness=83,flatness_witness='Repeated +1 circuit emits all83 labels once/circuit; source rank is h(s)-1. This is an existence proof, not prose likelihood.',indegree_range=[min(indeg),max(indeg)],full_graph_refinement_colors=len(set(colors)),automorphism_note='Unique full-graph colors prove trivial automorphism of the full unlettered graph; observed partial graph may still admit many embeddings. No exclusion from this score.')
