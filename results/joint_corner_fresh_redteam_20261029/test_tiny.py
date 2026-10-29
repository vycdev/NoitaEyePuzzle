from core import Engine,gates
n=5;read=[0,2];f=[0,1,2];g=[3,4];U=[3,1,4,0,2];deck=[2,4,0,1,3]
for kind in ('TB3','DP2','GX'):
 e=Engine(kind,deck,read,[U,U],f,g,236000111)
 for h0 in range(3):
  for h1 in range(3):
   for a in range(2):
    u=e.action((h0,h1),a);assert sorted(u)==list(range(n)) and all(u[p]!=read[a] for p in read)
 inp=[i%2 for i in range(50)];ct,_=e.codec(inp);assert e.codec(ct,True)[0]==inp and all(a!=b for a,b in zip(ct,ct[1:]))
assert len(gates(2,236000111))==4
print('PASS five-site permutation/ejection all contexts, odd context gate and roundtrips')
