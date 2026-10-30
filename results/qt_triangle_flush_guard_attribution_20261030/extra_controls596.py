#!/usr/bin/env python3
import copy,json,sys
from diagnostic596 import replay,masks,triangles
k=dict(deck=list(range(7)),read=[0,1,2],spare=3,kind='QT',d=2,guard=True,S=[1,2,3,4,5,6,0],actions=[[1,0,2,3,4,5,6],[0,2,1,3,4,5,6],[0,1,3,2,4,5,6]])
a=(0,0,0,0,1,0,0);b=(0,1,0,0,1,0,0)
_,ta=replay(k,a);_,tb=replay(k,b);z=masks(a,b,ta,tb,2,0,True)
assert z['G']=={4,5} and z['selected']=={4} and 6 not in z['G']
ku=dict(k,guard=False);_,ua=replay(ku,a);_,ub=replay(ku,b);u=masks(a,b,ua,ub,2,0,False)
assert not u['G'] and set(range(2,4))<=u['F'] and 4 not in u['unknown']
assert ua[2][1]!=ub[2][1] and ua[3][1]!=ub[3][1] and ua[4][1]==ub[4][1]
# A wrong-state mutation breaks the frozen-map equality at a later tick.
bad=copy.deepcopy(tb); bad[5][0][0],bad[5][0][1]=bad[5][0][1],bad[5][0][0]
try:masks(a,b,ta,bad,2,0,True)
except AssertionError: pass
else: raise AssertionError('wrong conjugation mutation was not caught')
assert triangles([],[])==dict(support=0,conflicts=0,triangles=0,details=[])
serial=json.loads(json.dumps(z,default=lambda x:sorted(x),sort_keys=True));assert serial['G']==[4,5]
print(json.dumps({'repair_example':{'left':a,'right':b,'F':sorted(z['F']),'bank_G':sorted(z['G']),'selected_G':sorted(z['selected']),'restored_at':6},'guard_free_G':0,'mutation_detected':True,'empty_reducer':True,'serialization_roundtrip':True},sort_keys=True))
