"""Maximal injective passage enumeration and six structure counters."""
from collections import Counter,defaultdict
from itertools import combinations
import time
SPECIAL={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def prefix(a,b):
 for i,(x,y) in enumerate(zip(a,b)):
  if x!=y:return i
 return min(len(a),len(b))
def passages(S):
 cuts=[max([0]+[prefix(S[i],S[j]) for j in range(i)]) for i in range(9)];out=[]
 for i,j in combinations(range(9),2):
  a,b=S[i],S[j]
  for offset in range(1-len(a),len(b)):
   lo=max(cuts[i],cuts[j]-offset,0,-offset);hi=min(len(a),len(b)-offset)
   if hi-lo<24:continue
   right=lo;prev=-1;f={};r={};freq=Counter();eq=0
   for left in range(lo,hi):
    while right<hi:
     x,y=a[right],b[right+offset]
     if (x in f and f[x]!=y) or (y in r and r[y]!=x):break
     f[x]=y;r[y]=x;freq[x,y]+=1;eq+=int(x==y);right+=1
    length=right-left
    if right>prev:
     if length>=24 and 4*eq<=length and length-len(f)>=3:
      out.append({'i':i,'j':j,'start':left,'end':right,'other_start':left+offset,'other_end':right+offset,'offset':offset,'length':length,'strength':length-len(f),'distinct':len(f),'literal_equalities':eq,'arrows':sorted([list(x) for x in f.items()])})
     prev=right
    if left<right:
     x,y=a[left],b[left+offset];freq[x,y]-=1;eq-=int(x==y)
     if not freq[x,y]:del f[x];del r[y]
 return out

def summarize(S,H,cap=10):
 def special(h):return (h['i'],h['j'],h['start'],h['other_start'],h['length']) in SPECIAL
 offsets=defaultdict(set);edges=[]
 for k,h in enumerate(H):
  i,j=h['i'],h['j'];f=dict(h['arrows']);rev={v:x for x,v in f.items()};assert len(f)==len(rev)
  assert all(f[x]==y for x,y in zip(S[i][h['start']:h['end']],S[j][h['other_start']:h['other_end']]))
  offsets[i,j].add(h['offset']);edges.append((i,j,h['start'],h['end'],h['offset'],f,2*k));edges.append((j,i,h['other_start'],h['other_end'],-h['offset'],rev,2*k+1))
 non=0
 for k,h in enumerate(H):
  f=dict(h['arrows'])
  for g0 in H[:k]:
   if special(h) and special(g0):continue
   g=dict(g0['arrows'])
   for x in f.keys() & g.keys():
    if f[x] in g and g[x] in f:non+=int(g[f[x]]!=f[g[x]])
 adj=defaultdict(list)
 for edge in edges:adj[edge[0]].append(edge)
 best=bad=0;witness=None
 for a,b,lo,hi,d,f,code in edges:
  for e in adj[b]:
   if e[1]==a:continue
   l=max(lo,e[2]-d);r=min(hi,e[3]-d)
   if l>=r:continue
   for z in adj[e[1]]:
    if z[1]!=a or d+e[4]+z[4]!=0:continue
    ll=max(l,z[2]-d-e[4]);rr=min(r,z[3]-d-e[4])
    if ll>=rr:continue
    labels=set(S[a][ll:rr]);n=sum(z[5][e[5][f[x]]]==x for x in labels);fail=len(labels)-n;bad+=fail
    if not fail and n>best:best=n;witness={'codes':[code,e[6],z[6]],'overlap':[ll,rr],'agree':n}
 started=time.monotonic();count=nodes=0;unknown=False
 def walk(root,at,seen,shift,lo,hi,first,last,depth):
  nonlocal count,nodes,unknown
  nodes+=1
  if nodes%16384==0 and time.monotonic()-started>cap:unknown=True;return
  for e in adj[at]:
   if e[6]==(last^1):continue
   l=max(lo,e[2]-shift);r=min(hi,e[3]-shift)
   if l>=r:continue
   n=depth+1;off=shift+e[4];b=e[1]
   if b==root:
    if 2<=n<=8 and off==0 and first<(e[6]^1):count+=1
   elif n<8 and b>root and b not in seen:walk(root,b,seen|{b},off,l,r,first,e[6],n)
   if unknown or count>=69:return
 for root in range(9):
  for e in adj[root]:
   if e[1]<=root:continue
   walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if unknown or count>=69:break
  if unknown or count>=69:break
 values={'passages':len(H),'extras':sum(not special(h) for h in H),'max_offsets':max(map(len,offsets.values()),default=0),'closures':count,'noncommuting':non,'triangle_agreements':best}
 floors={'passages':18,'extras':13,'max_offsets':4,'closures':69,'noncommuting':119,'triangle_agreements':25}
 hits={k:(None if k=='closures' and unknown else v>=floors[k]) for k,v in values.items()};hits['triangle_agreements']=hits['triangle_agreements'] and bad==0
 return {'values':values,'hits':hits,'closure_status':'UNKNOWN' if unknown else 'AT_LEAST' if count>=69 else 'EXACT','triangle_failures':bad,'triangle_witness':witness,'nodes':nodes}
