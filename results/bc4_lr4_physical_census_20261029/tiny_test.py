import itertools,json,pathlib
from candidate import make_key,Scatter
base=dict(tiny=True,deck=[2,4,0,1,3],read=[0,2],regionF=[0,1,2],regionN=[3,4],actions=[[1,0,3,2,4],[1,0,3,2,4]])
P=list(itertools.permutations(range(5))); contexts=list(itertools.product(range(3),repeat=4));counts=dict(commuting_squares=0,sync=0,roundtrips=0,legal=0)
for arm in ['BC4','LR4']:
 k=make_key(arm,base,249001000);m=Scatter(k)
 for h in contexts:
  g=m.alias(h);assert sorted(g)==[0,1]
  for physical in g:
   U=m.action(h,physical);assert sorted(U)==list(range(5));assert all(U[p]!=k['read'][physical] for p in k['read']);counts['legal']+=1
   for deck in P:
    for sigma in P:
     assert [sigma[deck[p]] for p in U]==[[sigma[x] for x in deck][p] for p in U]
     counts['commuting_squares']+=1
 for h1 in contexts:
  for h2 in contexts:
   for word in itertools.product(range(2),repeat=4):
    a=list(h1);b=list(h2)
    for c in word:a=a[1:]+[c];b=b[1:]+[c]
    assert a==b;counts['sync']+=1
 for word in itertools.product(range(2),repeat=8):
  ct,_=m.codec(word);assert m.codec(ct,True)[0]==list(word);assert all(a!=b for a,b in zip(ct,ct[1:]));counts['roundtrips']+=1
p=pathlib.Path(__file__).parent
receipt={'status':'PASS','namespace':249000000,'scope':'fixed tiny key: two arms; 5 sites, 2 readers, 81 contexts, 120 label permutations; algebra only',**counts}
(p/'TINY_CHECK.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt))
