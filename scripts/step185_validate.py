import collections,datetime,json,pathlib,time
P=pathlib.Path('results/self_window_encoder_screen_20261029');G=P/'generated'
rows=[json.loads(s) for s in (G/'selected.jsonl').read_text().splitlines()]; scores=[json.loads(s) for s in (G/'counts.jsonl').read_text().splitlines()];assert len(rows)==len(scores)==768

def canon(seq):
 d={};o=[]
 for x in seq:
  if x not in d:d[x]=len(d)
  o.append(d[x])
 return o

def direct(a,b,ca,cb,self_pair=False):
 out=[]
 for i in range(ca,len(a)-23):
  for j in range(max(cb,i+1) if self_pair else cb,len(b)-23):
   aa={};bb={};n=0;eq=0
   while i+n<len(a) and j+n<len(b):
    x,y=a[i+n],b[j+n]
    if aa.get(x,n)!=bb.get(y,n): break
    aa[x]=n;bb[y]=n;eq+=x==y;n+=1
   if n<24 or n-len(aa)<3 or eq*4>n:continue
   if i>ca and j>cb and canon(a[i-1:i+n])==canon(b[j-1:j+n]):continue
   out.append((i,j,n,n-len(aa),eq))
 return out

def run(b):
 cuts=[]
 for i,s in enumerate(b):
  best=0
  for t in b[:i]:
   k=0
   while k<min(len(s),len(t)) and s[k]==t[k]:k+=1
   best=max(best,k)
  cuts.append(best)
 adj=collections.defaultdict(set)
 for i in range(9):
  for j in range(i+1,9):
   for a,c,n,_,_ in direct(b[i],b[j],cuts[i],cuts[j]):
    for k in range(n):
     x=(i,a+k);y=(j,c+k);adj[x].add(y);adj[y].add(x)
 components={};index=0
 for x in adj:
  if x in components:continue
  index+=1; stack=[x];components[x]=index
  while stack:
   for y in adj[stack.pop()]:
    if y not in components:components[y]=index;stack.append(y)
 out=[]
 for i in range(9):
  for a,c,n,s,e in direct(b[i],b[i],cuts[i],cuts[i],True):
   linked=sum((i,a+k) in components and components[(i,a+k)]==components.get((i,c+k)) for k in range(n))
   out.append((i,c-a,a,c,n,s,e,linked))
 return sorted(out)
quota={'TB3':3,'TB6':3,'141':3,'O3':3,'Q4':2,'TS4':2}; neg=[]
for i,x in enumerate(scores):
 if not x['any'] and quota[x['cohort']]>0:neg.append(i);quota[x['cohort']]-=1
assert not any(quota.values()),quota
positive=[i for i,x in enumerate(scores) if x['any']]; indices=sorted(set(positive+neg));t=time.monotonic(); (P/'VALIDATION_SELECTION.json').write_text(json.dumps({'positives':positive,'negative_indices':neg,'quota_remaining':quota},indent=2)+'\n')
for z,i in enumerate(indices):
 got=run(rows[i]['packet']['S']);expected=sorted((w['body'],w['lag'],w['start'],w['other_start'],w['length'],w['strength'],w['literal'],w['linked']) for w in scores[i]['windows']);assert got==expected,('mismatch',i,got,expected)
 if (z+1)%32==0:print('validated',z+1,'of',len(indices),'seconds',round(time.monotonic()-t),flush=True)
(P/'VALIDATION.json').write_text(json.dumps({'passed':True,'packets':len(indices),'positive_packets':len(positive),'negative_packets':len(neg),'seconds':time.monotonic()-t,'method':'direct predecessor-distance canonical partitions, independent adjacency BFS graph','utc':datetime.datetime.now(datetime.timezone.utc).isoformat()},indent=2)+'\n')
print('validated',len(indices),flush=True)
