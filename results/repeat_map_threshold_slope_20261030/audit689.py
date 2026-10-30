"""Independent supplied-key physical roundtrip and synthetic passage/floor audit."""
from collections import defaultdict
from itertools import combinations
import analysis689 as a
ANCHORS={(6,7,67,70,34),(7,8,33,32,33),(7,8,67,65,33),(1,2,28,33,28),(6,8,67,68,30)}
def physical(k, sequence, reverse=False):
 deck=k['deck'][:];fifo=[None]*k['d'];last=None;history=[];out=[];guards=selected=0;A=len(k['read'])
 for val in sequence:
  kind=k['kind']; shift=0 if kind=='K0' else sum(history) if kind=='LF4' else sum(v+1 for v in fifo if v is not None)
  if kind=='RAIL':sites=[2*((i+shift)%(len(deck)//2)) for i in range(A)]
  else:sites=[k['read'][(shift-i if kind=='LF4' else i+shift)%A] for i in range(A)]
  bank=[deck[p] for p in sites];idx=bank.index(last) if k['guard'] and last in bank else -1
  if idx>=0:bank[idx]=deck[k['spare']];guards+=1
  assert len(set(bank))==A
  letter=bank.index(val) if reverse else val;face=bank[letter];out.append(letter if reverse else face);selected+=idx==letter
  move=letter if not fifo else fifo.pop(0);perm=k['S'] if move is None else k['actions'][move];deck=[deck[x] for x in perm]
  if k['d']:fifo.append(letter)
  if kind=='LF4':history=(history+[letter])[-3:]
  last=face
 return out,guards,selected
def check_physical(p):
 guards=selected=0
 for plain,cipher in zip(p['pt'],p['S']):
  out,g,s=physical(p['key'],plain);back,_,_=physical(p['key'],cipher,True);assert out==cipher and back==plain;guards+=g;selected+=s
 assert (guards,selected)==(p['guards'],p['selected_guards']);return sum(map(len,p['pt']))
def discovery(S):
 cuts=[]
 for i,s in enumerate(S):
  prefixes=[next((j for j,(x,y) in enumerate(zip(s,t)) if x!=y),min(len(s),len(t))) for t in S[:i]]
  cuts.append(max([0]+prefixes))
 result=[]
 for i,j in combinations(range(9),2):
  x,y=S[i],S[j]
  for offset in range(1-len(x),len(y)):
   low=max(cuts[i],cuts[j]-offset,0,-offset);high=min(len(x),len(y)-offset)
   if high-low<24:continue
   previous=None
   for begin in range(low,high):
    forward={};inverse={};eq=0;end=begin
    for pos in range(begin,high):
     u,v=x[pos],y[pos+offset]
     if (u in forward and forward[u]!=v) or (v in inverse and inverse[v]!=u):break
     forward[u]=v;inverse[v]=u;eq+=u==v;end=pos+1
    size=end-begin
    if end!=previous and size>=24 and 4*eq<=size and size-len(forward)>=3:
     result.append({'i':i,'j':j,'start':begin,'end':end,'other_start':begin+offset,'other_end':end+offset,'offset':offset,'length':size,'strength':size-len(forward),'distinct':len(forward),'literal_equalities':eq,'arrows':[[u,forward[u]] for u in sorted(forward)]})
    previous=end
 return result
def floors(S,H):
 # Each directed passage has a domain interval, signed offset and a partial map.
 directed=[]; nc=0
 for n,h in enumerate(H):
  f=dict(h['arrows']);inv={v:k for k,v in f.items()};i,j=h['i'],h['j'];d=h['offset']
  directed.extend([(i,j,h['start'],h['end'],d,f,2*n),(j,i,h['other_start'],h['other_end'],-d,inv,2*n+1)])
  for other in H[:n]:
   if (i,j,h['start'],h['other_start'],h['length']) in ANCHORS and (other['i'],other['j'],other['start'],other['other_start'],other['length']) in ANCHORS:continue
   g=dict(other['arrows'])
   nc+=sum(f[g[x]]!=g[f[x]] for x in f.keys()&g.keys() if g[x] in f and f[x] in g)
 bystart=defaultdict(list)
 for e in directed:bystart[e[0]].append(e)
 agree=conflict=0
 for e in directed:
  for f in bystart[e[1]]:
   if f[1]==e[0]:continue
   for g in bystart[f[1]]:
    if g[1]!=e[0] or e[4]+f[4]+g[4]!=0:continue
    lo=max(e[2],f[2]-e[4],g[2]-e[4]-f[4]);hi=min(e[3],f[3]-e[4],g[3]-e[4]-f[4]); labels=set(S[e[0]][lo:hi]) if lo<hi else set()
    err=sum(g[5][f[5][e[5][v]]]!=v for v in labels);conflict+=err
    if not err:agree=max(agree,len(labels))
 closures=0
 def walk(root,at,seen,offset,lo,hi,first,last,depth):
  nonlocal closures
  if closures>=69:return
  for e in bystart[at]:
   if e[6]==(last^1):continue
   x=max(lo,e[2]-offset);y=min(hi,e[3]-offset)
   if x>=y:continue
   if e[1]==root:
    if depth+1<=8 and offset+e[4]==0 and first<(e[6]^1):closures+=1
   elif depth+1<8 and e[1]>root and e[1] not in seen:
    walk(root,e[1],seen|{e[1]},offset+e[4],x,y,first,e[6],depth+1)
   if closures>=69:return
 for root in range(9):
  for e in bystart[root]:
   if e[1]>root:walk(root,e[1],{root,e[1]},e[4],e[2],e[3],e[6],e[6],1)
   if closures>=69:break
  if closures>=69:break
 extras=sum((h['i'],h['j'],h['start'],h['other_start'],h['length']) not in ANCHORS for h in H)
 return {'passages':len(H),'extras':extras,'closures':closures,'closure_status':'AT_LEAST' if closures>=69 else 'EXACT','noncommuting':nc,'triangle_agreements':agree,'triangle_failures':conflict}
def lags(S):
 hits=[0]*64;opp=[0]*64
 for i,j in combinations(range(9),2):
  x,y=S[i],S[j];limit=min(len(x),len(y));d=next((k for k in range(limit) if x[k]!=y[k]),limit)
  if not 0<d<limit:continue
  for pos in range(d+1,min(limit,d+65)):
   k=pos-d-1;opp[k]+=1;hits[k]+=x[pos]==y[pos]
 return hits,opp
def audit(p,r):
 check_physical(p); H=discovery(p['S']);assert H==p['H'],('passages',p['trial'],p['id']);fl=floors(p['S'],H)
 for k,v in fl.items():assert r[k]==v,(p['trial'],p['id'],k,r[k],v)
 h,o=lags(p['S']);assert h==r['lag_counts'] and o==r['opportunities'];assert sum(h[:32])==r['S2']
 z=a.bfs(a.edges(H));assert z==tuple(r[k] for k in ('R','J','M'));return {'trial':p['trial'],'id':p['id'],'language':p['language'],'book':p['book']['id'],'R':z[0],'J':z[1],'M':z[2],'C':a.corner(r)}
