import json,pathlib,itertools
from inverse607 import codec
from reducers607 import lag,floor_flags,structure
from analysis607 import writers
D=pathlib.Path(__file__).resolve().parent;G=D/'generated';n=chars=0
for line in (G/'toys.jsonl').open():
 q=json.loads(line);out,tr=codec(q['k'],q['word'],trace=True);assert out==q['out'];assert codec(q['k'],out,True)[0]==q['word']
 for a,b in zip(tr,q['trace']):assert list(a)==[b['c'],b['a'],b['guard'],b['selected'],b['deck']]
 n+=1;chars+=len(out)
x=[0]+list(range(1,70));y=[0]+list(range(100,169))
for i in (4,5,8,32,64):y[i+1]=x[i+1]
r=lag([x,y]);assert [r['lag_counts'][i-1] for i in (4,5,8,32,64)]==[1]*5 and r['S2']==4 and r['E8']==.75 and all(r['opportunities'])
r=lag([[0,1,2,3],[0,9,8,7]]);assert r['S2']==0 and r['E8'] is None
base={'passages':18,'extras':13,'closures':69,'noncommuting':119,'triangle_agreements':25,'triangle_failures':0,'max_offsets':4}
assert all(floor_flags(base).values())
for key,val in [('closures',None),('triangle_agreements',24),('triangle_failures',1),('max_offsets',3)]:
 q=dict(base);q[key]=val;flags=floor_flags(q)
 if key=='max_offsets':assert all(v for k,v in flags.items() if k!='max_offsets') and not flags[key]
 else:assert not flags['triangle_agreements' if key=='triangle_failures' else key]
def tri(size,conflict=False):
 S=[list(range(size)) for _ in range(9)];H=[]
 for i,j in [(0,1),(1,2),(0,2)]:
  p=list(range(size))
  if conflict and (i,j)==(0,2):p[0],p[1]=p[1],p[0]
  H.append(dict(i=i,j=j,start=0,end=size,other_start=0,other_end=size,length=size,offset=0,arrows=list(enumerate(p))))
 return structure(S,H)
assert not tri(24)['hits']['triangle_agreements'] and tri(25)['hits']['triangle_agreements'] and not tri(25,True)['hits']['triangle_agreements']
writers([],G/'empty_rebuild');assert json.loads((G/'empty_rebuild/failure.json').read_text())['status']=='EMPTY_INPUT'
print(json.dumps({'toys':n,'characters':chars,'historical_tick_equality':True,'boundary_and_floor_fixtures':'PASS','empty_rebuild':'PASS'}))
