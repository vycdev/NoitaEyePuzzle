import itertools as it,json,time
from core import *
t=time.monotonic(); count=0
for n in (2,3):
 ps=list(it.permutations(range(n))); words=[w for k in range(4) for w in it.product(range(2),repeat=k)]
 for u,v,d in it.product(ps,repeat=3):
  for readers in it.product(range(n),repeat=2):
   for a in words:
    for b in words:
     if len(a)!=len(b): continue
     trace([u,v],readers,a,b,tuple(range(n)),d);count+=1
for n in (4,5,6):
 ident=tuple(range(n));u=list(ident);u[0],u[1]=u[1],u[0];v=list(ident);v[1],v[2]=v[2],v[1]
 assert comp(u,v)!=comp(v,u)
 for a in it.product(range(2),repeat=3):
  for b in it.product(range(2),repeat=3):trace([u,v],[0,1],a,b,ident,tuple(u));count+=1
# scanner edge behavior and relation priority
assert runs([0]*90,[1]+[0]*89,1,65)==[(1,65,True,True)]
assert runs([0]*90,[1]*65+[0]*25,1,65)==[]
assert runs([0]*90,[1]*56+[0]*34,1,65)==[(56,65,False,True)]
assert classify((0,1,2),[0]*8,[0]*8)=='R2'
assert classify((0,2,1),[0]*8,[0]*8)=='R3'
assert classify((0,1,2),[0]*8,[1]*8)=='R4'
# legal FIFO: readers 0,1; queue 2..5; rotating queue with an emitted face
q=[2,3,4,5]; identity=tuple(range(6)); deck=identity; history=[]
for a in [0,1,0,1,0,1,0,1]:
 U=list(identity); U[a]=q[0]; U[q[0]]=q[1]; U[q[1]]=q[2]; U[q[2]]=q[3]; U[q[3]]=a
 c,deck=tick(deck,a,U);history.append(c)
 if len(history)>=4: assert [deck[x] for x in q]==history[-4:]
print(json.dumps({'binary_word_pairs':count,'n_le_3':'all actions, entering discrepancies and reader pairs, equal length 0..3','n_4_to_6':'one noncommuting action fixture each, all length 3 binary pairs','scanner_and_fifo':'PASS','seconds':time.monotonic()-t},indent=2))
