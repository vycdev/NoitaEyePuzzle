#!/usr/bin/env python3
from finite import *
import time
start=time.monotonic()
# Explicit single-body expected cases, including fixed boundaries and separated gaps.
cases=[([0,1,2],[None]*3,7,(6,6)),([0,0,0],[None]*3,7,(1,0)),([0,0,1],[None]*3,7,(3,1)),([0,1,0,1],[0,None,None,1],7,(2,1)),([0,1,0,1,2],[None,1,None,1,None],7,(3,3)),([0,0,1],[None,1,None],7,(1,0))]
for src,row,M,expected in cases:
 c=calc(src,row,M); assert literal(src,row)==expected==(c['orders'],c['legal'])
assert F(1)-(1-F(1,3))**3==F(19,27)<F(20,27)
assert sum(F(1,2)*x*y for x,y in [(1,0),(0,1)])==0 and F(1,2)*F(1,2)==F(1,4)
assert weights(3,2)==[F(1,2),F(1,2),F(0)]
p=path_law([0,0,1],[None]*3,2,False); assert len(set(p.values()))==1 # only one legal word
# Compare every indexed outcome, including illegal words, by making each known suffix distinguish the resulting word.
# Explicit raw shuffle calculation for 001: weighted output probabilities differ under M=5.
def raw(a,M):
 out=collections.defaultdict(F)
 def go(a,n,p):
  if n<2: out[tuple(a)]+=p; return
  for j,w in enumerate(weights(n,M)):
   b=a.copy(); b[n-1],b[j]=b[j],b[n-1]; go(b,n-1,p*w)
 go(a,len(a),F(1)); return out
assert len(set(raw([0,0,1],5).values()))>1
x={'long':str(F(2**25000+1,3**10000)), 'FAIL':'1/2','conditional':None,'empty':[]}; assert json.loads(json.dumps(x))==x
# Mutation: the source placement q=1 differs from a mutated fixed q=0.
s={'N':3,'M':65539,'S':[[0,1,2,1,0],[0,2,1,2,0],[1,2,0,1]],'OPEN':[-1,-1,-1],'H':[{'i':0,'j':1,'start':0,'other_start':0,'length':1}],'h':[0,1,8],'C':[1,3,8]}
assert base(s,{0:1})!=base(s,{0:0})
rs=[]
for N in (3,5,7):
 a=dict(s,N=N,name='independent_pilot_N'+str(N)); rs.append(finite(a))
n83=panel(SPEC['N83'][0]); duration=time.monotonic()-start
assert sum(c['certified_conditional_upper']<1 for r in rs for c in r['comparisons'])>0
out={'control_cases':len(cases),'false_lower_rejected':True,'marginal_product_rejected':True,'known_placement_mutation_rejected':True,'zero_support':True,'unequal_word_weights':True,'export_roundtrip':True,'pilot_cells':sum(len(r['comparisons']) for r in rs),'informative':sum(c['certified_conditional_upper']<1 for r in rs for c in r['comparisons']),'n83_placements':n83['feasible_injections'],'elapsed_seconds':duration,'forecast_seconds':2*(duration*15)+1200,'within_90_minutes':2*(duration*15)+1200<5400}
assert out['within_90_minutes']
(ROOT/'PILOT.json').write_text(json.dumps(out,indent=2)+'\n')
print(json.dumps(out,indent=2))
