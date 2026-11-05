"""Four explicit irregular-port puzzle machines. Each output is the new state.

These are fixed graph recipes, not free step tables, seeded gears or survivor
charts. The paid key is a common reset q; glyph names are arbitrary.
"""
from m86_1084_common import *
from functools import lru_cache
KEPT=MODELS
def portscore(m,s,d,n):
 y=(s+d)%n
 if m=='CARILLON':return (d*d+(s//9+1)*d+3*(s%9)*(d%3))%n
 if m=='ANNEAL':return ((d^(s<<1))*(d^(s>>1))+7*y)%n
 if m=='RETE':return (y*y+s*y+3*d)%n
 if m=='VAULT':return (d*(1+s%9)+5*(y//9)**2+3*(y%9)**2)%n
 if m=='CHIME':return (d*d*d+(s+1)*d)%n
 if m=='QUENCH':return (d*d+((s^y)+1)*d)%n
 if m=='AZIMUTH':return (y*y*y+s*y+1)%n
 if m=='VOUSSOIR':return (d*d+5*(y%9)*(s//9)+7*y)%n
 raise ValueError(m)
@lru_cache(None)
def table(m,n=83,A=27):
 assert 1<=A<n
 return tuple(tuple((s+d)%n for d in [1]+sorted(range(2,n),key=lambda d:(portscore(m,s,d,n),d))[:A-1])for s in range(n))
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
def proof(m):
 T=table(m);D=[{v:a for a,v in enumerate(row)}for row in T];assert all(len(r)==len(set(r))==27 and s not in r for s,r in enumerate(T))
 def bridge(s):
  target=(s+5)%83;forbidden=[(s+i)%83 for i in range(1,5)]
  def visit(x,j,path):
   if j==4:return path+[target]if target in D[x]else None
   for y in T[x]:
    if y!=forbidden[j]:
     r=visit(y,j+1,path+[y])
     if r:return r
  return visit(s,0,[])
 base=list(range(1,50));other=base.copy()
 for s in [24,32]:p=bridge(s);assert p;other[s:s+5]=p
 mask=''.join('='if a==b else'!'for a,b in zip(base,other));assert mask=='='*24+'!'*4+'='*4+'!'*4+'='*13
 def letters(path):return [D[x][y]for x,y in zip([0]+path,path)]
 assert encode(m,0,[letters(base),letters(other)])==[base,other]
 indeg=[sum(y in row for row in T)for y in range(83)];colors=indeg
 for _ in range(83):
  sig=[(colors[s],tuple(sorted(colors[y]for y in T[s])),tuple(sorted(colors[x]for x in range(83)if s in T[x])))for s in range(83)];lookup={v:i for i,v in enumerate(sorted(set(sig)))};new=[lookup[v]for v in sig]
  if len(set(new))==len(set(colors)):colors=new;break
  colors=new
 noncommute=sum(any(T[T[s][a]][b]!=T[T[s][b]][a]for s in range(83))for a in range(27)for b in range(a+1,27))
 # A gear row's targets are exactly the first27 multiples of one nonzero step.
 gear_rows=sum(any(set(row)=={(s+(a+1)*u)%83 for a in range(27)}for u in range(1,83))for s,row in enumerate(T))
 return dict(no_doubles=True,injective_rows=True,common_reset_forks=True,mask49=mask,mask_witness_source=[letters(base),letters(other)],balanced_return_witness='a=0 advances one state, so every83 outputs visit every label once; repeated circuits also give shifted isomorphs.',flatness_scope='Existence and full state mixing rationale only. Natural prose concentration is measured prospectively, never redrawn for these four machines.',indegree_histogram=sorted(collections.Counter(indeg).items()),indegree_range=[min(indeg),max(indeg)],full_graph_colors=len(set(colors)),noncommuting_source_pairs=noncommute,of_source_pairs=351,arithmetic_gear_rows=gear_rows,table_sha256=digest(T),passage_screen='Arbitrary observed passage relabellings need not be automorphisms or copied source text. Closure cycles and noncommuting passage counts supply no unconditional refutation. Final free graph embedding enforces every actual edge and closed walk.')
