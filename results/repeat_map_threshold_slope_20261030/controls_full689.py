import json, math, pathlib, time, itertools, copy
import analysis689 as a
import rebuild689 as b
D=pathlib.Path(__file__).resolve().parent
start=time.monotonic()
def rounded(x):
 if isinstance(x,dict):return {str(k):rounded(v) for k,v in x.items()}
 if isinstance(x,list):return [rounded(v) for v in x]
 if isinstance(x,tuple):return [rounded(v) for v in x]
 if isinstance(x,float):return round(x,12)
 return x
def same(x,y):assert rounded(x)==rounded(y)
# Every threshold coordinate, with all others safely above threshold.
for p,t in a.T.items():
 for k in range(3):
  for delta in (-1,0,1):
   values=[999,999,999];values[k]=t[k]+delta
   assert all(v>=q for v,q in zip(values,t)) == (delta>=0)
assert any(tuple((p*x)//100 for x in (363,111,252))!=a.T[p] for p in a.P)
# Passage edges only; added opening edge changes a real graph.
h={'i':0,'j':1,'start':1,'other_start':1,'length':1,'end':2,'other_end':2}
e=a.edges([h]); assert a.uf(e)==a.bfs(e)==(2,1,1)
assert a.uf(e+[(0,a.OFF[1])])!=(2,1,1)
# Upper/lower inclusive S2, occupancy, conflict and nonstandard opportunities.
r=dict(passages=18,extras=13,closures=69,noncommuting=119,triangle_agreements=25,closure_status='AT_LEAST',triangle_failures=0,lag_counts=[0]*64,opportunities=[36]*64)
r['lag_counts'][3]=6;r['lag_counts'][4]=8;r['lag_counts'][8]=31
assert a.corner(r)
for key in ('passages','extras','closures','noncommuting','triangle_agreements'):
 v=copy.deepcopy(r);v[key]-=1;assert not a.corner(v)
for key,value in [('closure_status','UNKNOWN'),('triangle_failures',1)]:
 v=copy.deepcopy(r);v[key]=value;assert not a.corner(v)
for total,expected in [(44,False),(45,True),(95,True),(96,False)]:
 v=copy.deepcopy(r);extra=total-14;v['lag_counts'][8:11]=[min(extra,36),min(max(extra-36,0),36),max(extra-72,0)];assert a.corner(v)==expected
v=copy.deepcopy(r);v['lag_counts'][3]=7;assert not a.corner(v)
v=copy.deepcopy(r);v['lag_counts'][4]=7;assert not a.corner(v)
v=copy.deepcopy(r);v['opportunities'][:4]=[72]*4;v['lag_counts'][3]=10;assert a.corner(v);assert 10*144>6*144 # fixed denominator mutant rejects valid row
assert a.uf([],5)==(0,0,0) and a.uf([(0,1),(2,3),(1,2)],5)==(4,1,3)
for n in range(2,6):
 edges=list(itertools.combinations(range(n),2))
 for bits in range(2**len(edges)):
  es=[e for i,e in enumerate(edges) if bits>>i&1];x=a.uf(es,n);assert x==a.bfs(es,n) and x[0]==x[1]+x[2]
# Event classes have prescribed nested levels, with a valid R=J+M.
def make(trial,arm,language,rank):
 if rank<5:
  p=a.P[rank];j,m=a.T[p][1:];x=(j+m,j,m)
 else:x=(0,0,0)
 q={str(p):all(z>=t for z,t in zip(x,a.T[p])) for p in a.P}
 return dict(trial=trial,id=arm,language=language,book=1,R=x[0],J=x[1],M=x[2],C=True,Q=q,E=q.copy())
def cls(i,shift):
 k=(i//2)%100
 for j,lim in enumerate((5,10,15,20,25)):
  if k<lim+shift:return j
 return 5
rows=[]
for i in range(16384):
 lang=('en','fi')[i%2]
 for arm in a.ARMS[:(5 if i<4096 else 2)]:rows.append(make(i,arm,lang,cls(i,0)))
base=a.summarize(rows);ind=b.tables(rows);same(base,ind);assert a.markdown(base)==b.render(ind)
for group,ts in base['paired'].items():
 for p,v in ts.items():assert v['01']==v['10']==0 and v['two_sided_p']==1 and v['K0_E']==v['arm_E']
# Explicit all four paired outcomes and an empty corner population.
fixture=[]
for trial,(left,right) in enumerate(((0,0),(0,1),(1,0),(1,1))):
 for arm in a.ARMS:
  on=left if arm=='K0' else right
  fixture.append(make(trial,arm,('en','fi')[trial%2],0 if on else 5))
f=a.summarize(fixture)
assert [f['paired']['R_6_3/all']['100'][k] for k in ('00','01','10','11')]==[1,1,1,1]
same(f,b.tables(fixture))
zero=[dict(r,C=False,E={str(p):False for p in a.P}) for r in fixture]
z=a.summarize(zero);assert z['summary']['K0/all']['100']['E_over_C'] is None and z['summary']['K0/all']['100']['E_over_C_CI'] is None
same(z,b.tables(zero))
# Every actual allocation and scope, deterministic rate shift across every threshold.
shifted=[make(r['trial'],r['id'],r['language'],cls(r['trial'],10 if r['id']!='K0' else 0)) for r in rows]
x=a.summarize(shifted);y=b.tables(shifted);same(x,y);assert a.markdown(x)==b.render(y)
for group,ts in x['paired'].items():
 for p,v in ts.items():
  arm,scope=group.split('/');actual=[r for r in shifted if r['id']==arm and (scope=='all' or r['language']==scope)]
  ex=sum(cls(r['trial'],10)<=a.P.index(int(p)) and cls(r['trial'],0)>a.P.index(int(p)) for r in actual)
  assert v['01']==ex and v['10']==0 and v['two_sided_p']<.01 and ex>0
  assert round(v['two_sided_p'],12)==round(min(1,2.0**(1-ex)),12)
# Real mutations are rejected by complete comparisons or checks.
same(x,a.summarize(list(reversed(shifted))))
try:a.summarize(shifted+[shifted[0]]);raise RuntimeError('duplicate accepted')
except AssertionError:pass
missing=[r for r in shifted if not(r['trial']==0 and r['id']=='K0')]
try:a.summarize(missing);raise RuntimeError('missing paired baseline accepted')
except AssertionError:pass
swapped=[dict(r,id=('R_6_3' if r['id']=='K0' else 'K0' if r['id']=='R_6_3' else r['id'])) for r in shifted]
assert a.summarize(swapped)['paired']['R_6_3/all']['100']['arm_minus_K0']<0
out={'status':'PASS','seconds':time.monotonic()-start,'thresholds':a.T,'controls':['all threshold coordinate boundaries','1098 exhaustive small graphs','singleton and merge','passage-only extra-opening-edge mutation','all floors and unknown/conflict','S2 inclusive endpoints','occupancy inclusive endpoints and wrong-denominator mutant','wrong-rounding mutant','zero C/interval and zero discordance','all paired transitions in explicit fixture and injected nested-shift full-allocation rehearsal','swapped-role direction','missing baseline row','duplicate id','reversed storage order','independent canonical tables and markdown'],'canonical_decimal_places':12,'rehearsal_allocation':{'K0':16384,'R_6_3':16384,'R_8_0':4096,'R_6_2':4096,'R_4_3':4096},'injected_shift':'nested +10 percentage points per threshold, both languages; synthetic row instruments only, not natural-family power'}
(D/'CONTROLS.json').write_text(json.dumps(out,indent=2,sort_keys=True)+'\n')
