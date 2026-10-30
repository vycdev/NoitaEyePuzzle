"""Five-floor recount from slices. Paths use explicit stacks and interval intersections."""
from collections import defaultdict
from itertools import combinations
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def calculate(S,H):
 outgoing=defaultdict(list);maps=[];extras=[];offsets=defaultdict(set)
 for h in H:
  i,j,a,b,n=(h[x] for x in ('i','j','start','other_start','length'))
  if i>j:i,j,a,b=j,i,b,a
  f=dict(zip(S[i][a:a+n],S[j][b:b+n]));inverse={v:k for k,v in f.items()}
  assert len(f)==len(inverse) and sorted(map(list,f.items()))==h['arrows']
  maps.append(f);extras.append((i,j,a,b,n) not in ANCHORS);offsets[i,j].add(b-a)
  for x,y,p,d,m in ((i,j,a,b-a,f),(j,i,b,a-b,inverse)):
   k=sum(map(len,outgoing.values()));outgoing[x].append((x,y,p,p+n,d,m,k))
 # IDs assigned in map order (forward, reverse), irrespective of outgoing grouping.
 for index,h in enumerate(H):
  pass
 # reconstruct IDs from original record order
 outgoing.clear()
 for index,h in enumerate(H):
  i,j,a,b,n=(h[x] for x in ('i','j','start','other_start','length'))
  if i>j:i,j,a,b=j,i,b,a
  f=maps[index];inverse={v:k for k,v in f.items()}
  outgoing[i].append((i,j,a,a+n,b-a,f,2*index));outgoing[j].append((j,i,b,b+n,a-b,inverse,2*index+1))
 noncom=0
 for i,j in combinations(range(len(maps)),2):
  if not(extras[i] or extras[j]):continue
  f,g=maps[i],maps[j]
  for x in f.keys()&g.keys():
   if g[x] in f and f[x] in g and f[g[x]]!=g[f[x]]:noncom+=1
 tri=bad=0
 for first in [e for edges in outgoing.values() for e in edges]:
  for second in outgoing[first[1]]:
   if second[1]==first[0]:continue
   for third in outgoing[second[1]]:
    if third[1]!=first[0] or first[4]+second[4]+third[4]!=0:continue
    lo=max(first[2],second[2]-first[4],third[2]-first[4]-second[4]);hi=min(first[3],second[3]-first[4],third[3]-first[4]-second[4])
    symbols=set(S[first[0]][lo:hi]) if lo<hi else set();matches=[]
    for x in symbols:matches.append(third[5][second[5][first[5][x]]]==x)
    bad+=matches.count(False)
    if all(matches):tri=max(tri,len(symbols))
 found=nodes=0;unknown=False
 for root in range(len(S)):
  for first in outgoing[root]:
   if first[1]<=root:continue
   stack=[([first],{root,first[1]})]
   while stack and found<70 and not unknown:
    path,seen=stack.pop();nodes+=1
    if nodes>20000000:unknown=True;break
    choices=[]
    for edge in outgoing[path[-1][1]]:
     if edge[6]==path[-1][6]^1:continue
     seq=path+[edge];shift=0;lo=-10**9;hi=10**9
     for e in seq:
      lo=max(lo,e[2]-shift);hi=min(hi,e[3]-shift);shift+=e[4]
     if lo>=hi:continue
     if edge[1]==root:
      if len(seq)<=8 and shift==0 and first[6]<(edge[6]^1):found+=1
     elif len(seq)<8 and edge[1]>root and edge[1] not in seen:choices.append((seq,seen|{edge[1]}))
     if found>=70:break
    stack.extend(reversed(choices))
   if found>=70 or unknown:break
  if found>=70 or unknown:break
 z={'passages':len(H),'extras':sum(extras),'noncommuting':noncom,'triangle_agreements':tri,'triangle_failures':bad,'closures':min(found,70),'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if found>=70 else 'EXACT','max_offsets':max(map(len,offsets.values()),default=0),'pair_offsets':{f'{i},{j}':sorted(v) for (i,j),v in offsets.items()}}
 z['J5']=len(H)>=18 and sum(extras)>=13 and found>=69 and not unknown and noncom>=119 and tri>=25 and bad==0
 return z
