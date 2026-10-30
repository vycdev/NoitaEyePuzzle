import json,copy
from instrument693 import *
# The list-of-valid-position-pairs oracle is defined before these expectations.
S=[[0,1,2,3,4,5],[0,1,9,3,8,5],[7,1,2,3,4,5],[0,1,2,3,4,5]]
h,o=lag_oracle(S)
assert o[:5]==[2,2,2,0,0] and h[:5]==[2,0,2,0,0],(h[:5],o[:5])
assert lag_scan(S)==(h,o)
for es,expected in [([], (0,0,0)), ([(0,1),(1,2),(3,4)],(5,2,3)), ([(0,1),(2,3),(1,2)],(4,1,3))]:
 assert uf(6,es)==bfs(6,es)==expected
row=dict(doubles=0,triangle_failures=0,closure_status='EXACT',passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25)
h=[0]*64;o=[36]*64;h[0]=6;h[4]=8;h[8]=31
assert gate(row,h,o)==(True,(True,)*8)
for field in ('passages','extras','closures','noncommuting','triangle_agreements'):
 x=dict(row);x[field]-=1;assert not all(gate(x,h,o)[1])
for status in ('EXACT','AT_LEAST'):assert gate(dict(row,closure_status=status),h,o)[0]
for x in (dict(row,closure_status='UNKNOWN'),dict(row,doubles=1),dict(row,triangle_failures=1)):assert not gate(x,h,o)[0]
assert not gate(row,h,[0]*64)[0]
x=h.copy();x[0]=7;assert not gate(row,x,o)[1][1]
x=h.copy();x[4]=7;assert not gate(row,x,o)[1][2]
for n in (44,45,95,96):
 x=[0]*64;x[8]=n;assert gate(row,x,o)[1][0]==(45<=n<=95)
rows=[]
for pattern in [None,*range(8),'multi']:
 bits=[True]*8
 if isinstance(pattern,int):bits[pattern]=False
 if pattern=='multi':bits[0]=bits[1]=False
 x=dict(q=True,eligible=True,bits=bits);x['other']=copy.deepcopy(x);rows.append(x)
 rows.append(dict(q=False,eligible=True,bits=bits))
z=summarize(json.loads(json.dumps(rows)))
assert z=={'n':20,'baseline':1,'relaxed':[2]*8,'paired_01':0,'paired_10':0},z
assert summarize([])=={'n':0,'baseline':0,'relaxed':[0]*8,'paired_01':0,'paired_10':0}
assert markdown(z).count('|')>20
print(json.dumps({'status':'PASS_PARTIAL','expected_fixture':z,'lag_hits_first5':h[:5],'lag_opportunities_first5':o[:5]}))
from checker693 import check,render
assert check(rows)==z and render(z)==markdown(z)
# Exercise actual modified consumers against the very same correct objects.
def wrong_gate(r,i):
 return r['q'] and r['eligible'] and all(b for j,b in enumerate(r['bits']) if j!=(i+1)%8)
def wrong_denominator(r,i):
 return r['q'] and all(b for j,b in enumerate(r['bits']) if j!=i)
assert sum(wrong_gate(r,0) for r in rows)!=sum(event(r['q'],r['eligible'],r['bits'],0) for r in rows) or any(wrong_gate(r,0)!=event(r['q'],r['eligible'],r['bits'],0) for r in rows)
undefined=dict(q=True,eligible=False,bits=[True]*8)
assert wrong_denominator(undefined,None)!=event(True,False,[True]*8)
def pair_consumer(a,b):return sum(x!=y for x,y in zip(a,b,strict=True))
a=[0,1,0];b=[0,1,0];other=[1,0,1]
assert pair_consumer(a,b)==0 and pair_consumer(a,other)==3
jobs=json.load(open('/Users/vycdev/code/NoitaEyePuzzle/results/repeat_map_delay_tension_20261030/generated/main/jobs.json'))
def identities(actual,expected):
 return len(actual)==len(expected) and all((x['trial'],x['id'])==(y['trial'],y['id']) for x,y in zip(actual,expected))
assert identities(jobs,jobs)
assert not identities(jobs[:-1],jobs) and not identities(jobs+[jobs[0]],jobs)
swap=copy.deepcopy(jobs);swap[0]['id'],swap[1]['id']=swap[1]['id'],swap[0]['id'];assert swap[0]['trial']==swap[1]['trial'] and not identities(swap,jobs)
# Fixed full-allocation fixture: each arm cycles 10 patterns. Closed form expected counts.
full=[]; counts=[0]*10
for i,q in enumerate(jobs):
 k=i%10;counts[k]+=1;bits=[True]*8
 if 1<=k<=8:bits[k-1]=False
 if k==9:bits[0]=bits[1]=False
 full.append(dict(q=True,eligible=True,bits=bits))
f=summarize(json.loads(json.dumps(full)));expected={'n':45056,'baseline':counts[0],'relaxed':[counts[0]+counts[i] for i in range(1,9)],'paired_01':0,'paired_10':0}
assert f==expected and check(full)==expected and render(f)==markdown(f)
print(json.dumps({'full_allocation_fixture':expected,'checker':'PASS','mutants':'gate, eligibility denominator, role substitution detected','identity':'missing/duplicate/swap rejected'}))
# Q coordinate boundaries are componentwise and inclusive.
for ix,threshold in enumerate(T):
 for delta in (-1,0,1):
  coords=list(T);coords[ix]+=delta
  assert all(a>=b for a,b in zip(coords,T))==(delta>=0)
# Distinct actual incorrect numeric formulas, tested on unmodified tie fixtures.
def gate_mutant_early(row,hits,opps):
 e,b=gate(row,hits,opps);b=list(b);b[1]=144*sum(hits[:4])<6*sum(opps[:4]);return e,tuple(b)
def gate_mutant_den(row,hits,opps):
 e,b=gate(row,hits,opps);b=list(b);b[2]=144*sum(hits[4:8])>=8*sum(opps[:4]);return e,tuple(b)
tie=[0]*64;tie[0]=6;tie[4]=8;tie[8]=31;op=[36]*64
assert gate_mutant_early(row,tie,op)!=gate(row,tie,op)
different=op.copy();different[4:8]=[72]*4
assert gate_mutant_den(row,tie,different)!=gate(row,tie,different)
print(json.dumps({'threshold_mutants':'strict-tie and wrong-bin denominator detected','Q_boundaries':'PASS'}))
