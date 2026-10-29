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
