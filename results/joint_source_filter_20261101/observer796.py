"""Independent literal observer: exact 24-seed indexing, then maximal extension.

No historical observer is imported. Nonzero relative offsets only. Original
maximal equality must have length >=24+s; discard its first s coordinates.
The opening at offset zero is excluded entirely, including post-fork returns.
Same-clock no24 is separate: only starts strictly after the first fork count.
"""
from collections import defaultdict, Counter
from itertools import combinations

def windows(pt,s=0):
 assert s in (0,3)
 index=defaultdict(list)
 for i,p in enumerate(pt):
  for a in range(len(p)-23): index[tuple(p[a:a+24])].append((i,a))
 found=set()
 for locations in index.values():
  for (i,a),(j,b) in combinations(locations,2):
   if i==j or a==b: continue
   if i>j: i,j,a,b=j,i,b,a
   # Only the seed at the beginning of a maximal match is processed.
   if a and b and pt[i][a-1]==pt[j][b-1]: continue
   n=24
   while a+n<len(pt[i]) and b+n<len(pt[j]) and pt[i][a+n]==pt[j][b+n]: n+=1
   if n>=24+s: found.add((i,j,b-a,a+s,a+n))
 return sorted(found)

def from_spans(lengths,hs,include_classes=False):
 # Adjacency + flood fill, rather than the historical union-find reducer.
 offsets=[];n=0
 for length in lengths: offsets.append(n); n+=length
 edges=defaultdict(set)
 for i,j,d,a,b in hs:
  assert i<j and d!=0 and 0<=a<b<=lengths[i] and 0<=a+d<b+d<=lengths[j]
  for t in range(a,b):
   x,y=offsets[i]+t,offsets[j]+t+d; edges[x].add(y);edges[y].add(x)
 seen=set();classes=[]
 for x in sorted(edges):
  if x in seen:continue
  todo=[x];seen.add(x);cc=[]
  while todo:
   z=todo.pop();cc.append(z)
   for y in edges[z]:
    if y not in seen:seen.add(y);todo.append(y)
  classes.append(sorted(cc))
 hist=Counter(map(len,classes));merged=[]
 for h in sorted(hs):
  if merged and h[:3]==merged[-1][:3] and h[3]<merged[-1][4]:merged[-1][4]=max(h[4],merged[-1][4])
  else:merged.append(list(h))
 result=dict(R=sum(len(c) for c in classes),J=len(classes),M=len(merged),largest=max(hist,default=1),histogram={str(k):v for k,v in sorted(hist.items())},windows=[list(h) for h in sorted(hs)],lengths=[h[4]-h[3] for h in sorted(hs)])
 if include_classes:result['classes']=classes
 return result

def observe(pt,s=0,include_classes=False):return from_spans(list(map(len,pt)),windows(pt,s),include_classes)

def violations(pt):
 # Literal sliding slices, independent of a consecutive-run counter.
 bad=[]
 for i,j in combinations(range(len(pt)),2):
  f=next((t for t,(a,b) in enumerate(zip(pt[i],pt[j])) if a!=b),min(len(pt[i]),len(pt[j])))
  starts=[t for t in range(f+1,min(len(pt[i]),len(pt[j]))-23) if pt[i][t:t+24]==pt[j][t:t+24]]
  # One receipt per maximal run, matching the historical rejection identifier.
  bad.extend([i,j,t] for t in starts if t==f+1 or t-1 not in starts)
 return bad

def ancestry(pt,plan,opens):
 tags=[[{'kind':'opening','donor':None,'coordinate':t} if t<=opens[i] else {'kind':'filler','donor':None,'coordinate':t} for t in range(len(p))] for i,p in enumerate(pt)]
 for op in plan:
  i=op['body']
  for t in range(max(op['start'],0),min(op['end'],len(pt[i]))):
   tags[i][t]={'kind':'donor' if op.get('donor') is not None else 'filler','donor':op.get('donor'),'coordinate':t-op['start']}
 return tags

def classify_run(pt,tags,run):
 i,j,a=run;b=a+24
 while b<min(len(pt[i]),len(pt[j])) and pt[i][b]==pt[j][b]:b+=1
 labels=[]
 for t in range(a,b):
  x,y=tags[i][t],tags[j][t]
  if x['kind']==y['kind']=='opening':label='opening'
  elif x['kind']==y['kind']=='donor':
   label='donor' if (x['donor'],x['coordinate'])==(y['donor'],y['coordinate']) else 'donor-overlap'
  elif x['kind']==y['kind']=='filler':label='filler'
  else:label='mixed'
  labels.append(label)
 return dict(run=[i,j,a,b],labels=sorted(set(labels)),first_cause=labels[0] if len(set(labels))==1 else 'mixed',position_causes=dict(Counter(labels)),unexplained=0)
