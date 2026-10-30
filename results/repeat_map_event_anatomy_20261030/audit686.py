"""Independent sliding-window discovery and direct-deck physical replay."""
import collections

def discover(S):
 cuts=[]
 for i,a in enumerate(S):
  prefixes=[]
  for b in S[:i]:
   k=0
   while k<min(len(a),len(b)) and a[k]==b[k]:k+=1
   prefixes.append(k)
  cuts.append(max(prefixes,default=0))
 out=[]
 for i in range(len(S)):
  for j in range(i+1,len(S)):
   a,b=S[i],S[j]
   for d in range(1-len(a),len(b)):
    lo=max(cuts[i],cuts[j]-d,0,-d);hi=min(len(a),len(b)-d)
    if hi-lo<24:continue
    f={};back={};freq=collections.Counter();eq=0;end=lo;previous=-1
    for s in range(lo,hi):
     while end<hi:
      x,y=a[end],b[end+d]
      if (x in f and f[x]!=y) or (y in back and back[y]!=x):break
      f[x]=y;back[y]=x;freq[x]+=1;eq+=x==y;end+=1
     n=end-s
     if end!=previous and n>=24 and 4*eq<=n and n-len(f)>=3:
      out.append({'i':i,'j':j,'start':s,'end':end,'other_start':s+d,'other_end':end+d,'offset':d,'length':n,'strength':n-len(f),'distinct':len(f),'literal_equalities':eq,'arrows':[list(x) for x in sorted(f.items())]})
     previous=end
     if s<end:
      x,y=a[s],b[s+d];freq[x]-=1;eq-=x==y
      if not freq[x]:del freq[x];del f[x];del back[y]
     else:end=s+1
 return out

def physical(p):
 key=p['key']; n=len(key['deck']);guards=0;selected=0
 for expected,source in zip(p['S'],p['pt']):
  deck=key['deck'][:];queue=[None]*key['d'];last=None;out=[];decoded=[]
  for letter,cipher in zip(source,expected):
   shift=0 if key['kind']=='K0' else sum(x+1 for x in queue if x is not None)
   locations=[2*((a+shift)%(n//2)) if key['kind']=='RAIL' else key['read'][(a+shift)%len(key['read'])] for a in range(len(key['read']))]
   if key['guard'] and last is not None:
    lp=deck.index(last)
    for ix,site in enumerate(locations):
     if site==lp:locations[ix]=key['spare'];guards+=1
   c=deck[locations[letter]];out.append(c);decoded.append(locations.index(deck.index(cipher)))
   selected+=bool(key['guard'] and locations[letter]==key['spare'])
   old=letter if not key['d'] else queue.pop(0)
   action=key['S'] if old is None else key['actions'][old]
   deck=[deck[action[x]] for x in range(n)]
   if key['d']:queue.append(letter)
   last=c
  assert out==expected and decoded==source
 assert guards==p['guards'] and selected==p['selected_guards'];return sum(map(len,p['pt']))
