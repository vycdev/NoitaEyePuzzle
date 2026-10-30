import itertools,json,pathlib
from inverse597 import codec
from counters597 import returns
D=pathlib.Path(__file__).resolve().parent
n=chars=0
for line in (D/'generated/toys.jsonl').open():
 q=json.loads(line);out,t=codec(q['k'],q['word'],capture=True)
 assert out==q['out'] and [list(x) for x in t]==q['trace']
 assert codec(q['k'],out,True)[0]==q['word'];n+=1;chars+=len(out)
# Boundary and recurrent/first-return fixture, a single eligible pair.
x=[0]+list(range(1,70));y=[0]+list(range(100,169));
for lag in (4,5,8,64):y[1+lag]=x[1+lag]
r=returns([x,y]);assert r['S2']==3 and r['E8']==1 and [r['lag_counts'][i-1] for i in (4,5,8,64)]==[1]*4 and r['first_counts'][3]==1 and sum(r['first_counts'])==1
r=returns([[0,1,2,3],[0,9,8,7]]);assert r['S2']==0 and r['E8'] is None and sum(r['first_counts'])==0
res={'status':'partial','toy_words':n,'characters':chars,'sizes':[7,8,9],'delays':[2,3],'guards':[False,True],'checks':'every tick pull vs inverse, exact decode, relabel equivariance','lag_fixtures':'PASS'}
(D/'TOY_CONTROLS.json').write_text(json.dumps(res,indent=2)+'\n');print(res)
from counters597 import structure
# Three directed identity passages form a full-support triangle.
def tri(size,conflict=False):
 S=[list(range(size)) for _ in range(9)];H=[]
 for i,j in [(0,1),(1,2),(0,2)]:
  mapping=list(range(size))
  if conflict and (i,j)==(0,2):mapping[0],mapping[1]=mapping[1],mapping[0]
  H.append(dict(i=i,j=j,start=0,end=size,other_start=0,other_end=size,length=size,offset=0,arrows=list(enumerate(mapping))))
 return structure(S,H)
a,b,c=tri(24),tri(25),tri(25,True)
assert not a['hits']['triangle_agreements'] and b['hits']['triangle_agreements'] and not c['hits']['triangle_agreements'] and c['triangle_failures']>0
# Physical isolated forks: compare d ticks after the differing symbol. After flush,
# sigma maps same-site faces from left to right; guard can break emitted covariance.
counts={'unguarded_early_equal':0,'guarded_early_equal':0,'guarded_post_flush_failure':0,'post_flush_checks':0}
for guard in (False,True):
 for d in (2,3):
  n=7;S=list(range(1,n))+[0];actions=[]
  for j in (2,3):
   p=list(range(n));p[0],p[j]=p[j],p[0];actions.append([S[i] for i in p])
  k=dict(deck=list(range(n)),read=[0,1],spare=2,S=S,actions=actions,kind='QT',d=d,guard=guard)
  for plen in range(4):
   for prefix in itertools.product(range(2),repeat=plen):
    for suffix in itertools.product(range(2),repeat=7):
     left=list(prefix)+( [0] )+list(suffix);right=list(prefix)+[1]+list(suffix)
     lo,lt=codec(k,left,capture=True);ro,rt=codec(k,right,capture=True);t=plen
     early=sum(lo[t+i]==ro[t+i] for i in range(1,d+1))
     counts['guarded_early_equal' if guard else 'unguarded_early_equal']+=early
     D1=lt[t+d][4];D2=rt[t+d][4];sigma={a:b for a,b in zip(D1,D2)}
     for i in range(t+d+1,len(left)):
      counts['post_flush_checks']+=1
      if sigma[lo[i]]!=ro[i] and guard:counts['guarded_post_flush_failure']+=1
assert counts['unguarded_early_equal']==0 and counts['guarded_early_equal']>0 and counts['guarded_post_flush_failure']>0
res.update(status='PASS',triangle_fixtures='PASS',fork_counts=counts)
(D/'TOY_CONTROLS.json').write_text(json.dumps(res,indent=2)+'\n');print(res)
