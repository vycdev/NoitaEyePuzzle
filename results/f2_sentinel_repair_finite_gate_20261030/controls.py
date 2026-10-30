import os
for x in ('OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS','VECLIB_MAXIMUM_THREADS','NUMEXPR_NUM_THREADS'):os.environ[x]='1'
import itertools,time,json,pathlib,datetime
from compact import Compact
from pysat.solvers import Cadical195
import oracle as o
from runner import repr_test,save,clock
P=pathlib.Path(__file__).parent

def action_only(n,m):
 c=Compact.__new__(Compact);c.n=n;c.m=m;c.B=max(1,n.bit_length());c.encoding='F2';c.start=time.monotonic();c.end=c.start+60;c.progress=None;c.s=Cadical195();c.s.add_clause([1]);c.top=1;c.calls=0;c.clauses=1;c.actions=[];c.action_params=[];c.fixed_preprocessing=[];c.build_action(0)
 return c

def bit_domains():
 rows=[]
 for n in range(2,6):
  for m in range(5):
   c=action_only(n,m); outputs=[c.action(0,c.const(i)) for i in range(n)];raw=set();legal=set();models=0
   while c.s.solve():
    model=set(c.s.get_model()); t=tuple(c.number(x,model) for x in outputs); assert all(x<n for x in t) and sorted(t)==list(range(n));raw.add(t);models+=1
    if o.distance(t)<=m and (m-o.distance(t))%2==0:legal.add(t)
    c.s.add_clause([-q if q in model else q for q in c.action_params[0]])
   c.s.delete();assert legal==set(o.domain(n,m));assert len(raw)==models
   rows.append(dict(n=n,m=m,raw=models,filtered=len(legal)))
 return rows

def boundary():
 out=[]
 for n in (2,3,4,5,7,8,9):
  for m in (0,1,2):
   c=action_only(n,m);t=list(range(n))
   # Fixed output relation: identity iff parity permits; swap iff m odd.
   for swap in (False,True):
    t=list(range(n))
    if swap:t[0],t[n-1]=t[n-1],t[0]
    assumptions=[]
    for i,v in enumerate(t):
     y=c.action(0,c.const(i));assumptions.extend(bit if v>>j&1 else -bit for j,bit in enumerate(y))
    sat=c.s.solve(assumptions=assumptions)
    # Raw F2 is support-based, with parity filtering in solve().
    expected=(not swap or m>=1)
    assert sat==expected,(n,m,swap,sat)
    if sat: assert (o.distance(t)<=m and (m-o.distance(t))%2==0)==(swap==bool(m%2))
    out.append(dict(n=n,m=m,swap=swap,raw_sat=sat,legal=(o.distance(t)<=m and (m-o.distance(t))%2==0)))
   if c.actions[0]:
    site,image,rank=c.actions[0][0]
    # A legal active site cannot map to sentinel, even if forced directly.
    ass=[-c.equal(site,c.const(n)),c.equal(image,c.const(n))]
    assert not c.s.solve(assumptions=ass)
   c.s.delete()
 return out
if __name__=='__main__':
 clock('before domains');a=repr_test();b=bit_domains();d=boundary();save(P/'CONTROLS.json',dict(abstract=a,actual_bit=b,boundary=d,quantifiers='For N2..5 and m0..4, enumerate every satisfying primary support/rank assignment, project action outputs at all N fixed input coordinates, require a permutation and uniqueness, then apply exact distance/parity filter and compare the full physical domain. N6 abstract all permutations and canonical representations only. Boundary fixed-output SAT uses raw F2 support constraints and separately checks the exact filter.'));clock('checkpoint domains')
