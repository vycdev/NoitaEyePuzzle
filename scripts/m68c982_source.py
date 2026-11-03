"""980 menu-conditioned form quotient using969 six-letter copy contexts; book remainder, disclosed seams."""
from m68c982_common import *
LENGTHS=L
TREE=[(i,j,24 if i<3 and j<3 else 2 if i<3 else 20 if i>=6 else 9 if i in(4,6,7,8)and j in(4,6,7,8)else 5)for i in range(9)for j in range(i+1,9)]
GROUPS=[([0,1,2],[28,31,34]),([0,1,2],[64,67,70]),([3,4,5,6,7],[28,31,34,37,40]),([3,8],[65,73]),([5,8],[78,39])]
OFF=[sum(LENGTHS[:b])for b in range(9)]
PAIRS=[(b,s,bs[j],ss[j],34)for bs,ss in GROUPS for i,(b,s)in enumerate(zip(bs,ss))for j in range(i+1,len(bs))]
def components():
 parent=list(range(1027))
 def root(x):
  while parent[x]!=x:parent[x]=parent[parent[x]];x=parent[x]
  return x
 def join(x,y):parent[root(y)]=root(x)
 for b,c,n in TREE:
  for j in range(n):join(OFF[b]+j,OFF[c]+j)
 for b,s,c,t,n in PAIRS:
  # Corrected969/972 six preceding letters:40 equal letters per copied block.
  for j in range(-6,n):join(OFF[b]+s+j,OFF[c]+t+j)
 ids=[root(j)for j in range(1027)];edges=set()
 for b,c,n in TREE:
  x,y=ids[OFF[b]+n],ids[OFF[c]+n];assert x!=y;edges.add(tuple(sorted((x,y))))
 return ids,edges
IDS,EDGES=components()

def fill(streams,A,seed,crib=None,anchor=False):
 rng=random.Random(seed);values={};adj={}
 for x,y in EDGES:adj.setdefault(x,set()).add(y);adj.setdefault(y,set()).add(x)
 if crib:
  for b,row in enumerate(crib):
   for j,ch in enumerate(row):
    r=IDS[OFF[b]+j];assert r not in values or values[r]==ch,('Incompatible crib copy',b,j);values[r]=ch
 for x,y in EDGES:
  if x in values and y in values:assert values[x]!=values[y],('Crib fork',x,y)
 used=[]
 for b in range(9):
  source=streams[b];offset=0 if anchor else rng.randrange(max(1,len(source)-LENGTHS[b]));used.append({'body':b,'source_offset':offset})
  for j in range(LENGTHS[b]):
   r=IDS[OFF[b]+j]
   if r in values:continue
   # Each chosen character is a literal source character. At a fork, advance
   # to another source position if needed; this creates a disclosed seam.
   k=offset+j;forbidden={values[v]for v in adj.get(r,[])if v in values}
   while source[k%len(source)]in forbidden:k+=1
   values[r]=source[k%len(source)]
 text=[[values[IDS[OFF[b]+j]]for j in range(LENGTHS[b])]for b in range(9)]
 assert all(text[b][:n]==text[c][:n]and text[b][n]!=text[c][n]for b,c,n in TREE)
 assert all(text[b][s-6:s+n]==text[c][t-6:t+n]for b,s,c,t,n in PAIRS)
 return text,used
