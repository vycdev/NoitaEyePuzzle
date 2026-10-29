#!/Users/vycdev/eyeloop/venv/bin/python
"""Development controls. This is not the specified complete production gate."""
import hashlib,itertools,json
from replay import Actions,stream,shuffle,run,scalar
P=311000000
payload=json.dumps([P,'test',0,[3,3,3]],separators=(',',':')).encode()
assert payload==b'[311000000,"test",0,[3,3,3]]'
assert hashlib.sha256(payload).hexdigest()=='e71464445ebc4e3227433f5cea71043363876d586665b809099ccb184796472c'
g=stream('test',0,[3,3,3],namespace=P)
assert [next(g) for _ in range(5)]==[3047406212,488705192,943679664,449396375,397437227]
assert all((x*n//2**32)<n for n in (1,2,82,83) for x in (0,1,2**32-1))
assert shuffle(iter([0,2**32-1,0]),4)==[1,3,2,0]
for mode in ['AC3','DC3']:
 k={'id':mode,'trial':311,'deck':list(range(83)),'read':[0,1,2]}
 actions=Actions(k,namespace=P);h=(3,3,3)
 for a in range(3):
  u=actions.get(h,a);assert sorted(u)==list(range(83));assert k['read'][a] not in [u[x] for x in k['read']];assert actions.get(h,a) is u
 for n in range(5):
  for x in itertools.product(range(3),repeat=n):
   x=list(x);c=run(k,x,actions=actions); assert c==run(k,x,location=True,actions=actions);assert run(k,c,decode=True,location=True,actions=actions)==x
   assert all(a!=b for a,b in zip(c,c[1:]))
 # A joint physical renaming retains the exact physical histories.
 perm=[2,0,1];rename=[perm.index(i) for i in range(3)]
 renamed=dict(k,read=[k['read'][i] for i in perm]); z=Actions(renamed,namespace=P)
 # Chart tags include physical names, so a fresh-key rename is not a covariance guarantee;
 # the explicit pi adapter keeps the original physical names and chart stream.
 adapted=dict(k,pi=perm)
 p=[0,1,2,1,0];assert run(adapted,p,actions=actions)==run(k,[perm[a] for a in p],actions=actions)
 assert run(adapted,run(adapted,p,actions=actions),decode=True,actions=actions)==p
z=scalar([[0]*25 for _ in range(9)])
assert z['den']==(25*9-sum((24,24,24,5,9,5,20,20,20))) and z['S2']==0 and z['E8'] is None and sum(z['opportunities'])==0
print(json.dumps({'status':'partial controls pass','hash_rng_shuffle':True,'fixture_namespace':P,'tiny_roundtrips_per_arm':121,'reuse_and_reader_exclusion':True,'physical_naming_adapter':True,'missing_e8':True,'production_gate':'NOT RUN'},indent=2))
# Controlled draw stream: force a rejected identity then legal +3.
import replay
original_stream=replay.stream
U32=2**32

def fake(*tags,namespace=None):
 if tags[0]=='action':return iter([0,0,0,(3*U32+82)//83])
 raise AssertionError('preloaded chart expected')
replay.stream=fake
try:
 k={'id':'AC3','trial':1,'deck':list(range(83)),'read':[0,1,2]};a=Actions(k,namespace=P);a.charts[(3,3,3)]=(list(range(83)),list(range(83)))
 u=a.get((3,3,3),0);assert a.rejections==1 and u==[(x+3)%83 for x in range(83)]
 def signs(*tags,namespace=None):return iter([0,(3*U32+82)//83])
 replay.stream=signs;k['id']='DC3';a=Actions(k,namespace=P);a.charts[(3,3,3)]=(list(range(83)),list(range(83)));u=a.get((3,3,3),0)
 assert u==[(3-x)%83 for x in range(83)]
 def signs2(*tags,namespace=None):return iter([U32//2,(3*U32+82)//83])
 replay.stream=signs2;a=Actions(k,namespace=P);a.charts[(3,3,3)]=(list(range(83)),list(range(83)));u=a.get((3,3,3),0)
 assert u==[(x+3)%83 for x in range(83)]
finally:replay.stream=original_stream
# After three identical physical letters, contexts align; deck states can differ
# but a fixed output-label permutation relates the common continuation.
k={'id':'AC3','trial':42,'deck':list(range(83)),'read':[0,1,2]};ac=Actions(k,namespace=P)
def suffix_trace(deck,h,letters):
 out=[]
 for a in letters:
  out.append(deck[k['read'][a]]);u=ac.get(h,a);deck=[deck[x] for x in u];h=(*h[1:],a)
 return out,deck,h
a,da,ha=suffix_trace(list(range(83)),(3,3,3),[0,1,2]);b,db,hb=suffix_trace(list(reversed(range(83))),(2,1,0),[0,1,2]);assert ha==hb==(0,1,2)
c,_,_=suffix_trace(da,ha,[2,0,1,0,2,1]);d,_,_=suffix_trace(db,hb,[2,0,1,0,2,1]);label_map={da[i]:db[i] for i in range(83)};assert [label_map[x] for x in c]==d
# Exhaust every short message for a hand-written five-site legal action.
from itertools import product
small_read=[0,1];small_u=[2,3,4,0,1]
assert 0 not in [small_u[x] for x in small_read] and 1 not in [small_u[x] for x in small_read]
for n in range(7):
 for msg in product(range(2),repeat=n):
  deck=list(range(5));ct=[]
  for a in msg:ct.append(deck[small_read[a]]);deck=[deck[x] for x in small_u]
  deck=list(range(5));decoded=[]
  for x in ct:
   found=[i for i in range(2) if deck[small_read[i]]==x];assert len(found)==1;decoded.append(found[0]);deck=[deck[x] for x in small_u]
  assert tuple(decoded)==msg
print('Forced rejection, signs, aligned-history covariance and 127 five-site round trips pass')
