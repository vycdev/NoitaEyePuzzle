import json,pathlib,collections
P=pathlib.Path(__file__).parent
lay=json.loads((P/'LAYOUT.json').read_text())['entries']
e=[]
for a,b,lo,hi in [(0,1,0,24),(0,1,28,32),(0,1,36,49),(6,8,0,20),(6,8,22,53)]:
 e += [((a,k),(b,k),'kin') for k in range(lo,hi)]
for i,x in enumerate(lay):e += [((x['i'],x['start']+k),(x['j'],x['other_start']+k),i) for k in range(x['length'])]
adj=collections.defaultdict(list)
for a,b,t in e:adj[a].append((b,t));adj[b].append((a,t))
for a,b,lo,hi in [(0,1,24,28),(0,1,32,36),(6,8,20,22)]:
 for k in range(lo,hi):
  x=(a,k);y=(b,k);todo=collections.deque([x]);prev={x:None}
  while todo:
   at=todo.popleft()
   for z,t in adj[at]:
    if z not in prev:prev[z]=(at,t);todo.append(z)
  if y in prev:
   path=[];z=y
   while prev[z]:q,t=prev[z];path.append([q,z,t]);z=q
   print('CONTRADICTION',x,y,path[::-1])
