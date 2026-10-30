import json,itertools,collections,subprocess
from fractions import Fraction as F
from controls543 import comp,inv,legal,phase,physical,deterministic
from phase_driver543 import calculate
from menu543 import actions,validate
from pathlib import Path
P=Path(__file__).resolve().parent
# All equality checks between computed results use JSON serialization after round trip.
def eq(a,b):
 def canon(x):return json.dumps(json.loads(json.dumps(x,sort_keys=True)),sort_keys=True)
 return canon(a)==canon(b)
def pat(a,b,r):
 d=comp(inv(a),b);x=r[0];v=[]
 for _ in range(8):v.append(int(d[x]==x));x=a[x]
 return v
def symmetry(n):
 ps=list(itertools.permutations(range(n)));lit=collections.Counter();red=collections.Counter();full=collections.Counter()
 for r in itertools.permutations(range(n),2):
  va=[p for p in ps if all(p[x] != r[0] for x in r)];vb=[p for p in ps if all(p[x] != r[1] for x in r)]
  for a in va:
   for b in vb:
    lit[tuple(pat(a,b,r))]+=1
    d=comp(inv(a),b);x=r[0];bits=[]
    for _ in range(32):bits.append(int(d[x]==x));x=a[x]
    fixed={i for i in range(n) if d[i]==i};reach=set(r);early=False;late=False
    for t in range(8):
     if reach & fixed:
      if t<4:early=True
      else:late=True
     reach={v[y] for y in reach for v in (a,b)}
    full[(sum(v<<i for i,v in enumerate(bits[:8])),sum(bits),int(not early and late))]+=1
 r=(0,1);vs=[p for p in ps if all(p[x] != r[0] for x in r)];vb=[p for p in ps if all(p[x] != r[1] for x in r)];group=[p for p in ps if p[:2]==r];seen=set()
 for a in vs:
  if a in seen:continue
  orb={comp(comp(g,a),inv(g)) for g in group};seen.update(orb)
  for b in vb:red[tuple(pat(a,b,r))]+=len(orb)*n*(n-1)
 assert eq(sorted(lit.items()),sorted(red.items())) and eq(len(seen),len(vs))
 raw=subprocess.check_output([str(P/"generated/census"),str(n)],text=True).splitlines();actual={tuple(map(int,line.split()[:3])):int(line.split()[3]) for line in raw[1:]}
 assert eq(sorted(full.items()),sorted(actual.items()))
 return {'labelled':sum(lit.values()),'actions':len(vs)}
def words(u,r,w,k):
 n=len(u[0]);ident=tuple(range(n));neq=1-sum(x*x for x in w);out=[F(0)]*8
 def visit(t,d,e,p):
  if t>=9:return
  opts=[(a,b,w[a]*w[b]/neq) for a in range(2) for b in range(2) if a!=b] if t<k else [(a,a,w[a]) for a in range(2)]
  for a,b,q in opts:
   if t and d[r[a]]==e[r[b]]:out[t-1]+=p*q
   visit(t+1,comp(d,u[a]),comp(e,u[b]),p*q)
 visit(0,ident,ident,F(1));return out
def check_inverse(u,r):
 d=tuple(range(len(u[0])));e=d;d=comp(d,u[0]);e=comp(e,u[1]);fixed={i for i,v in enumerate(comp(inv(d),e)) if i==v};x=r[0]
 for _ in range(8):
  assert eq(d[r[0]]==e[r[0]],x in fixed)
  assert eq(inv(d)[e[r[0]]],r[0]) if x in fixed else not eq(inv(d)[e[r[0]]],r[0])
  d=comp(d,u[0]);e=comp(e,u[0]);x=u[0][x]
def witness(u,r):return legal(u,r) and eq(deterministic(u,r),[0,0,0,0,1,1,1,1])
def main():
 expectations={'N4_N5':'full agreement including compiled census and 32-lag cost and full path graph','physical_relative':'exact','N6_direct_words':'exact','inverse_location':'exact','mutations':'all rejected','menu_legality':'24 pass','phase_engine':'exact'}
 print(json.dumps({'expected':expectations}),flush=True)
 s={str(n):symmetry(n) for n in (4,5)}
 u=((2,3,4,5,0,1),(3,4,5,2,1,0));r=(0,1);w=(F(1,3),F(2,3));assert legal(u,r);check_inverse(u,r)
 for k in (1,4,8,9):
  a=words(u,r,w,k);b=phase(u,r,w,k);c=physical(u,r,w,k);hist=[0]*10;hist[k]=1;d=calculate(u,r,[1,2],hist,1)
  assert eq(list(map(str,a)),list(map(str,b))) and eq(list(map(str,a)),list(map(str,c))) and eq(list(map(str,a)),[str(x+y) for x,y in d])
 wit=((1,2,3,4,5,6,7,0),(2,3,4,1,5,6,7,0));rr=(0,4);assert witness(wit,rr);check_inverse(wit,rr)
 mutations={'wrong_reader':not witness(wit,(1,4)),'swapped_action':not witness(wit[::-1],rr),'doubled_reader':not witness(wit,(0,0))};assert all(mutations.values())
 for name in ('PN41','JUG3','BRAID','THROAT','WARD40','HUNT41','CREASE','COR30','D41','Q80','ADD83','AFF83'):
  for A in (27,30):v,rs=actions(name,A);validate(v,rs)
 result={'expected':expectations,'status':'PASS','symmetry':s,'K':[1,4,8,9],'mutations':mutations,'menu_legal':24}
 (P/'CONTROLS.json').write_text(json.dumps(result,sort_keys=True,indent=2)+'\n');print(json.dumps(result))
if __name__=='__main__':main()
