import json
from reducers627 import score
S=[list(range(30)) for _ in range(9)]
H=[]
def edge(i,j,n,wrong=False):
 m=[[a,(1-a if wrong and a in (0,1) else a)] for a in range(n)]
 return {'i':i,'j':j,'start':0,'end':n,'other_start':0,'other_end':n,'offset':0,'length':n,'arrows':m}
for i,j in [(0,1),(1,2),(0,2)]:H.append(edge(i,j,25))
p={'S':S,'H':H,'guards':0,'selected_guards':0,'trial':0,'arm':'NG','language':'en','book':'x'}
a=score(p);assert a['triangle']==25 and a['conflicts']==0 and a['hits']['triangle']
p['H']=[edge(i,j,24) for i,j in [(0,1),(1,2),(0,2)]];b=score(p);assert b['triangle']==24 and not b['hits']['triangle']
p['H']=[edge(0,1,25),edge(1,2,25),edge(0,2,25,True)];c=score(p);assert c['conflicts']>0 and not c['hits']['triangle']
p['H']=[];p['S']=[[1,2,3,4,5],[1,2,9,4,5]]+[[10+i] for i in range(7)]
d=score(p);assert d['prefix_lengths'][0]==2 and d['lag_counts'][:2]==[1,1] and d['opportunities'][:3]==[1,1,0] and d['first_counts'][:2]==[1,0] and d['risk_counts'][:2]==[1,0]
p['S'][0]=[1,1,3]; assert score(p)['doubles']==1
print(json.dumps({'triangle_24_25_and_conflict':'PASS','prefix_first_censor_double':'PASS','status':'PASS'}))
