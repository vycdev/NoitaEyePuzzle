"""Independent encrypter-based physical-position root checker.

Uses physical card destinations, never the consumer's pull table or deck state.
The independently pinned physical encrypter supplies the puzzle's physical moves.
"""
from sc1034_common import *
from sc1034_physical import physical_key

@functools.lru_cache(None)
def full_physical(A,w):
 return physical_key('M61_A4',w,list(range(83)),A)

def one_root(p,w):
 N=p['N'];A=p['A'];B=len(p['ct'])
 if N==83:rs,H,moves=full_physical(A,tuple(w))
 else:
  rs=[0,3];H=list(range(N));buf=(G/'tables/reduced_A4.actions').read_bytes();rows=[list(buf[((w[0]*A+w[1])*A+a)*N:((w[0]*A+w[1])*A+a+1)*N])for a in range(A)];moves=[[r.index(i)for i in range(N)]for r in rows]
 pos=[list(range(N))for _ in range(B)];text=[[]for _ in range(B)];names={};used={};rd={r:a for a,r in enumerate(rs)}
 for y,v in enumerate(p['fixed']):
  if v>=0:
   q=H[v]
   if q in used:return False,[-1,-1,2]
   names[y]=q;used[q]=y
 forks={}
 for b in range(B):
  for c in range(b+1,B):forks[b,c]=next((i for i,(u,v)in enumerate(zip(p['ct'][b],p['ct'][c]))if u!=v),min(len(p['ct'][b]),len(p['ct'][c])))
 def legal():
  for rel in p['ties']:
   b,t,c,u,n=rel
   for k in range(n):
    if len(text[b])>t+k and len(text[c])>u+k and text[b][t+k]!=text[c][u+k]:return False
  for b,t,c,u,n in p['unequal_fields']:
   if len(text[b])>=t+n and len(text[c])>=u+n and text[b][t:t+n]==text[c][u:u+n]:return False
  for(b,c),f in forks.items():
   n=min(f,len(text[b]),len(text[c]))
   if text[b][:n]!=text[c][:n]:return False
   if len(text[b])>f and len(text[c])>f and text[b][f]==text[c][f]:return False
  return True
 change=True
 while change:
  change=False
  for b in range(B):
   while len(text[b])<len(p['ct'][b]):
    t=len(text[b]);y=p['ct'][b][t];a=p['known'][b][t]if t<len(p['known'][b])else-1
    if a<0:
     if y not in names:break
     current=pos[b][names[y]]
     if current not in rd:return False,[b,t,1]
     a=rd[current]
    origin=pos[b].index(rs[a])
    if y in names and names[y]!=origin or origin in used and used[origin]!=y:return False,[b,t,2]
    names[y]=origin;used[origin]=y;text[b].append(a);pos[b]=[moves[a][v]for v in pos[b]]
    if not legal():return False,[b,t,3]
    change=True
 seen=set()
 for b in range(B):
  t=len(text[b])
  if t>=len(p['ct'][b]):continue
  y=p['ct'][b][t]
  if y in seen:continue
  seen.add(y);allowed=set(range(N))-set(used)
  for c in range(B):
   u=len(text[c])
   if u>=len(p['ct'][c])or p['ct'][c][u]!=y:continue
   a=p['known'][c][u]if u<len(p['known'][c])else-1
   readers=rs if a<0 else[rs[a]];allowed&={pos[c].index(r)for r in readers}
  if not allowed:return False,[b,t,4]
 return True,None

def roots(p,only=None):
 live=[];dead=[]
 for w in itertools.product(*p['domains']):
  index=w[0]*p['A']+w[1]
  if only is not None and index not in only:continue
  ok,why=one_root(p,w)
  if ok:live.append(index)
  else:dead.append([index,*why])
 return live,dead
