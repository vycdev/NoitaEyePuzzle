import copy, json, pathlib
from physical468 import check
n=9; read=[0,1,2]; S=list(range(n)); pairs=[[[a,3],[4,5]] for a in read]; acts=[]
for ps in pairs:
 t=list(range(n))
 for x,y in ps:t[x],t[y]=t[y],t[x]
 acts.append([S[x] for x in t])
k={'n':9,'a':3,'m':2,'F':[0,1,2,3],'deck':list(range(n)),'read':read,'S':S,'pairs':pairs,'actions':acts}
p={'n':9,'a':3,'f':4,'m':2,'lengths':[9,6]};pt=[[0,1,2]*3,[2,1,0]*2]
def independent_encode(k,pt):
 result=[]
 for row in pt:
  deck=k['deck'][:]; out=[]
  for x in row:
   out.append(deck[k['read'][x]])
   new=[None]*n
   for i,origin in enumerate(k['actions'][x]):new[i]=deck[origin]
   deck=new
  result.append(out)
 return result
ct=independent_encode(k,pt);assert check(k,pt,ct,p)[0]
bad=copy.deepcopy(ct);bad[1][0]=(bad[1][0]+1)%n;assert not check(k,pt,bad,p)[0]
bad=copy.deepcopy(k);bad['actions'][0][0],bad['actions'][0][1]=bad['actions'][0][1],bad['actions'][0][0];assert not check(bad,pt,ct,p)[0]
bad=copy.deepcopy(k);bad['pairs'][0][0]=[0,0];assert not check(bad,pt,ct,p)[0]
bad=copy.deepcopy(k);bad['F']=[0,1,3,4];assert not check(bad,pt,ct,p)[0]
path=pathlib.Path(__file__).parent/'generated'/'physical_controls.json';path.write_text(json.dumps({'supplied_key':True,'cipher_corruption':True,'action_corruption':True,'pair_corruption':True,'partition_corruption':True},indent=2)+'\n')
print(path.read_text())
