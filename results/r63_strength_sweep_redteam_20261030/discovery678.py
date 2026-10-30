"""Literal maximal substring discovery and triangle replay, step 678."""
from collections import defaultdict

def discover(messages):
 cut=[]
 for i,a in enumerate(messages):
  lengths=[0]
  for b in messages[:i]:
   n=0
   for x,y in zip(a,b):
    if x!=y: break
    n+=1
   lengths.append(n)
  cut.append(max(lengths))
 found=[]
 for i in range(9):
  for j in range(i+1,9):
   a,b=messages[i],messages[j]
   for shift in range(1-len(a),len(b)):
    start=max(cut[i],cut[j]-shift,0,-shift);stop=min(len(a),len(b)-shift)
    last_end=-1
    for pos in range(start,max(start,stop-23)):
     mapping={}; inverse={}; end=pos; identical=0
     while end<stop:
      x,y=a[end],b[end+shift]
      if (x in mapping and mapping[x]!=y) or (y in inverse and inverse[y]!=x): break
      mapping[x]=y;inverse[y]=x;identical+=x==y;end+=1
     length=end-pos
     if end!=last_end and length>=24 and 4*identical<=length and length-len(mapping)>=3:
      found.append({'i':i,'j':j,'start':pos,'end':end,'other_start':pos+shift,'other_end':end+shift,'offset':shift,'length':length,'strength':length-len(mapping),'distinct':len(mapping),'literal_equalities':identical,'arrows':[list(z) for z in sorted(mapping.items())]})
     last_end=end
 return found

def triangle(S,H):
 adj=defaultdict(list)
 for h in H:
  mapping=dict(h['arrows']);adj[h['i']].append((h['j'],h['start'],h['end'],h['offset'],mapping));adj[h['j']].append((h['i'],h['other_start'],h['other_end'],-h['offset'],{v:k for k,v in mapping.items()}))
 best=bad=0
 for root in range(9):
  for v,a,b,d,f in adj[root]:
   for w,c,e,g,m in adj[v]:
    if w==root:continue
    for z,h,k,q,n in adj[w]:
     if z!=root or d+g+q:continue
     lo=max(a,c-d,h-d-g);hi=min(b,e-d,k-d-g)
     if lo>=hi:continue
     labels=set(S[root][lo:hi]); errors=sum(n[m[f[x]]]!=x for x in labels);bad+=errors
     if not errors:best=max(best,len(labels))
 return best,bad
